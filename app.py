"""Mini NotebookLM: ask a question about one source and get a cited, source-grounded answer.

Purpose: help newcomers get answers from official documents without guessing.
Run:  python app.py --question "What time does the Pool Grill close on boarding day?"
"""
import argparse
import sys
from pathlib import Path

import llm_client
from llm_client import LLMCallError
from output_validator import OutputFormatError, parse_and_validate
from output_writer import write_output
from prompt_builder import DEFAULT_ARTIFACT, DEFAULT_AUDIENCE, build_messages
from retriever import select_context
from source_loader import SourceEmptyError, SourceError, SourceMissingError, inspect_source, load_source, split_sections

TITLE = "Mini NotebookLM - one-source question answering"
DEFAULT_SOURCE = "data/lovebyte_guest_guide.md"

DEMO_ERRORS = {
    "missing": {"source": "data/does_not_exist.md"},
    "empty": {"source": "data/bad_samples/empty.txt"},
    "llm": {"llm": llm_client.call_mock_failure},
    "format": {"llm": llm_client.call_mock_bad_format},
}


def run_pipeline(source_path, question, mode="auto", k=5, audience=DEFAULT_AUDIENCE,
                 artifact=DEFAULT_ARTIFACT, llm=None, show_prompt=False, log=print, retries=1):
    """Load -> inspect -> select context -> prompt -> LLM -> validate -> save. Raises typed errors."""
    text = load_source(source_path)
    log(f"Source: {Path(source_path).name}  {inspect_source(text)}")
    sections = split_sections(text)
    selection = select_context(question, sections, text, mode=mode, k=k)
    log(f"Context method: {selection.method}. {selection.reason}")
    for s in selection.sections:
        log(f"  - {s.id} {s.title} (score {selection.scores.get(s.id)})")

    if not selection.sections:
        result = {
            "answerable": False,
            "answer": "",
            "citations": [],
            "not_covered": "No section of the source matched the question, so the LLM was not called.",
        }
    else:
        messages = build_messages(question, selection.sections, audience, artifact)
        if show_prompt:
            log("\n--- PROMPT ---")
            for m in messages:
                log(f"[{m['role']}]\n{m['content']}\n")
            log("--- END PROMPT ---\n")
        ask = llm or llm_client.call_llm
        raw = ask(messages)
        try:
            result = parse_and_validate(raw, selection.sections)
        except OutputFormatError as exc:
            if retries <= 0:
                raise
            # One more try: tell the model what was wrong. A second failure is raised as before.
            log(f"Reply rejected ({exc}) Asking the model once more.")
            messages = messages + [
                {"role": "assistant", "content": raw},
                {"role": "user", "content": (
                    f"Your reply was rejected: {exc} Fix the quotes: each quote must be one or two consecutive sentences, or ONE list item, "
                    "copied exactly, word for word, from a single section, with no word added, dropped or changed. "
                    "Never join sentences from different places or different sections into one quote; "
                    "use several short quotes instead. Keep the answer to facts those quotes state. "
                    "Reply again in the same JSON format.")},
            ]
            raw = ask(messages)
            result = parse_and_validate(raw, selection.sections)

    path = write_output(question, Path(source_path).name, selection, result)
    return result, selection, path


def friendly_error(exc: Exception) -> str:
    if isinstance(exc, SourceMissingError):
        return f"[source missing] {exc}"
    if isinstance(exc, SourceEmptyError):
        return f"[no usable text] {exc}"
    if isinstance(exc, SourceError):
        return f"[source problem] {exc}"
    if isinstance(exc, LLMCallError):
        return f"[LLM call failed] {exc}"
    if isinstance(exc, OutputFormatError):
        return f"[output format mismatch] {exc} No file was saved; try again or adjust the prompt."
    return f"[unexpected error] {type(exc).__name__}: {exc}"


def launch_ui(args):
    import gradio as gr  # optional dependency

    def ask(question):
        try:
            result, selection, path = run_pipeline(args.source, question, args.mode, args.k, llm=_pick_llm(args), log=lambda *_: None)
        except Exception as exc:  # show friendly message in the UI
            return friendly_error(exc), ""
        text = result["answer"] if result["answerable"] else "The source does not contain enough information. " + result["not_covered"]
        evidence = "\n".join(f"{c['section_id']}: \"{c['quote']}\"" for c in result["citations"])
        return text, evidence

    gr.Interface(ask, gr.Textbox(label="Question"), [gr.Textbox(label="Answer"), gr.Textbox(label="Evidence")], title=TITLE).launch()


def _pick_llm(args):
    if args.demo_error and "llm" in DEMO_ERRORS[args.demo_error]:
        return DEMO_ERRORS[args.demo_error]["llm"]
    return llm_client.call_mock if args.mock else None


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    parser = argparse.ArgumentParser(description=TITLE)
    parser.add_argument("--source", default=DEFAULT_SOURCE)
    parser.add_argument("--question")
    parser.add_argument("--mode", choices=["auto", "direct", "retrieval"], default="auto")
    parser.add_argument("--k", type=int, default=5, help="sections to keep in retrieval mode")
    parser.add_argument("--show-prompt", action="store_true")
    parser.add_argument("--mock", action="store_true", help="use the offline mock LLM (no API call)")
    parser.add_argument("--demo-error", choices=list(DEMO_ERRORS), help="trigger one failure case on purpose")
    parser.add_argument("--ui", action="store_true", help="launch the Gradio interface")
    args = parser.parse_args()

    if args.demo_error and "source" in DEMO_ERRORS[args.demo_error]:
        args.source = DEMO_ERRORS[args.demo_error]["source"]

    print(f"=== {TITLE} ===")
    if args.ui:
        launch_ui(args)
        return 0

    question = args.question or input("Question: ").strip()
    if not question:
        print("[no question] Please provide a question with --question or type one when asked.")
        return 2
    try:
        result, selection, path = run_pipeline(
            args.source, question, args.mode, args.k, llm=_pick_llm(args), show_prompt=args.show_prompt
        )
    except Exception as exc:
        print(friendly_error(exc))
        return 1

    print("\nANSWER:")
    print(result["answer"] if result["answerable"] else "The source does not contain enough information. " + result["not_covered"])
    for c in result["citations"]:
        print(f'  evidence {c["section_id"]}: "{c["quote"]}"')
    print(f"\nSaved: {path}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
