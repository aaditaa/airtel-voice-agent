"""Fail if a secret from .env is in any tracked file or anywhere in git history."""
import subprocess, sys
from common import ROOT, env

git = lambda *a: subprocess.run(["git", "-C", str(ROOT), *a], capture_output=True).stdout
e, bad = env(), []
needles = {k: v for k, v in e.items() if v}
digits = "".join(c for c in e.get("TRANSFER_NUMBER", "") if c.isdigit())
if len(digits) >= 10:
    needles["TRANSFER_NUMBER (last 10 digits)"] = digits[-10:]
if not needles:
    sys.exit("STOP: .env is empty, nothing to compare against")
files = [f for f in git("ls-files", "-z", "--cached", "--others", "--exclude-standard").decode().split("\0") if f]
history = git("log", "--all", "-p", "--text")
for name, v in needles.items():
    b = v.encode()
    bad += [f"{name} in {f}" for f in files if (ROOT / f).is_file() and b in (ROOT / f).read_bytes()]
    if b in history:
        bad.append(f"{name} in git history")
if any(f == ".env" or f.startswith(("private/", "brief/")) for f in files):
    bad.append("a private file is tracked")
print("\n".join(bad) or f"OK: {len(files)} files and full history clean, checked {len(needles)} values")
sys.exit(bool(bad))
