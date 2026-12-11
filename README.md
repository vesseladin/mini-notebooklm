# Mini NotebookLM: one-source question answering

> Status: working prototype. Retrieval, validation, saving and the four error cases are tested offline, and real API runs on the demo questions and a few others gave correct, validated answers. No open items.

## Team
- **Vessela Dinslage:** backend, retrieval, validation, README and repository.
- **Alex Dragon:** prompt, Captain Pip interface, user experience and demo.

Built for an Ironhack mini AI creator project. The work split is in [docs/work_agreement.md](docs/work_agreement.md).

## Purpose and audience
Answer questions from one official document, with citations, so newcomers do not have to guess.
Audience: first-time cruise passengers.

## Required decisions
| Decision | Answer |
|---|---|
| Source | `data/lovebyte_guest_guide.md`: a fictional guest guide for "LoveByte Cruises", written by us in original wording, so there is no licensing issue. 25,783 characters, about 6,400 tokens, 21 numbered sections (see "Source description") |
| Question or content task | Answer a passenger's question using only the source |
| Audience | First-time cruise passengers: no prior knowledge, plain language, no legal vocabulary |
| Content artifact | Answer card: a plain-language answer, the supporting quotes with section ids, and a "not covered" note when the source is silent |
| Output format | JSON validated in Python (`answerable`, `answer`, `citations`, `not_covered`), saved as markdown + JSON in `output/` |
| LLM provider and model | OpenAI, `gpt-4o-mini` by default (`OPENAI_MODEL` to change). OpenAI's models page lists it as deprecated, so set `OPENAI_MODEL` to a current model if it stops working. Only this model was used; no second model was compared. |
| Context method | Automatic: direct injection if the cleaned source is at most 24,000 characters (about 6k tokens), otherwise keyword retrieval of the top-ranked sections |
| Why this context method fits one source | The guide is 25,783 characters (about 6,400 tokens), just over the 24,000-character limit, so the app uses retrieval. For the three demo questions the top 5 sections are about 6,100 to 6,400 characters, roughly a quarter of the source, so each question sends about a quarter of the tokens. Several questions need more than one section (for example luggage delivery uses sections 7 and 11), and a correct section can sit right at the cutoff when the wording differs from the guide, which is why we keep the top 5 and not the top 1 or 4. Time, measured on real runs: 2.9 to 4.0 seconds per question when the answer is one fact, and 5.4 to 6.8 seconds for the food question, whose answer lists several venues. Loading, retrieval and prompt building take about 0.15 seconds of that; the rest is the model call. Cost, estimated (token counts were not measured): about 2,000 input tokens and under 100 output tokens at the listed gpt-4o-mini price of 0.15 dollars per million input tokens and 0.60 dollars per million output tokens, which is about 0.03 cents per question. Sending the whole guide would use about three times the input tokens. |
| One known limitation | Keyword retrieval can miss a paraphrased question and wrongly report "not covered". Next: embeddings or a hybrid search |

## Source description
**What it is:** a guest guide for first-time passengers of a made-up cruise line, LoveByte Cruises (ship: the MS LoveByte). We wrote it ourselves, in original wording. The facts (times, prices, rules) are invented, loosely based on common cruise practice. No text from a real cruise line is included, which avoids copyright and terms-of-use problems.

**Why fictional:** we first looked at real cruise-line pages, but their terms do not clearly allow reuse, and the pages were too small or did not cover our questions. Fictional data can be "garbage in, garbage out" if it is not checked, so every fact must be reviewed by both of us and matched to the test questions in `eval/test_questions.md`. Alex cross-checked the 101-row fact table (docs/fact_table.md) against the guide on 11 December 2026: the core passenger journeys are covered, and a few minor wording nuances remain that do not affect the demo questions.

**Size and structure** (from `inspect_source`):
- 25,783 characters, 4,668 words, about 6,400 tokens
- 22 sections after splitting: a title plus 21 numbered sections (S02 to S22), each about 1,000 to 1,400 characters, with markdown headings so citations name a real section
- Topics: documents, online check-in, terminal arrival, carry-on bag, checked luggage and delivery, banned items, drinks, boarding-day timeline, food and dining, allergies, onboard card and billing, Wi-Fi, safety drill, health and accessibility, ports, disembarkation, contacts

**Planted test cases:**
- The Pool Grill's opening time is given, but not its closing time (hallucination trap).
- Luggage delivery is stated as 3:00 to 6:30 p.m., after loading starts at 1:30 p.m., so "will my suitcase be in my cabin at 1 pm?" is answered with no.

**Known retrieval weakness:** wording that the guide never uses can be missed. For example, "keycard" does not match "LoveByte Card", and the keyword search ranks that section 17th.

## Setup
1. Install Python 3.10 or newer. On this machine Anaconda is installed, so use an Anaconda Prompt.
2. Create an environment and install the packages:
   ```
   conda create -n notebooklm python=3.11 -y
   conda activate notebooklm
   pip install -r requirements.txt
   ```
3. Set the environment variable `OPENAI_API_KEY` in your operating system (not in the repository). Restart the terminal afterwards.
   Optional: `OPENAI_MODEL`.

Packages in `requirements.txt`: `openai` and `gradio` (for the UI). Optional: `pypdf` (text PDFs).

## Run
```
python app.py --source data/lovebyte_guest_guide.md --question "What time does the Pool Grill close on boarding day?"
python app.py --source data/lovebyte_guest_guide.md --question "..." --show-prompt
python app.py --ui            # Gradio interface with Captain Pip (live model)
python app.py --ui --mock     # same interface, offline, prepared examples only
```
Offline check without an API call: add `--mock`.

## The user interface (Captain Pip)
`python app.py --ui` opens a local page (the address is printed in the terminal, usually http://127.0.0.1:7860). The passenger meets **Captain Pip**, the concierge of the fictional MS LoveByte, types a question, and gets the answer card: a short answer, the supporting quotes with their section ids, a "View source context" panel with the sections that were sent to the model, and the path of the saved file in `output/`. Under the question box are popular-question buttons.

- **Live mode** (`--ui`): every question goes through the same pipeline as the command line, including validation and the one retry. The button **Live demo** asks three prepared questions in a row (up to 6 API calls, because each question may be retried once). A question the guide cannot answer, for example "Is there a singles welcome reception?", gets a "not covered" card instead of an invented answer.
- **Offline mode** (`--ui --mock`): no API call and no key needed. The buttons show prepared examples, and **Play demo** runs them in a row. The page says "Offline demo", so nobody mistakes it for a live answer.
- **Stop demo** ends a running demo. Voice (the browser's own speech) and an original jingle are generated in the browser; there are **Mute** and volume controls, and nothing is loaded from the internet. If a browser blocks sound until the first click, click anywhere on the page once.
- The interface only displays what the pipeline returns. The code is in `ui.py`; the pictures and styles are in `assets/`.

Check which sections retrieval finds for a list of questions (offline, no API call). Add questions to `eval/retrieval_cases.csv`:
```
python eval/check_retrieval.py
```

Run the same questions through the whole pipeline with the real model and write one table (answer, cited sections, time) to `eval/batch_results.md`. This calls the API, about 1 to 5 seconds per question. Use `--mock` to try it offline:
```
python eval/run_batch.py
```
The check column is only a hint, so read the answers yourself. A case can set `answerable` to `no` in the CSV when the guide cannot answer it.

## Output
Saved to `output/answer_<timestamp>.md` (readable) and `.json` (structured). Each file lists the source name, the question, the context method, the answer, the evidence quotes and the sections sent to the LLM. The `output/` folder is not in the repository, so one real answer is kept as an example: [docs/example_answer.md](docs/example_answer.md) and [docs/example_answer.json](docs/example_answer.json).

Test questions with the expected sections and the real-run results (43 of 46 passed, the 3 misses explained) are in [eval/test_questions.md](eval/test_questions.md).

## Error handling (each shows a clear message)
| Case | Try it |
|---|---|
| Source file missing | `python app.py --demo-error missing` |
| Source has no usable text | `python app.py --demo-error empty` |
| LLM call fails | `python app.py --demo-error llm` |
| Output does not match the format | `python app.py --demo-error format` |

Run the offline tests: `python -m unittest discover -s tests`

## Limitation and next improvement
**Main limitation: keyword retrieval depends on the guide's own words.** What we saw with `eval/check_retrieval.py`:
- "How do I get a refund for a lost keycard?" does not find the LoveByte Card section, because the guide never says "keycard". The section ranks 17th.
- A correct section can sit right at the cutoff. The luggage delivery section ranks 4th for the suitcase question, which is why we keep the top 5.
- A question the guide cannot answer ("Can I smoke on the balcony?") still pulls in an unrelated section, because retrieval cannot tell that nothing is relevant. The model then has to say "not covered" on its own. In the real runs for the Pool Grill trap and the smoking question it did, but this rests on the prompt and the model, not on the retrieval step.

We reduced the problem with plural handling, a small synonym list (luggage, suitcase and bag; food, eat and hungry; and similar) and a top 5 cutoff. The synonym list only covers words we thought of.

**Next improvement:** embedding-based retrieval, or a hybrid of embeddings and keywords, so that "keycard" finds "LoveByte Card" without a hand-made list.

**Smaller limitations:**
- Quote checking proves the quote exists in the cited section, not that it supports the claim. The check ignores bold marks and punctuation at the edges of a quote, and treats single and double quote marks as the same, accepts a quote that joins parts with an ellipsis only if every part is in the section, in order, and corrects a wrong section id when the quote is word for word in exactly one of the sections sent. We added this after the model's correct quotes for the food question were rejected for formatting. If a reply still fails the check, the app tells the model what was wrong and asks once more before it reports an error. In our 46 test questions, every answer passed the check after at most one retry.
- Section splitting depends on headings. A source without headings would need smarter chunking.
- The cost figure is an estimate, because token counts were not measured.

## Project layout
`app.py` entry point and CLI, `ui.py` and `assets/` Captain Pip interface, `source_loader.py` load/clean/split, `retriever.py` context selection, `prompt_builder.py` prompt template, `llm_client.py` OpenAI call and mocks, `output_validator.py` format and quote checks, `output_writer.py` saving, `data/` source, `output/` results, `eval/` test questions, `docs/` demo and planning notes.
