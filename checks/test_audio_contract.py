import pytest
from unittest.mock import AsyncMock, Mock, patch
from ttskit.utils.audio_manager import AudioManager
from ttskit.exceptions import AudioConversionError


@pytest.mark.asyncio
async def test_missing_local_voice_never_routes_online(tmp_path):
    manager = AudioManager(cache_dir=str(tmp_path))
    with patch("ttskit.utils.audio_manager.engine_registry", Mock(engines={})), patch("ttskit.utils.audio_manager.SmartRouter") as router:
        assert await manager._generate_audio("local text", "fa", "piper", None, None, "wav") == b""
        router.assert_not_called()


@pytest.mark.asyncio
async def test_piper_to_mp3_is_actually_converted(tmp_path):
    manager = AudioManager(cache_dir=str(tmp_path))
    engine = Mock(synth_async=AsyncMock(return_value=b"WAV"))
    with patch("ttskit.utils.audio_manager.engine_registry", Mock(engines={"piper":engine})), patch.object(manager, "process_audio", new_callable=AsyncMock, return_value=b"MP3") as convert:
        assert await manager._generate_audio("text", "fa", "piper", None, None, "mp3") == b"MP3"
        convert.assert_awaited_once_with(b"WAV", input_format="wav", output_format="mp3")


@pytest.mark.asyncio
async def test_conversion_failure_raises_instead_of_returning_mislabeled_data(tmp_path):
    manager = AudioManager(cache_dir=str(tmp_path))
    with patch("ttskit.audio.pipeline.pipeline.convert_format", side_effect=RuntimeError("failed")), patch("pydub.AudioSegment.from_file", side_effect=RuntimeError("failed")):
        with pytest.raises(AudioConversionError):
            await manager.process_audio(b"wav", "wav", "ogg")
