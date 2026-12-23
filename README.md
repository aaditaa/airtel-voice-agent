# Airtel internet support voice agent (Bolna)

Asha is an inbound voice agent for "my internet is not working" calls. She verifies the caller, finds the cause with four API tools and gives one clear next step.

Student case study by Aaditaa Vashisht (Section A, roll number 2). Mock API and mock data. Not affiliated with or endorsed by Airtel.

| Folder | What is in it |
|---|---|
| `prompt/` | System prompt |
| `tools/` | The four API tools as JSON, with a placeholder key |
| `eval/` | Test cases and results |
| `evidence/` | API smoke test and test log |
| `scripts/` | Smoke test, deploy, call logs, secrets check |
| `submission/` | One-pager, deck facts, checklist |

Setup: copy `.env.example` to `.env`, fill in the values, then run `python3 scripts/smoke_test.py` and `python3 scripts/deploy_agent.py`.
