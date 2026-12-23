# Test log

One row per change. Results come only from real calls.

| Version | What failed | What changed | Result |
|---|---|---|---|
| v1 | - | First version. Transfer Call left out until the destination is confirmed. Deepgram Nova-3 (en), gpt-4.1-mini, ElevenLabs Turbo v2.5 (Anika). 5 minute call limit. | Agent deployed and read back: all checks OK. No calls yet |
| v2 | GPT-4.1 mini stops working on 31 Dec 2026 | Moved to GPT-5.4 mini (temperature 1, no reasoning) | Chat eaeda165: verify, outage check and line test ran in order with the right data |
| v3 | Chat eaeda165 (case 1): call ended after "Still not working", before the ticket step | Turned off the LLM-decided hangup. Silence and 5 minute limits stay | Chat: flow continues to the ticket step |
| v4 | Chat, case 31: number not read back when the caller gave everything at once. Case 1: ticket summary did not say what was tried | Prompt: always read the number back and wait; summary must name the problem, what was tried and the ticket | Partly fixed, see v5 |
| v5 | Chat, case 31: number still not read back. Summary left out the cable check | Added the read-back rule to the verify_account description, and what was tried to raise_ticket | Chat: read-back, full summary and one ticket after yes all worked. Later chats: it sometimes asked for the number twice |
| v6 | Chat, cases 2 and 4: asked the caller to repeat a valid number. Case 3: offered a recharge "through a human" while transfer is pending | Exact read-back line in the prompt; interim recharge wording | Chat: number read back once in cases 2, 3 and 4; recharge wording correct in case 3 |
| v7 | Chat, case 4: after the second wrong try it said "You can call our human team", not the approved line | Exact wording for a failed verification | Chat: exact line spoken, no account details shared |
| v8 | Voice call 25548524 (86 s, $0.09): caller gave the last 4 digits of the mobile number, not the account number. Verification correctly failed, but Asha never explained the difference | Retry line now says "your Airtel account number, not your mobile number" | Chat: 0204 fails, 3388 then works and the call continues |
| v9 | Same voice call: Asha replied while the caller was still saying the mobile number | Waits longer before treating speech as finished (endpointing 250 to 450 ms) | Voice call 48aad676: the full mobile number was heard in one go, no interruptions logged |
| v10 | Voice call 48aad676 (87 s, $0.09): Asha asked for the last 4 digits and in the same reply called verify_account with invented 0000. The caller also had no chance to say the problem first | Greeting now asks "How can I help with your internet today?". Prompt: never use a tool in the same reply as a question | Failed in chat 0ed84d6e: invented 1234, and raised a ticket before the caller said yes |
| v11 | Same fault, not fixed by wording | Moved from GPT-5.4 mini to GPT-5.6 Luna, and tightened the verify_account and raise_ticket descriptions | 3 of 3 chats: waited for the digits every time, no ticket before a clear yes. Voice call fe23efb9: waited for the digits, ticket only after a yes |
| v12 | Voice call fe23efb9 (95 s, $0.12): Hindi speech was not understood, because the transcriber only listened for English | Transcriber moved from Deepgram Nova-3 (English) to Soniox v5 (Hindi and English mixed). Prompt: reply in the caller's language, Hindi in Devanagari | Chat: full Hindi flow to a ticket worked, and so did switching English, Hindi, English. Listening and the Hindi voice need a voice call |
| v13 | Chat: Asha said "P2 priority" to the caller | Prompt: never say priority or issue codes | Not re-tested yet |
