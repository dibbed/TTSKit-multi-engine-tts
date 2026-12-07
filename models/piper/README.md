# Local Piper voices

Voice models are no longer bundled with the source checkout or Python package. Install the optional runtime and download the voices you need:

```sh
python -m pip install -e ".[piper]"
python -m piper.download_voices --data-dir models/piper fa_IR-amir-medium en_US-lessac-medium
```

Each voice requires both its `.onnx` model and matching `.onnx.json` configuration. Consult the [upstream voice catalog and model cards](https://huggingface.co/rhasspy/piper-voices) for availability and individual licensing. Existing local voices can be kept in this directory or another directory selected with `PIPER_MODEL_PATH`.

No model is downloaded automatically during installation or import. See [setup](../../docs/piper_setup.md) for Docker and offline usage.
