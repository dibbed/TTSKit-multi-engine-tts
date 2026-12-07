# Verification notes

- The earlier HEAD with models bundled had four ONNX weights totaling 253,135,261 bytes. The current source tree does not contain model weights.
- Before cleanup, a full mirror had a 223.69 MiB Git pack. After removal of the four historical ONNX blobs, a fresh full clone used 997.69 KiB. All 41 existing commits and both version tags were retained with new object IDs. The main source tree at the 1.1.0 tag was byte-identical before and after the rewrite. Old commit links and clones may need updating; existing clones should be backed up and freshly cloned rather than blindly pulling.
- A Windows 3.12 clean-wheel install verified package imports and the four-entry manifest without Telegram, Redis, or NumPy installed. The pre-final 1.1.0 wheel was 227,800 bytes; sdist was 382,369 bytes. The final CI builds exact release artifacts.
- The final 1.1.0 Windows suite passed 2,151 tests with 68 skipped; Linux Python 3.11 and 3.12, package and Docker CI all passed. Four pinned voices synthesized non-empty WAV files at their expected sample rates. CI is the exact-commit reference.
- pip-audit reported no known vulnerabilities in the sampled clean core and full development installations on 2026-12-07. This is not a security guarantee.
- Docker is not installed on the Windows verification machine. CI now runs a real Docker Compose smoke test on Linux.
- Model rights: refer to the four upstream model cards. No voice weights are redistributed.
- The maintainer reported satisfactory prior listening tests. This is informal feedback, not a blinded listening study. The benchmark script generates local listening samples.
