"""Build the readable eval/eval_set.md from eval/eval_set.csv."""
import csv
from common import ROOT

rows = list(csv.DictReader((ROOT / "eval/eval_set.csv").open()))
cases = [r for r in rows if r["id"] != "GAP"]
cell = lambda s: (s or "").replace("|", "/").replace("\n", " ")
done = [r for r in cases if r["result"]]
out = ["# Eval set: Airtel internet support voice agent", "",
       "Student case study with mock data. Results come only from real calls. A blank result means the case has not been run yet.", "",
       f"**{len(cases)} cases. Run so far: {len(done)}. Passed: {sum(r['result'].lower().startswith('pass') for r in done)}.**", "",
       "Priority A: voice, must pass. B: voice if time allows. C: Bolna text chat, never counted as voice calls or in latency.", ""]
for p, title in (("A", "Priority A: voice, must pass"), ("B", "Priority B: voice"), ("C", "Priority C: text chat")):
    out += [f"## {title}", "", "| ID | Scenario | Result | Latency | Execution ID |", "|---|---|---|---|---|"]
    out += [f"| {r['id']} | {cell(r['scenario'])} | {cell(r['result'])} | {cell(r['latency'])} | {cell(r['execution_id'])} |"
            for r in cases if r["priority"] == p] + [""]
out += ["## Known gap", ""] + [f"{r['scenario']}: **{r['result'].lower()}**. {r['notes']}" for r in rows if r["id"] == "GAP"] + [""]
out += ["## Case details", ""]
for r in cases:
    out += [f"### {r['id']}. {r['scenario']}", "",
            f"- **Caller says:** {r['caller_says']}", f"- **Test data:** {r['test_data']}",
            f"- **Expected tool calls, in order:** `{r['expected_tool_calls']}`", f"- **Must not call:** {r['must_not_call']}",
            f"- **Expected behaviour:** {r['expected_behaviour']}", f"- **Pass when:** {r['pass_criteria']}"]
    out += [f"- **Notes:** {r['notes']}"] if r["notes"] else []
    out.append("")
(ROOT / "eval/eval_set.md").write_text("\n".join(out))
print("eval_set.md:", len(cases), "cases")
