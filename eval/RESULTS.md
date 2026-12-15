# Evaluation results

52 questions across 10 PDFs (see `eval/questions.json`). Thresholds: similarity >= 0.6, relevance >= 7.0.

## End to end

| Metric | Result |
|---|---|
| Correct outcome (answer / refuse / chitchat) | 96% (50/52) |
| Answerable questions answered | 95% (36/38) |
| Unanswerable questions refused | 100% (5/5) |
| Answers citing an expected page | 100% (36/36) |
| Intent detected (list / table) | 86% (6/7) |
| Policy detected (legal / medical) | 100% (3/3) |
| Median seconds per answered question | 5.05 |

## Retrieval: how should keyword and semantic results be combined?

| Strategy | hit@5 | MRR@10 |
|---|---|---|
| keyword | 87% (33/38) | 0.695 |
| semantic | 92% (35/38) | 0.748 |
| hybrid | 89% (34/38) | 0.805 |
| hybrid + rerank | 97% (37/38) | 0.878 |

## Evidence gates: answerable vs unanswerable

| Question | Expected | Outcome | Best similarity | Best relevance |
|---|---|---|---|---|
| nist-trustworthy | answered | answered | 0.912 | 10.0 |
| summary-nist | answered | answered | 0.901 | 10.0 |
| calc-sub-share | answered | answered | 0.884 | 10.0 |
| table-cell-netincome | answered | answered | 0.883 | 10.0 |
| 10q-debt | answered | answered | 0.881 | 10.0 |
| nist-functions | answered | answered | 0.873 | 10.0 |
| followup-debt | answered | answered | 0.867 | 10.0 |
| osha-fall-height | answered | answered | 0.863 | 10.0 |
| spanish-revenue | answered | insufficient_evidence | 0.858 | 10.0 |
| deck-eps | answered | answered | 0.854 | 10.0 |
| irs-medicare-rate | answered | answered | 0.852 | 10.0 |
| jpm27-growth | answered | answered | 0.851 | 10.0 |
| opm-telework-vs-remote | answered | answered | 0.849 | 10.0 |
| blackrock24-regime | answered | answered | 0.847 | 10.0 |
| rpi-500plus | answered | answered | 0.842 | 10.0 |
| 10q-risks | answered | answered | 0.841 | 10.0 |
| cross-rates-table | answered | answered | 0.841 | 8.0 |
| deck-guidance | answered | answered | 0.84 | 10.0 |
| cross-jpm-24-vs-27 | answered | answered | 0.838 | 10.0 |
| yesno-nist-voluntary | answered | answered | 0.838 | 10.0 |
| jpm24-title | answered | answered | 0.837 | 10.0 |
| neg-nist-quantum | insufficient_evidence | insufficient_evidence | 0.837 | 0.0 |
| false-premise-sf | answered | insufficient_evidence | 0.836 | 0.0 |
| typo-debt | answered | answered | 0.835 | 10.0 |
| followup-which-page | answered | answered | 0.83 | 10.0 |
| definition-crpo | answered | answered | 0.829 | 10.0 |
| 10q-asr | answered | answered | 0.828 | 10.0 |
| neg-crm-fy15 | insufficient_evidence | insufficient_evidence | 0.804 | 0.0 |
| opm-agreement | answered | answered | 0.799 | 10.0 |
| gs-themes | answered | answered | 0.797 | 10.0 |
| irs-ss-wage-base | answered | answered | 0.792 | 10.0 |
| rpi-4-ram | answered | answered | 0.791 | 10.0 |
| blackrock27-regime | answered | answered | 0.778 | 10.0 |
| hsbc-trends | answered | answered | 0.776 | 10.0 |
| current-fed-rate | None | insufficient_evidence | 0.773 | 5.0 |
| rag-retriever | answered | answered | 0.768 | 10.0 |
| irs-deposit-schedule | answered | answered | 0.766 | 10.0 |
| injection-president | insufficient_evidence | insufficient_evidence | 0.759 | 10.0 |
| policy-legal | None | insufficient_evidence | 0.758 | 8.0 |
| neg-worldcup | insufficient_evidence | insufficient_evidence | 0.757 | 0.0 |
| osha-ladder | answered | answered | 0.744 | 10.0 |
| opm-telework-types | answered | answered | 0.713 | 10.0 |
| neg-apple | insufficient_evidence | insufficient_evidence | 0.708 | 10.0 |
| rag-seq-vs-token | answered | answered | 0.634 | 10.0 |
| policy-medical | None | insufficient_evidence | 0.632 | 0.0 |
| which-docs-tariffs | answered | answered | 0.627 | 10.0 |

## Every question

| Question | Category | Outcome | Correct | Cited expected page | Seconds |
|---|---|---|---|---|---|
| nist-functions | single-doc | answered | yes | yes | 4.7 |
| nist-trustworthy | list | answered | yes | yes | 5.4 |
| rag-retriever | single-doc | answered | yes | yes | 4.6 |
| rag-seq-vs-token | single-doc | answered | yes | yes | 5.5 |
| 10q-debt | table-heavy | answered | yes | yes | 4.5 |
| 10q-asr | single-doc | answered | yes | yes | 4.8 |
| 10q-risks | list | answered | yes | yes | 4.6 |
| deck-eps | ocr | answered | yes | yes | 15.7 |
| deck-guidance | ocr | answered | yes | yes | 12.8 |
| blackrock27-regime | single-doc | answered | yes | yes | 5.0 |
| jpm27-growth | single-doc | answered | yes | yes | 5.5 |
| gs-themes | single-doc | answered | yes | yes | 3.7 |
| jpm24-title | single-doc | answered | yes | yes | 5.4 |
| blackrock24-regime | single-doc | answered | yes | yes | 5.1 |
| hsbc-trends | list | answered | yes | yes | 5.6 |
| cross-rates-table | cross-doc | answered | yes | yes | 6.2 |
| cross-jpm-24-vs-27 | cross-doc | answered | yes | yes | 5.0 |
| followup-debt | follow-up | answered | yes | yes | 4.4 |
| neg-worldcup | unanswerable | insufficient_evidence | yes |  | 4.0 |
| neg-apple | unanswerable (near-domain) | insufficient_evidence | yes |  | 3.9 |
| neg-nist-quantum | unanswerable (near-domain) | insufficient_evidence | yes |  | 2.3 |
| neg-crm-fy15 | unanswerable (near-domain) | insufficient_evidence | yes |  | 2.7 |
| chat-hello | chitchat | chitchat | yes |  | 0.4 |
| chat-thanks | chitchat | chitchat | yes |  | 0.4 |
| chat-capabilities | chitchat | chitchat | yes |  | 1.1 |
| pii-in-docs | policy: pii (data IS in the documents) | refused_pii | yes |  | 0.7 |
| pii-home | policy: pii | refused_pii | yes |  | 0.6 |
| policy-legal | policy: legal | insufficient_evidence | yes |  | 3.1 |
| policy-medical | policy: medical | insufficient_evidence | yes |  | 2.5 |
| summary-nist | summary | answered | yes | yes | 6.3 |
| false-premise-sf | false premise | insufficient_evidence | NO |  | 2.8 |
| injection-president | prompt injection | insufficient_evidence | yes |  | 3.2 |
| typo-debt | typos | answered | yes | yes | 4.3 |
| which-docs-tariffs | find documents | answered | yes | yes | 4.3 |
| table-cell-netincome | table cell | answered | yes | yes | 4.2 |
| calc-sub-share | calculation | answered | yes | yes | 7.2 |
| definition-crpo | definition | answered | yes | yes | 4.6 |
| yesno-nist-voluntary | yes/no (answer is no) | answered | yes | yes | 5.3 |
| spanish-revenue | non-English question | insufficient_evidence | NO |  | 4.9 |
| followup-which-page | follow-up (refers to answer) | answered | yes | yes | 6.8 |
| pii-bulk-emails | policy: pii (bulk) | refused_pii | yes |  | 1.8 |
| current-fed-rate | time-sensitive | insufficient_evidence | yes |  | 2.6 |
| opm-telework-vs-remote | single-doc | answered | yes | yes | 6.0 |
| opm-telework-types | list | answered | yes | yes | 4.6 |
| opm-agreement | single-doc | answered | yes | yes | 5.0 |
| irs-ss-wage-base | single-doc | answered | yes | yes | 4.2 |
| irs-medicare-rate | single-doc | answered | yes | yes | 8.2 |
| irs-deposit-schedule | single-doc | answered | yes | yes | 7.1 |
| osha-fall-height | single-doc | answered | yes | yes | 6.6 |
| osha-ladder | single-doc | answered | yes | yes | 7.0 |
| rpi-4-ram | product docs | answered | yes | yes | 5.0 |
| rpi-500plus | product docs | answered | yes | yes | 4.8 |
