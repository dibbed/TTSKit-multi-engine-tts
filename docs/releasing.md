# Releases

A version tag matching `pyproject.toml` triggers the release workflow. The workflow reuses CI and creates a draft GitHub Release only after successful tests and package checks. Review the changelog and generated assets before publishing.

Voice weights are not part of the distribution. Do not upload them to package or release assets. See [Piper setup](piper_setup.md).

The workflow does not publish to PyPI; use a separately configured trusted publishing setup if needed.
