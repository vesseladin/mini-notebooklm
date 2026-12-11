"""Run every question in a cases CSV through the full pipeline and write one results table.

Uses the same CSV as check_retrieval.py (columns id,question,expected,note, and an optional
column "answerable" with yes or no for questions the guide cannot answer even though the
section that should be retrieved is known, like the Pool Grill closing time). Needs the real API
unless --mock is given. Each run also saves its normal answer file in output/.

Run from the project root:
    python eval/run_batch.py                  # real API, all cases
    python eval/run_batch.py --mock           # offline, to test the script itself
    python eval/run_batch.py --only food-boarding,smoking

The automatic "check" column is only a hint. Read the answers yourself before you trust them:
  ok      answerable and cites an expected section, or NONE expected and the app said not covered
  CHECK   answerable but cites none of the expected sections
  WRONG   the app answered a question that should not be answerable, or refused one that should be
  ERROR   the pipeline raised an error (message shown)
"""
import argparse
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "eval"))

import llm_client  # noqa: E402
from app import friendly_error, run_pipeline  # noqa: E402
from check_retrieval import load_cases, section_matches  # noqa: E402
from source_loader import load_source, split_sections  # noqa: E402

DEFAULT_SOURCE = ROOT / "data" / "lantern_bay_guest_guide.md"
DEFAULT_CASES = ROOT / "eval" / "retrieval_cases.csv"
DEFAULT_OUT = ROOT / "eval" / "batch_results.md"


def judge(case, result, sections) -> str:
    cited = [s for c in result["citations"] for s in sections if s.id == c["section_id"]]
    should_answer = case["answerable"] != "no" if case["answerable"] else bool(case["expected"])
    if not should_answer:  # the guide has no answer (trap question or NONE)
        return "WRONG" if result["answerable"] else "ok"
    if not result["answerable"]:
        return "WRONG"
    if not case["expected"]:
        return "CHECK"
    hit = any(section_matches(s, tok) for s in cited for tok in case["expected"])
    return "ok" if hit else "CHECK"


def cell(text: str, limit=220) -> str:
    text = " ".join((text or "").split()).replace("|", "/")
    return text if len(text) <= limit else text[: limit - 3] + "..."


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--source", default=str(DEFAULT_SOURCE))
    ap.add_argument("--cases", default=str(DEFAULT_CASES))
    ap.add_argument("--out", default=str(DEFAULT_OUT), help="markdown file to write")
    ap.add_argument("--k", type=int, default=5)
    ap.add_argument("--mock", action="store_true", help="use the offline mock model")
    ap.add_argument("--only", default="", help="comma-separated case ids to run")
    args = ap.parse_args(argv)

    cases = load_cases(args.cases)
    if args.only:
        wanted = {x.strip() for x in args.only.split(",")}
        cases = [c for c in cases if c["id"] in wanted]
    if not cases:
        print("No cases to run.")
        return 1
    sections = split_sections(load_source(args.source))
    llm = llm_client.call_mock if args.mock else None

    rows, times = [], []
    for case in cases:
        start = time.perf_counter()
        try:
            result, selection, path = run_pipeline(args.source, case["question"], k=args.k, llm=llm, log=lambda *_: None)
            seconds = time.perf_counter() - start
            status = judge(case, result, sections)
            answer = result["answer"] if result["answerable"] else "NOT COVERED: " + result["not_covered"]
            cites = ", ".join(sorted({c["section_id"] for c in result["citations"]})) or "-"
            top = ", ".join(s.id for s in selection.sections)
        except Exception as exc:  # keep going so one failure does not hide the others
            seconds = time.perf_counter() - start
            status, answer, cites, top = "ERROR", friendly_error(exc), "-", "-"
        times.append(seconds)
        rows.append((case, status, answer, cites, top, seconds))
        print(f"{status:<6} {seconds:5.1f}s  {case['id']}")

    counts = {s: sum(1 for r in rows if r[1] == s) for s in ("ok", "CHECK", "WRONG", "ERROR")}
    lines = [
        "# Batch results",
        "",
        f"Model: {'mock (offline)' if args.mock else llm_client.__dict__.get('DEFAULT_MODEL', 'see OPENAI_MODEL, default gpt-4o-mini')}. "
        f"Questions: {len(rows)}. ok {counts['ok']}, CHECK {counts['CHECK']}, WRONG {counts['WRONG']}, ERROR {counts['ERROR']}. "
        f"Time per question: {min(times):.1f} to {max(times):.1f} s (mean {sum(times) / len(times):.1f} s).",
        "",
        "The check column is automatic and only a hint. A person has to read each answer.",
        "",
        "| id | question | check | answer | cited | retrieved | seconds |",
        "|---|---|---|---|---|---|---|",
    ]
    for case, status, answer, cites, top, seconds in rows:
        lines.append(f"| {case['id']} | {cell(case['question'], 120)} | {status} | {cell(answer)} | {cites} | {top} | {seconds:.1f} |")
    Path(args.out).write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(f"\nok {counts['ok']}, CHECK {counts['CHECK']}, WRONG {counts['WRONG']}, ERROR {counts['ERROR']}. Written to {args.out}")
    return 0 if counts["WRONG"] == 0 and counts["ERROR"] == 0 else 1


if __name__ == "__main__":
    sys.exit(main())
