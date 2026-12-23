"""Show whether Transfer Call really fired, and what was said just before it. Usage: check_transfer.py [main|failure] [how many]"""
import json, sys
from common import BOLNA, ROOT, call, need, redact

which = sys.argv[1] if len(sys.argv) > 1 else "main"
count = int(sys.argv[2]) if len(sys.argv) > 2 else 1
key = need("BOLNA_API_KEY")["BOLNA_API_KEY"]
agent = json.loads((ROOT / "agent.json").read_text())[which]["agent_id"]
_, page, _ = call("GET", f"{BOLNA}/v2/agent/{agent}/executions?page_number=1&page_size={count}", key)
for run in (page.get("data") or [])[:count]:
    rid = run.get("id") or run.get("execution_id")
    _, log, _ = call("GET", f"{BOLNA}/executions/{rid}/log", key)
    print("==", rid, run.get("status"), "| transfer record:", redact(json.dumps(run.get("transfer_call_data"))))
    for x in (log.get("data") or []):
        if x.get("component") == "llm" and x.get("type") == "request":
            continue
        print("  ", str(x.get("created_at"))[11:23], x.get("component"), x.get("type"), redact(str(x.get("data")))[:230].replace("\n", " "))
