"""Reject accidental model weights in the tracked tree and built archives."""

from pathlib import Path
import subprocess
import tarfile
import zipfile


def check_entries(entries):
    for name in entries:
        if name.lower().endswith((".onnx", ".onnx.data")):
            raise SystemExit(f"Unexpected voice weights: {name}")


def main():
    tracked = subprocess.check_output(["git", "ls-files", "-z"]).decode().split("\0")
    check_entries(tracked)
    for name in tracked:
        path = Path(name)
        if name and path.is_file() and path.stat().st_size > 10 * 1024 * 1024:
            raise SystemExit(f"Unexpected tracked file over 10 MiB: {name}")
    archives = sorted(Path("dist").glob("*"))
    if not archives:
        raise SystemExit("No distributions found")
    for archive in archives:
        if archive.suffix == ".whl":
            with zipfile.ZipFile(archive) as wheel:
                check_entries(wheel.namelist())
        elif archive.name.endswith(".tar.gz"):
            with tarfile.open(archive, "r:gz") as source:
                check_entries(source.getnames())


if __name__ == "__main__":
    main()
