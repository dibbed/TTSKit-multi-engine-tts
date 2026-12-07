# Contributing

Use Python 3.11 or 3.12 and install FFmpeg before working on audio conversion.

```sh
python -m pip install -e ".[all,dev]"
python -m pytest -o addopts= -q checks/
python -m pytest -o addopts= -q
```

The regular suite uses mocks and does not require bundled voice models. For changes to Piper inference, also run the optional Piper smoke workflow or download a voice and validate actual audio. Do not commit model weights or credentials.

Keep changes focused, add a regression check for behavioral fixes, and update the changelog when user-facing behavior changes. Include observed test outcomes and any limitations in pull requests.

Report suspected vulnerabilities privately using GitHub security advisories when available. See [security notes](docs/SECURITY.md).
