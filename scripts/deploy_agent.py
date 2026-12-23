"""Create or update the Bolna agent, then fetch it back and check it.

python3 scripts/deploy_agent.py              main agent
python3 scripts/deploy_agent.py failure      COPY - failure test (case 10, wrong key on every tool)
python3 scripts/deploy_agent.py ticket       COPY - ticket failure (case 37, wrong key on raise_ticket only)
"""
import json, re, sys
from common import BOLNA, ROOT, call, env, need, redact

NAMES = {"main": "Asha - Airtel internet support", "failure": "COPY - failure test", "ticket": "COPY - ticket failure"}
ORDER = ["verify_account", "check_outage", "run_line_test", "raise_ticket"]
which = sys.argv[1] if len(sys.argv) > 1 else "main"
if which not in NAMES:
    sys.exit("Use: main, failure or ticket")
E = need("BOLNA_API_KEY", "MESA_CLASS_KEY")
SET = json.loads((ROOT / "scripts/settings.json").read_text())
# Set "transfer": false in settings.json to deploy without Transfer Call.
TRANSFER = SET["transfer"]
if TRANSFER:
    # A real number in .env wins. Otherwise use the demo number: it cannot belong to anyone, so nobody is ever rung.
    dest = env().get("TRANSFER_NUMBER", "")
    if not re.fullmatch(r"\+91[6-9]\d{9}", dest):
        dest = SET["demo_transfer_number"]
        print("transfer destination: demo number", dest)
PROMPT = (ROOT / "prompt/system_prompt.md").read_text().strip()
WELCOME = (ROOT / "prompt/welcome_message.txt").read_text().strip()

tools, params = [], {}
for name in ORDER:
    t = json.loads((ROOT / f"tools/{name}.json").read_text())
    wrong = which == "failure" or (which == "ticket" and name == "raise_ticket")
    if not TRANSFER:
        t["description"] = t["description"].replace("; use Transfer Call for that", "")
    v = t.pop("value")
    v["api_token"] = "Bearer wrong-key-on-purpose" if wrong else v["api_token"].replace("<MESA_CLASS_KEY>", E["MESA_CLASS_KEY"])
    tools.append(t)
    params[name] = v
if TRANSFER:
    tools.append({
        "name": "transfer_call", "key": "transfer_call",
        "description": "Use when the caller asks for a human, accepts your offer of a human, verification has failed twice, the mobile number is still not found after asking again, or a tool has failed twice. Always say a two-line summary first. Call this tool in the same reply as the summary: the words alone do not connect the caller.",
        "pre_call_message": "Please stay on the line.",
        "parameters": {"type": "object", "properties": {"call_sid": {"type": "string", "description": "unique call id, filled in by the phone system; leave it empty"}}, "required": []},
    })
    params["transfer_call"] = {"method": "POST", "url": None, "api_token": None,
                               "param": {"call_transfer_number": dest, "call_sid": "%(call_sid)s"}}

payload = {
    "agent_config": {
        "agent_name": NAMES[which], "agent_type": "other", "agent_welcome_message": WELCOME,
        "tasks": [{
            "task_type": "conversation",
            "toolchain": {"execution": "parallel", "pipelines": [["transcriber", "llm", "synthesizer"]]},
            "tools_config": {
                "llm_agent": {"agent_type": "simple_llm_agent", "agent_flow_type": "streaming", "llm_config": SET["llm"]},
                "synthesizer": SET["synthesizer"], "transcriber": SET["transcriber"],
                "input": {"provider": "plivo", "format": "wav"}, "output": {"provider": "plivo", "format": "wav"},
                "api_tools": {"tools": tools, "tools_params": params},
            },
            "task_config": SET["task_config"],
        }],
    },
    "agent_prompts": {"task_1": {"system_prompt": PROMPT}},
}

store = ROOT / "agent.json"
ids = json.loads(store.read_text()) if store.exists() else {}
agent_id = ids.get(which, {}).get("agent_id")
if agent_id:
    status, body, _ = call("PUT", f"{BOLNA}/v2/agent/{agent_id}", E["BOLNA_API_KEY"], body=payload)
else:
    status, body, _ = call("POST", f"{BOLNA}/v2/agent", E["BOLNA_API_KEY"], body=payload)
print("deploy", status, redact(json.dumps(body))[:600])
if status >= 300:
    sys.exit(1)
if not agent_id:
    agent_id = body["agent_id"]
    ids[which] = {"name": NAMES[which], "agent_id": agent_id}
    store.write_text(json.dumps(ids, indent=2) + "\n")

status, got, _ = call("GET", f"{BOLNA}/v2/agent/{agent_id}", E["BOLNA_API_KEY"])
if status != 200:
    sys.exit(f"Could not read the agent back: {status}")
cfg = got.get("agent_config", got)
task = cfg["tasks"][0]
api = task["tools_config"].get("api_tools") or {}
live = api.get("tools") or []
live = json.loads(live) if isinstance(live, str) else live
lp = api.get("tools_params") or {}
prompts = got.get("agent_prompts") or cfg.get("agent_prompts") or {}


def same_params(n):
    a = lp.get(n) or {}
    p = a.get("param")
    p = json.loads(p) if isinstance(p, str) else p
    return a.get("url") == params[n]["url"] and p == params[n]["param"]


checks = {"welcome message": cfg.get("agent_welcome_message") == WELCOME,
          "system prompt": (prompts.get("task_1") or {}).get("system_prompt", "").strip() == PROMPT,
          f"{len(params)} tools": sorted(t["name"] for t in live) == sorted(params)}
for n in ORDER:
    checks[f"{n} url and params"] = same_params(n)
    checks[f"{n} soft-errors header"] = (lp.get(n, {}).get("headers") or {}).get("X-Mesa-Soft-Errors") == "1"
    checks[f"{n} key"] = lp.get(n, {}).get("api_token") == params[n]["api_token"]
if TRANSFER:
    checks["transfer destination"] = dest in json.dumps(lp.get("transfer_call", {}))
else:
    checks["no transfer tool yet"] = "transfer_call" not in lp
for k, ok in checks.items():
    print("OK  " if ok else "MISSING", k)
tc = task["tools_config"]
print("live settings:", json.dumps({"llm": tc["llm_agent"].get("llm_config"), "stt": tc["transcriber"],
      "tts": {k: tc["synthesizer"].get(k) for k in ("provider", "provider_config", "stream", "buffer_size")}})[:900])
print("agent_id", agent_id)
sys.exit(not all(checks.values()))
