"""Scan engine: builtin signatures + heuristics, optional ClamAV (clamscan) if installed."""
import hashlib, json, os, shutil, subprocess
from dataclasses import dataclass, field
from pathlib import Path

EICAR = b"X5O!P%@AP[4\\PZX54(P^)7CC)7}$EICAR-STANDARD-ANTIVIRUS-TEST-FILE!$H+H*"
KNOWN_BAD_SHA256 = {
    # EICAR test file (harmless industry-standard AV test, not real malware)
    "275a021bbfb6489e54d471899f7db9d1663fc695ec2fe2a2c4538aabf651fd0f": "EICAR-Test-File",
}
SUSPICIOUS_DOUBLE_EXT = (".pdf.exe", ".doc.exe", ".jpg.exe", ".zip.scr", ".txt.vbs", ".mp4.exe")
SUSPICIOUS_MARKERS = [b"powershell -enc", b"Invoke-Expression", b"FromBase64String", b"VirtualAlloc", b"CreateRemoteThread"]

@dataclass
class Finding:
    path: str
    threat: str
    reason: str
    sha256: str

@dataclass
class ScanResult:
    scanned: int = 0
    findings: list = field(default_factory=list)
    errors: list = field(default_factory=list)

def sha256_of(p: Path, chunk=1024*1024):
    h = hashlib.sha256()
    with p.open("rb") as f:
        while True:
            b = f.read(chunk)
            if not b: break
            h.update(b)
    return h.hexdigest()

def scan_file(p: Path) -> Finding | None:
    try:
        digest = sha256_of(p)
        if digest in KNOWN_BAD_SHA256:
            return Finding(str(p), KNOWN_BAD_SHA256[digest], "sha256 signature match", digest)
        data_head = p.read_bytes()[: 2*1024*1024] if p.stat().st_size <= 20*1024*1024 else b""
        if EICAR in data_head:
            return Finding(str(p), "EICAR-Test-File", "EICAR signature in content", digest)
        name = p.name.lower()
        if name.endswith(SUSPICIOUS_DOUBLE_EXT):
            return Finding(str(p), "Heuristic.DoubleExtension", "suspicious double extension", digest)
        # Suspicious-string markers are only meaningful in scripts/text. Legitimate
        # PE binaries (.exe/.dll) routinely contain API names like VirtualAlloc in
        # their import tables, so applying string markers to PE files produced
        # false positives (fixed in v0.3.1 after it flagged legitimate IDM files).
        if not data_head.startswith(b"MZ"):
            for m in SUSPICIOUS_MARKERS:
                if m in data_head:
                    return Finding(str(p), "Heuristic.SuspiciousMarker", f"suspicious marker: {m.decode(errors='ignore')}", digest)
        return None
    except Exception:
        return None

def find_clamscan():
    exe = shutil.which("clamscan") or shutil.which("clamscan.exe")
    if exe:
        return exe
    # Windows installer does not always add ClamAV to PATH; check its default locations.
    for cand in (r"C:\Program Files\ClamAV\clamscan.exe", r"C:\Program Files (x86)\ClamAV\clamscan.exe"):
        if os.path.exists(cand):
            return cand
    return None

def clamav_scan(p: Path):
    """Return Finding or None using clamscan when available; None if clamscan absent."""
    exe = find_clamscan()
    if not exe:
        return None
    try:
        r = subprocess.run([exe, "--no-summary", str(p)], capture_output=True, text=True, timeout=120)
        if r.returncode == 1 and ":" in r.stdout:
            label = r.stdout.strip().split(":")[-1].strip().removesuffix(" FOUND").strip()
            return Finding(str(p), label or "ClamAV.Detection", "ClamAV engine", sha256_of(p))
    except Exception:
        return None
    return None

def scan_path(target, use_clamav=False, extra_signatures=None) -> ScanResult:
    if extra_signatures:
        KNOWN_BAD_SHA256.update(extra_signatures)
    target = Path(target)
    files = [target] if target.is_file() else [x for x in target.rglob("*") if x.is_file()]
    res = ScanResult()
    for f in files:
        res.scanned += 1
        hit = scan_file(f)
        if hit is None and use_clamav:
            hit = clamav_scan(f)
        if hit:
            res.findings.append(hit)
    return res

def load_signatures(path):
    with open(path, encoding="utf-8") as f:
        return json.load(f)
