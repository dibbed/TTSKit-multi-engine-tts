"""Measure real buffered engine requests using an explicitly versioned corpus."""
from __future__ import annotations

import argparse
import asyncio
import hashlib
import importlib.metadata
import io
import json
import platform
import statistics
import threading
import time
import wave
from pathlib import Path

import psutil
from pydub import AudioSegment

from ttskit.engines.edge_engine import EdgeEngine
from ttskit.engines.gtts_engine import GTTSEngine
from ttskit.engines.piper_engine import PiperEngine
from ttskit.model_store import load_manifest, verify_voice

ROOT = Path(__file__).resolve().parents[1]
VOICES = {"fa": "fa_IR-amir-medium", "en": "en_US-lessac-medium"}
EDGE = {"fa": "fa-IR-DilaraNeural", "en": "en-US-JennyNeural"}


def sha(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def wav_bytes(data: bytes, fmt: str) -> tuple[bytes, float]:
    if fmt != "wav":
        segment = AudioSegment.from_file(io.BytesIO(data), format=fmt)
        with io.BytesIO() as output:
            segment.export(output, format="wav")
            data = output.getvalue()
    with wave.open(io.BytesIO(data), "rb") as wav:
        duration = wav.getnframes() / wav.getframerate()
        if duration <= 0:
            raise ValueError("Empty decoded audio")
    return data, duration


async def run(args):
    corpus_path = ROOT / "data/evaluation/v1.json"
    corpus = json.loads(corpus_path.read_text(encoding="utf-8"))
    output = args.output.resolve()
    output.mkdir(parents=True, exist_ok=True)
    (output / "samples").mkdir(exist_ok=True)
    process = psutil.Process()
    model_dir = args.model_dir.resolve()
    for voice in VOICES.values():
        if not verify_voice(voice, model_dir):
            raise RuntimeError(f"Unverified model: {voice}")
    start = time.perf_counter()
    piper = PiperEngine(model_path=str(model_dir))
    load = time.perf_counter() - start
    engines = {"piper": piper}
    if args.online:
        engines.update(edge=EdgeEngine(save_timeout_seconds=12), gtts=GTTSEngine())
    rows, unavailable, concurrent, first_chunks = [], [], [], []
    for name in ("piper", "edge", "gtts"):
        if name not in engines:
            unavailable.append({"engine": name, "status": "not requested; online opt-in required"})
            continue
        engine = engines[name]
        for lang in ("fa", "en"):
            if not engine.supports_language(lang):
                unavailable.append({"engine": name, "language": lang, "status": "unsupported by installed engine"})
                continue
            voice = VOICES[lang] if name == "piper" else EDGE[lang] if name == "edge" else None
            cases = [c for c in corpus["cases"] if c["language"] == lang]
            if name != "piper":
                cases = cases[:args.online_cases]
            failed = False
            for case in cases:
                for repeat in range(args.repeats):
                    if failed:
                        break
                    samples = []
                    stop = threading.Event()
                    def sample_rss(stop=stop, samples=samples):
                        while not stop.wait(0.01):
                            samples.append(process.memory_info().rss)
                    watcher = threading.Thread(target=sample_rss, daemon=True)
                    before = process.cpu_times()
                    initial = process.memory_info().rss
                    watcher.start()
                    started = time.perf_counter()
                    try:
                        data = await engine.synth_async(case["text"], lang=lang, voice=voice)
                        wall = time.perf_counter() - started
                        after = process.cpu_times()
                        wav, duration = wav_bytes(data, "wav" if name == "piper" else "mp3")
                    except Exception as exc:
                        unavailable.append({"engine": name, "language": lang, "case": case["id"], "status": "provider or decode failure", "error_type": type(exc).__name__})
                        failed = True
                        break
                    finally:
                        stop.set()
                        watcher.join()
                    row = {
                        "engine": name, "language": lang, "case": case["id"], "repeat": repeat,
                        "voice": voice, "wall_s": wall, "audio_s": duration, "rtf": wall/duration,
                        "cpu_s": after.user+after.system-before.user-before.system,
                        "rss_before": initial, "rss_sampled_peak": max([initial, process.memory_info().rss,*samples]),
                        "sha256": sha(wav), "bytes": len(wav),
                    }
                    # The buffered API cannot deliver audio before completion.
                    row["buffered_first_audio_s"] = wall
                    if repeat == 0:
                        filename = f"{name}-{case['id']}.wav"
                        (output / "samples" / filename).write_bytes(wav)
                        row["sample"] = filename
                    rows.append(row)
                    print(name, case["id"], round(wall,3), round(row["rtf"],4), flush=True)
                if failed:
                    break
    # Upstream first-chunk measurements are separate invocations, not SDK TTFA.
    from piper import SynthesisConfig
    for name in engines:
        for lang in VOICES:
            if not any(r["engine"] == name and r["language"] == lang for r in rows):
                continue
            text = next(c["text"] for c in corpus["cases"] if c["language"] == lang)
            started = time.perf_counter()
            try:
                if name == "piper":
                    stream = iter(piper.voices[VOICES[lang]].synthesize(text, syn_config=SynthesisConfig(volume=0.8, length_scale=1.0, noise_scale=0.8, noise_w_scale=0.9, normalize_audio=True)))
                    try:
                        chunk = next(stream).audio_int16_bytes
                    finally:
                        stream.close()
                elif name == "edge":
                    import edge_tts
                    async def first_edge(text=text, lang=lang):
                        stream = edge_tts.Communicate(text, EDGE[lang]).stream()
                        try:
                            async for chunk in stream:
                                if chunk["type"] == "audio":
                                    return chunk["data"]
                            raise ValueError("No audio chunks")
                        finally:
                            await stream.aclose()
                    chunk = await asyncio.wait_for(first_edge(), timeout=12)
                else:
                    from gtts import gTTS
                    def first_gtts(text=text, lang=lang):
                        stream = gTTS(text=text, lang=lang, timeout=(10, 30)).stream()
                        try:
                            return next(stream)
                        finally:
                            stream.close()
                    chunk = await asyncio.to_thread(first_gtts)
                if not chunk:
                    raise ValueError("Empty chunk")
                first_chunks.append({"engine":name,"language":lang,"case":lang+"-01","upstream_first_chunk_s":time.perf_counter()-started,"bytes":len(chunk)})
            except Exception as exc:
                first_chunks.append({"engine":name,"language":lang,"status":"failed","error_type":type(exc).__name__})
    # Controlled Piper bursts, separate from the single-request measurement.
    for count in (1, 2, 4):
        case = corpus["cases"][0]
        started = time.perf_counter()
        data = await asyncio.gather(*(piper.synth_async(case["text"], lang="fa", voice=VOICES["fa"]) for _ in range(count)))
        wall = time.perf_counter() - started
        durations = [wav_bytes(x, "wav")[1] for x in data]
        concurrent.append({"requests":count,"wall_s":wall,"audio_s":sum(durations),"requests_per_second":count/wall})
    summary = []
    for name in engines:
        for lang in VOICES:
            selection = [r for r in rows if r["engine"]==name and r["language"]==lang]
            if selection:
                summary.append({"engine":name,"language":lang,"n":len(selection),
                                "median_wall_s":statistics.median(r["wall_s"] for r in selection),
                                "median_rtf":statistics.median(r["rtf"] for r in selection),
                                "max_sampled_rss_bytes":max(r["rss_sampled_peak"] for r in selection)})
    manifest=load_manifest()
    report={"schema":1,"corpus_version":corpus["version"],"corpus_sha256":sha(corpus_path.read_bytes()),
            "platform":platform.platform(),"python":platform.python_version(),"logical_cpus":psutil.cpu_count(),
            "versions":{pkg:importlib.metadata.version(pkg) for pkg in ("piper-tts","edge-tts","gTTS","psutil")},
            "voice_revision":manifest["revision"],"models":{v:manifest["voices"][v]["files"] for v in VOICES.values()},
            "piper_load_s":load,"rows":rows,"unavailable":unavailable,"concurrency":concurrent,"upstream_first_chunks":first_chunks,"summary":summary,
            "method":"Buffered engine wall time excludes decode; CPU excludes decode; sampled process RSS includes decode and all loaded engines; not a controlled quality study or true streaming TTFA. Online cases are a bounded subset, only compare paired case IDs."}
    (output/"report.json").write_bytes((json.dumps(report,indent=2,ensure_ascii=False)+"\n").encode("utf-8"))
    print(json.dumps({"summary":summary,"unavailable":unavailable,"concurrency":concurrent,"upstream_first_chunks":first_chunks},indent=2),flush=True)


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--model-dir",type=Path,required=True)
    parser.add_argument("--output",type=Path,default=Path("quality-results"))
    parser.add_argument("--repeats",type=int,default=1,choices=range(1,6))
    parser.add_argument("--online",action="store_true",help="Send only synthetic corpus prompts to Edge/gTTS")
    parser.add_argument("--online-cases",type=int,default=2,choices=range(1,8))
    asyncio.run(run(parser.parse_args()))


if __name__=="__main__":
    main()
