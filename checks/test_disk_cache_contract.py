from concurrent.futures import ThreadPoolExecutor
from ttskit.utils.audio_manager import AudioManager


def test_independent_managers_share_index_without_lost_updates(tmp_path):
    a=AudioManager(str(tmp_path))
    b=AudioManager(str(tmp_path))
    with ThreadPoolExecutor(max_workers=2) as pool:
        futures=[pool.submit(manager._save_to_cache, key, key.encode(), "wav")
                 for manager,key in [(a,"a"),(b,"b")]]
        for future in futures:
            future.result()
    c=AudioManager(str(tmp_path))
    assert c.get_from_cache("a")==b"a"
    assert c.get_from_cache("b")==b"b"
    assert a.get_from_cache("b")==b"b"


def test_clear_and_stats_cover_all_audio_formats(tmp_path):
    manager=AudioManager(str(tmp_path))
    for fmt in ("mp3","ogg","wav"):
        manager._save_to_cache(fmt,b"abc",fmt)
    assert manager.get_cache_stats()["total_files"]==3
    assert manager.get_cache_size()==9
    manager.clear_cache()
    assert manager.get_cache_files()==[]
    assert AudioManager(str(tmp_path)).cache_index=={}


def test_maximum_cache_size_is_enforced_after_insert(tmp_path):
    manager=AudioManager(str(tmp_path),max_cache_size=2)
    for i in range(3):
        manager._save_to_cache(str(i),b"audio","wav")
    assert len(manager.cache_index)==2
    assert len(list(tmp_path.glob("*.wav")))==2

async def _cached_request_stats(manager):
    from unittest.mock import AsyncMock, patch
    with patch.object(manager, "_generate_audio", new_callable=AsyncMock, return_value=b"audio"):
        await manager.get_audio("test", "en", "edge")
        await manager.get_audio("test", "en", "edge")


def test_cache_hit_rate_counts_requests_once(tmp_path):
    import asyncio
    manager=AudioManager(str(tmp_path))
    asyncio.run(_cached_request_stats(manager))
    stats=manager.get_cache_stats()
    assert stats["total_requests"]==2
    assert stats["hits"]==1 and stats["misses"]==1
    assert stats["hit_rate"]==0.5

def test_constructor_waits_for_index_transaction(tmp_path):
    import threading
    from filelock import FileLock
    AudioManager(str(tmp_path))._save_to_cache("a", b"a", "wav")
    started = threading.Event()
    def construct():
        started.set()
        return AudioManager(str(tmp_path))
    with ThreadPoolExecutor(max_workers=1) as pool:
        with FileLock(str(tmp_path / ".index.lock")):
            future = pool.submit(construct)
            assert started.wait(2)
            import time
            time.sleep(0.15)
            assert not future.done()
        assert future.result(timeout=3).get_from_cache("a") == b"a"


def test_atomic_replace_retries_transient_permission_error(tmp_path, monkeypatch):
    from importlib import import_module
    module = import_module("ttskit.utils.audio_manager")
    replace = module.os.replace
    calls = []
    def flaky(source, target):
        calls.append(target)
        if len(calls) == 1:
            raise PermissionError("temporarily opened")
        return replace(source, target)
    monkeypatch.setattr(module.os, "replace", flaky)
    module._atomic_write(tmp_path / "test.bin", b"data")
    assert len(calls) == 2
    assert (tmp_path / "test.bin").read_bytes() == b"data"


def test_disk_cache_across_processes(tmp_path):
    import subprocess
    import sys
    code = (
        "import sys; from ttskit.utils.audio_manager import AudioManager; "
        "m=AudioManager(sys.argv[1]); "
        "m._save_to_cache(sys.argv[2], sys.argv[2].encode(), 'wav')"
    )
    def run(i):
        result = subprocess.run(
            [sys.executable, "-c", code, str(tmp_path), str(i)],
            capture_output=True, timeout=60,
        )
        assert result.returncode == 0, result.stderr.decode(errors="replace")
        assert b"Failed to save cache index" not in result.stderr
    with ThreadPoolExecutor(max_workers=6) as pool:
        list(pool.map(run, range(12)))
    manager = AudioManager(str(tmp_path))
    assert all(manager.get_from_cache(str(i)) == str(i).encode() for i in range(12))

def test_pcm_wav_metadata_does_not_invoke_external_decoder(tmp_path):
    import io
    import wave
    from unittest.mock import patch
    buffer = io.BytesIO()
    with wave.open(buffer, "wb") as wav:
        wav.setnchannels(2)
        wav.setsampwidth(2)
        wav.setframerate(16000)
        wav.writeframes(b"\x00" * 64000)
    with patch("pydub.AudioSegment.from_file", side_effect=AssertionError("decoder not needed")) as decoder:
        info = AudioManager(str(tmp_path)).get_audio_info(buffer.getvalue())
    decoder.assert_not_called()
    assert info["duration"] == 1.0
    assert info["channels"] == 2
    assert info["sample_rate"] == 16000
    assert info["bitrate"] == 512
