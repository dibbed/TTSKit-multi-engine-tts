# Persian speech benchmark

Run on a clean environment with FFmpeg on PATH:

```sh
python -m pip install -e ".[piper]"
python -m ttskit.model_store download en_US-lessac-low fa_IR-amir-medium
python examples/benchmark_persian.py --repeats 3
```

The command creates a JSON report and seven WAV samples under the ignored
`benchmark-results/` directory. No text is sent to a network speech service.
The only network action is the explicitly requested verified model download.

## Observed run (2026-12-07)

[Raw measurements](benchmarks/persian-windows-2026-12-07.json), Windows,
Python 3.12.8, Piper 1.9.0, CPU inference, 4 physical/8 logical cores.
Seven cases, three repeats each; two local models loaded.

| Metric | Observed |
| --- | ---: |
| Model size (Persian) | 63,221,984 bytes |
| Initial engine load (two voices) | 1.186 s |
| Median real-time factor | 0.0378 |
| Median direct Piper first chunk | 0.115 s |
| Maximum sampled RSS after synthesis | 499.9 MB |
| Long WAV to MP3 | 0.297 s |
| Long WAV to OGG | 0.159 s |

RSS is sampled after each call, not the process peak. First-chunk timing is
the upstream streaming interface, not TTSKit's buffered WAV endpoint.
These results are hardware/version-specific and are not provider rankings.

## Listening review

Ask consenting Persian-speaking reviewers to independently listen to the
same anonymized, randomized clips. Record pronunciation, naturalness,
numbers/dates, mixed-language handling and intelligibility on a 1–5 scale,
plus specific errors. Include reviewer count and aggregate results only.
The maintainer reported that prior listening tests sounded good (2026-12-07). This is informal feedback, not a blinded study or proof of quality for every pinned model revision. Performance is not speech quality.

For online providers, run the existing benchmark only with synthetic text;
measure network time separately and record errors/unsupported languages.
Do not compare cloud and offline timings without describing connectivity.

## Online provider smoke check

On the same Windows machine, one synthetic Persian sentence was synthesized by Edge TTS in 1.905 s (3.384 s of audio, 20,304 bytes). This is one network-dependent observation, not a statistically comparable benchmark. The installed gTTS language catalog did not include Persian, so no Persian gTTS request was sent. All four pinned Piper voices passed checksum verification and produced non-empty WAV audio at their expected sample rates.

## Audio example

[Listen to a generated Persian MP3 sample](samples/persian-piper.mp3) from the benchmark's short sentence: «سلام دنیا، امروز حال شما چطور است؟». The sample is synthetic speech, not a human recording or a quality rating. It uses the pinned fa_IR-amir-medium model and contains no model weights.
