"""Check the live mock API. Saves real responses and timings, never the key."""
import datetime, json
from common import MESA, ROOT, call, need

KEY = need("MESA_CLASS_KEY")["MESA_CLASS_KEY"]
A, O, L, T = (MESA + "/telecom/" + p for p in ("accounts", "outages", "line-test", "tickets"))
SUM = "No internet since morning. Line test shows ONT_LOS. Cable check did not help."
tk = lambda issue="no_internet", pr="P2": {"mobile": "9100000204", "issue": issue, "priority": pr, "summary": SUM}
acc = lambda m, l: dict(params={"mobile": m, "account_last4": l})
SOFT = {"X-Mesa-Soft-Errors": "1"}

# name, method, url, call arguments, expected status, expected fields
CHECKS = [
    ("account Rohit", "GET", A, acc("9100000201", "4821"), 200, {"verified": True, "pincode": "560034"}),
    ("account Sneha", "GET", A, acc("9100000202", "1137"), 200, {"verified": True, "data_left_gb": 0}),
    ("account Kiran", "GET", A, acc("9100000204", "3388"), 200, {"verified": True, "pincode": "400076"}),
    ("account wrong last 4", "GET", A, acc("9100000202", "0000"), 200, {"verified": False}),
    ("account unknown", "GET", A, acc("9100000999", "1234"), 404, {"error": "ACCOUNT_NOT_FOUND"}),
    ("outage 560034", "GET", O, dict(params={"pincode": "560034"}), 200, {"outage": True}),
    ("outage 400076", "GET", O, dict(params={"pincode": "400076"}), 200, {"outage": False}),
    ("outage bad pincode", "GET", O, dict(params={"pincode": "5600"}), 422, {"field": "pincode"}),
    ("line test Rohit", "POST", L, dict(body={"mobile": "9100000201"}), 200, {"result": "ok"}),
    ("line test Kiran", "POST", L, dict(body={"mobile": "9100000204"}), 200,
     {"result": "fault", "fault_code": "ONT_LOS", "recommended_priority": "P2"}),
    ("ticket valid", "POST", T, dict(body=tk()), 200, {"created": True, "priority": "P2"}),
    ("ticket bad issue", "POST", T, dict(body=tk(issue="wifi")), 422, {"field": "issue"}),
    ("ticket bad priority", "POST", T, dict(body=tk(pr="P9")), 422, {"field": "priority"}),
    ("wrong key", "GET", A, dict(key="wrong-key", **acc("9100000204", "3388")), 401, {"error": "UNAUTHORIZED"}),
    ("soft errors 404", "GET", A, dict(headers=SOFT, **acc("9100000999", "1234")), 200,
     {"error": "ACCOUNT_NOT_FOUND", "status": 404}),
    ("soft errors 401", "GET", A, dict(key="wrong-key", headers=SOFT, **acc("9100000204", "3388")), 200,
     {"error": "UNAUTHORIZED", "status": 401}),
]

rows = []
for name, method, url, kw, want, fields in CHECKS:
    kw = dict(kw)
    status, body, ms = call(method, url, kw.pop("key", KEY), **kw)
    ok = status == want and isinstance(body, dict) and all(body.get(k) == v for k, v in fields.items())
    rows.append({"check": name, "method": method, "url": url, "request": kw, "expected_status": want,
                 "status": status, "ms": ms, "pass": ok, "response": body})
    print("PASS" if ok else "FAIL", status, f"{ms}ms", name, "" if ok else body)

out = {"run_at": datetime.datetime.now().astimezone().isoformat(timespec="seconds"),
       "passed": sum(r["pass"] for r in rows), "total": len(rows), "checks": rows}
(ROOT / "evidence/api_smoke_test.json").write_text(json.dumps(out, indent=2) + "\n")
print(f"{out['passed']}/{out['total']} passed")
