import sys; sys.path.insert(0, ".")
from pathlib import Path
from robinshield.scanner import scan_path, EICAR
from robinshield.quarantine import Quarantine

def test_eicar_detected(tmp_path):
    f = tmp_path / "eicar.com"; f.write_bytes(EICAR)
    res = scan_path(f); assert res.findings and res.findings[0].threat == "EICAR-Test-File"

def test_clean(tmp_path):
    f = tmp_path / "hello.txt"; f.write_text("hello world")
    assert scan_path(f).findings == []

def test_quarantine_roundtrip(tmp_path):
    f = tmp_path / "eicar.com"; f.write_bytes(EICAR)
    q = Quarantine(tmp_path / "q"); qid = q.add(str(f), "EICAR-Test-File", "x")
    assert not f.exists() and len(q.list()) == 1
    q.restore(qid); assert f.exists()
