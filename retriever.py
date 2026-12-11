"""Context selection: direct injection for small sources, keyword retrieval for large ones."""
import math
import re
from collections import Counter
from dataclasses import dataclass, field

DIRECT_LIMIT_CHARS = 24000  # about 6,000 tokens; change after you measure your source

STOPWORDS = set(
    "a an the and or of to in on for with is are was were be been it this that these those "
    "i you we they he she do does did can could should would will my our your their at by from "
    "as how what when where who which why if not no about into than then so "
    "get something place".split()
)


@dataclass
class ContextSelection:
    method: str  # "direct" or "retrieval"
    reason: str
    sections: list = field(default_factory=list)
    scores: dict = field(default_factory=dict)


# Words that people use for the same thing. Each group maps to its first word.
# Keys are written in their stemmed form (see _stem), because mapping happens after stemming.
SYNONYM_GROUPS = [
    ("luggage", "suitcase", "baggage", "bag", "trunk"),
    ("cabin", "stateroom"),
    ("food", "eat", "eating", "meal", "hungry", "snack", "dine", "dining"),
    ("drink", "drinking", "beverage", "refreshment"),
    ("alcohol", "wine", "beer", "liquor", "champagne", "spirit"),
    ("cost", "price", "fee", "charge"),
    ("keep", "pack", "carry"),  # "What can I keep with me?" vs "Pack these items in your carry-on"
]
SYNONYMS = {word: group[0] for group in SYNONYM_GROUPS for word in group}


def _stem(word: str) -> str:
    """Very light plural handling: 'bags' -> 'bag', 'fees' -> 'fee'. Leaves 'class' and short words alone."""
    if len(word) > 3 and word.endswith("s") and not word.endswith("ss"):
        return word[:-1]
    return word


def tokenize(text: str) -> list:
    words = re.findall(r"[a-z0-9]+", text.lower())
    stems = (_stem(w) for w in words if w not in STOPWORDS and len(w) > 1)
    return [SYNONYMS.get(w, w) for w in stems]


def rank_sections(question: str, sections: list) -> list:
    """BM25-style keyword ranking. Returns [(section, score)] sorted best first."""
    q_terms = set(tokenize(question))
    docs = [tokenize(s.title + " " + s.text) for s in sections]
    n = len(docs)
    avg_len = (sum(len(d) for d in docs) / n) if n else 1
    df = Counter()
    for d in docs:
        for term in set(d):
            df[term] += 1

    k1, b = 1.5, 0.75
    ranked = []
    for section, doc in zip(sections, docs):
        tf = Counter(doc)
        score = 0.0
        for term in q_terms:
            if term not in tf:
                continue
            idf = math.log(1 + (n - df[term] + 0.5) / (df[term] + 0.5))
            denom = tf[term] + k1 * (1 - b + b * len(doc) / avg_len)
            score += idf * tf[term] * (k1 + 1) / denom
        ranked.append((section, round(score, 3)))
    return sorted(ranked, key=lambda x: x[1], reverse=True)


def select_context(question, sections, source_text, mode="auto", k=5) -> ContextSelection:
    """Choose which sections go to the LLM and record why."""
    size = len(source_text)
    if mode == "auto":
        mode = "direct" if size <= DIRECT_LIMIT_CHARS else "retrieval"

    if mode == "direct":
        return ContextSelection(
            method="direct",
            reason=f"Source is {size:,} characters (limit {DIRECT_LIMIT_CHARS:,}); sending all sections.",
            sections=list(sections),
            scores={s.id: None for s in sections},
        )

    ranked = rank_sections(question, sections)
    top = [(s, sc) for s, sc in ranked[:k] if sc > 0]
    return ContextSelection(
        method="retrieval",
        reason=f"Source is {size:,} characters; kept the top {k} sections by keyword score "
        f"({len(top)} had any match).",
        sections=[s for s, _ in top],
        scores={s.id: sc for s, sc in top},
    )
