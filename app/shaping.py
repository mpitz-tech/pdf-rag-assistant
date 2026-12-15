"""Structured outputs: turn list and table answers into machine-readable JSON.

The answer model writes markdown (easy to read in the UI). For list and table intents the API
also returns the same content as data, so another program can use it without parsing text:

  list  -> {"type": "list",  "intro": "...", "items": [{"text": "...", "citations": [1, 3]}]}
  table -> {"type": "table", "columns": [...], "rows": [{"<column>": "...", ...}], "citations": [[2], ...]}
"""

import re
from typing import List, Optional

_CITE = re.compile(r"\[(\d+)\]")
_LIST_ITEM = re.compile(r"^\s*(?:[-*]|\d+\.)\s+(.*)$")
_TABLE_SEP = re.compile(r"^\|?[\s:|-]+\|?$")


def _citations(text: str) -> List[int]:
    return sorted({int(n) for n in _CITE.findall(text)})


def _strip_cites(text: str) -> str:
    return re.sub(r"\s*(\[\d+\])+", "", text).strip()


def parse_list(answer: str) -> Optional[dict]:
    lines = answer.split("\n")
    items = [m.group(1) for line in lines if (m := _LIST_ITEM.match(line))]
    if not items:
        return None
    intro = next((l.strip() for l in lines if l.strip() and not _LIST_ITEM.match(l)), "")
    return {"type": "list", "intro": _strip_cites(intro),
            "items": [{"text": _strip_cites(i), "citations": _citations(i)} for i in items]}


def parse_table(answer: str) -> Optional[dict]:
    rows = [l.strip() for l in answer.split("\n") if l.strip().startswith("|")]
    rows = [r for r in rows if not _TABLE_SEP.match(r)]
    if len(rows) < 2:
        return None
    cells = lambda r: [c.strip() for c in r.strip("|").split("|")]
    columns = [_strip_cites(c).strip("* ") for c in cells(rows[0])]
    body = []
    for r in rows[1:]:
        values = cells(r)
        values += [""] * (len(columns) - len(values))
        body.append(dict(zip(columns, values)))
    return {"type": "table", "columns": columns,
            "rows": [{k: _strip_cites(v).strip("* ") for k, v in row.items()} for row in body],
            "citations": [_citations(" ".join(row.values())) for row in body]}


def structure(answer: str, intent: str) -> Optional[dict]:
    if intent == "list":
        return parse_list(answer)
    if intent == "table":
        return parse_table(answer) or parse_list(answer)
    return None
