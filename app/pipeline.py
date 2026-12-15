"""The question-answering pipeline, end to end.

understand -> (policy / chitchat shortcuts) -> hybrid search -> re-rank -> evidence gates
-> answer with citations

Every step records what it did in `trace`, which the UI shows in its "How I got this" panel.
"""

import re
import time
from typing import Callable, List, Optional

from app import config, prompts
from app.evidence import check_answer
from app.mistral_client import MistralClient
from app.policies import mask_pii
from app.shaping import structure
from app.retriever import Candidate, get_retriever
from app.store import Store
from app.understanding import understand


class Timer:
    """Times each stage and announces it as it starts (the UI shows this as live progress)."""

    def __init__(self, on_stage: Optional[Callable[[str], None]] = None):
        self.stages = {}
        self.on_stage = on_stage

    def run(self, name, fn, *args, **kwargs):
        if self.on_stage:
            self.on_stage(name)
        start = time.perf_counter()
        result = fn(*args, **kwargs)
        self.stages[name] = round((time.perf_counter() - start) * 1000)
        return result


def rerank(question: str, candidates: List[Candidate], store: Store, client: MistralClient,
           topic: str = "") -> List[Candidate]:
    """One model call scores every candidate 0-10 against the question; best first."""
    if not candidates:
        return []
    passages = "\n\n".join(f"[{n}] {store.chunks[c.index].text}" for n, c in enumerate(candidates, 1))
    data = client.chat_json([{"role": "system", "content": prompts.RERANK_SYSTEM},
                             {"role": "user", "content": f"Question: {question}\n"
                                                         + (f"Topic: {topic}\n" if topic else "")
                                                         + f"\nPassages:\n{passages}"}],
                            max_tokens=600)
    scores = {int(s["id"]): float(s["score"]) for s in data.get("scores", [])
              if str(s.get("id", "")).isdigit()}
    for n, c in enumerate(candidates, 1):
        c.rerank = scores.get(n, 0.0)
    # Sort by relevance; fall back to fusion order for ties.
    return sorted(candidates, key=lambda c: (c.rerank, c.fused), reverse=True)


def evidence_gates(top: List[Candidate]) -> dict:
    """Both must pass: a similarity floor (measured) and a relevance floor (judged by the re-ranker)."""
    best_cosine = max((c.cosine for c in top), default=0.0)
    best_rerank = max((c.rerank or 0.0 for c in top), default=0.0)
    return {"best_similarity": round(best_cosine, 3), "min_similarity": config.MIN_SIMILARITY,
            "similarity_ok": best_cosine >= config.MIN_SIMILARITY,
            "best_relevance": best_rerank, "min_relevance": config.MIN_RERANK_SCORE,
            "relevance_ok": best_rerank >= config.MIN_RERANK_SCORE}


def where(chunk) -> str:
    return "document overview, AI-generated" if chunk.kind == "overview" else f"page {chunk.page}"


def format_passages(top: List[Candidate], store: Store) -> str:
    return "\n\n".join(
        f"[{n}] ({store.chunks[c.index].doc_name}, {where(store.chunks[c.index])})\n{store.chunks[c.index].text}"
        for n, c in enumerate(top, 1))


def generate(question: str, intent: str, top: List[Candidate], store: Store, client: MistralClient) -> str:
    passages = format_passages(top, store)
    fmt = prompts.ANSWER_FORMATS.get(intent, prompts.ANSWER_FORMATS["factual"])
    return client.chat([{"role": "system", "content": prompts.ANSWER_SYSTEM},
                        {"role": "user", "content": f"Passages:\n{passages}\n\nQuestion: {question}\n\nFormat: {fmt}"}],
                       model=config.ANSWER_MODEL, max_tokens=900).strip()


def citations_for(answer: str, top: List[Candidate], store: Store) -> List[dict]:
    """Citation records for every passage number the answer actually uses."""
    used = sorted({int(n) for n in re.findall(r"\[(\d+)\]", answer) if 1 <= int(n) <= len(top)})
    out = []
    for n in used:
        chunk = store.chunks[top[n - 1].index]
        snippet = mask_pii(chunk.text[:280] + ("..." if len(chunk.text) > 280 else ""))[0]
        out.append({"id": n, "document": chunk.doc_name, "page": chunk.page, "kind": chunk.kind,
                    "snippet": snippet})
    return out


def _candidate_trace(cands: List[Candidate], store: Store) -> List[dict]:
    return [{"document": store.chunks[c.index].doc_name, "page": store.chunks[c.index].page,
             "similarity": round(c.cosine, 3), "bm25": round(c.bm25, 2), "fused": round(c.fused, 4),
             "relevance": c.rerank, "kind": store.chunks[c.index].kind,
             "preview": mask_pii(store.chunks[c.index].text[:160])[0]} for c in cands]


def answer_question(question: str, history: Optional[List[dict]], store: Store, client: MistralClient,
                    mode: str = "hybrid", use_rerank: bool = True,
                    on_stage: Optional[Callable[[str], None]] = None) -> dict:
    timer = Timer(on_stage)
    trace: dict = {"mode": mode, "rerank": use_rerank}

    u = timer.run("understand", understand, question, history, client)
    trace.update(intent=u.intent, policy=u.policy, search_query=u.search_query, sub_queries=u.sub_queries,
                 standalone_question=u.standalone_question, routed_by=u.via)

    def done(answer, status, citations=None, **extra):
        trace["timings_ms"] = timer.stages
        answer, masked = mask_pii(answer)
        if masked:
            trace["pii_masked"] = masked
        if u.policy in prompts.DISCLAIMERS and status == "insufficient_evidence":
            answer = f"_{prompts.DISCLAIMERS[u.policy]}_\n\n{answer}"
        shaped = structure(answer, u.intent) if status == "answered" else None
        return {"answer": answer, "status": status, "format": u.intent, "structured": shaped,
                "citations": citations or [], "trace": {**trace, **extra}}

    if u.policy == "pii":
        return done(prompts.PII_REFUSAL, "refused_pii")
    if u.intent == "chitchat":
        reply = timer.run("chitchat", client.chat,
                          [{"role": "system", "content": prompts.CHITCHAT_SYSTEM},
                           {"role": "user", "content": question}], max_tokens=120)
        return done(reply.strip(), "chitchat")

    retriever = get_retriever(store, client)
    candidates = timer.run("search", retriever.multi_search, [u.search_query, *u.sub_queries], mode)
    if not candidates:
        return done(prompts.INSUFFICIENT_EVIDENCE, "insufficient_evidence", gates={"reason": "no matches"})

    if use_rerank:
        # Judge relevance against the full question: the keyword query loses meaning
        # ("mandatory requirement" makes a passage saying "voluntary" look irrelevant).
        candidates = timer.run("rerank", rerank, u.standalone_question, candidates, store, client,
                               u.search_query)
    top = candidates[:config.TOP_K]
    gates = evidence_gates(top) if use_rerank else {**evidence_gates(top), "relevance_ok": True}
    trace["candidates"] = _candidate_trace(candidates, store)
    trace["gates"] = gates

    if not (gates["similarity_ok"] and gates["relevance_ok"]):
        return done(prompts.INSUFFICIENT_EVIDENCE, "insufficient_evidence")

    answer = timer.run("generate", generate, u.standalone_question, u.intent, top, store, client)
    if answer.startswith("INSUFFICIENT_EVIDENCE"):
        return done(prompts.INSUFFICIENT_EVIDENCE, "insufficient_evidence", model_declined=True)

    check = timer.run("evidence_check", check_answer, answer, format_passages(top, store), client)
    trace["evidence_check"] = {"checked": check["checked"], "unsupported": check["unsupported"],
                               "action": config.EVIDENCE_ACTION}
    answer = check["answer"]
    if check["unsupported"] and config.EVIDENCE_ACTION == "remove":
        n = len(check["unsupported"])
        answer += f"\n\n_Removed {n} statement{'s' if n > 1 else ''} the sources didn't support._"
    if not re.search(r"\[\d+\]", answer):
        return done(prompts.INSUFFICIENT_EVIDENCE, "insufficient_evidence", all_claims_unsupported=True)

    if u.policy in prompts.DISCLAIMERS:
        answer = f"_{prompts.DISCLAIMERS[u.policy]}_\n\n{answer}"
    return done(answer, "answered", citations_for(answer, top, store))
