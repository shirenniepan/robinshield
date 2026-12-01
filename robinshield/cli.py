"""Command line interface: scan / quarantine / monitor / gui"""
import argparse, json, sys
from pathlib import Path
from .scanner import scan_path
from .quarantine import Quarantine
from .monitor import watch

DEFAULT_Q = Path.home() / ".robinshield" / "quarantine"

def main(argv=None):
    ap = argparse.ArgumentParser(prog="robinshield", description="RobinShield antivirus MVP (educational)")
    sub = ap.add_subparsers(dest="cmd", required=True)
    s = sub.add_parser("scan"); s.add_argument("path"); s.add_argument("--use-clamav", action="store_true"); s.add_argument("--quarantine", action="store_true")
    q = sub.add_parser("quarantine"); q.add_argument("action", choices=["list", "restore", "delete"]); q.add_argument("id", nargs="?")
    m = sub.add_parser("monitor"); m.add_argument("folder"); m.add_argument("--quarantine", action="store_true"); m.add_argument("--logfile")
    sub.add_parser("gui")
    a = ap.parse_args(argv)
    quar = Quarantine(DEFAULT_Q)
    if a.cmd == "scan":
        res = scan_path(a.path, use_clamav=a.use_clamav)
        print(f"Scanned: {res.scanned}")
        if not res.findings: print("Result: CLEAN")
        for hit in res.findings:
            print(f"FOUND  {hit.threat}  {hit.path}  ({hit.reason})  sha256={hit.sha256}")
            if a.quarantine:
                qid = quar.add(hit.path, hit.threat, hit.sha256); print(f"  -> quarantined id={qid}")
        return 1 if res.findings else 0
    if a.cmd == "quarantine":
        if a.action == "list": print(json.dumps(quar.list(), ensure_ascii=False, indent=2))
        elif a.action == "restore": print("Restored:", quar.restore(a.id))
        elif a.action == "delete": quar.delete(a.id); print("Deleted:", a.id)
        return 0
    if a.cmd == "monitor":
        if a.logfile:
            logp = Path(a.logfile); logp.parent.mkdir(parents=True, exist_ok=True)
            def on_event(msg):
                print(msg, flush=True)
                with logp.open("a", encoding="utf-8") as fh: fh.write(msg + "\n")
            watch(a.folder, quarantine=quar if a.quarantine else None, on_event=on_event)
        else:
            watch(a.folder, quarantine=quar if a.quarantine else None)
        return 0
    if a.cmd == "gui":
        from .gui import launch; launch(); return 0

if __name__ == "__main__":
    sys.exit(main())
