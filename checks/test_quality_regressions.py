"""Real SDK contracts; no provider credentials or network calls."""
import asyncio
from pathlib import Path
from unittest.mock import AsyncMock, Mock, patch

import pytest

from ttskit.engines.edge_engine import EdgeEngine
from ttskit.engines.gtts_engine import GTTSEngine
from ttskit.exceptions import TTSKitEngineError
from ttskit.public import TTS, SynthConfig


@pytest.mark.asyncio
async def test_default_piper_fails_closed():
    sdk = object.__new__(TTS)
    sdk.default_engine = "piper"
    sdk.cache_enabled = False
    local = Mock(synth_async=AsyncMock(side_effect=RuntimeError("local failure")))
    with patch("ttskit.public.engine_factory.get_engine", return_value=local) as get, patch.object(TTS, "_try_fallback_engines", new_callable=AsyncMock) as fallback:
        with pytest.raises(TTSKitEngineError):
            await sdk.synth_async(SynthConfig("private", cache=False))
        get.assert_called_once_with("piper")
        fallback.assert_not_awaited()


@pytest.mark.asyncio
async def test_edge_async_respects_voice_and_rate(monkeypatch):
    captured = {}
    class Communicate:
        def __init__(self, text, voice, **kwargs):
            captured.update(text=text, voice=voice, **kwargs)
        async def save(self, path):
            captured["path"] = Path(path)
            await asyncio.sleep(0)
            Path(path).write_bytes(b"ID3-example")
    monkeypatch.setattr("ttskit.engines.edge_engine.edge_tts.Communicate", Communicate)
    engine = EdgeEngine()
    assert await engine.synth_async("example", voice="en-US-GuyNeural", rate=1.2) == b"ID3-example"
    assert captured["voice"] == "en-US-GuyNeural"
    assert captured["rate"] == "+20%"
    assert not captured["path"].exists()


@pytest.mark.asyncio
async def test_edge_failure_removes_partial_output(monkeypatch):
    paths = []
    class Communicate:
        def __init__(self, *args, **kwargs): pass
        async def save(self, path):
            paths.append(Path(path))
            Path(path).write_bytes(b"partial")
            raise RuntimeError("failed")
    monkeypatch.setattr("ttskit.engines.edge_engine.edge_tts.Communicate", Communicate)
    with pytest.raises(TTSKitEngineError):
        await EdgeEngine().synth_async("example")
    assert paths and not paths[0].parent.exists()


@pytest.mark.asyncio
async def test_gtts_bytes_without_temp_file(monkeypatch):
    calls = []
    class Provider:
        def __init__(self, **kwargs): calls.append(kwargs)
        def write_to_fp(self, fp): fp.write(b"ID3-example")
    monkeypatch.setattr("ttskit.engines.gtts_engine.gTTS", Provider)
    assert await GTTSEngine().synth_async("example", "en") == b"ID3-example"
    assert calls[0]["timeout"] == (10, 30)


def test_pinned_corrupt_voice_not_loaded(tmp_path, monkeypatch):
    from ttskit.engines.piper_engine import PiperEngine
    (tmp_path / "fa_IR-amir-medium.onnx").write_bytes(b"corrupt")
    load = Mock()
    monkeypatch.setattr("ttskit.engines.piper_engine.PiperVoice.load", load)
    engine = PiperEngine(model_path=str(tmp_path))
    assert not engine.is_available()
    load.assert_not_called()


def test_reused_sdk_registry_does_not_reload_engine():
    from ttskit.engines.factory import EngineFactory
    from ttskit.engines.registry import EngineRegistry
    factory = EngineFactory()
    factory.engine_classes = {"gtts": Mock(return_value=GTTSEngine())}
    registry = EngineRegistry()
    factory.setup_registry(registry, reuse=True)
    first = registry.get_engine("gtts")
    factory.setup_registry(registry, reuse=True)
    assert registry.get_engine("gtts") is first
    factory.engine_classes["gtts"].assert_called_once()


@pytest.mark.asyncio
async def test_bot_offline_failure_never_uses_smart_cache_or_router():
    from types import SimpleNamespace

    from ttskit.bot.unified_bot import UnifiedTTSBot
    bot = UnifiedTTSBot("synthetic-token", offline_only=True)
    bot.adapter = Mock()
    bot.adapter.send_message = AsyncMock(return_value=SimpleNamespace(id=1))
    bot.adapter.send_voice = AsyncMock()
    bot._send_error_message = AsyncMock()
    bot.smart_router = Mock(synth_async=AsyncMock())
    sdk = Mock(synth_async=AsyncMock(side_effect=RuntimeError("local failure")))
    with patch("ttskit.bot.unified_bot.TTS", return_value=sdk), patch("ttskit.bot.unified_bot.audio_manager_module.audio_manager.get_audio", new_callable=AsyncMock) as cache:
        await bot._process_tts_request(SimpleNamespace(chat_id=1,id=2), "private", "fa")
        request = sdk.synth_async.call_args.args[0]
        assert request.engine == "piper" and request.cache is False
        cache.assert_not_awaited()
        bot.smart_router.synth_async.assert_not_awaited()
        bot.adapter.send_voice.assert_not_awaited()
        bot._send_error_message.assert_awaited_once()


@pytest.mark.asyncio
async def test_configured_local_default_fails_closed():
    with patch("ttskit.public.settings.default_engine", "piper"), patch.object(TTS,"_setup_engines"):
        sdk = TTS(cache_enabled=False)
    assert sdk.default_engine == "piper"
    local = Mock(synth_async=AsyncMock(side_effect=RuntimeError("local failure")))
    with patch("ttskit.public.engine_factory.get_engine", return_value=local) as get, patch.object(TTS,"_try_fallback_engines",new_callable=AsyncMock) as fallback:
        with pytest.raises(TTSKitEngineError):
            await sdk.synth_async(SynthConfig("private",cache=False))
        get.assert_called_once_with("piper")
        fallback.assert_not_awaited()
