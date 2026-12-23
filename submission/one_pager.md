# One-pager: Asha, Airtel internet support voice agent

Aaditaa Vashisht, Section A, roll number 2. Student case study with a mock API and mock data. Not affiliated with or endorsed by Airtel.

[Call Asha](https://airtel-voice-agent-asha.vercel.app) | [Prompt](../prompt/system_prompt.md) | [Tool JSON](../tools) | [Test log](../evidence/test_log.md) | [Eval set](../eval/eval_set.md) | [Pitch deck](Airtel_Asha_Pitch_Deck.pdf) | [Call recording](../evidence/case7_call_recording.mp3)

## What it does

Asha answers "my internet is not working" calls. She verifies the caller, finds the cause and gives one clear next step. She starts in English and replies in Hindi if the caller speaks Hindi.

## Flow

1. Ask for the mobile number and the last 4 digits of the account number, then verify.
2. Data used up: say so with the plan end date, and offer a person for a recharge.
3. Outage in the area: say the cause and the fix time. No line test.
4. No outage: run a line test and give one self-fix step.
5. Still not working: read a summary, get a clear yes, raise a ticket and read the ID slowly.
6. The caller asks for a person or verification fails twice: give a short summary and start the transfer. If a tool fails twice, say so and offer a person first.

## Tools

| Tool | When it is used |
|---|---|
| verify_account | First, once the caller gives both details |
| check_outage | After verification, if data is left |
| run_line_test | If there is no outage |
| raise_ticket | Only after a clear yes to the summary |
| Transfer Call (built into Bolna) | When a person is asked for or needed |

Built on Bolna with Soniox v5 (speech to text), GPT-5.6 Luna and ElevenLabs (voice).

## Guardrails

- No account details before verification
- No ticket without a clear yes. "Maybe" is not a yes
- Say only what a tool returned

## Test results

- All 39 cases tested: 37 passed on their final run, 1 partly passed, 1 failed. 4 of the 37 failed first and were fixed
- Partly: case 15. She handled an interruption, but it came just after the check, not during it
- Failed: case 38. When the caller went silent she asked once, not twice, and ended without a goodbye. A goodbye was added but not re-tested
- Reply time in 5 voice calls: median 0.69 s, worst 1.33 s. This leaves out pause detection and network delay
- Cost: about $0.06 a minute on Bolna

## Limitations

- Most cases were run in Bolna text chat, which does not test hearing or timing. Six voice calls were made. The test log shows which is which
- The transfer goes to a demo number that cannot belong to anyone. Transfer Call starts, but nobody is connected
- In a Hindi call, the short "one moment" lines before each check are still in English
- Misheard digits happened in one voice call. The fix worked in the next call, but it has been tested by voice only once
