# Deck facts

- Tools: verify_account, check_outage, run_line_test, raise_ticket, and Bolna Transfer Call
- Stack: Soniox v5 (Hindi and English), GPT-5.6 Luna, ElevenLabs (Anika), all on Bolna
- Tested: 37 of 39 cases, all 37 passed on the final run; cases 8, 10, 11 and 37 failed first in that round and were fixed. Voice call: 7 and 9. Text chat: the other 35. Not tested: 15 and 38
- Reply time: median 0.69 s, worst 1.33 s (31 replies, 5 voice calls; leaves out pause detection and network)
- Bolna cost: $0.09 for 80 to 87 s, $0.12 for 95 to 100 s, billed in 30 second blocks, so $0.06 a minute
- Edge cases: verification fails twice, data used up, area outage
- Top risks: acting without a yes, making something up, sharing data with the wrong person

## Sources for the business numbers

- 1.54 crore home broadband customers: https://telecomlead.com/4g-lte/bharti-airtel-invests-%E2%82%B912467-crore-in-q2-fy2027-as-subscriber-base-reaches-692-6-million-and-network-coverage-expands-128571
- 4.26 faults per 100 customers: https://telecomlead.com/4g-lte/telecom-complaints-in-india-rise-63-how-airtel-jio-vi-and-bsnl-customers-can-escalate-network-billing-and-broadband-issues-128620 (the article does not say the period; the deck treats it as quarterly)
- Human call cost, Rs 55 to 75 outsourced: https://caller.digital/blog/ai-voice-agent-vs-human-india-cost-roi (an AI vendor's estimate for telecallers, not support agents)
- Assumptions of ours: one call per fault, Rs 90 per dollar, 50% solved without a person, Rs 20 lakh setup cost
