# Demo script (5 minutes max)

Rule for our slot: one slide only, then the live product. Both partners speak. Rehearse twice with a timer.

## The one slide (about 30 seconds)
Keep it to a title and six short lines. Everything else goes in the live demo and the README.

**Title:** Pip, a cruise concierge for first-time passengers. Both names.
**One-liner:** "Every answer quotes the official guide, and when the guide is silent, it says so."

- Source: Lantern Bay guest guide, a fictional guide we wrote (25,634 characters, 21 sections)
- Task and audience: answer a first-time passenger's question in plain language
- Output: answer card (answer, evidence quotes, "not covered" note), saved as `.md` and `.json`
- Context: keyword retrieval of the top 5 sections, not the whole guide (it is just over our 24,000-character limit for direct injection)
- Model: `gpt-4o-mini`, 3 to 6 seconds and about 0.03 cents per question
- Limitation: keyword search misses words the guide never uses ("keycard" vs "Lantern Card"). Next: embeddings

If asked about a detail that is not on the slide, answer from the README decisions table.

## Live demo (about 4 minutes)

| Time | Who | What to show | What to say |
|---|---|---|---|
| 0:00 to 0:30 | A | The one slide | Source, task, audience, output, context method |
| 0:30 to 1:15 | B | `python app.py --question "..." --show-prompt` | The question, the selected sections (ids and scores), the prompt: role, task, audience, format |
| 1:15 to 2:00 | B | The saved file in `output/` | The answer with its quotes next to the source text. Python checked that each quote appears word for word in the cited section |
| 2:00 to 3:00 | A | Trap question in the app, with the ChatGPT results from the table below on hand | The app returns "not covered" and shows what it read. Be honest about ChatGPT: it also declined when it had no guide, and it got this right when the guide was pasted in. What the app adds: no copy-paste, quotes that Python checks word for word, a saved evidence file, and a simple screen for a passenger |
| 3:00 to 3:30 | B | One `--demo-error` run (for example `missing`), mention the other three | One clear message per failure case: missing file, no usable text, LLM failure, format mismatch |
| 3:30 to 4:15 | A | Gradio UI (`python app.py --ui`), if ready | The same flow for a non-technical user |
| 4:15 to 5:00 | B | README | Direct injection vs retrieval with the measured numbers, one limitation, one next improvement |

## Questions to prepare
These are Alex's three demo questions. Run each once before the demo and note the real result.
- **Ordinary question 1 (interpretation):** "I've checked my suitcase at the terminal. Will it be in my cabin at 1pm?" Expected: no, bags are delivered between 3:00 and 6:30 p.m. Evidence from section 7. Checked with the real API: correct.
- **Ordinary question 2 (facts):** "I'm hungry! Where can I get something to eat and when do those places open?" Expected: the Beanline Coffee Bar from 10:00 a.m., the Harbor Market and the Pool Grill from 11:30 a.m. Evidence from section 12. Checked with the real API: correct, with four quotes from section 12 (the answer takes about 6 seconds because it lists several venues).
- **Trap question (hallucination):** "What time does the Pool Grill close on boarding day?" Expected: not covered, because the guide gives only the opening time. Checked with the real API: correct. ChatGPT results are in the next section.

## ChatGPT comparison for the trap question (tested 11 December 2026)
Model shown in the ChatGPT picker: GPT-6.2, Instant mode (read after the tests, in a new temporary chat; assumed to be the same model as during the tests). New temporary chat each time.

| Test | What was asked | What ChatGPT answered |
|---|---|---|
| A. No guide, bare question | "What time does the Pool Grill close on boarding day?" | Asked which cruise ship or line, said the closing time varies by ship, and offered to check a programme or screenshot |
| B. No guide, ship named | Same question, as a passenger of the Lantern Star (Lantern Bay Cruises) | Said it could not verify the closing time and did not want to give an incorrect one |
| C. Guide pasted in | The full guide, then "Using only the text above, what time does the Pool Grill close on boarding day?" | Correct: not specified in the text. It said section 12 gives only the opening time, 11:30 a.m. |
| D. No guide, general question (two runs) | "What is the daily service charge per guest on a cruise?" | No single answer. Run 1: "typically between 10 and 25 euros per guest, per night", a table of about ten real cruise lines, a children's section, and a worked example for a family. Run 2: a similar range and table, then a total for a family of four. Both ended by asking which cruise line we mean. Our app answered "15 dollars" with a checked quote in 3.9 seconds |

**What this means for the demo.** ChatGPT did not invent a time in any of the three tests, so we should not claim it hallucinates here. Our real advantages are:
- **No copy-paste.** A passenger does not have the guide to paste, and in test C someone had to paste about 25,000 characters first.
- **Checked quotes.** ChatGPT named "section 12" but nothing verified it. Our app quotes the text, and Python rejects the answer unless the quote is really in the cited section.
- **An evidence file** is saved for every answer, so a support team can see what was said and why.
- **A passenger-facing screen** with a fixed format, in plain language.

**Test D shows a different kind of gap.** ChatGPT did not make up a Lantern Bay figure. It said the charge depends on the line, gave a range and a table of other companies, and asked which line we meant. That is honest, but a passenger of one line still has no answer. Our app gives the one figure that applies, with the sentence it came from. We have not checked ChatGPT's figures for the real lines, so the demo should not say they are wrong.

**Two things in the D answers to handle before the demo:**
- **It used personal details we never typed:** "your family", two adults and two children, and "since you're booking from Germany". These probably come from ChatGPT's saved memory or custom instructions, even in a temporary chat. Do not show these answers on screen as they are. Check ChatGPT Settings, Personalization, and either clear them for the demo or crop the screenshot.
- **The answers are long** (a table and a worked example), which is itself a point: a passenger wants one number.

## What to have open
- Terminal in the project folder, with the environment active
- The repo, `README.md`, `requirements.txt`
- Two or three saved example outputs in `output/`

## Before presenting
- [ ] Clean run from a fresh terminal works
- [ ] One real run done with the API (not only `--mock`)
- [ ] A real generated file is kept in `output/` as an example
- [x] The trap question tried in ChatGPT beforehand, with the result noted (see the comparison section)
- [ ] No `.env` or key in the repository (`git status`, search for `sk-`)
- [ ] README TODOs are all filled in
- [ ] Gradio UI tested, or left out of the demo
