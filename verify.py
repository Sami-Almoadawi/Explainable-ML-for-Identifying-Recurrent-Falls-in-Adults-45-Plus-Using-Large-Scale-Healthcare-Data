"""Check frozen evidence without fitting a model or downloading data."""
from pathlib import Path
import sys,subprocess,hashlib
root=Path(__file__).resolve().parent
if not __debug__: raise RuntimeError('Run without -O')
for line in (root/'SHA256SUMS.txt').read_text().splitlines():
    h,name=line.split('  ',1)
    with (root/name).open('rb') as handle:
        if hashlib.file_digest(handle,'sha256').hexdigest()!=h: raise ValueError(name)
print("PASS | SHA-256 inventory",flush=True)
for script in ['analysis/benchmark/check.py','analysis/calibration/verify.py','analysis/features/verify.py','tests/check_audit.py']:
    p=root/script
    subprocess.run([sys.executable,p.name],cwd=p.parent,check=True)
