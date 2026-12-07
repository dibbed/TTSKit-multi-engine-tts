"""Regression checks independent of the legacy global test mocks."""

import io
import wave
from types import SimpleNamespace
from unittest.mock import AsyncMock, Mock, patch

import pytest

from ttskit.engines.piper_engine import PiperEngine
from ttskit.exceptions import TTSKitEngineError
from ttskit.public import SynthConfig, TTS


@pytest.mark.asyncio
async def test_explicit_piper_failure_never_uses_cloud_fallback():
    tts = object.__new__(TTS)
    tts.cache_enabled = False
    engine = SimpleNamespace(synth_async=AsyncMock(side_effect=RuntimeError("no local voice")))
    request = SynthConfig(text="private text", engine="piper", cache=False)
    with (
        patch("ttskit.public.engine_factory.get_engine", return_value=engine),
        patch.object(TTS, "_try_fallback_engines", new_callable=AsyncMock) as fallback,
    ):
        with pytest.raises(TTSKitEngineError, match="fallback disabled"):
            await tts.synth_async(request)
        fallback.assert_not_awaited()


def test_piper_wav_uses_voice_sample_rate_and_inverse_speed():
    engine = object.__new__(PiperEngine)
    config = SimpleNamespace(sample_rate=16000)
    chunk = SimpleNamespace(audio_int16_bytes=b"\x00\x00" * 160)
    synthesize = Mock(return_value=[chunk])
    engine.voices = {"test": SimpleNamespace(config=config, synthesize=synthesize)}
    with patch("ttskit.engines.piper_engine.SynthesisConfig", side_effect=SimpleNamespace):
        audio = engine._synth_sync_to_bytes("hello", "test", rate=2.0)
    with wave.open(io.BytesIO(audio), "rb") as wav:
        assert wav.getframerate() == 16000
        assert wav.getnframes() == 160
    assert synthesize.call_args.kwargs["syn_config"].length_scale == 0.5


def test_piper_conversion_fails_if_ffmpeg_is_unavailable():
    with patch("ttskit.utils.audio.check_ffmpeg_available", return_value=False):
        with pytest.raises(RuntimeError, match="FFmpeg"):
            PiperEngine._convert_wav(b"RIFF", "mp3")


def test_factory_uses_configured_local_model_directory(tmp_path):
    from ttskit.engines.factory import EngineFactory

    factory = EngineFactory()
    runtime = Mock()
    factory.engine_classes["piper"] = runtime
    with patch("ttskit.config.settings", SimpleNamespace(piper_model_path=str(tmp_path), piper_use_cuda=False)):
        factory.get_engine("piper")
    runtime.assert_called_once_with(model_path=str(tmp_path), use_cuda=False)
