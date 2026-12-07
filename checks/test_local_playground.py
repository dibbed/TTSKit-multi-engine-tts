import io
import json
import threading
import urllib.error
import urllib.request
import wave

from examples.local_playground import make_server


def test_loopback_only_and_input_bounds():
    output = io.BytesIO()
    with wave.open(output, "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(22050)
        w.writeframes(b"\x00\x00" * 100)
    calls = []
    def synth(text, lang):
        calls.append((text, lang))
        return output.getvalue()
    with make_server(0, synth) as server:
        thread = threading.Thread(target=server.serve_forever)
        thread.start()
        try:
            url = f"http://127.0.0.1:{server.server_port}"
            def post(data, origin):
                req = urllib.request.Request(url+"/synth", data=json.dumps(data).encode(), headers={"Content-Type":"application/json","Origin":origin})  # noqa: S310 - fixed loopback HTTP URL
                try:
                    with urllib.request.urlopen(req,timeout=5) as r:  # noqa: S310 - fixed loopback HTTP URL
                        return r.status,r.read()
                except urllib.error.HTTPError as e:
                    return e.code,e.read()
            assert post({"text":"test","lang":"en"},"https://other.invalid")[0]==403
            assert post({"text":"x"*501,"lang":"en"},url)[0]==400
            assert post({"text":"test","lang":"ar"},url)[0]==400
            code,data=post({"text":"سلام","lang":"fa"},url)
            assert code==200 and data==output.getvalue()
            assert calls==[("سلام","fa")]
        finally:
            server.shutdown()
            thread.join()
