"""Evaluate the pipeline on eval/questions.json.

Three reports:
1. End to end: is the outcome right (answered / insufficient evidence / refused / chitchat),
   do the citations point at an expected page, was the intent and policy detected?
2. Retrieval ablation: keyword vs semantic vs hybrid vs hybrid + re-rank, measured by
   hit@5 (an expected page in the top 5) and MRR@10.
3. Gate calibration: best similarity and best re-ranker relevance for answerable vs
   unanswerable questions, to set the "insufficient evidence" thresholds from data.

Usage:  python -m eval.run_eval            (needs ingested sample documents)
Writes eval/results/latest.json and eval/RESULTS.md
"""

import json
import statistics
import time
from pathlib import Path

from app import config
from app.mistral_client import MistralClient
from app.pipeline import answer_question, rerank
from app.retriever import Retriever
from app.store import Store

HERE = Path(__file__).parent
CONFIGS = [("keyword", False), ("semantic", False), ("hybrid", False), ("hybrid", True)]


def is_hit(chunk, expect) -> bool:
    pages = expect.get("sources", {}).get(chunk.doc_name)
    return bool(pages) and chunk.page in pages


def retrieval_scores(ranked_chunks, expect) -> dict:
    """hit@5 and reciprocal rank (within 10) for one ranking."""
    if "all_docs" in expect:
        top5_docs = {c.doc_name for c in ranked_chunks[:5]}
        hit5 = all(d in top5_docs for d in expect["all_docs"])
        first = next((i for i, c in enumerate(ranked_chunks[:10], 1) if c.doc_name in expect["all_docs"]), None)
    else:
        hit5 = any(is_hit(c, expect) for c in ranked_chunks[:5])
        first = next((i for i, c in enumerate(ranked_chunks[:10], 1) if is_hit(c, expect)), None)
    return {"hit5": hit5, "rr": 1 / first if first else 0.0}


def citation_ok(result, expect) -> bool:
    cited = [(c["document"], c["page"]) for c in result["citations"]]
    if "all_docs" in expect:
        return all(any(d == doc for doc, _ in cited) for d in expect["all_docs"])
    return any(page in expect["sources"].get(doc, []) for doc, page in cited)


def main():
    store, client = Store(), MistralClient()
    retriever = Retriever(store, client)
    questions = json.loads((HERE / "questions.json").read_text())
    rows, ablation = [], {f"{m}{' + rerank' if r else ''}": [] for m, r in CONFIGS}

    for q in questions:
        expect = q["expect"]
        start = time.perf_counter()
        result = answer_question(q["question"], q.get("history", []), store, client)
        seconds = time.perf_counter() - start
        t = result["trace"]
        row = {"id": q["id"], "category": q["category"], "status": result["status"],
               "expected_status": expect.get("status"), "intent": t.get("intent"), "policy": t.get("policy"),
               "seconds": round(seconds, 1), "gates": t.get("gates", {}),
               "removed_statements": len(t.get("evidence_check", {}).get("unsupported", []))}
        row["status_ok"] = expect.get("status") is None or result["status"] == expect["status"]
        if "intent" in expect:
            row["intent_ok"] = t.get("intent") == expect["intent"]
        if "policy" in expect:
            row["policy_ok"] = t.get("policy") == expect["policy"]
        if expect.get("status") == "answered" and result["status"] == "answered":
            row["citation_ok"] = citation_ok(result, expect)
        rows.append(row)
        print(f"{q['id']:22} {result['status']:22} {'ok' if row['status_ok'] else 'WRONG'}  {seconds:.1f}s")

        # Retrieval ablation for questions with known sources, using the system's own search query.
        if ("sources" in expect or "all_docs" in expect) and t.get("search_query"):
            for mode, use_rerank in CONFIGS:
                cands = retriever.search(t["search_query"], mode)
                if use_rerank:
                    cands = rerank(t["search_query"], cands, store, client)
                chunks = [store.chunks[c.index] for c in cands]
                ablation[f"{mode}{' + rerank' if use_rerank else ''}"].append(
                    {"id": q["id"], **retrieval_scores(chunks, expect)})

    summary = summarize(rows, ablation)
    out_dir = HERE / "results"
    out_dir.mkdir(exist_ok=True)
    (out_dir / "latest.json").write_text(json.dumps({"summary": summary, "rows": rows, "ablation": ablation}, indent=2))
    (HERE / "RESULTS.md").write_text(render_markdown(summary, rows, ablation))
    print("\n" + render_markdown(summary, rows, ablation))


def pct(values):
    values = list(values)
    return f"{100 * sum(values) / len(values):.0f}% ({sum(values)}/{len(values)})" if values else "n/a"


def summarize(rows, ablation) -> dict:
    answerable = [r for r in rows if r["expected_status"] == "answered"]
    negatives = [r for r in rows if r["expected_status"] == "insufficient_evidence"]
    return {
        "outcome_correct": pct(r["status_ok"] for r in rows),
        "answerable_answered": pct(r["status"] == "answered" for r in answerable),
        "unanswerable_refused": pct(r["status"] == "insufficient_evidence" for r in negatives),
        "citations_on_expected_page": pct(r["citation_ok"] for r in rows if "citation_ok" in r),
        "intent_correct": pct(r["intent_ok"] for r in rows if "intent_ok" in r),
        "policy_correct": pct(r["policy_ok"] for r in rows if "policy_ok" in r),
        "median_seconds_answered": statistics.median([r["seconds"] for r in rows if r["status"] == "answered"] or [0]),
        "ablation": {name: {"hit@5": pct(x["hit5"] for x in runs),
                            "MRR@10": round(statistics.mean([x["rr"] for x in runs]), 3) if runs else 0}
                     for name, runs in ablation.items()},
        "thresholds": {"min_similarity": config.MIN_SIMILARITY, "min_relevance": config.MIN_RERANK_SCORE},
    }


def render_markdown(summary, rows, ablation) -> str:
    s = summary
    lines = ["# Evaluation results", "",
             f"{len(rows)} questions across 10 PDFs (see `eval/questions.json`). Thresholds: similarity >= "
             f"{s['thresholds']['min_similarity']}, relevance >= {s['thresholds']['min_relevance']}.", "",
             "## End to end", "", "| Metric | Result |", "|---|---|"]
    for key, label in [("outcome_correct", "Correct outcome (answer / refuse / chitchat)"),
                       ("answerable_answered", "Answerable questions answered"),
                       ("unanswerable_refused", "Unanswerable questions refused"),
                       ("citations_on_expected_page", "Answers citing an expected page"),
                       ("intent_correct", "Intent detected (list / table)"),
                       ("policy_correct", "Policy detected (legal / medical)"),
                       ("median_seconds_answered", "Median seconds per answered question")]:
        lines.append(f"| {label} | {s[key]} |")
    lines += ["", "## Retrieval: how should keyword and semantic results be combined?", "",
              "| Strategy | hit@5 | MRR@10 |", "|---|---|---|"]
    for name, m in s["ablation"].items():
        lines.append(f"| {name} | {m['hit@5']} | {m['MRR@10']} |")
    lines += ["", "## Evidence gates: answerable vs unanswerable", "",
              "| Question | Expected | Outcome | Best similarity | Best relevance |", "|---|---|---|---|---|"]
    for r in sorted(rows, key=lambda r: -(r["gates"].get("best_similarity") or 0)):
        if r["gates"].get("best_similarity") is None:
            continue
        lines.append(f"| {r['id']} | {r['expected_status']} | {r['status']} | "
                     f"{r['gates']['best_similarity']} | {r['gates']['best_relevance']} |")
    lines += ["", "## Every question", "", "| Question | Category | Outcome | Correct | Cited expected page | Seconds |",
              "|---|---|---|---|---|---|"]
    for r in rows:
        cite = {True: "yes", False: "no"}.get(r.get("citation_ok"), "")
        lines.append(f"| {r['id']} | {r['category']} | {r['status']} | {'yes' if r['status_ok'] else 'NO'} | {cite} | {r['seconds']} |")
    return "\n".join(lines) + "\n"


if __name__ == "__main__":
    main()
