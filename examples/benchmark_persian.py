"""Reproducible, opt-in local Persian speech benchmark; no text sent online."""
import argparse
import asyncio
import importlib.metadata
import io
import json
import platform
import statistics
import time
import wave
from pathlib import Path

import psutil
from piper import SynthesisConfig
from ttskit.engines.piper_engine import PiperEngine
from ttskit.model_store import install_voice, verify_voice, load_manifest

CASES = {
    "short": "سلام دنیا، امروز حال شما چطور است؟",
    "numbers": "در تاریخ ۱۴۰۵/۰۹/۱۶ مبلغ ۲۵۰٬۰۰۰ تومان پرداخت شد.",
    "mixed": "نسخه Python 3.12 و API جدید آماده است.",
    "spacing": "می‌خواهم کتاب‌های روان‌شناسی را دوباره مطالعه کنم.",
    "names": "علی، سارا و مریم از گرگان به تهران رفتند.",
    "punctuation": "واقعاً؟ بله! این یک آزمایشِ کوتاه است.",
    "long": "یادگیری یک فرایند تدریجی است. " * 8,
}
VOICE = "fa_IR-amir-medium"

def seconds(data):
    with wave.open(io.BytesIO(data), "rb") as wav:
        if not wav.getnframes() or wav.getnchannels() != 1:
            raise ValueError("Invalid synthesized WAV")
        return wav.getnframes() / wav.getframerate()

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--model-dir", type=Path, default=Path("models/piper"))
    parser.add_argument("--output", type=Path, default=Path("benchmark-results"))
    parser.add_argument("--repeats", type=int, default=3)
    parser.add_argument("--download", action="store_true")
    args = parser.parse_args()
    if args.repeats < 1:
        parser.error("--repeats must be positive")
    if args.download:
        install_voice(VOICE, args.model_dir)
    if not verify_voice(VOICE, args.model_dir):
        parser.error("Voice integrity check failed; run with --download")
    args.output.mkdir(parents=True, exist_ok=True)
    proc = psutil.Process()
    initial_rss = proc.memory_info().rss
    start = time.perf_counter()
    engine = PiperEngine(model_path=str(args.model_dir))
    load_seconds = time.perf_counter() - start
    if VOICE not in engine.voices:
        raise RuntimeError("Persian voice failed to load")
    voice = engine.voices[VOICE]
    rows = []
    for case, text in CASES.items():
        for repeat in range(args.repeats):
            start = time.perf_counter()
            data = asyncio.run(engine.synth_async(text, lang="fa", voice=VOICE, output_format="wav"))
            elapsed = time.perf_counter() - start
            duration = seconds(data)
            # Direct upstream stream timing is separate from the SDK's buffered WAV API.
            start = time.perf_counter()
            chunks = iter(voice.synthesize(text, syn_config=SynthesisConfig()))
            first = next(chunks)
            ttfa = time.perf_counter() - start
            if not first.audio_int16_bytes:
                raise RuntimeError("Empty first audio chunk")
            chunks.close()
            rows.append({"case": case, "repeat": repeat, "wall_s": elapsed, "audio_s": duration,
                         "rtf": elapsed / duration, "first_chunk_s": ttfa,
                         "rss_bytes_after": proc.memory_info().rss, "wav_bytes": len(data)})
            if repeat == 0:
                (args.output / (case + ".wav")).write_bytes(data)
    wav = (args.output / "long.wav").read_bytes()
    conversion = {}
    for fmt in ("mp3", "ogg"):
        start = time.perf_counter()
        converted = engine._convert_wav(wav, fmt)
        conversion[fmt] = {"wall_s": time.perf_counter()-start, "bytes": len(converted)}
    report = {
        "platform": platform.platform(), "cpu_architecture": platform.machine(),
        "logical_cpu_count": psutil.cpu_count(), "physical_cpu_count": psutil.cpu_count(logical=False),
        "python": platform.python_version(),
        "piper_version": importlib.metadata.version("piper-tts"),
        "voice": VOICE, "voice_revision": load_manifest()["revision"],
        "model_bytes": (args.model_dir / (VOICE+".onnx")).stat().st_size,
        "load_s": load_seconds, "initial_rss_bytes": initial_rss,
        "repeats": args.repeats, "rows": rows, "conversion": conversion,
        "median_rtf": statistics.median(row["rtf"] for row in rows),
        "median_first_chunk_s": statistics.median(row["first_chunk_s"] for row in rows),
        "max_sampled_rss_bytes": max(row["rss_bytes_after"] for row in rows),
        "notes": ["CPU inference; no external provider", "RSS sampled after each call, not true peak",
                  "First-chunk timing uses upstream Piper stream, not buffered TTSKit API",
                  "First repeat includes first-use overhead; subsequent repeats are warm",
                  "No human quality ratings are implied"],
    }
    (args.output / "report.json").write_text(json.dumps(report, indent=2)+"\n", encoding="utf-8")
    print(json.dumps({k:v for k,v in report.items() if k != "rows"}, indent=2))

if __name__ == "__main__":
    main()
