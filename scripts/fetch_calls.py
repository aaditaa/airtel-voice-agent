"""Pull calls from Bolna and show what happened. Usage: fetch_calls.py [main|failure|ticket] [how many]"""
import datetime, json, statistics, sys
from common import BOLNA, ROOT, call, need, redact

which = sys.argv[1] if len(sys.argv) > 1 else "main"
limit = int(sys.argv[2]) if len(sys.argv) > 2 else 5
KEY = need("BOLNA_API_KEY")["BOLNA_API_KEY"]
agent = json.loads((ROOT / "agent.json").read_text())[which]["agent_id"]
now = datetime.datetime.now(datetime.timezone.utc)
iso = lambda d: d.strftime("%Y-%m-%dT%H:%M:%S.000Z")
status, body, _ = call("GET", f"{BOLNA}/v2/agent/{agent}/executions", KEY,
                       params={"from": iso(now - datetime.timedelta(days=1)), "to": iso(now), "page_size": 50})
if status != 200:
    sys.exit(f"{status} {redact(str(body))[:400]}")
runs = body.get("data", body) if isinstance(body, dict) else body
runs = sorted(runs, key=lambda r: r.get("created_at", ""), reverse=True)[:limit]
out, ttfa = [], []
for r in runs:
    s, ex, _ = call("GET", f"{BOLNA}/executions/{r['id']}", KEY)
    ex = ex if s == 200 else r
    s, logs, _ = call("GET", f"{BOLNA}/executions/{r['id']}/log", KEY)
    rows = (logs.get("data") if s == 200 and isinstance(logs, dict) else None) or []
    tools = [{k: x.get(k) for k in ("created_at", "type", "tool_name", "data", "latency")}
             for x in rows if x.get("component") == "function_call"]
    ms = (ex.get("latency_data") or {}).get("time_to_first_audio")
    ttfa += [ms] if ms else []
    rec = {"execution_id": r["id"], "created_at": ex.get("created_at"), "status": ex.get("status"),
           "duration_s": ex.get("conversation_duration") or ex.get("conversation_time"), "cost_cents": ex.get("total_cost"),
           "time_to_first_audio_ms": ms, "latency_data": ex.get("latency_data"), "tools": tools, "transcript": ex.get("transcript")}
    out.append(rec)
    print("=" * 70)
    print(redact(json.dumps({k: rec[k] for k in ("execution_id", "created_at", "status", "duration_s", "cost_cents", "time_to_first_audio_ms")})))
    for t in tools:
        print(redact(f"  TOOL {t['type']} {t['tool_name']} {t['latency']}s {str(t['data'])[:350]}"))
    print(redact(rec["transcript"] or "(no transcript)"))
if ttfa:
    print(f"\nTime to first audio: median {statistics.median(ttfa):.0f} ms, worst {max(ttfa):.0f} ms, {len(ttfa)} calls")
(ROOT / "private" / f"calls_{which}.json").write_text(redact(json.dumps(out, indent=2)))
