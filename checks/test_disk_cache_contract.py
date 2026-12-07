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
