"""LLM calls. The API key is read from the environment only and is never printed."""
import json
import os
import re


class LLMCallError(Exception):
    """The LLM call failed (missing key, network, rate limit, bad request)."""


def _scrub(message: str) -> str:
    """Remove anything that looks like a key from an error message."""
    return re.sub(r"sk-[A-Za-z0-9_\-]{6,}", "sk-***", message)


def call_llm(messages, model=None, timeout=60) -> str:
    """Call the OpenAI chat API and return the raw text reply (expected to be JSON)."""
    if not os.getenv("OPENAI_API_KEY"):
        raise LLMCallError("OPENAI_API_KEY is not available in the environment. Set it and restart the terminal.")
    try:
        from openai import OpenAI
    except ImportError as exc:
        raise LLMCallError("The 'openai' package is not installed. Run: pip install -r requirements.txt") from exc

    model = model or os.getenv("OPENAI_MODEL", "gpt-4o-mini")
    try:
        client = OpenAI(timeout=timeout)
        response = client.chat.completions.create(
            model=model,
            messages=messages,
            temperature=0.2,
            response_format={"type": "json_object"},
        )
        return response.choices[0].message.content or ""
    except Exception as exc:  # network, auth, rate limit, etc.
        raise LLMCallError(f"LLM call failed ({type(exc).__name__}): {_scrub(str(exc))}") from exc


# --- Offline stand-ins, used by tests and by the --demo-error / --mock flags ---

def call_mock(messages) -> str:
    """Return a well-formed answer built from the first source section in the prompt."""
    user = messages[-1]["content"]
    match = re.search(r"\[(S\d+)\] [^\n]*\n(.+?)(?:\n\n---|\n\nQUESTION:)", user, re.S)
    if not match:
        return json.dumps({"answerable": False, "answer": "", "citations": [], "not_covered": "No context."})
    section_id, body = match.group(1), match.group(2)
    sentence = next((ln.strip() for ln in body.split("\n")[1:] if len(ln.strip()) > 20), body.strip())
    quote = sentence.split(". ")[0].rstrip(".")
    return json.dumps(
        {
            "answerable": True,
            "answer": f"(mock) According to the source: {quote}.",
            "citations": [{"section_id": section_id, "quote": quote}],
            "not_covered": "",
        }
    )


def call_mock_bad_format(messages) -> str:
    return "Sure! Here is my answer, but it is not JSON."


def call_mock_failure(messages) -> str:
    raise LLMCallError("Simulated LLM failure (demo flag): the provider did not respond.")
