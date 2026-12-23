"""Show the Bolna wallet balance only."""
from common import BOLNA, call, need

s, b, _ = call("GET", f"{BOLNA}/user/me", need("BOLNA_API_KEY")["BOLNA_API_KEY"])
if s != 200:
    raise SystemExit(f"Could not read the balance: {s}")
w = float(b["wallet"]) / 100  # Bolna returns cents
print(f"Balance ${w:.2f}.", "STOP testing: keep this for the grader." if w <= 2 else "WARNING: close to the $2.00 limit." if w <= 3 else "OK to test.")
