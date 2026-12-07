import os
import time
from unittest.mock import AsyncMock, Mock, patch

import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient

from ttskit.api.dependencies import get_session
from ttskit.api.routers import synthesis, engines
from ttskit.config import settings
from ttskit.utils.audio_manager import AudioManager
from ttskit.public import SynthConfig, TTS


@pytest.mark.parametrize("method,path,payload", [
    ("GET", "/api/v1/engines", None),
    ("GET", "/api/v1/engines/gtts", None),
    ("GET", "/api/v1/engines/gtts/voices", None),
    ("GET", "/api/v1/engines/gtts/test", None),
    ("GET", "/api/v1/capabilities", None),
    ("GET", "/api/v1/voices", None),
    ("POST", "/api/v1/synth", {"text":"test","lang":"en"}),
    ("POST", "/api/v1/synth/batch", {"texts":["test"],"lang":"en"}),
    ("GET", "/api/v1/synth/preview?text=test&lang=en", None),
])
def test_auth_enabled_routes_reject_missing_bearer(monkeypatch,method,path,payload):
    app=FastAPI()
    app.include_router(synthesis.router)
    app.include_router(engines.router)
    app.dependency_overrides[get_session] = lambda: Mock()
    monkeypatch.setattr(settings, "enable_auth", True)
    monkeypatch.setattr(settings, "enable_rate_limiting", False)
    with patch.object(synthesis, "init_tts", side_effect=AssertionError("unauthenticated synthesis reached")):
        response=TestClient(app,raise_server_exceptions=False).request(method,path,json=payload)
    assert response.status_code == 401, response.text


@pytest.mark.asyncio
async def test_legacy_cache_separates_format_and_voice(tmp_path):
    manager=AudioManager(cache_dir=str(tmp_path))
    async def generate(text,lang,engine,voice,effects,fmt):
        return f"{voice}:{fmt}".encode()
    with patch.object(manager,"_generate_audio",side_effect=generate) as synth:
        assert await manager.get_audio("hello","en","edge",voice="a",format="mp3")==b"a:mp3"
        assert await manager.get_audio("hello","en","edge",voice="b",format="mp3")==b"b:mp3"
        assert await manager.get_audio("hello","en","edge",voice="b",format="wav")==b"b:wav"
        assert await manager.get_audio("hello","en","edge",voice="b",format="wav")==b"b:wav"
        assert synth.await_count==3
    assert "hello" not in (tmp_path/"cache_index.json").read_text()


@pytest.mark.asyncio
async def test_legacy_cache_does_not_reuse_expired_ogg(tmp_path):
    manager=AudioManager(cache_dir=str(tmp_path),max_file_age=1)
    with patch.object(manager,"_generate_audio",new_callable=AsyncMock,side_effect=[b"old",b"fresh"]) as synth:
        assert await manager.get_audio("hello","en","edge",format="ogg")==b"old"
        cached=next(tmp_path.glob("*.ogg"))
        os.utime(cached,(time.time()-10,time.time()-10))
        assert await manager.get_audio("hello","en","edge",format="ogg")==b"fresh"
        assert synth.await_count==2


def test_sdk_cache_keys_are_unambiguous():
    tts=object.__new__(TTS)
    a=SynthConfig(text="a|b",lang="c")
    b=SynthConfig(text="a",lang="b|c")
    assert tts._generate_cache_key(a)!=tts._generate_cache_key(b)


@pytest.mark.asyncio
@pytest.mark.parametrize("bad_output", [None, b"", object()])
async def test_router_does_not_report_invalid_output_as_success(monkeypatch, bad_output):
    from ttskit.engines.smart_router import SmartRouter
    from ttskit.exceptions import AllEnginesFailedError
    engine = Mock(synth_async=AsyncMock(return_value=bad_output))
    engine.is_available.return_value = True
    registry = Mock()
    registry.get_engine.return_value = engine
    registry.meets_requirements.return_value = True
    router = SmartRouter(registry)
    monkeypatch.setattr(router, "select_best_engine", lambda *args: "test")
    monkeypatch.setattr(router, "get_engine_ranking", lambda *args: ["test"])
    with pytest.raises(AllEnginesFailedError):
        await router.synth_async("test", "en")
    registry.record_success.assert_not_called()


@pytest.mark.asyncio
async def test_router_honors_disabled_fallback(monkeypatch):
    from ttskit.engines.smart_router import SmartRouter
    from ttskit.exceptions import AllEnginesFailedError
    primary = Mock(synth_async=AsyncMock(side_effect=RuntimeError("unavailable")))
    secondary = Mock(synth_async=AsyncMock(return_value=b"other"))
    registry = Mock()
    registry.meets_requirements.return_value = True
    registry.get_engine.side_effect = {"first":primary,"second":secondary}.get
    router = SmartRouter(registry)
    monkeypatch.setattr(router, "select_best_engine", lambda *args: "first")
    monkeypatch.setattr(router, "get_engine_ranking", lambda *args: ["first","second"])
    monkeypatch.setattr(settings, "fallback_enabled", False)
    with pytest.raises(AllEnginesFailedError):
        await router.synth_async("test","en")
    secondary.synth_async.assert_not_awaited()


@pytest.mark.asyncio
async def test_global_cache_disable_does_not_write_or_read(tmp_path, monkeypatch):
    manager=AudioManager(cache_dir=str(tmp_path))
    monkeypatch.setattr(settings, "enable_caching", False)
    with patch.object(manager,"_generate_audio",new_callable=AsyncMock,side_effect=[b"one",b"two"]):
        assert await manager.get_audio("hello","en","edge")==b"one"
        assert await manager.get_audio("hello","en","edge")==b"two"
    assert not list(tmp_path.iterdir())
