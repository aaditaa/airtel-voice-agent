# Test log

One row per change. Results come only from real calls.

| Version | What failed | What changed | Result |
|---|---|---|---|
| v1 | - | First version. Transfer Call left out until the destination is confirmed. Deepgram Nova-3 (en), gpt-4.1-mini, ElevenLabs Turbo v2.5 (Anika). 5 minute call limit. | Agent deployed and read back: all checks OK. No calls yet |
| v2 | GPT-4.1 mini stops working on 31 Dec 2026 | Moved to GPT-5.4 mini (temperature 1, no reasoning) | Chat eaeda165: verify, outage check and line test ran in order with the right data |
| v3 | Chat eaeda165 (case 1): call ended after "Still not working", before the ticket step | Turned off the LLM-decided hangup. Silence and 5 minute limits stay | Chat: flow continues to the ticket step |
| v4 | Chat, case 31: number not read back when the caller gave everything at once. Case 1: ticket summary did not say what was tried | Prompt: always read the number back and wait; summary must name the problem, what was tried and the ticket | Partly fixed, see v5 |
| v5 | Chat, case 31: number still not read back. Summary left out the cable check | Added the read-back rule to the verify_account description, and what was tried to raise_ticket | Chat: read-back, full summary and one ticket after yes all worked |
