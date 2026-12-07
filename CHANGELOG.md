# Changelog

## Unreleased (1.1.5 candidate): speech quality and performance

- Fix Edge async voice/rate forwarding and temporary output cleanup; reject unsupported semitone pitch rather than silently ignoring it.
- Generate gTTS async audio in a worker-owned buffer with connect/read timeouts.
- Respect the SDK default engine and preserve explicit local-only routing. Preserve explicit empty-string initialization for compatibility.
- Reuse SDK engine instances and verify pinned local voices before loading.
- Add native pull-driven PCM/MP3 streaming with explicit engine selection and fail-closed offline mode.
- Move disk cache and audio conversion work outside the event loop.
- Add a versioned bilingual corpus, real benchmark observations, sample provenance, a serial loopback playground and a proposed blinded listening protocol.


## 1.1.4

- Lock initial cache index reads to prevent Windows readers blocking atomic replacement.
- Retry transient access-denied errors during atomic publication.
- Verify separate-process cache writers and constructor locking in regression tests.
- Read PCM WAV metadata without a decoder subprocess and benchmark valid audio instead of malformed bytes.

## 1.1.3

- Serialize disk cache index transactions across independent managers using a file lock, and publish cache files and index via atomic replacement.
- Include WAV and MP3 files in disk cache accounting, cleanup and clear operations.
- Enforce cache capacity after insertion and count cache requests once.
- Add isolated concurrency, format, capacity and metrics regression tests.

## 1.1.2

- Require authentication for synthesis and engine discovery whenever API authentication is enabled. Root and public health remain public.
- Isolate cache entries by voice, format, effects and fallback policy; do not serve expired entries or persist new plaintext request metadata.
- Honor the global caching switch and serialize SDK cache identities unambiguously.
- Reject empty or non-byte engine responses and honor disabled router fallback.
- Use atomic Redis SET with expiration and require explicit dedicated database mode before flushing an unprefixed database.
- Restore skipped Redis error-contract tests; correct performance mocks so invalid responses cannot count as success.
- Upgrade GitHub Actions to Node 24 compatible versions and verify Redis against a real Compose service.

## 1.1.1

- Rename the distribution to `ttskit-multi-engine` to avoid the unrelated PyPI package; keep the Python and CLI names.
- Add an explicit, manually triggered Trusted Publishing workflow for verified release assets.
- Remove four historical ONNX blobs while retaining commit messages, authors, version tags and the current source tree. Commit hashes changed; existing clones should be backed up and re-cloned.
- Document the maintainer's informal listening feedback and the measured full-clone size.

## 1.1.0

Installation change: the default package now contains the core SDK/CLI only. Install the relevant extras or `.[all]` to retain the previous full feature set.

- Remove bundled ONNX voices from the source tree and document explicit downloads.
- Add an optional Piper runtime extra; online engines do not require ONNX.
- Shorten the bilingual project overview and retain extended usage references.
- Preserve existing Git history. Back up local model files before updating an older checkout.
- Add Python 3.11/3.12 CI with test, coverage and distribution artifacts.
- Build Docker images from package metadata, without voice weights or a network-dependent health check.
- Fix the Compose bot command; isolate Redis and bind the development API to localhost.
- Remove active placeholder credentials from the environment example.
- Declare psutil as a runtime dependency so a fresh wheel can import the CLI.
- Keep explicit Piper requests local on failure and honor disabled SDK fallback.
- Correct Piper output format handling, WAV sample rates, and speech-rate scaling.
- Add isolated regression checks for the offline synthesis contract.
- Install SQLAlchemy's asyncio extra to ensure greenlet is present on fresh environments.
- Test voice discovery, validation and availability with isolated local fixtures rather than bundled weights.
- Separate audio processing cold-start measurements from steady-state timing without relaxing thresholds.
- Repair the dedicated bot entry point and Makefile API/container commands.
- Use configured Piper paths for direct factory requests.
- Add an optional real-voice smoke check and a gated draft-release workflow.
- Remove unused README/changelog generator scripts.

- Pin Piper model artifacts to an upstream revision with size and SHA-256 checks, staged downloads and cache verification.
- Split the base install from optional API, Telegram, Redis, Piper and advanced audio extras. Use the all extra to retain the full runtime.
- Add a real Persian CPU benchmark and documented local audio samples.

- Reject failed conversions instead of returning mislabeled audio; do not route missing explicit local voices online or cache empty synthesis output.

- Derive gTTS language support from the installed provider catalog and reject unsupported requests rather than defaulting to English.
