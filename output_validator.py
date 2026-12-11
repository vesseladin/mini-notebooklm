"""Check that the LLM reply has the requested format and that every quote is really in the source."""
import json
import re


class OutputFormatError(Exception):
    """The LLM output does not match the requested format."""


def normalize(text: str) -> str:
    """Collapse whitespace and fold curly quotes. Does not change case or words."""
    text = text.replace("‘", "'").replace("’", "'").replace("“", '"').replace("”", '"')
    return " ".join(text.split())


def parse_and_validate(raw: str, selected_sections: list) -> dict:
    cleaned = re.sub(r"^```(?:json)?\s*|\s*```$", "", raw.strip())
    try:
        data = json.loads(cleaned)
    except json.JSONDecodeError as exc:
        raise OutputFormatError(f"Output is not valid JSON ({exc.msg}).") from exc
    if not isinstance(data, dict):
        raise OutputFormatError("Output must be a JSON object.")

    problems = []
    for key, typ in [("answerable", bool), ("answer", str), ("citations", list), ("not_covered", str)]:
        if key not in data:
            problems.append(f"missing key '{key}'")
        elif not isinstance(data[key], typ):
            problems.append(f"'{key}' must be {typ.__name__}")
    if problems:
        raise OutputFormatError("Output does not match the format: " + "; ".join(problems) + ".")

    by_id = {s.id: normalize(s.text) for s in selected_sections}
    if data["answerable"]:
        if not data["answer"].strip():
            problems.append("answerable is true but the answer is empty")
        if not data["citations"]:
            problems.append("answerable is true but there are no citations")
    for i, cit in enumerate(data["citations"], start=1):
        sid = cit.get("section_id") if isinstance(cit, dict) else None
        quote = cit.get("quote") if isinstance(cit, dict) else None
        if sid not in by_id:
            problems.append(f"citation {i} points to a section that was not provided ({sid})")
        elif not quote or normalize(quote) not in by_id[sid]:
            problems.append(f"citation {i} quote was not found verbatim in {sid}")
    if problems:
        raise OutputFormatError("Output failed validation: " + "; ".join(problems) + ".")
    return data
