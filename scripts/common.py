"""Shared helpers: read .env, make HTTP calls, hide secrets."""
import json, pathlib, time, urllib.error, urllib.parse, urllib.request

ROOT = pathlib.Path(__file__).resolve().parent.parent
MESA = "https://api-production-ace1b4c4.up.railway.app/v1"
BOLNA = "https://api.bolna.ai"


def env():
    out = {}
    for line in (ROOT / ".env").read_text().splitlines():
        line = line.strip()
        if line and not line.startswith("#") and "=" in line:
            k, v = line.split("=", 1)
            out[k.strip()] = v.strip().strip("\"'")
    return out


def need(*names):
    e = env()
    missing = [n for n in names if not e.get(n)]
    if missing:
        raise SystemExit("Missing in .env: " + ", ".join(missing))
    return e


def call(method, url, key, params=None, body=None, headers=None, timeout=30):
    """Return (status, parsed body, milliseconds)."""
    if params:
        url += "?" + urllib.parse.urlencode(params)
    h = {"User-Agent": "voice-agent-script/1.0", "Accept": "application/json", **(headers or {})}
    if key:
        h["Authorization"] = "Bearer " + key
    data = None
    if body is not None:
        data = json.dumps(body).encode()
        h["Content-Type"] = "application/json"
    req = urllib.request.Request(url, data=data, headers=h, method=method)
    t = time.time()
    try:
        with urllib.request.urlopen(req, timeout=timeout) as r:
            status, raw = r.status, r.read().decode()
    except urllib.error.HTTPError as e:
        status, raw = e.code, e.read().decode()
    ms = round((time.time() - t) * 1000)
    try:
        return status, json.loads(raw), ms
    except ValueError:
        return status, raw, ms


def redact(text):
    """Replace any .env value, and the phone number in any format, with its name."""
    e = env()
    for k, v in e.items():
        if v:
            text = text.replace(v, f"<{k}>")
    d = "".join(c for c in e.get("TRANSFER_NUMBER", "") if c.isdigit())
    return text.replace(d[-10:], "<TRANSFER_NUMBER>") if len(d) >= 10 else text
