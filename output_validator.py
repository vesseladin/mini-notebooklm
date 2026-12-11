"""Check that the LLM reply has the requested format and that every quote is really in the source."""
import json
import re


class OutputFormatError(Exception):
    """The LLM output does not match the requested format."""


def normalize(text: str) -> str:
    """Collapse whitespace, fold curly quotes and ignore markdown emphasis marks.

    The words themselves are never changed: a quote still has to appear word for word in
    the section. Bold markers (**text**) are dropped on both sides, because a model usually
    quotes the words and leaves out the formatting marks.
    """
    text = text.replace("‘", "'").replace("’", "'").replace("“", '"').replace("”", '"')
    # A model's JSON reply often turns "double quotes" inside a quote into 'single quotes'.
    # Quote marks are punctuation, so they count as the same mark; the words still must match.
    text = text.replace('"', "'")
    text = re.sub(r"\*\*|__|`", "", text)
    return " ".join(text.split())


MIN_FRAGMENT_CHARS = 8  # parts of a quote joined with "..." must be at least this long


def quote_in_section(quote: str, section_text: str) -> bool:
    """True if the quote appears word for word in the section (both already normalized or not).

    A quote may join passages with an ellipsis ("..." or "…"). Then every part must appear
    in the section, in the same order, and no part may be trivially short.
    """
    # Second try: a model often flattens a bullet list into one sentence and drops the "- " marks.
    return _match(quote, section_text) or _match(_drop_list_marks(quote), _drop_list_marks(section_text))


_LIST_MARK = re.compile(r"(?m)^[ \t]*(?:[-*•]|\d+[.)])[ \t]+")


def _drop_list_marks(text: str) -> str:
    """Remove bullet and number marks at the start of a line (words are not touched)."""
    return _LIST_MARK.sub("", text)


def _match(quote: str, section_text: str) -> bool:
    section = normalize(section_text)
    # Punctuation at the edges of a part is ignored: a quote may stop mid-sentence and end with a period.
    parts = [normalize(p).strip(" .,;:") for p in re.split(r"\.\.\.|…", quote)]
    parts = [p for p in parts if p]
    if not parts:
        return False
    if len(parts) > 1 and any(len(p) < MIN_FRAGMENT_CHARS for p in parts):
        return False
    position = 0
    for part in parts:
        found = section.find(part, position)
        if found < 0:
            return False
        position = found + len(part)
    return True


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

    by_id = {s.id: s.text for s in selected_sections}
    if data["answerable"]:
        if not data["answer"].strip():
            problems.append("answerable is true but the answer is empty")
        if not data["citations"]:
            problems.append("answerable is true but there are no citations")
    for i, cit in enumerate(data["citations"], start=1):
        sid = cit.get("section_id") if isinstance(cit, dict) else None
        quote = cit.get("quote") if isinstance(cit, dict) else None
        if quote and (sid not in by_id or not quote_in_section(quote, by_id[sid])):
            # The model sometimes labels a real quote with the wrong id (it reads the heading
            # number "12." as "S12"). If the quote is word for word in exactly one of the
            # sections we sent, the evidence is real: correct the label to where it really is.
            where = [other for other, text in by_id.items() if quote_in_section(quote, text)]
            if len(where) == 1:
                cit["section_id"] = sid = where[0]
        if sid not in by_id:
            problems.append(f"citation {i} points to a section that was not provided ({sid})")
        elif not quote or not quote_in_section(quote, by_id[sid]):
            problems.append(f"citation {i} quote was not found verbatim in {sid}")
    if problems:
        raise OutputFormatError("Output failed validation: " + "; ".join(problems) + ".")
    return data
