"""Explicit, verified downloads for the pinned Piper voice catalog."""

import argparse
import hashlib
import json
import os
import shutil
import tempfile
import time
from pathlib import Path

import requests
from filelock import FileLock

from .config import settings


def load_manifest():
    return json.loads(Path(__file__).with_name("model_manifest.json").read_text(encoding="utf-8"))


def _voice(voice_id):
    try:
        return load_manifest()["voices"][voice_id]
    except KeyError:
        raise ValueError(f"Unknown voice: {voice_id}") from None


def _valid(path, item):
    if not path.is_file() or path.stat().st_size != item["size"]:
        return False
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest() == item["sha256"]


def verify_voice(voice_id, directory):
    directory = Path(directory)
    return all(_valid(directory / item["filename"], item) for item in _voice(voice_id)["files"])


def _download(item, target):
    for attempt in range(3):
        try:
            with requests.get(item["url"], stream=True, timeout=(15, 60)) as response:
                response.raise_for_status()
                size = 0
                with target.open("wb") as stream:
                    for chunk in response.iter_content(chunk_size=1024 * 1024):
                        size += len(chunk)
                        if size > item["size"]:
                            raise ValueError(f"Download integrity check failed: {item['filename']}")
                        stream.write(chunk)
            return
        except requests.RequestException:
            target.unlink(missing_ok=True)
            if attempt == 2:
                raise
            time.sleep(2 ** attempt)


def install_voice(voice_id, directory):
    voice = _voice(voice_id)
    directory = Path(directory)
    directory.mkdir(parents=True, exist_ok=True)
    with FileLock(str(directory / (voice_id + ".lock")), timeout=120):
        if verify_voice(voice_id, directory):
            return directory / (voice_id + ".onnx")
        items = voice["files"]
        if shutil.disk_usage(directory).free < sum(item["size"] for item in items):
            raise OSError("Insufficient disk space for verified voice download")
        with tempfile.TemporaryDirectory(prefix=".voice-", dir=directory) as tmp:
            stage = Path(tmp)
            for item in items:
                path = stage / item["filename"]
                _download(item, path)
                if not _valid(path, item):
                    raise ValueError(f"Download integrity check failed: {item['filename']}")
            # Publish configuration first and weights last. Never expose a partial file.
            for item in sorted(items, key=lambda x: not x["filename"].endswith(".json")):
                os.replace(stage / item["filename"], directory / item["filename"])
        return directory / (voice_id + ".onnx")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=["list", "download", "verify"])
    parser.add_argument("voices", nargs="*")
    parser.add_argument("--data-dir", type=Path, default=Path(settings.piper_model_path))
    args = parser.parse_args()
    if args.action == "list":
        for voice_id in load_manifest()["voices"]:
            print(voice_id)
        return
    if not args.voices:
        parser.error("Provide at least one voice ID")
    try:
        for voice_id in args.voices:
            if args.action == "download":
                print(install_voice(voice_id, args.data_dir))
            elif not verify_voice(voice_id, args.data_dir):
                parser.exit(1, f"Missing or invalid voice: {voice_id}\n")
            else:
                print(f"Verified: {voice_id}")
    except (ValueError, OSError, requests.RequestException, TimeoutError) as exc:
        parser.exit(1, f"{exc}\n")


if __name__ == "__main__":
    main()
