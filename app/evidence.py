"""Post-hoc hallucination filter: check every answer sentence against the passages.

The answer is split into checkable units (prose sentences, list items, table rows). One
model call labels each unit supported or unsupported. Unsupported units are either flagged
or removed, depending on config.EVIDENCE_ACTION.
"""

import re
from typing import List

from app import config, prompts
from app.mistral_client import MistralClient

# Sentence ends, but not after initials or common abbreviations ("J.P. Morgan", "U.S.", "e.g.").
_SENTENCE = re.compile(r"(?<![A-Z]\.[A-Z]\.)(?<!\b[A-Z]\.)(?<!\bvs\.)(?<!\bInc\.)(?<!\bNo\.)(?<!e\.g\.)(?<!i\.e\.)"
                       r"(?<=[.!?\]])\s+(?=[A-Z\"(])")


def split_units(answer: str) -> List[str]:
    """Split an answer into prose sentences, list items and table rows worth checking."""
    units = []
    for line in answer.split("\n"):
        stripped = line.strip()
        if not stripped or not re.search(r"[A-Za-z0-9]", stripped):
            continue
        if re.fullmatch(r"\|?[\s:|-]+\|?", stripped):         # table separator row
            continue
        if stripped.startswith("|") or re.match(r"^([-*]|\d+\.)\s", stripped):
            units.append(stripped)                             # table row or list item: one unit
        else:
            units.extend(s.strip() for s in _SENTENCE.split(stripped) if s.strip())
    return units


def remove_units(answer: str, units: List[str]) -> str:
    """Drop units; whole-line units (list items, table rows) take their line with them,
    so a table or list never gets split by a leftover blank line."""
    lines = []
    for line in answer.split("\n"):
        if line.strip() in units:
            continue
        for unit in units:
            line = line.replace(unit, "")
        lines.append(line.rstrip())
    return re.sub(r"\n{3,}", "\n\n", "\n".join(lines)).strip()


def _is_table_header(unit: str, answer: str) -> bool:
    lines = [l.strip() for l in answer.split("\n")]
    if unit not in lines:
        return False
    i = lines.index(unit)
    return i + 1 < len(lines) and re.fullmatch(r"\|?[\s:|-]+\|?", lines[i + 1] or "x") is not None


def is_lead_in(unit: str) -> bool:
    """An introductory line such as "The two types of telework are:". It makes no claim of its own
    (the items after it carry the facts and the citations), so it is not sent to the checker."""
    return unit.rstrip().endswith(":") and not re.search(r"\[\d+\]", unit)


def check_answer(answer: str, passages: str, client: MistralClient) -> dict:
    units = [u for u in split_units(answer) if not _is_table_header(u, answer) and not is_lead_in(u)]
    if not units:
        return {"checked": 0, "unsupported": [], "answer": answer}

    numbered = "\n".join(f"{i}. {u}" for i, u in enumerate(units, 1))
    data = client.chat_json([{"role": "system", "content": prompts.EVIDENCE_SYSTEM},
                             {"role": "user", "content": f"Passages:\n{passages}\n\nAnswer sentences:\n{numbered}"}],
                            model=config.EVIDENCE_MODEL, max_tokens=900)
    flagged = []
    for item in data.get("sentences", []):
        try:
            idx = int(item.get("id")) - 1
        except (TypeError, ValueError):
            continue
        if 0 <= idx < len(units) and item.get("verdict") == "unsupported":
            flagged.append({"sentence": units[idx], "reason": item.get("reason", "")})

    filtered = answer
    if config.EVIDENCE_ACTION == "remove":
        filtered = remove_units(answer, [f["sentence"] for f in flagged])
    return {"checked": len(units), "unsupported": flagged, "answer": filtered}
