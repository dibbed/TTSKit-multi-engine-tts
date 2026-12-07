# Verification notes

- The earlier HEAD with models bundled had four ONNX weights totaling 253,135,261 bytes. The current source tree does not contain model weights.
- A clean shallow clone of the previous stabilized main (bfa97ac) used a 515.44 KiB Git pack. The full history still contains the original models; full clone size has not been measured in this pass. No history rewrite was performed.
- A Windows 3.12 clean-wheel install verified package imports and the four-entry manifest without Telegram, Redis, or NumPy installed. The pre-final 1.1.0 wheel was 227,800 bytes; sdist was 382,369 bytes. The final CI builds exact release artifacts.
- The full Windows legacy suite before the last audio-contract changes passed 2,139 tests with 68 skipped. Focused regression tests for the final changes passed separately. CI is the exact-commit reference.
- pip-audit reported no known vulnerabilities in the sampled clean core installation on 2026-12-07. This is not a security guarantee.
- Docker is not installed on the Windows verification machine. CI now runs a real Docker Compose smoke test on Linux.
- Model rights: refer to the four upstream model cards. No voice weights are redistributed.
- Human pronunciation/naturalness reviews have not been performed. The benchmark script generates local listening samples.
