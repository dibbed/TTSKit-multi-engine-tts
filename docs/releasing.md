# Releases

A version tag matching `pyproject.toml` triggers the release workflow. The workflow reuses CI and creates a draft GitHub Release only after successful tests and package checks. Review the changelog and generated assets before publishing.

Voice weights are not part of the distribution. Do not upload them to package or release assets. See [Piper setup](piper_setup.md).

## PyPI

The bare `ttskit` name on PyPI belongs to an unrelated package. Starting at 1.1.1, the distribution name is `ttskit-multi-engine`. The Python import and command remain `ttskit`. Do not install the unrelated package; use a clean environment for migration.

The [PyPI project](https://pypi.org/project/ttskit-multi-engine/) was first published at version 1.1.4 using Trusted Publishing. Both published artifact SHA-256 digests were verified against GitHub Release assets and a clean installation was tested. The following steps document the one-time setup and ongoing release process:

1. Sign in at https://pypi.org/manage/account/publishing/ and create a pending GitHub publisher.
2. Enter project name `ttskit-multi-engine`, owner `dibbed`, repository `TTSKit-multi-engine-tts`, workflow filename `publish-pypi.yml`, environment `pypi`.
3. After the GitHub Release is public and CI has passed, dispatch **Publish to PyPI** from main with the desired release tag. Leave the publish option off to verify only. Enable it after configuring the pending publisher to upload through OIDC. The workflow checks the release metadata and SHA-256 digests and verifies the distributions.

See [PyPI's pending publisher instructions](https://docs.pypi.org/trusted-publishers/creating-a-project-through-oidc/). No PyPI API token is needed. A pending publisher does not reserve the name. For subsequent versions, verify the upload using the PyPI JSON API and install the exact version in a clean environment.
