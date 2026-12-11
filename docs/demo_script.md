# Demo script (5 minutes max)

Rule from the instructor: two slides at most, then spend the rest of the time on the live product. Both partners speak. Rehearse once with a timer.

## Slides (about 30 seconds in total)

**Slide 1: title**
- Project name, both names
- One-liner: "A cruise-line guide you can trust: every answer quotes the official source, and when the source is silent, it says so."

**Slide 2: decisions** (short lines, not necessarily a table)
- Source: TODO (one real PDF or markdown file, loaded locally)
- Task: answer a passenger's question
- Audience: first-time cruise passengers, plain language
- Output: answer card (answer, evidence quotes, "not covered" note), saved as `.md` and `.json`
- Context: direct injection if the source is small, keyword retrieval of the top sections if it is large (TODO: add measured numbers)
- Model: TODO (default `gpt-4o-mini`), plus limitation in one line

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

## Questions to prepare (fill in once the source is chosen)
- Ordinary question 1: TODO (answer is in the source)
- Ordinary question 2: TODO
- Trap question: TODO (sounds plausible, but the source does not say; ChatGPT will guess)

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
