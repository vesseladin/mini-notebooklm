# Mini NotebookLM: one-source question answering

> Status: skeleton. Items marked TODO are decisions to make with your partner.

## Purpose and audience
Answer questions from one official document, with citations, so newcomers do not have to guess.
Audience: first-time cruise passengers.

## Required decisions
| Decision | Answer |
|---|---|
| Source | TODO (name, link, license, size). One real PDF or markdown file, loaded locally. Candidates are listed in `docs/sources_shortlist.md` |
| Question or content task | Answer a passenger's question using only the source |
| Audience | First-time cruise passengers: no prior knowledge, plain language, no legal vocabulary |
| Content artifact | Answer card: a plain-language answer, the supporting quotes with section ids, and a "not covered" note when the source is silent |
| Output format | JSON validated in Python (`answerable`, `answer`, `citations`, `not_covered`), saved as markdown + JSON in `output/` |
| LLM provider and model | OpenAI, `gpt-4o-mini` by default (`OPENAI_MODEL` to change). TODO: note which second model was compared, if any |
| Context method | Automatic: direct injection if the cleaned source is at most 24,000 characters (about 6k tokens), otherwise keyword retrieval of the top-ranked sections |
| Why this context method fits one source | TODO: three sentences using the measured source size in tokens, how many test questions need several sections, and cost and time per query |
| One known limitation | Keyword retrieval can miss a paraphrased question and wrongly report "not covered". Next: embeddings or a hybrid search |

## Source description
TODO: what it is, where it comes from, number of characters and tokens (run the app and copy the `inspect_source` line), structure.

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

Required packages: `openai`. Optional: `gradio` (UI), `pypdf` (text PDFs).

## Run
```
python app.py --question "How many vacation days do I get?"
python app.py --source data/your_source.md --question "..." --show-prompt
python app.py --ui            # optional Gradio interface
```
Offline check without an API call: add `--mock`.

## Output
Saved to `output/answer_<timestamp>.md` (readable) and `.json` (structured). Each file lists the source name, the question, the context method, the answer, the evidence quotes and the sections sent to the LLM.

## Error handling (each shows a clear message)
| Case | Try it |
|---|---|
| Source file missing | `python app.py --demo-error missing` |
| Source has no usable text | `python app.py --demo-error empty` |
| LLM call fails | `python app.py --demo-error llm` |
| Output does not match the format | `python app.py --demo-error format` |

Run the offline tests: `python -m unittest discover -s tests`

## Limitation and next improvement
TODO. Ideas to pick from:
- Keyword retrieval can miss a paraphrased question and wrongly report "not covered". Next: embeddings or a hybrid search.
- Section splitting depends on markdown headings. Next: smarter chunking for sources without headings.
- Quote checking proves the quote exists, not that it supports the claim.

## Project layout
`app.py` entry point and CLI, `source_loader.py` load/clean/split, `retriever.py` context selection, `prompt_builder.py` prompt template, `llm_client.py` OpenAI call and mocks, `output_validator.py` format and quote checks, `output_writer.py` saving, `data/` source, `output/` results, `eval/` test questions, `docs/` demo and planning notes.
