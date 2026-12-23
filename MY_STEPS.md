# My steps

- [ ] 1. Close WhatsApp, Slack, Gmail and other accounts
- [x] 2. Create the Bolna API key (30 days) and copy it once
- [x] 3. Fill in the 3 values in `.env` and save
- [x] 4. GitHub login (already done on this laptop)
- [x] 5. Work on the pitch deck during the build
- [x] 6. Check the agent in the Bolna dashboard
- [x] 7. Test calls, one at a time: https://airtel-voice-agent-asha.vercel.app (case 1 first)
- [ ] 8. Submit deck and eval set to get a testing turn
- [x] 9. Record one full call of about 60 seconds
- [x] 10. Open every link in a private window
- [ ] 11. Fill in the submission form

## Human transfer: live, using a demo number

- [x] Transfer Call added. It uses a demo number that cannot ring anyone, so nothing is needed in `.env`.
- [x] Chat tests for cases 4, 5, 7, 10, 11 and Sneha saying yes. Results are in `evidence/test_log.md`.
- [x] One voice call for case 7: passed.

## Credit rules ($5.00 total)

1. Test the tools on the class API first (free). Done: 16 of 16 passed.
2. Text chat tests are done. Chat does use credit: about $0.06 for 11 chats.
3. Then voice calls, one at a time, started only by me.
4. Calls stop at 5 minutes, or after repeated silence.
5. After the first voice call: note the real cost and how many calls are left.
6. Warning at $3.00. Stop testing at $2.00, which is kept for the grader.
