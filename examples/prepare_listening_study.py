"""Prepare a private blinded listening packet from genuine benchmark samples.

No ratings are created and no files are published. Confirm permission to use
and share each selected clip with study participants before running a study.
"""
import argparse
import csv
import hashlib
import json
import random
import shutil
from pathlib import Path


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def prepare(report_path: Path, output: Path, seed: int):
    report = json.loads(report_path.read_text(encoding="utf-8"))
    rows = [r for r in report["rows"] if r.get("sample")]
    if not rows:
        raise ValueError("No genuine sample entries in report")
    # Validate all inputs before creating a packet.
    samples = report_path.parent / "samples"
    for row in rows:
        filename = row["sample"]
        if Path(filename).name != filename or not filename.endswith(".wav"):
            raise ValueError("Invalid sample name")
        if digest(samples / filename) != row["sha256"]:
            raise ValueError("Sample hash mismatch")
    output.mkdir(parents=True, exist_ok=False)
    public = output / "listener"
    private = output / "organizer-private"
    public.mkdir()
    private.mkdir()
    (public / "audio").mkdir()
    rng = random.Random(seed)
    rng.shuffle(rows)
    mapping = []
    with (public / "ratings.csv").open("w", newline="", encoding="utf-8") as file:
        writer = csv.writer(file)
        writer.writerow(["clip_id","language","participant_code","transcription","naturalness_1_to_5","pronunciation_1_to_5","notes"])
        for index,row in enumerate(rows,1):
            clip = f"clip-{index:03d}"
            shutil.copyfile(samples / row["sample"], public/"audio"/(clip+".wav"))
            mapping.append({"clip_id":clip, **row})
            writer.writerow([clip,row["language"],"","","","",""])
    (private/"mapping.json").write_text(json.dumps({"seed":seed,"corpus_sha256":report["corpus_sha256"],"report_sha256":digest(report_path),"clips":mapping},indent=2),encoding="utf-8")
    (public/"INSTRUCTIONS.txt").write_text("Research packet; not yet evaluated. Listen and transcribe before viewing reference text. Leave ratings blank until a real listener completes them. The organizer must provide consent, language-specific reference text in a separate second stage, and confirm audio permissions. Do not share the organizer-private directory. Raw clips are not loudness-normalized; normalize consistently and record new hashes before a formal study.",encoding="utf-8")
    return len(mapping)


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--report",type=Path,required=True)
    parser.add_argument("--output",type=Path,required=True)
    parser.add_argument("--seed",type=int,required=True)
    args=parser.parse_args()
    print(f"Prepared {prepare(args.report,args.output,args.seed)} blinded clips; no ratings collected.")
