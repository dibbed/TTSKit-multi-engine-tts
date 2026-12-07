"""Streaming contracts with provider stubs; no external calls."""
import threading
from contextlib import aclosing
from types import SimpleNamespace
from unittest.mock import Mock, patch

import pytest

from ttskit import stream_audio


@pytest.mark.asyncio
async def test_offline_guard_before_factory_access():
    with patch("ttskit.streaming.factory.get_engine") as get:
        with pytest.raises(ValueError, match="Offline"):
            await anext(stream_audio("test", engine="edge", offline=True))
        get.assert_not_called()


@pytest.mark.asyncio
async def test_piper_incremental_pcm_and_early_close():
    events = []
    def synthesize(*args, **kwargs):
        try:
            events.append("first")
            yield SimpleNamespace(audio_int16_bytes=b"\x01\x00")
            events.append("second")
            yield SimpleNamespace(audio_int16_bytes=b"\x02\x00")
        finally:
            events.append("closed")
    model = SimpleNamespace(config=SimpleNamespace(sample_rate=22050), synthesize=synthesize)
    engine = Mock()
    engine.voices = {"fa_IR-test":model}
    with patch("ttskit.streaming.factory.get_engine", return_value=engine), patch("ttskit.engines.piper_engine.SynthesisConfig", return_value=None):
        async with aclosing(stream_audio("test", engine="piper", voice="fa_IR-test", lang="fa", offline=True)) as stream:
            chunk = await anext(stream)
            assert chunk.format == "pcm_s16le" and chunk.sample_rate == 22050
            assert chunk.data == b"\x01\x00" and events == ["first"]
        assert events == ["first", "closed"]


@pytest.mark.asyncio
async def test_edge_preserves_fragments_and_closes():
    events = []
    class Provider:
        def __init__(self, text, voice, **kwargs):
            assert voice == "en-US-GuyNeural" and kwargs["rate"] == "+20%"
        async def stream(self):
            try:
                yield {"type":"WordBoundary"}
                yield {"type":"audio","data":b"first"}
                events.append("second")
                yield {"type":"audio","data":b"second"}
            finally:
                events.append("closed")
    engine = Mock(save_timeout_seconds=1)
    with patch("ttskit.streaming.factory.get_engine", return_value=engine), patch("ttskit.engines.edge_engine.edge_tts.Communicate", Provider):
        async with aclosing(stream_audio("test", engine="edge", voice="en-US-GuyNeural", rate=1.2)) as stream:
            assert (await anext(stream)).data == b"first"
            assert not events
        assert events == ["closed"]


@pytest.mark.asyncio
async def test_gtts_worker_not_event_loop():
    main = threading.get_ident()
    class Provider:
        def __init__(self, **kwargs):
            assert kwargs["timeout"] == (10,30)
        def stream(self):
            assert threading.get_ident() != main
            yield b"first"
            yield b"second"
    engine = Mock()
    engine._provider_language.return_value = "en"
    with patch("ttskit.streaming.factory.get_engine", return_value=engine), patch("ttskit.engines.gtts_engine.gTTS", Provider):
        chunks = [c async for c in stream_audio("test",engine="gtts")]
        assert [c.data for c in chunks] == [b"first",b"second"]


@pytest.mark.asyncio
async def test_conversion_and_disk_cache_offload(tmp_path):
    from ttskit.utils.audio_manager import AudioManager
    main = threading.get_ident()
    manager = AudioManager(cache_dir=str(tmp_path))
    def convert(*args):
        assert threading.get_ident() != main
        return b"converted"
    with patch("ttskit.utils.audio_manager._convert_audio_sync", side_effect=convert):
        assert await manager.process_audio(b"data",input_format="wav",output_format="mp3")==b"converted"
    def cached(*args):
        assert threading.get_ident() != main
        return b"cached"
    with patch.object(manager,"get_from_cache",side_effect=cached), patch("ttskit.utils.audio_manager.settings.enable_caching",True):
        assert await manager.get_audio("test","en","edge")==b"cached"
