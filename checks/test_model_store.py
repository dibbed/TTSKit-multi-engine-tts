import hashlib
from pathlib import Path
from unittest.mock import patch
import pytest
from ttskit.model_store import install_voice, verify_voice, load_manifest

def test_manifest_covers_original_voices():
    assert set(load_manifest()["voices"]) == {"fa_IR-amir-medium", "ar_JO-kareem-medium", "en_US-lessac-low", "en_US-lessac-medium"}

def entry(data, suffix):
    return {"filename": "voice"+suffix, "url": "https://example.invalid/voice"+suffix, "size": len(data), "sha256": hashlib.sha256(data).hexdigest()}

def test_verified_download_and_offline_cache(tmp_path):
    voice = {"files": [entry(b"weights", ".onnx"), entry(b"{}", ".onnx.json")]}
    def download(item, target):
        target.write_bytes(b"{}" if item["filename"].endswith(".json") else b"weights")
    with patch("ttskit.model_store.load_manifest", return_value={"voices":{"voice":voice}}), patch("ttskit.model_store._download", side_effect=download) as fetch:
        install_voice("voice", tmp_path)
        assert verify_voice("voice", tmp_path)
        install_voice("voice", tmp_path)
        assert fetch.call_count == 2

def test_failed_download_does_not_replace_cache(tmp_path):
    voice = {"files": [entry(b"weights", ".onnx"), entry(b"{}", ".onnx.json")]}
    old = tmp_path / "voice.onnx"
    old.write_bytes(b"old")
    def download(item, target):
        target.write_bytes(b"corrupt")
    with patch("ttskit.model_store.load_manifest", return_value={"voices":{"voice":voice}}), patch("ttskit.model_store._download", side_effect=download):
        with pytest.raises(ValueError, match="integrity"):
            install_voice("voice", tmp_path)
        assert old.read_bytes() == b"old"
        assert not (tmp_path / "voice.onnx.json").exists()
        assert not verify_voice("voice", tmp_path)

def test_unknown_voice_is_rejected(tmp_path):
    with pytest.raises(ValueError, match="Unknown voice"):
        install_voice("../outside", tmp_path)
