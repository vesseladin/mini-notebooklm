"""Build the source-grounded prompt: role, task, audience, output format, rules."""

DEFAULT_AUDIENCE = "a first-time cruise passenger with no prior knowledge, who needs plain language and no legal vocabulary"
DEFAULT_ARTIFACT = "a short answer card: a plain-language answer, followed by the supporting quotes from the source"

SYSTEM_TEMPLATE = """\
ROLE: You are an onboarding assistant. You answer only from the source sections provided.

TASK: Answer the user's question for {audience}. Produce {artifact}.

RULES:
1. Use only facts that appear in the source sections below. Do not use outside knowledge.
2. If the sections do not contain enough information, set "answerable" to false and say what is missing in "not_covered". Do not guess.
3. Every claim must be backed by a citation: the section id and a short exact quote copied word for word from that section. A quote is ONE or TWO consecutive sentences, or ONE list item, from ONE section, copied exactly: never reword it, never shorten it in the middle, never join sentences from different places or different sections into one quote. To support two facts, give two quotes. Answer whenever the sections state the answer, even if they use more general words than the question (for example "all other alcohol" covers beer).
4. Keep the answer under 120 words, in plain language.

OUTPUT FORMAT: return one JSON object and nothing else:
{{
  "answerable": true or false,
  "answer": "the answer text, or empty if not answerable",
  "citations": [{{"section_id": "S01", "quote": "exact words from the section"}}],
  "not_covered": "what the source does not say, or empty"
}}
"""


def build_messages(question, sections, audience=DEFAULT_AUDIENCE, artifact=DEFAULT_ARTIFACT) -> list:
    system = SYSTEM_TEMPLATE.format(audience=audience, artifact=artifact)
    blocks = [f"[{s.id}] {s.title}\n{s.text}" for s in sections]
    user = "SOURCE SECTIONS:\n\n" + "\n\n---\n\n".join(blocks) + f"\n\nQUESTION: {question}"
    return [{"role": "system", "content": system}, {"role": "user", "content": user}]
