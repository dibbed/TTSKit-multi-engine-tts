# TTSKit

[![CI](https://github.com/dibbed/TTSKit-multi-engine-tts/actions/workflows/ci.yml/badge.svg)](https://github.com/dibbed/TTSKit-multi-engine-tts/actions/workflows/ci.yml)

[فارسی](README.md) · [API reference](docs/api.md) · [Architecture](docs/architecture.md) · [Security](docs/SECURITY.md)

TTSKit is a Python speech synthesis toolkit with a common interface for Edge TTS, gTTS and local Piper voices. It provides a Python API, a CLI, a FastAPI service and Telegram adapters, with an emphasis on Persian text and voices.

| Engine | Network | Notes |
| --- | --- | --- |
| Edge TTS | Required | Online voices, including Persian |
| gTTS | Required | Language availability depends on the provider |
| Piper | Not required after setup | Optional runtime and separately downloaded voice models |

[Listen to a Persian Piper sample](docs/samples/persian-piper.mp3) · [Measured benchmark](docs/benchmark-persian.md)

## Install

The distribution is named `ttskit-multi-engine` (the Python import and command remain `ttskit`). The bare `ttskit` name on PyPI belongs to an unrelated project. Install from source or the [GitHub Release wheel](https://github.com/dibbed/TTSKit-multi-engine-tts/releases/latest). PyPI publication requires the maintainer's Trusted Publisher setup; do not install the unrelated package. Use a clean virtual environment when migrating from older release wheels.

Requires Python 3.11+ and FFmpeg for audio conversion. Install FFmpeg using your system package manager and ensure it is on PATH.

```sh
git clone https://github.com/dibbed/TTSKit-multi-engine-tts.git
cd TTSKit-multi-engine-tts
python -m venv .venv
# Activate the virtual environment before installing.
python -m pip install -e .
ttskit --help
```

For offline synthesis: `python -m pip install -e ".[piper]"` and follow the [Piper setup guide](docs/piper_setup.md). Voice weights are not bundled.

The base install is for the SDK and CLI. Use `python -m pip install -e ".[api]"` for the HTTP API, `.[aiogram]` (or `.[pyrogram]`, `.[telethon]`, `.[telebot]`) for the bot, `.[audio]` for advanced processing, and `.[redis]` for Redis. `.[all]` installs the complete runtime. Existing full-install users can use `.[all]` when upgrading.

## Python and CLI

```python
from ttskit import synth

audio = synth("سلام دنیا", lang="fa", engine="edge", output_format="mp3")
audio.save("speech.mp3")
```

```sh
ttskit synth "سلام دنیا" --lang fa --engine edge --out speech.mp3
ttskit engines
ttskit voices --help
```

The async API is available as `synth_async`. See [examples](examples/) for additional use cases.

## API and Telegram

```sh
ttskit api --host 127.0.0.1 --port 8080
```

Open http://127.0.0.1:8080/docs for the live OpenAPI schema. The synthesis endpoint is `POST /api/v1/synth`.

Copy `.env.example` to `.env` and configure only the settings you need. For the Telegram bot, set `BOT_TOKEN`, then run:

```sh
ttskit start --adapter aiogram
```

Supported adapters include aiogram, Pyrogram, Telethon and pyTelegramBotAPI. Some require additional Telegram credentials.

For Docker, `docker compose up -d --build` starts the API and Redis on a local setup. The API is available at http://127.0.0.1:8081. The bot is opt-in: `docker compose --profile bot up -d` (requires a valid token). See the [Piper guide](docs/piper_setup.md) for local voice mounts.

## Tests and limitations

```sh
python -m pip install -e ".[all,dev]"
python -m pytest -o addopts= -q
```

The [Actions runs](https://github.com/dibbed/TTSKit-multi-engine-tts/actions) report actual CI status. Use the CI workflow's optional Piper smoke run for an actual upstream voice. The existing suite includes mocked tests; passing them does not establish live provider availability or production throughput. Real provider checks require separate credentials/network or downloaded models.

Edge and gTTS send text to external services. For private or offline text use Piper with cloud fallback disabled. API authentication is disabled by default for local development; enable authentication and configure credentials before exposing it beyond localhost. The code is MIT-licensed; third-party models and services have separate terms.

## Documentation

- [Extended usage reference](docs/usage-reference-en.md)
- [Configuration](.env.example)
- [API reference](docs/api.md)
- [Architecture](docs/architecture.md)
- [Persian benchmark and samples](docs/benchmark-persian.md)
- [Piper setup](docs/piper_setup.md)
- [Advanced features](docs/ADVANCED_FEATURES.md)
- [Security](docs/SECURITY.md)
- [Test notes](tests/README.md)

[License](LICENSE)
