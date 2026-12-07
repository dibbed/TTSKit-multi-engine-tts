"""Generate a local WAV using an explicit engine and verified model."""
import argparse
from pathlib import Path

from ttskit.config import settings
from ttskit.model_store import verify_voice
from ttskit.public import TTS, SynthConfig


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--model-dir", type=Path, required=True)
    parser.add_argument("--output", type=Path, default=Path("speech.wav"))
    args = parser.parse_args()
    voice = "fa_IR-amir-medium"
    if not verify_voice(voice, args.model_dir):
        parser.error("Download and verify the pinned Persian voice first")
    settings.piper_model_path = str(args.model_dir.resolve())
    sdk = TTS(default_engine="piper", cache_enabled=False)
    audio = sdk.synth(SynthConfig("سلام دنیا", lang="fa", voice=voice,
                                  engine="piper", output_format="wav", cache=False))
    audio.save(args.output)
    print(audio.get_info())


if __name__ == "__main__":
    main()
