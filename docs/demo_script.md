# Demo script (5 minutes max)

Rule from the instructor: two slides at most, then spend the rest of the time on the live product. Both partners speak. Rehearse once with a timer.

## Slides (about 30 seconds in total)

**Slide 1: title**
- Project name, both names
- One-liner: "A cruise-line guide you can trust: every answer quotes the official source, and when the source is silent, it says so."

**Slide 2: decisions** (short lines, not necessarily a table)
- Source: Lantern Bay guest guide, a fictional cruise guide we wrote (25,634 characters, about 6,400 tokens, 21 sections)
- Task: answer a passenger's question
- Audience: first-time cruise passengers, plain language
- Output: answer card (answer, evidence quotes, "not covered" note), saved as `.md` and `.json`
- Context: keyword retrieval of the top 5 sections, about a quarter of the guide per question (the guide is just over our 24,000-character direct-injection limit)
- Model: `gpt-4o-mini`, 3 to 6 seconds and about 0.03 cents per question
- Limitation: keyword search misses words the guide never uses ("keycard" vs "Lantern Card"). Next: embeddings

## Live demo (about 4 minutes)

| Time | Who | What to show | What to say |
|---|---|---|---|
| 0:00 to 0:30 | A | The two slides | Source, task, audience, output, context method |
| 0:30 to 1:15 | B | `python app.py --question "..." --show-prompt` | The question, the selected sections (ids and scores), the prompt: role, task, audience, format |
| 1:15 to 2:00 | B | The saved file in `output/` | The answer with its quotes next to the source text. Python checked that each quote appears word for word in the cited section |
| 2:00 to 3:00 | A | Trap question, first in ChatGPT, then in the app | ChatGPT answers confidently from general knowledge. The app returns "not covered" and explains why |
| 3:00 to 3:30 | B | One `--demo-error` run (for example `missing`), mention the other three | One clear message per failure case: missing file, no usable text, LLM failure, format mismatch |
| 3:30 to 4:15 | A | Gradio UI (`python app.py --ui`), if ready | The same flow for a non-technical user |
| 4:15 to 5:00 | B | README | Direct injection vs retrieval with the measured numbers, one limitation, one next improvement |

## Questions to prepare
These are Alex's three demo questions. Run each once before the demo and note the real result.
- **Ordinary question 1 (interpretation):** "I've checked my suitcase at the terminal. Will it be in my cabin at 1pm?" Expected: no, bags are delivered between 3:00 and 6:30 p.m. Evidence from section 7. Checked with the real API: correct.
- **Ordinary question 2 (facts):** "I'm hungry! Where can I get something to eat and when do those places open?" Expected: the Beanline Coffee Bar from 10:00 a.m., the Harbor Market and the Pool Grill from 11:30 a.m. Evidence from section 12. Checked with the real API: correct, with four quotes from section 12 (the answer takes about 6 seconds because it lists several venues).
- **Trap question (hallucination):** "What time does the Pool Grill close on boarding day?" Expected: not covered, because the guide gives only the opening time. Checked with the real API: correct. TODO: note what ChatGPT answers without the guide.

## What to have open
- Terminal in the project folder, with the environment active
- The repo, `README.md`, `requirements.txt`
- Two or three saved example outputs in `output/`

## Before presenting
- [ ] Clean run from a fresh terminal works
- [ ] One real run done with the API (not only `--mock`)
- [ ] A real generated file is kept in `output/` as an example
- [ ] The trap question tried in ChatGPT beforehand, with the result noted
- [ ] No `.env` or key in the repository (`git status`, search for `sk-`)
- [ ] README TODOs are all filled in
- [ ] Gradio UI tested, or left out of the demo
