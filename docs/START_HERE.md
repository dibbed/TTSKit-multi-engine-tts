# Start here: TTSKit

## Who this is for

Python developers generating Persian and multilingual audio, including offline use.

## Three practical use cases

1. Create spoken Persian study notes using a local Piper voice after downloading the model.
2. Generate spoken notifications using the online Edge engine when sharing the text with its service is acceptable.
3. Integrate the same SDK into a local FastAPI service or optional Telegram adapter.

## First experience

Install the [published package](https://pypi.org/project/ttskit-multi-engine/) in a clean Python 3.11/3.12 environment. Run `ttskit --help` and `python -m ttskit.model_store list`; see [Piper setup](piper_setup.md) for verified model downloads, and [examples](../examples/) for Python calls.

## Where it fits

Use an upstream engine directly if one engine is enough. TTSKit offers a common Python/CLI interface, optional adapters, and explicit local-only routing. It does not improve the underlying voice model automatically. Online engines transmit text to external providers; local models have separate license terms.

| Reference project | Scope stated in its documentation |
| --- | --- |
| [Edge TTS](https://github.com/rany2/edge-tts) | Python library and CLI for the online Microsoft Edge speech service |
| [Piper](https://github.com/OHF-Voice/piper1-gpl) | Local neural speech engine with its own API and model licenses |

Documentation-based comparison, reviewed 2026-12-07; no comparative latency, quality or security tests were run.

## Inspectable evidence

[Real Persian sample](samples/persian-piper.mp3), [CPU benchmark](benchmark-persian.md), [verification notes](verification.md).

## Feedback

[Report installation friction or a reproducible issue](https://github.com/dibbed/TTSKit-multi-engine-tts/issues/new/choose). Include OS, version, minimal reproduction and expected versus actual behavior. Never include API keys, personal data or production backups.
