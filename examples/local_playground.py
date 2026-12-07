"""Single-request loopback speech playground; Piper only, no text persistence."""
from __future__ import annotations

import argparse
import json
from collections.abc import Callable
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path

MAX_TEXT = 500
MAX_BODY = 8192
MAX_WAV = 12 * 1024 * 1024
PAGE = """<!doctype html><html lang="en"><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>TTSKit offline playground</title>
<style>body{font:16px system-ui;max-width:680px;margin:32px auto;padding:0 16px}
textarea,select,button,audio{display:block;width:100%;box-sizing:border-box;margin:12px 0}
textarea{min-height:110px;padding:8px}button{padding:10px}p{line-height:1.55}</style>
<h1>TTSKit local speech playground</h1><p>Piper only. No cloud requests or saved input.
One synthesis request at a time; maximum 500 characters.</p>
<label for="lang">Language</label><select id="lang"><option value="fa">فارسی</option>
<option value="en">English</option></select>
<label for="text">Text</label><textarea id="text" maxlength="500" dir="auto">سلام دنیا</textarea>
<button id="go">Generate locally</button><p id="status" role="status"></p><audio id="audio" controls></audio>
<script>
const go=document.getElementById('go'), status=document.getElementById('status'),
audio=document.getElementById('audio'); let url;
go.onclick=async()=>{go.disabled=true;status.textContent='Generating locally...';
try{const r=await fetch('/synth',{method:'POST',headers:{'Content-Type':'application/json'},
body:JSON.stringify({text:document.getElementById('text').value,lang:document.getElementById('lang').value})});
if(!r.ok)throw Error('Request failed ('+r.status+')');
if(url)URL.revokeObjectURL(url);url=URL.createObjectURL(await r.blob());audio.src=url;
status.textContent='Ready. Play the generated WAV.';
}catch(e){status.textContent=e.message;}finally{go.disabled=false;}};
</script></html>"""


def make_server(port: int, synthesize: Callable[[str, str], bytes]) -> HTTPServer:
    class Handler(BaseHTTPRequestHandler):
        def setup(self):
            super().setup()
            self.connection.settimeout(8)

        def log_message(self, *_args):
            pass  # do not log input or URLs

        def respond(self, code, body, content_type):
            self.send_response(code)
            self.send_header("Content-Type", content_type)
            self.send_header("Content-Length", str(len(body)))
            self.send_header("Cache-Control", "no-store")
            self.send_header("X-Content-Type-Options", "nosniff")
            self.send_header("X-Frame-Options", "DENY")
            self.end_headers()
            self.wfile.write(body)

        def trusted_host(self):
            return self.headers.get("Host") == f"127.0.0.1:{self.server.server_port}"

        def do_GET(self):
            if not self.trusted_host():
                self.respond(403, b"Local host required", "text/plain")
            elif self.path == "/":
                self.respond(200, PAGE.encode("utf-8"), "text/html; charset=utf-8")
            else:
                self.respond(404, b"Not found", "text/plain")

        def do_POST(self):
            # Consume only bounded bodies before rejecting, so closing the
            # connection with unread bytes does not reset a valid 4xx response.
            try:
                size = int(self.headers.get("Content-Length", "0"))
                if not 0 < size <= MAX_BODY:
                    raise ValueError
                body = self.rfile.read(size)
                if len(body) != size:
                    raise ValueError
            except (ValueError, OSError):
                self.respond(400, b"Invalid input", "text/plain")
                return
            expected = f"http://127.0.0.1:{self.server.server_port}"
            if not self.trusted_host() or self.headers.get("Origin") != expected:
                self.respond(403, b"Same-origin local request required", "text/plain")
                return
            if self.path != "/synth" or self.headers.get("Content-Type") != "application/json":
                self.respond(415, b"Expected JSON at /synth", "text/plain")
                return
            try:
                data = json.loads(body)
                text, lang = data["text"], data["lang"]
                if not isinstance(text, str) or not text.strip() or len(text) > MAX_TEXT or lang not in ("fa", "en"):
                    raise ValueError
            except (ValueError, KeyError, TypeError, OSError):
                self.respond(400, b"Invalid input", "text/plain")
                return
            try:
                wav = synthesize(text, lang)
                if not wav.startswith(b"RIFF") or len(wav) > MAX_WAV:
                    raise ValueError
            except Exception:
                self.respond(503, b"Local synthesis failed or output exceeded limit", "text/plain")
                return
            self.respond(200, wav, "audio/wav")

    # Deliberately serial HTTPServer: no unbounded worker threads.
    return HTTPServer(("127.0.0.1", port), Handler)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--model-dir", type=Path, required=True)
    parser.add_argument("--port", type=int, default=8766)
    args = parser.parse_args()
    from ttskit.config import settings
    from ttskit.model_store import verify_voice
    from ttskit.public import TTS, SynthConfig

    voices = {"fa": "fa_IR-amir-medium", "en": "en_US-lessac-medium"}
    if not all(verify_voice(voice, args.model_dir) for voice in voices.values()):
        parser.error("Both pinned voices must be downloaded and verified first")
    settings.piper_model_path = str(args.model_dir.resolve())
    sdk = TTS(default_engine="piper", cache_enabled=False)

    def synthesize(text, lang):
        return sdk.synth(SynthConfig(text, lang=lang, voice=voices[lang],
                                     engine="piper", output_format="wav", cache=False)).data

    with make_server(args.port, synthesize) as server:
        print(f"Open http://127.0.0.1:{server.server_port} (Ctrl+C to stop)")
        try:
            server.serve_forever()
        except KeyboardInterrupt:
            pass


if __name__ == "__main__":
    main()
