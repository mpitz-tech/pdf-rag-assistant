"""Query understanding: decide whether to search, rewrite the query, and check policies.

A regex shortcut handles bare greetings ("hello", "thanks!") without any model call.
Everything else goes through ONE Mistral call that returns intent, search query and policy
together, which keeps latency to a single round trip.
"""

import re
from dataclasses import dataclass
from typing import List, Optional

from app import config, prompts
from app.mistral_client import MistralClient

INTENTS = {"chitchat", "factual", "list", "table", "summary"}
POLICIES = {"none", "pii", "legal", "medical"}

_GREETING = re.compile(
    r"^\s*(hi|hello|hey|hiya|yo|good (morning|afternoon|evening)|thanks|thank you|thx|bye|goodbye|ok|okay|cool)"
    r"(\s+(there|all|again|so much|a lot))?\s*[!.?]*\s*$", re.IGNORECASE)


@dataclass
class Understanding:
    intent: str
    search_query: str
    sub_queries: List[str]
    standalone_question: str
    policy: str
    via: str          # "rule" or "model"


def _history_text(history: List[dict]) -> str:
    recent = history[-2 * config.HISTORY_TURNS:]
    return "\n".join(f"{t['role']}: {t['content'][:500]}" for t in recent)


def understand(question: str, history: Optional[List[dict]], client: MistralClient) -> Understanding:
    if _GREETING.match(question):
        return Understanding("chitchat", "", [], question, "none", via="rule")

    user = f"Conversation so far:\n{_history_text(history or []) or '(none)'}\n\nNew message: {question}"
    data = client.chat_json([{"role": "system", "content": prompts.UNDERSTAND_SYSTEM},
                             {"role": "user", "content": user}], max_tokens=300)

    intent = data.get("intent") if data.get("intent") in INTENTS else "factual"
    policy = data.get("policy") if data.get("policy") in POLICIES else "none"
    search_query = (data.get("search_query") or "").strip()
    if intent != "chitchat" and not search_query:
        search_query = question          # never search with an empty query
    standalone = (data.get("standalone_question") or "").strip() or question
    subs = [q.strip() for q in data.get("sub_queries") or [] if isinstance(q, str) and q.strip()][:3]
    return Understanding(intent, search_query, subs, standalone, policy, via="model")
