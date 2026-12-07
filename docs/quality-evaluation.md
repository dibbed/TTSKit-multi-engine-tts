# Quality evaluation and local playground

## Reproduce the engineering evaluation

Install the source checkout in an isolated Python 3.11/3.12 environment:

```sh
python -m pip install -e ".[piper,dev]"
python -m ttskit.model_store download fa_IR-amir-medium en_US-lessac-medium --data-dir models/piper
python -m ttskit.model_store verify fa_IR-amir-medium en_US-lessac-medium --data-dir models/piper
python -m examples.benchmark_engines --model-dir models/piper --output quality-results
```

Add `--online --online-cases 7` only if you explicitly consent to sending the original synthetic prompts to Edge/gTTS. The default is offline Piper. The report includes raw observations, corpus and model hashes, dependency versions, sampled process RSS, CPU time, buffered request completion, and controlled concurrency bursts. The buffered API cannot stream first audible samples before completion. Compare only matched successful cases and do not infer human pronunciation quality from speed or waveform validity.

## Try actual local synthesis

```sh
python -m examples.local_playground --model-dir models/piper
```

Open http://127.0.0.1:8766. The demo binds loopback, uses one request at a time, requires a same-origin JSON POST, accepts 500 characters and limits response size. It uses pinned verified local voices and disables SDK caching. It is not a public hosting service, a hardened multi-user system, or a hard native CPU/memory sandbox. The native synthesis itself has no hard deadline. Stop with Ctrl+C.

```sh
python -m examples.offline_sdk --model-dir models/piper --output speech.wav
```

For FastAPI, install the api and piper extras, set the verified model directory and use an explicit `engine: "piper"` in the authenticated synth request. For Telegram, set `DEFAULT_ENGINE=piper` or construct `UnifiedTTSBot(..., offline_only=True)`. Local-only mode bypasses the shared smart cache and online router; if Piper fails it reports failure rather than sending text to an online TTS provider. The Telegram bot still contacts Telegram to deliver the audio and is not end-to-end offline. Test the local SDK first, and use only authorized test bots.

## Model and adapter scope

The four pinned model cards were retrieved at the manifest revision. Amir's dataset is labelled CC0; both Lessac cards link the Blizzard 2013 dataset license and Kareem links its dataset source rather than granting an explicit license. The code license does not grant model redistribution rights. Known pinned voice files are checked against the manifest before loading; unknown custom local voices are not covered by the manifest. Download and model verification do not constitute a complete supply-chain or model-rights audit.

Edge now applies requested voice and rate to its async provider call. Semitone pitch is rejected, since the provider exposes a Hz offset, not a semitone parameter. gTTS has no rate or pitch control and supports only languages in the installed catalog. Provider failures, unsupported languages and missing credentials are not benchmark scores. Piper supports local rate control; pitch is not a supported capability. SDK engine reuse assumes startup configuration; restart after changing the voice directory or hardware settings.

## Native streaming API (no cache or automatic fallback)

```python
import asyncio
from contextlib import aclosing
from ttskit import stream_audio

async def main():
    async with aclosing(stream_audio("سلام دنیا", engine="piper", lang="fa", offline=True)) as stream:
        async for chunk in stream:
            # Raw PCM16LE, mono, sample rate from the actual voice.
            # Send to a compatible audio sink or transport as it arrives.
            print(chunk.format, chunk.sample_rate, len(chunk.data))

asyncio.run(main())
```

Edge and gTTS yield native MP3 fragments (not standalone MP3 files). Offline mode rejects online engines before engine resolution. The iterator is pull-driven, has no unbounded prefetch queue, and closes upstream resources on early exit. A native inference or blocking gTTS network operation already running in a worker cannot be forcibly interrupted; cleanup waits for that operation. No automatic fallback occurs mid-stream. The existing buffered FastAPI endpoint still returns complete files; this is a separate SDK API.

[Real SDK streaming measurements](benchmarks/streaming-20261207.json) cover five engine/language pairs. Reproduce using `python -m examples.verify_streaming --model-dir models/piper --online` (omit --online for local-only use). See [voice and output rights](voice-rights.md) before generating or sharing audio.

An explicit `DEFAULT_ENGINE=piper` is honored by SDK callers, including CLI and the buffered FastAPI synthesis route when no engine is supplied. Explicit request-level engine selection still overrides the default; use `offline=True` with the native streaming API to reject online engines.
