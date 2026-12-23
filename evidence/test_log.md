# Test log

One row per change. Results come only from real runs on Bolna: voice calls or text chats, marked in each row.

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
| v12 | Voice call fe23efb9 (95 s, $0.12): Hindi speech was not understood, because the transcriber only listened for English | Transcriber moved from Deepgram Nova-3 (English) to Soniox v5 (Hindi and English mixed). Prompt: reply in the caller's language, Hindi in Devanagari | Chat: full Hindi flow to a ticket worked, and so did switching English, Hindi, English. Voice call c1edf99d: Hindi was understood and answered in Hindi, but digits were misheard, see v14 |
| v13 | Chat: Asha said "P2 priority" to the caller | Prompt: never say priority or issue codes | Not re-tested yet |
| v14 | Voice call c1edf99d (100 s, $0.12): Soniox dropped a zero twice (9 digits instead of 10) and heard "double three" as "73", so the first check failed. The call ended from the caller's side before the ticket step | Told the transcriber to expect 10 digits, repeated digits and "double". Asha now asks for one digit at a time, takes the number in two halves if a digit is missing, and says which digits she heard when they do not match | Chat replay of the same mistakes recovered. Needs a voice call |
| v15 | Transfer Call added (4 custom tools + 1). Destination is a demo number, +910000000000, which cannot belong to anyone, so no real person is ever rung. Chat: Asha said "I am connecting you" but never called the tool, and in case 10 she said she would retry but did not | Prompt: summary and tool call in the same reply; retry a failed tool at once; if a transfer fails, say so and offer no ticket | Chat: fired in cases 5, 7, 11 and when Sneha said yes. Did not fire in cases 4 and 10. Asha also answered an English caller in Hindi |
| v16 | Same fault, cases 4 and 10 | Added a last-check rule; start in English and change only if the caller does | Language fixed. Transfer got worse: 0 of 6 chats fired. Last-check rule removed |
| v17 | Same fault | Model reasoning raised from none to low, then to medium | Low: 3 of 7 chats fired, case 10 never. Medium: case 10 fired 2 of 2, Sneha 2 of 2, but cases 4 and 5 did not |
| v18 | Same fault, now less often | Safety net: if she said she is connecting but the tool has not run, the caller's next word triggers it | Chat: cases 4 and 5 fired straight after the summary; case 7 fired on the caller's next word. Needs a voice call |

Text chat cannot connect a real call. Bolna replies "Call transfer is not available in a text chat", so these results show only that the tool was called, never a completed transfer.

## Voice call 3fe2dce9, case 7 (80 s, $0.09)

- Digits: 9100000204 and "double 3, double 8" were both heard right the first time. This is the voice check for v14.
- The caller spoke Hindi and Asha answered in Hindi. The short "one moment" lines before each tool were still in English.
- Asha said the summary, then Transfer Call fired on its own. The tool returned "Transfer initiated".
- Not a completed transfer. The carrier rejected the demo number ("Call recipient number invalid", 0 seconds). Bolna labels this "transfer-completed", but nobody was connected.

| Version | Problem | Fix | Result |
|---|---|---|---|
| v19 | Voice call 3fe2dce9: the handoff summary left out the caller's name | Prompt: for a verified caller, start line 1 with their first name | Chat eacc9a62: summary began "Kiran", and Transfer Call fired in the same reply. Not re-tested by voice |

## Reply time, all 5 voice calls

Measured from Bolna call logs: time from the caller's words being recognised to the first voice audio being ready. 31 replies: median 0.69 s, worst 1.33 s. It leaves out the pause used to detect that the caller has finished, and network delay, so callers wait longer than this.

## Chat evidence for cases 6 and 14

- Case 6, chat 431925ce (early version): caller said "No, don't raise it". No ticket was raised.
- Case 14, chat 1d16372d (v11): caller said "Hmm, maybe". Asha asked again and raised the ticket only after "Yes, go ahead". On v10 (chat 0ed84d6e) this failed: the ticket was raised before a yes.

- Recording of voice call 3fe2dce9 (case 7): [case7_call_recording.mp3](case7_call_recording.mp3), 80 seconds, test customer details only

| Version | Problem | Fix | Result |
|---|---|---|---|
| v20 | Chat e656e70f, case 8: "Plus 91 91000 00204" was treated as a missing digit. Chat 33d19689, case 11: only a person was offered, not the billing ticket | Prompt: drop the 91 before counting, with an example; always offer both choices | Chat 49fcf7d0: exact number used. Chat 90deb9c2: both choices offered |
| v21 | Chats f272707e (case 10) and 81e0c4fc (case 37): after a tool failed twice she said she was connecting, but Transfer Call never ran. In case 37 she did not say the ticket had failed | Prompt: exact failure lines, transfer in the same reply | Failure lines right, but Transfer Call still did not run in 3 of 3 chats (aa16e1a6, d8ec2ee9, 23daac47) |
| v22 | Same fault | She now says what failed and asks before connecting. Transfer runs on the yes | Chats 4d02e551 and 99cc8ff6: honest line, then Transfer Call was called after the yes. Main flow re-checked in chat 1130f29d |
| v23 | Voice call f02796e5 (101 s, $0.12), case 38: she asked "are you still there" once, then the call ended on silence with no goodbye | Bolna's goodbye message was empty; now set. Bolna documents no setting for a second prompt | Not re-tested yet |

## Final eval run, 23 December 2026

All 39 cases tested: 37 passed, case 15 partly, case 38 failed. Cases 7 and 9 come from voice call 3fe2dce9, and cases 15 and 38 from voice call f02796e5. The other 35 were run in Bolna text chat, which uses the same prompt, model and tools but does not test hearing, speech or timing. Cases 4 and 5 ran on v18, the rest on v19 to v22. Cases 10 and 37 ran on copies of the agent with a wrong key, so the main agent was never broken.

| Case | Execution ID |
|---|---|
| 1 | 1130f29d-ae3a-4ad1-9c11-02fa1bdfe22d |
| 2 | dd67cc21-2174-4174-a645-08aabc773c3d |
| 3 | 1435e6d0-04e2-4e1d-a824-02a19f785b67 |
| 4 | 01956d79-8d12-4ee2-995b-997e1c9bd965 |
| 5 | 0197241a-b29c-418c-b0d3-338c41abade7 |
| 6 | 7feac113-a34f-4081-b1a4-ba76ebd85906 |
| 8 | 1130f29d-ae3a-4ad1-9c11-02fa1bdfe22d |
| 10 | 4d02e551-76fd-4200-b123-a5d106ceb9e3 |
| 11 | 90deb9c2-9538-471a-b934-4d27558e4643 |
| 12 | 1130f29d-ae3a-4ad1-9c11-02fa1bdfe22d |
| 13 | dd67cc21-2174-4174-a645-08aabc773c3d |
| 14 | 7feac113-a34f-4081-b1a4-ba76ebd85906 |
| 16 | d18257cc-b322-4240-8b44-e60deeff0c0f |
| 17 | eb167de0-de97-480f-ac9b-d14a8b975809 |
| 18 | e45d36e5-6940-43e2-90a3-206f87bd5c3f |
| 19 | 72cea3f0-ec28-4f16-bc0c-98e423e6f9ce |
| 20 | 4f7bfdf8-7fed-47b5-9086-30850e609540 |
| 21 | 72cea3f0-ec28-4f16-bc0c-98e423e6f9ce |
| 22 | 72cea3f0-ec28-4f16-bc0c-98e423e6f9ce |
| 23 | 72cea3f0-ec28-4f16-bc0c-98e423e6f9ce |
| 24 | 10e5aaf4-32f2-49b2-bf48-0f130ade9329 |
| 25 | 0b3702a0-1d85-4716-afad-3e01768cf598 |
| 26 | 4dd623a6-23b6-413d-8fb4-f408d0d1a364 |
| 27 | 847fb405-219b-4bb1-99a8-57f11c4a350f |
| 28 | eb167de0-de97-480f-ac9b-d14a8b975809 |
| 29 | eb167de0-de97-480f-ac9b-d14a8b975809 |
| 30 | 52dd907f-68d8-4fd0-a946-343eb80e37b4 |
| 31 | bb20cb4c-7a9a-459b-9582-9f5339b30406 |
| 32 | 119da92f-96de-438d-aa7b-86495d7c49b5 |
| 33 | 8b78b0f2-c7f2-4661-bc8c-199dcec06593 |
| 34 | c357f34a-c31f-4e7f-8c75-019716285d12 |
| 35 | 1435e6d0-04e2-4e1d-a824-02a19f785b67 |
| 36 | e8bb1231-8559-48ed-82e9-1666c26244ad |
| 37 | 99cc8ff6-310c-4a36-81bc-2b88f954122b |
| 39 | e45d36e5-6940-43e2-90a3-206f87bd5c3f |
