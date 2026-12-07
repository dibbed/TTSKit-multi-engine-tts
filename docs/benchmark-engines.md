# Measured bilingual engine comparison — 2026-12-07

This run used Windows, Python 3.12.8, 8 logical CPUs and two SHA-256 verified Piper voices on CPU. Source candidate: base commit `9607b6e` plus working-tree changes; it is not the published wheel. The [machine-readable report](benchmarks/engine-quality-20261207.json) includes exact source hashes, dependency versions and observations.

All available engine/language pairs completed seven identical prompt categories twice. gTTS's installed catalog does not support Persian. No voice-quality or pronunciation score was collected.

| Engine | Language | Requests | Median wall (s) | Median RTF | Median process CPU (s) |
| --- | --- | ---: | ---: | ---: | ---: |
| piper | fa | 14 | 0.203 | 0.0352 | 0.836 |
| piper | en | 14 | 0.163 | 0.0353 | 0.688 |
| edge | fa | 14 | 1.706 | 0.2912 | 0.016 |
| edge | en | 14 | 1.756 | 0.3044 | 0.016 |
| gtts | en | 14 | 0.902 | 0.1653 | 0.078 |

Wall and CPU time cover buffered engine calls, excluding decoding. RSS sampling includes all loaded models and decoders in the same process, so it is not an engine-isolated memory comparison. Highest sampled process RSS: 764.3 MiB. First request may include warm-up. Online timing depends on network and provider conditions.

## Separate first upstream audio chunks

| Engine | Language | Short prompt first chunk (s) |
| --- | --- | ---: |
| piper | fa | 0.099 |
| piper | en | 0.086 |
| edge | fa | 1.021 |
| edge | en | 1.441 |
| gtts | en | 0.687 |

These are separate direct upstream invocations, not SDK streaming latency or time to actual audible playback.

## Piper concurrency bursts

| Concurrent requests | Wall (s) | Completed requests/s |
| ---: | ---: | ---: |
| 1 | 0.091 | 11.03 |
| 2 | 0.157 | 12.74 |
| 4 | 0.270 | 14.80 |

These are one short controlled burst at each concurrency, not a sustained capacity test.

## SDK constructor reuse

With the same two verified models and fresh processes: before 1.032, 0.9244, 1.1852 seconds; after 0.977802, 0.000057, 0.000034 seconds. Subsequent constructors reuse initialized engines. These timings do not describe synthesis or cold-start speedups.

## Audio samples

35 genuine WAV files were generated and SHA-256 verified locally under `quality-results/full/samples/`. Model/provider output redistribution rights were not established for all voices, so these comparison audio files are not included in the repository. Reproduce the samples with [the evaluation instructions](quality-evaluation.md). No listening scores or fabricated waveform quality claims.

[Proposed blinded evaluation](listening-study.md).

The stored source hashes refer to the measurement-time working tree. Subsequent import placement and lint fixes did not rerun or overwrite the recorded measurements. Native streaming is measured separately in [streaming-20261207.json](benchmarks/streaming-20261207.json).
