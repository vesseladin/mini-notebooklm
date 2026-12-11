"""Check which sections retrieval finds for a list of test questions. Offline: no API call.

Run from the project folder:
    python eval/check_retrieval.py
    python eval/check_retrieval.py --cases eval/retrieval_cases.csv --k 5 --strict

Cases file (CSV, lines starting with # are ignored), columns: id,question,expected,note
  expected  sections that must be retrieved, separated by |
            a token is a section id (S08) or the heading number (7 matches "7. Title")
            NONE means the guide has no answer, so there is nothing to find (shown for information)
  note      free text. Start it with "KNOWN MISS" for a documented weakness: it is shown
            but does not make --strict fail.
"""
import argparse
import csv
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from retriever import rank_sections  # noqa: E402
from source_loader import SourceError, load_source, split_sections  # noqa: E402

DEFAULT_SOURCE = ROOT / "data" / "lantern_bay_guest_guide.md"
DEFAULT_CASES = ROOT / "eval" / "retrieval_cases.csv"
DEFAULT_K = 5  # same as the app's default


def load_cases(path) -> list:
    lines = [ln for ln in Path(path).read_text(encoding="utf-8").splitlines()
             if ln.strip() and not ln.lstrip().startswith("#")]
    cases = []
    for row in csv.DictReader(lines):
        expected = [t.strip() for t in (row.get("expected") or "").split("|") if t.strip()]
        cases.append({
            "id": (row.get("id") or "").strip(),
            "question": (row.get("question") or "").strip(),
            "expected": [] if expected == ["NONE"] else expected,
            "note": (row.get("note") or "").strip(),
            # optional column, used by run_batch.py: yes / no. Default: yes unless expected is NONE.
            "answerable": (row.get("answerable") or "").strip().lower(),
        })
    return cases


def section_matches(section, token: str) -> bool:
    """A token is a section id (S08) or a heading number (7 matches the title '7. ...')."""
    return token == section.id or re.match(rf"^{re.escape(token)}\.", section.title) is not None


def evaluate(cases, sections, k=DEFAULT_K) -> list:
    """Return one result per case: status, the rank of each expected section, the top-k ids."""
    results = []
    for case in cases:
        ranked = [(s, sc) for s, sc in rank_sections(case["question"], sections)]
        retrieved = [s for s, sc in ranked[:k] if sc > 0]
        found = {}
        for token in case["expected"]:
            rank = next((i + 1 for i, (s, sc) in enumerate(ranked) if sc > 0 and section_matches(s, token)), None)
            found[token] = rank
        hits = [t for t, r in found.items() if r is not None and r <= k]
        if not case["expected"]:
            status = "INFO"
        elif len(hits) == len(case["expected"]):
            status = "PASS"
        elif hits:
            status = "PART"
        else:
            status = "MISS"
        results.append({
            "case": case,
            "status": status,
            "ranks": found,
            "top": [s.id for s in retrieved],
            "known": case["note"].upper().startswith("KNOWN MISS"),
        })
    return results


def print_report(results, k) -> None:
    print(f"Retrieval check, top {k} sections per question\n")
    for r in results:
        case = r["case"]
        flag = r["status"] + (" (known)" if r["known"] and r["status"] != "PASS" else "")
        if case["expected"]:
            ranks = ", ".join(f"{t}: " + (f"rank {n}" if n else "not retrieved") for t, n in r["ranks"].items())
        else:
            ranks = "no answer in the guide"
        print(f"[{flag:<12}] {case['id']:<14} {case['question']}")
        print(f"               expected -> {ranks}")
        print(f"               kept     -> {', '.join(r['top']) or 'nothing'}")
        if case["note"]:
            print(f"               note     -> {case['note']}")
    scored = [r for r in results if r["case"]["expected"]]
    passed = sum(r["status"] == "PASS" for r in scored)
    any_hit = sum(r["status"] in ("PASS", "PART") for r in scored)
    print(f"\nAll expected sections found: {passed} of {len(scored)}")
    print(f"At least one expected section found: {any_hit} of {len(scored)}")


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description="Check retrieval against expected sections (offline).")
    parser.add_argument("--source", default=str(DEFAULT_SOURCE))
    parser.add_argument("--cases", default=str(DEFAULT_CASES))
    parser.add_argument("--k", type=int, default=DEFAULT_K)
    parser.add_argument("--strict", action="store_true", help="exit 1 if a case fails (known misses are ignored)")
    args = parser.parse_args(argv)
    try:
        sections = split_sections(load_source(args.source))
        cases = load_cases(args.cases)
    except (SourceError, OSError) as exc:
        print(f"[cannot run] {exc}")
        return 2
    results = evaluate(cases, sections, args.k)
    print_report(results, args.k)
    failed = [r for r in results if r["status"] in ("PART", "MISS") and not r["known"]]
    return 1 if (args.strict and failed) else 0


if __name__ == "__main__":
    sys.exit(main())
