"""Quarantine: move a file out of harm's way, keep metadata, allow restore/delete."""
import json, shutil, time, uuid
from pathlib import Path

class Quarantine:
    def __init__(self, root):
        self.root = Path(root); self.root.mkdir(parents=True, exist_ok=True)
        self.index = self.root / "index.json"
        if not self.index.exists():
            self.index.write_text("[]", encoding="utf-8")
    def _load(self): return json.loads(self.index.read_text(encoding="utf-8"))
    def _save(self, rows): self.index.write_text(json.dumps(rows, ensure_ascii=False, indent=2), encoding="utf-8")
    def add(self, path, threat="", sha256=""):
        p = Path(path); qid = uuid.uuid4().hex
        dest = self.root / f"{qid}.quarantined"
        shutil.move(str(p), str(dest))
        rows = self._load(); rows.append({"id": qid, "original_path": str(p), "stored": str(dest),
            "threat": threat, "sha256": sha256, "time": time.strftime("%Y-%m-%d %H:%M:%S")}); self._save(rows)
        return qid
    def list(self): return self._load()
    def restore(self, qid):
        rows = self._load()
        for r in rows:
            if r["id"] == qid:
                dest = Path(r["original_path"]); dest.parent.mkdir(parents=True, exist_ok=True)
                shutil.move(r["stored"], str(dest)); rows.remove(r); self._save(rows); return str(dest)
        raise KeyError(qid)
    def delete(self, qid):
        rows = self._load()
        for r in rows:
            if r["id"] == qid:
                Path(r["stored"]).unlink(missing_ok=True); rows.remove(r); self._save(rows); return True
        raise KeyError(qid)
