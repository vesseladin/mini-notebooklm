"""Save the answer plus the evidence (source name, selected context, citations)."""
import json
from datetime import datetime
from pathlib import Path

OUTPUT_DIR = Path("output")


def write_output(question, source_name, selection, result, output_dir=OUTPUT_DIR) -> Path:
    output_dir = Path(output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)
    stamp = datetime.now().strftime("%Y%m%d-%H%M%S")
    md_path = output_dir / f"answer_{stamp}.md"

    lines = [
        "# Source-grounded answer",
        "",
        f"- **Source:** {source_name}",
        f"- **Question:** {question}",
        f"- **Context method:** {selection.method} ({selection.reason})",
        "",
        "## Answer",
        result["answer"] if result["answerable"] else "_The source does not contain enough information._",
        "",
    ]
    if result["not_covered"]:
        lines += ["## Not covered by the source", result["not_covered"], ""]
    if result["citations"]:
        lines.append("## Evidence")
        for c in result["citations"]:
            lines.append(f"- **{c['section_id']}**: \"{c['quote']}\"")
        lines.append("")
    lines.append("## Context sent to the LLM")
    for s in selection.sections:
        score = selection.scores.get(s.id)
        suffix = f" (score {score})" if score is not None else ""
        lines.append(f"- {s.id}: {s.title}{suffix}")
    md_path.write_text("\n".join(lines) + "\n", encoding="utf-8")

    (output_dir / f"answer_{stamp}.json").write_text(
        json.dumps({"question": question, "source": source_name, "result": result}, indent=2), encoding="utf-8"
    )
    return md_path
