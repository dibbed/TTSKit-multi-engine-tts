# Piper offline setup

Piper is an optional engine. The online Edge and gTTS engines do not require ONNX models.

## Install

From the repository root, with Python 3.11 or newer:

```sh
python -m pip install -e ".[piper]"
python -m ttskit.model_store download fa_IR-amir-medium en_US-lessac-medium
```

Use the official [voice catalog](https://huggingface.co/rhasspy/piper-voices) to select additional voices and review their model cards and licenses. Download the matching model and configuration together. For reproducible deployments, retain the upstream revision and checksums of the artifacts you have validated. Models are not distributed under the project's code license by default.

If the download command cannot reach the catalog, obtain the two files from the upstream voice directory on a connected machine and copy them into the model directory. No network is needed for Piper synthesis once the runtime and voices are installed.

## Configure

```dotenv
PIPER_ENABLED=true
PIPER_MODEL_PATH=./models/piper/
PIPER_USE_CUDA=false
TTS_DEFAULT=piper
TTS_POLICY_FA=piper
TTS_POLICY_EN=piper
TTS_POLICY_AR=piper
FALLBACK_ENABLED=false
```

For offline-only operation, explicitly select Piper and disable fallback to network engines. The SDK rejects a failed explicit Piper request rather than trying a cloud engine. Use the appropriate voice for the language.

```sh
ttskit synth "سلام دنیا" --lang fa --engine piper --out speech.wav
```

WAV does not require FFmpeg for direct Piper synthesis; other formats may require it. CPU inference is the default. CUDA requires a compatible runtime, drivers and dependencies; Apple MPS acceleration is not verified by this project.

## Docker

Download voices to `models/piper/` on the host, then set `INSTALL_PIPER=true` before building:

```sh
INSTALL_PIPER=true docker compose build
docker compose up -d ttskit-api
```

Compose mounts the model directory read-only into the container. The image does not contain voice weights. For local-only synthesis, pass the configuration above in the project's `.env` file before starting Compose.

## Upgrading an older checkout

Existing tracked voice files were removed from the current source tree. Back up any local voice models before updating an older checkout, then restore them to the ignored model directory or download fresh copies. The public Git history was subsequently rewritten to remove the large model blobs. Re-download pinned voices instead of relying on old objects.

If Piper is unavailable, check that the runtime is installed, both files for each voice exist under the configured directory, and the model is compatible with the runtime.

## Verified voice catalog

The packaged [manifest](../ttskit/model_manifest.json) pins the upstream revision, size and SHA-256 for each model and its configuration. Run `python -m ttskit.model_store list` to see the catalog, and `python -m ttskit.model_store verify fa_IR-amir-medium` to verify a local voice without network access. The downloader retries bounded network failures, checks free space, validates staged files, and publishes them with atomic per-file replacements under a per-voice lock. Stop synthesis while repairing an existing voice pair. Custom local models remain supported but are not covered by this manifest. Piper 1.5+ is required for the pinned Persian voice. Dataset license notes are not a grant of model redistribution rights.
