# Work agreement (agree in the first 15 minutes)

Partners: Sella (backend and retrieval)  and  Alex (prompt, UI and demo)

Working style (picked): [ ] taking turns sharing the screen   [x] split tasks, meet every hour and combine

Topic: cruise onboarding assistant for first-time passengers. Source: a fictional LoveByte Cruises guest guide that we wrote (see README).

## Split (agreed)
| Area | Owner | Files |
|---|---|---|
| Source cleaning, sections, retrieval, retrieval tests, error handling for source problems | Sella | `source_loader.py`, `retriever.py`, `data/` |
| Prompt, answer format, UI, demo, test questions | Alex | `prompt_builder.py`, `app.py --ui`, `eval/` |
| LLM call, output validation, README decisions table | shared (Sella starts the code, Alex reviews the wording) | `llm_client.py`, `output_validator.py`, `README.md` |

## Interface between the two halves (so nobody blocks the other)
- Sella delivers `select_context(question, sections, text)` returning `selection.sections` (id, title, text) and the reason string. Alex builds the prompt from those sections only.
- The LLM reply is the JSON object described in `prompt_builder.py` (`answerable`, `answer`, `citations`, `not_covered`). Do not change the keys without telling the other person.
- Alex can work with `python app.py --mock` until the real source is in place.

## Rules
- One repo, one branch each, merge at every hourly sync. Small commits.
- Nobody commits `.env` or keys. The key lives in each person's OS environment.
- Decisions go in the README table as soon as they are made.
- Stuck for 10 minutes: write down the symptom and two guesses, then ask.

## Timeline for the day
| Time | Goal |
|---|---|
| Hour 1 | Pick the source, fill the decisions table, run the skeleton on the real source |
| Hour 2 | Prompt and retrieval working, test questions written |
| Hour 3 | Error cases checked, output committed, README done |
| Hour 4 | Demo rehearsal, fixes, submit the repository link |
