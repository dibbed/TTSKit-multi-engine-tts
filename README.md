# TTSKit

[![CI](https://github.com/dibbed/TTSKit-multi-engine-tts/actions/workflows/ci.yml/badge.svg)](https://github.com/dibbed/TTSKit-multi-engine-tts/actions/workflows/ci.yml)
[![PyPI](https://img.shields.io/pypi/v/ttskit-multi-engine)](https://pypi.org/project/ttskit-multi-engine/)

[فارسی](README.fa.md) · [API reference](docs/api.md) · [Architecture](docs/architecture.md) · [Security](docs/SECURITY.md)

Generate Persian or multilingual speech from one Python API or CLI. Choose online Edge TTS / gTTS or local Piper; HTTP and Telegram integrations are optional. Language availability varies by engine.

```bash
python -m pip install ttskit-multi-engine
ttskit synth "Hello world" --lang en --engine edge --out speech.mp3
```

[Listen to the real Persian Piper recording](docs/samples/persian-piper.mp3) · [Offline setup](docs/piper_setup.md) · [Measured benchmark](docs/benchmark-persian.md)

![Waveform computed from the Persian Piper MP3 sample](docs/media/persian-sample-waveform.png)

*Waveform generated from the included audio file; it is not a quality score.*

| Engine | Network | Notes |
| --- | --- | --- |
| Edge TTS | Required | Online voices, including Persian |
| gTTS | Required | Language availability depends on the provider |
| Piper | Not required after setup | Optional runtime and separately downloaded voice models |

[Fresh offline Persian recording (7.198 s)](docs/media/persian-offline-demo.mp3) · [Measured benchmark](docs/benchmark-persian.md)

The fresh recording was generated with the published 1.1.4 SDK and the checksum-verified Persian Piper voice, without online fallback. It is an audio sample, not a listening-test score.

[GitHub Releases](https://github.com/dibbed/TTSKit-multi-engine-tts/releases/latest) · [PyPI](https://pypi.org/project/ttskit-multi-engine/)

## Install

Install the official [PyPI distribution](https://pypi.org/project/ttskit-multi-engine/). The Python import and CLI remain `ttskit`. The bare PyPI name `ttskit` belongs to an unrelated project. Use a fresh virtual environment when migrating from older release wheels.

Requires Python 3.11+ and FFmpeg for audio conversion. Install FFmpeg using your system package manager and ensure it is on PATH.

```sh
python -m pip install ttskit-multi-engine
ttskit --help
```

For offline synthesis: `python -m pip install "ttskit-multi-engine[piper]"` and follow the [Piper setup guide](docs/piper_setup.md). Voice weights are not bundled.

The base install is for the SDK and CLI. Use `python -m pip install "ttskit-multi-engine[api]"` for the HTTP API. The extras `aiogram`, `pyrogram`, `telethon`, and `telebot` install the bot adapters; `audio` enables advanced processing and `redis` adds Redis support. Install `ttskit-multi-engine[all]` for the complete runtime.

## Offline synthesis

```sh
python -m pip install "ttskit-multi-engine[piper]"
python -m ttskit.model_store download fa_IR-amir-medium
python -m ttskit.model_store verify fa_IR-amir-medium
ttskit synth "سلام دنیا" --lang fa --engine piper --out speech.wav
```

Voice downloads use pinned revisions, sizes and SHA-256 checksums. Explicit SDK Piper requests do not fall back to online providers after a failure. See the [Piper setup guide](docs/piper_setup.md) for configuration.

## Engineering highlights

- Lightweight core distribution with optional extras and separately managed voice weights.
- Configurable API authentication, voice- and format-aware caching, and atomic disk-cache writes.
- Python 3.11/3.12 CI, Docker smoke checks, and verified release artifacts.
- [Reproducible Persian benchmark](docs/benchmark-persian.md) and [verification notes](docs/verification.md); results are specific to the measured environment.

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
python -m pip install "ttskit-multi-engine[api]"
ttskit api --host 127.0.0.1 --port 8080
```

Open http://127.0.0.1:8080/docs for the live OpenAPI schema. The synthesis endpoint is `POST /api/v1/synth`.

Copy `.env.example` to `.env` and configure only the settings you need. For the Telegram bot, set `BOT_TOKEN`, then run:

```sh
python -m pip install "ttskit-multi-engine[aiogram]"
ttskit start --adapter aiogram
```

Supported adapters include aiogram, Pyrogram, Telethon and pyTelegramBotAPI. Some require additional Telegram credentials.

For Docker, `docker compose up -d --build` starts the API and Redis on a local setup. The API is available at http://127.0.0.1:8081. The bot is opt-in: `docker compose --profile bot up -d` (requires a valid token). See the [Piper guide](docs/piper_setup.md) for local voice mounts.

## Tests and limitations

```sh
git clone https://github.com/dibbed/TTSKit-multi-engine-tts.git
cd TTSKit-multi-engine-tts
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


[Start here: use cases, examples and limitations](docs/START_HERE.md)


## Bilingual evaluation and local playground

[Measured three-engine comparison](docs/benchmark-engines.md) · [Evaluation corpus and local playground](docs/quality-evaluation.md) · [Proposed blinded listening study (not conducted)](docs/listening-study.md). The source candidate includes 70 real buffered synthesis observations; gTTS does not support Persian in the tested version. No independent listening ratings have been collected.

Native streaming: [SDK example and measurements](docs/quality-evaluation.md#native-streaming-api-no-cache-or-automatic-fallback) · [Voice and output rights](docs/voice-rights.md).

## Maintainer

Maintained by **Ali Khalili (Dibbed / ItsDibbed)**.

- [Official website and profile](https://dibbed.github.io/about/)
- [GitHub profile](https://github.com/dibbed)
- [LinkedIn](https://www.linkedin.com/in/itsdibbed/)
- [Telegram](https://t.me/dibbed)
