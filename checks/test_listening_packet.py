import csv
import hashlib
import json

import pytest

from examples.prepare_listening_study import prepare


def test_packet_blinding_and_integrity(tmp_path):
    samples=tmp_path/"samples"
    samples.mkdir()
    data=b"synthetic fixture"
    (samples/"piper-fa-01.wav").write_bytes(data)
    row={"sample":"piper-fa-01.wav","engine":"piper","language":"fa","case":"fa-01",
         "sha256":hashlib.sha256(data).hexdigest()}
    report=tmp_path/"report.json"
    report.write_text(json.dumps({"corpus_sha256":"test","rows":[row]}))
    output=tmp_path/"packet"
    assert prepare(report,output,42)==1
    assert (output/"listener/audio/clip-001.wav").read_bytes()==data
    with (output/"listener/ratings.csv").open(newline="",encoding="utf-8") as file:
        rows=list(csv.DictReader(file))
    assert rows[0]["clip_id"]=="clip-001"
    assert rows[0]["naturalness_1_to_5"]==""
    assert rows[0]["pronunciation_1_to_5"]==""
    assert "piper" not in (output/"listener/ratings.csv").read_text()
    assert json.loads((output/"organizer-private/mapping.json").read_text())["clips"][0]["engine"]=="piper"
    (samples/"piper-fa-01.wav").write_bytes(b"corrupt")
    with pytest.raises(ValueError,match="hash"):
        prepare(report,tmp_path/"bad",42)
    assert not (tmp_path/"bad").exists()
