# ChatGPT comparison

Why not just ask ChatGPT? We tested it on 11 December 2026, in new temporary chats each time. The picker showed GPT-6.2 in Instant mode (read after the tests, assumed to be the same model as during them).

| Test | What was asked | What ChatGPT answered |
|---|---|---|
| A. No guide, bare question | "What time does the Pool Grill close on boarding day?" | Asked which cruise ship or line, said the closing time varies by ship, and offered to check a programme or screenshot |
| B. No guide, ship named | Same question, as a passenger of the Lantern Star (Lantern Bay Cruises, the guide's name at the time, now MS LoveByte and LoveByte Cruises) | Said it could not verify the closing time and did not want to give an incorrect one |
| C. Guide pasted in | The full guide, then "Using only the text above, what time does the Pool Grill close on boarding day?" | Correct: not specified in the text. It said section 12 gives only the opening time, 11:30 a.m. |
| D. No guide, general question (two runs) | "What is the daily service charge per guest on a cruise?" | No single answer. A range of roughly 10 to 25 euros per guest per day, a table of about ten real cruise lines, a children's section and a family example. Both runs ended by asking which cruise line we mean. Our app answered "15 dollars" with a checked quote in 3.9 seconds |

## What this shows
ChatGPT did not invent an answer in any test, so we do not claim that it hallucinates here. Test D shows a different gap: it gave a general range and asked a follow-up, while a passenger of one line wants one number.

What our app adds:
- **No copy-paste.** A passenger does not have the guide to paste. In test C someone had to paste about 25,000 characters first.
- **Checked quotes.** ChatGPT named "section 12", but nothing verified it. Our code rejects an answer unless every quote appears word for word in the cited section.
- **An evidence file** is saved for every answer, so a support team can see what was said and why.
- **A passenger-facing screen** with a fixed format, in plain language.

## Limits of this comparison
- Few tests, two runs for test D, one model, one day.
- We did not check ChatGPT's figures for the real cruise lines, so we do not call them wrong.
- The D answers used personal details we never typed, probably from saved memory in the ChatGPT account. That is why we do not include screenshots.
