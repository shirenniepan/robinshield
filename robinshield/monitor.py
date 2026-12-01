"""Folder monitor (stdlib polling, no extra deps): scan new/changed files as they appear."""
import time
from pathlib import Path
from .scanner import scan_path

def snapshot(folder):
    return {str(p): (p.stat().st_mtime, p.stat().st_size) for p in Path(folder).rglob("*") if p.is_file()}

def watch(folder, quarantine=None, interval=2.0, iterations=None, on_event=print):
    prev = snapshot(folder); n = 0
    on_event(f"[monitor] watching {folder} (Ctrl+C to stop)")
    while iterations is None or n < iterations:
        time.sleep(interval); n += 1
        cur = snapshot(folder)
        for path, meta in cur.items():
            if path not in prev or prev[path] != meta:
                res = scan_path(path)
                for hit in res.findings:
                    on_event(f"[ALERT] {hit.threat} in {hit.path} ({hit.reason})")
                    if quarantine: quarantine.add(hit.path, hit.threat, hit.sha256); on_event("[monitor] quarantined")
                if not res.findings:
                    on_event(f"[ok] new file clean: {path}")
        prev = cur
