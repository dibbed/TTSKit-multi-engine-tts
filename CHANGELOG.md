# Changelog

## Unreleased

- Remove bundled ONNX voices from the source tree and document explicit downloads.
- Add an optional Piper runtime extra; online engines do not require ONNX.
- Shorten the bilingual project overview and retain extended usage references.
- Preserve existing Git history. Back up local model files before updating an older checkout.
- Add Python 3.11/3.12 CI with test, coverage and distribution artifacts.
- Build Docker images from package metadata, without voice weights or a network-dependent health check.
- Fix the Compose bot command; isolate Redis and bind the development API to localhost.
- Remove active placeholder credentials from the environment example.
