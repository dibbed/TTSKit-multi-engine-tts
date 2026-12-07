"""Verify native streaming with real models; online providers require explicit opt-in."""
import argparse
import asyncio
import io
import json
import time
from contextlib import aclosing
from pathlib import Path

from pydub import AudioSegment

from ttskit import stream_audio
from ttskit.config import settings
from ttskit.model_store import verify_voice


async def run(args):
    for voice in ("fa_IR-amir-medium", "en_US-lessac-medium"):
        if not verify_voice(voice, args.model_dir):
            raise ValueError(f"Unverified model: {voice}")
    settings.piper_model_path = str(args.model_dir.resolve())
    texts = {"fa": "سلام دنیا. این یک آزمایش جریان صوت است. " * 4,
             "en": "Hello world. This is a real streaming test. " * 4}
    pairs = [("piper","fa","fa_IR-amir-medium"),("piper","en","en_US-lessac-medium")]
    if args.online:
        pairs += [("edge","fa","fa-IR-DilaraNeural"),("edge","en","en-US-JennyNeural"),("gtts","en",None)]
    rows = []
    for engine, lang, voice in pairs:
        started = time.perf_counter()
        first = None
        chunks = []
        async with aclosing(stream_audio(texts[lang],engine=engine,lang=lang,voice=voice,offline=engine=="piper")) as stream:
            async for chunk in stream:
                if first is None:
                    first = time.perf_counter()-started
                    meta = chunk
                chunks.append(chunk.data)
        wall = time.perf_counter()-started
        data = b"".join(chunks)
        if meta.format == "pcm_s16le":
            assert len(data) % 2 == 0
            duration = len(data)/(2*meta.sample_rate)
        else:
            duration = len(AudioSegment.from_file(io.BytesIO(data), format="mp3"))/1000
        assert len(chunks)>1 and duration>0 and first<wall
        rows.append({"engine":engine, "language":lang, "first_chunk_s":first,
                     "complete_s":wall, "chunks":len(chunks), "duration_s":duration,
                     "bytes":len(data), "format":meta.format})
    args.output.parent.mkdir(parents=True,exist_ok=True)
    args.output.write_text(json.dumps(rows,indent=2),encoding="utf-8")
    print(json.dumps(rows,indent=2))


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--model-dir",type=Path,required=True)
    parser.add_argument("--output",type=Path,default=Path("quality-results/streaming-real.json"))
    parser.add_argument("--online",action="store_true")
    asyncio.run(run(parser.parse_args()))
