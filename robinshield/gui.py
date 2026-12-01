"""Minimal Tkinter GUI (stdlib only): pick a file/folder, scan, quarantine findings."""
import threading, tkinter as tk
from tkinter import filedialog, messagebox, scrolledtext
from pathlib import Path
from .scanner import scan_path
from .quarantine import Quarantine
from .cli import DEFAULT_Q

def launch():
    root = tk.Tk(); root.title("RobinShield MVP"); root.geometry("680x420")
    log = scrolledtext.ScrolledText(root, wrap=tk.WORD); log.pack(fill=tk.BOTH, expand=True, padx=8, pady=8)
    quar = Quarantine(DEFAULT_Q)
    def say(t): log.insert(tk.END, t + "\n"); log.see(tk.END)
    def do_scan(path):
        def run():
            res = scan_path(path, use_clamav=True)  # uses ClamAV automatically when installed, builtin engine otherwise
            say(f"Scanned {res.scanned} file(s) in {path}")
            if not res.findings: say("Result: CLEAN")
            for h in res.findings:
                say(f"FOUND {h.threat}: {h.path}")
                if messagebox.askyesno("Threat found", f"{h.threat}\n{h.path}\n\nQuarantine it?"):
                    say("Quarantined id=" + quar.add(h.path, h.threat, h.sha256))
        threading.Thread(target=run, daemon=True).start()
    tk.Button(root, text="Scan file", command=lambda: (p := filedialog.askopenfilename()) and do_scan(p)).pack(side=tk.LEFT, padx=6, pady=6)
    tk.Button(root, text="Scan folder", command=lambda: (p := filedialog.askdirectory()) and do_scan(p)).pack(side=tk.LEFT, padx=6, pady=6)
    tk.Button(root, text="Quarantine list", command=lambda: say(str(quar.list()))).pack(side=tk.LEFT, padx=6, pady=6)
    say("RobinShield MVP ready. Educational tool - keep Windows Defender / a commercial AV as your main protection.")
    root.mainloop()
