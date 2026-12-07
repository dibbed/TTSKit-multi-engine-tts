"""Native, incremental speech delivery with explicit engine selection.

No automatic fallback, full-file conversion or disk cache is involved.
"""
from __future__ import annotations

import asyncio
import math
from collections.abc import AsyncGenerator, Iterator
from contextlib import aclosing
from dataclasses import dataclass
from typing import cast

from .engines.factory import factory
from .exceptions import EngineNotAvailableError, TTSKitEngineError


@dataclass(frozen=True)
class SpeechChunk:
    data: bytes
    engine: str
    format: str
    sample_rate: int | None = None
    channels: int | None = None
    sample_width: int | None = None


async def _next_chunk(iterator: Iterator):
    # A worker may still be executing native or blocking network code after
    # cancellation. Wait for that one operation before closing its iterator.
    task = asyncio.create_task(asyncio.to_thread(next, iterator, None))
    try:
        return await asyncio.shield(task)
    except asyncio.CancelledError:
        try:
            await task
        except Exception:
            pass
        raise


async def _iterate(iterator: Iterator) -> AsyncGenerator:
    try:
        while True:
            chunk = await _next_chunk(iterator)
            if chunk is None:
                return
            yield chunk
    finally:
        close = getattr(iterator, "close", None)
        if close is not None:
            await asyncio.to_thread(close)


async def stream_audio(
    text: str, *, engine: str, lang: str = "en", voice: str | None = None,
    rate: float = 1.0, pitch: float = 0.0, offline: bool = False,
) -> AsyncGenerator[SpeechChunk, None]:
    """Yield native PCM16LE (Piper) or MP3 (Edge/gTTS) as it arrives.

    Use contextlib.aclosing when stopping consumption early. MP3 chunks are
    fragments of a single encoded stream, not individually decodable files.
    Piper chunks are raw mono PCM, not WAV files. No output is cached.
    """
    if engine not in {"piper", "edge", "gtts"}:
        raise ValueError("Streaming requires an explicit supported engine")
    if offline and engine != "piper":
        raise ValueError("Offline streaming requires Piper")
    if not text.strip() or len(text) > 5000:
        raise ValueError("Text must contain 1–5000 characters")
    if not math.isfinite(rate) or not 0.1 <= rate <= 3.0 or pitch != 0:
        raise ValueError("Streaming supports rate 0.1–3.0 and zero pitch")
    if engine == "gtts" and (rate != 1.0 or voice is not None):
        raise ValueError("gTTS does not support voice or rate control")

    selected = await asyncio.to_thread(factory.get_engine, engine)
    if selected is None or not selected.is_available():
        raise EngineNotAvailableError(engine, "Requested streaming engine unavailable")
    if not selected.supports_language(lang.split("-")[0]):
        raise ValueError(f"{engine} does not support language {lang!r}")

    emitted = False
    if engine == "piper":
        from .engines.piper_engine import PiperEngine, SynthesisConfig
        piper = cast(PiperEngine, selected)
        key = voice or piper._find_best_voice(lang)
        if not key or key not in piper.voices:
            raise ValueError("Requested local voice is unavailable")
        if not voice and not key.startswith(lang.replace("-", "_").split("_")[0] + "_"):
            raise ValueError("No matching local voice")
        model = piper.voices[key]
        source = iter(model.synthesize(text, syn_config=SynthesisConfig(
            volume=0.8, length_scale=1.0 / rate, noise_scale=0.8,
            noise_w_scale=0.9, normalize_audio=True,
        )))
        async with aclosing(_iterate(source)) as chunks:
            async for chunk in chunks:
                data = chunk.audio_int16_bytes
                if data:
                    emitted = True
                    yield SpeechChunk(data, engine, "pcm_s16le", model.config.sample_rate, 1, 2)
    elif engine == "edge":
        from .engines.edge_engine import EdgeEngine, edge_tts
        edge = cast(EdgeEngine, selected)
        source = edge_tts.Communicate(
            text, voice or edge._pick_voice(lang),
            rate=f"{round((rate - 1) * 100):+d}%",
        ).stream()
        async with aclosing(source):
            while True:
                try:
                    chunk = await asyncio.wait_for(anext(source), edge.save_timeout_seconds)
                except StopAsyncIteration:
                    break
                if chunk["type"] == "audio" and chunk["data"]:
                    emitted = True
                    yield SpeechChunk(chunk["data"], engine, "mp3")
    else:
        from .engines.gtts_engine import GTTSEngine, gTTS
        google = cast(GTTSEngine, selected)
        source = iter(gTTS(text=text, lang=google._provider_language(lang),
                           timeout=(10, 30)).stream())
        async with aclosing(_iterate(source)) as chunks:
            async for data in chunks:
                if data:
                    emitted = True
                    yield SpeechChunk(data, engine, "mp3")
    if not emitted:
        raise TTSKitEngineError("Provider returned no audio chunks", engine)
