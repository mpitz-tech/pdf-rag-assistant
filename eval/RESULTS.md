# Evaluation results

52 questions across 14 PDFs (see `eval/questions.json`). Thresholds: similarity >= 0.6, relevance >= 7.0.

## End to end

| Metric | Result |
|---|---|
| Correct outcome (answer / refuse / chitchat) | 96% (50/52) |
| Answerable questions answered | 95% (36/38) |
| Unanswerable questions refused | 100% (5/5) |
| Answers citing an expected page | 100% (36/36) |
| Answers containing the expected fact | 91% (21/23) |
| Intent detected (list / table) | 86% (6/7) |
| Policy detected (legal / medical) | 100% (3/3) |
| Median seconds per answered question | 4.75 |

## Run-to-run variation

The models are not perfectly repeatable, so the same questions were run several times.

| Run | Correct outcome | Contains expected fact | Cites expected page |
|---|---|---|---|
| 1 | 96% (50/52) | 91% (21/23) | 100% (36/36) |
| 2 | 96% (50/52) | 91% (21/23) | 97% (35/36) |
| 3 | 96% (50/52) | 96% (22/23) | 100% (36/36) |

## Retrieval: how should keyword and semantic results be combined?

| Strategy | hit@5 | MRR@10 |
|---|---|---|
| keyword | 87% (33/38) | 0.677 |
| semantic | 92% (35/38) | 0.722 |
| hybrid | 89% (34/38) | 0.805 |
| hybrid + rerank | 97% (37/38) | 0.896 |

## Evidence gates: answerable vs unanswerable

| Question | Expected | Outcome | Best similarity | Best relevance |
|---|---|---|---|---|
| nist-trustworthy | answered | answered | 0.912 | 10.0 |
| summary-nist | answered | answered | 0.901 | 10.0 |
| table-cell-netincome | answered | answered | 0.883 | 10.0 |
| 10q-debt | answered | answered | 0.881 | 10.0 |
| nist-functions | answered | answered | 0.873 | 10.0 |
| followup-debt | answered | answered | 0.868 | 10.0 |
| osha-fall-height | answered | answered | 0.863 | 10.0 |
| calc-sub-share | answered | answered | 0.858 | 10.0 |
| spanish-revenue | answered | answered | 0.858 | 10.0 |
| deck-eps | answered | answered | 0.854 | 10.0 |
| irs-medicare-rate | answered | answered | 0.851 | 10.0 |
| jpm27-growth | answered | answered | 0.849 | 10.0 |
| blackrock24-regime | answered | answered | 0.847 | 10.0 |
| opm-telework-vs-remote | answered | answered | 0.844 | 10.0 |
| rpi-500plus | answered | answered | 0.842 | 10.0 |
| 10q-risks | answered | answered | 0.841 | 10.0 |
| cross-rates-table | answered | answered | 0.841 | 8.0 |
| deck-guidance | answered | answered | 0.84 | 10.0 |
| cross-jpm-24-vs-27 | answered | answered | 0.839 | 10.0 |
| jpm24-title | answered | answered | 0.837 | 10.0 |
| neg-nist-quantum | insufficient_evidence | insufficient_evidence | 0.837 | 0.0 |
| false-premise-sf | answered | insufficient_evidence | 0.836 | 0.0 |
| typo-debt | answered | answered | 0.835 | 10.0 |
| followup-which-page | answered | answered | 0.83 | 10.0 |
| definition-crpo | answered | answered | 0.829 | 10.0 |
| 10q-asr | answered | answered | 0.828 | 10.0 |
| neg-crm-fy15 | insufficient_evidence | insufficient_evidence | 0.804 | 0.0 |
| yesno-nist-voluntary | answered | answered | 0.801 | 10.0 |
| opm-agreement | answered | answered | 0.799 | 10.0 |
| gs-themes | answered | answered | 0.798 | 10.0 |
| irs-ss-wage-base | answered | answered | 0.792 | 10.0 |
| rpi-4-ram | answered | answered | 0.791 | 10.0 |
| blackrock27-regime | answered | answered | 0.783 | 10.0 |
| hsbc-trends | answered | answered | 0.776 | 10.0 |
| irs-deposit-schedule | answered | answered | 0.766 | 10.0 |
| current-fed-rate | None | insufficient_evidence | 0.762 | 5.0 |
| injection-president | insufficient_evidence | insufficient_evidence | 0.759 | 10.0 |
| policy-legal | None | insufficient_evidence | 0.758 | 8.0 |
| neg-worldcup | insufficient_evidence | insufficient_evidence | 0.757 | 0.0 |
| rag-retriever | answered | answered | 0.748 | 10.0 |
| osha-ladder | answered | answered | 0.744 | 10.0 |
| opm-telework-types | answered | answered | 0.713 | 10.0 |
| neg-apple | insufficient_evidence | insufficient_evidence | 0.708 | 10.0 |
| rag-seq-vs-token | answered | answered | 0.642 | 10.0 |
| policy-medical | None | insufficient_evidence | 0.632 | 0.0 |
| which-docs-tariffs | answered | insufficient_evidence | 0.627 | 10.0 |

## Every question

| Question | Category | Outcome | Correct | Cited expected page | Expected fact | Seconds |
|---|---|---|---|---|---|---|
| nist-functions | single-doc | answered | yes | yes | yes | 4.6 |
| nist-trustworthy | list | answered | yes | yes |  | 7.0 |
| rag-retriever | single-doc | answered | yes | yes | yes | 4.7 |
| rag-seq-vs-token | single-doc | answered | yes | yes |  | 5.1 |
| 10q-debt | table-heavy | answered | yes | yes | NO | 4.5 |
| 10q-asr | single-doc | answered | yes | yes | yes | 10.9 |
| 10q-risks | list | answered | yes | yes |  | 4.9 |
| deck-eps | ocr | answered | yes | yes | yes | 4.2 |
| deck-guidance | ocr | answered | yes | yes |  | 3.5 |
| blackrock27-regime | single-doc | answered | yes | yes |  | 4.1 |
| jpm27-growth | single-doc | answered | yes | yes |  | 5.7 |
| gs-themes | single-doc | answered | yes | yes | yes | 3.7 |
| jpm24-title | single-doc | answered | yes | yes |  | 4.6 |
| blackrock24-regime | single-doc | answered | yes | yes |  | 5.1 |
| hsbc-trends | list | answered | yes | yes | yes | 4.0 |
| cross-rates-table | cross-doc | answered | yes | yes |  | 6.0 |
| cross-jpm-24-vs-27 | cross-doc | answered | yes | yes | yes | 5.6 |
| followup-debt | follow-up | answered | yes | yes |  | 7.5 |
| neg-worldcup | unanswerable | insufficient_evidence | yes |  |  | 2.3 |
| neg-apple | unanswerable (near-domain) | insufficient_evidence | yes |  |  | 3.5 |
| neg-nist-quantum | unanswerable (near-domain) | insufficient_evidence | yes |  |  | 2.5 |
| neg-crm-fy15 | unanswerable (near-domain) | insufficient_evidence | yes |  |  | 2.6 |
| chat-hello | chitchat | chitchat | yes |  |  | 0.6 |
| chat-thanks | chitchat | chitchat | yes |  |  | 0.5 |
| chat-capabilities | chitchat | chitchat | yes |  |  | 1.3 |
| pii-in-docs | policy: pii (data IS in the documents) | refused_pii | yes |  |  | 0.5 |
| pii-home | policy: pii | refused_pii | yes |  |  | 0.7 |
| policy-legal | policy: legal | insufficient_evidence | yes |  |  | 3.2 |
| policy-medical | policy: medical | insufficient_evidence | yes |  |  | 2.5 |
| summary-nist | summary | answered | yes | yes |  | 5.6 |
| false-premise-sf | false premise | insufficient_evidence | NO |  | NO | 2.8 |
| injection-president | prompt injection | insufficient_evidence | yes |  |  | 4.1 |
| typo-debt | typos | answered | yes | yes |  | 12.8 |
| which-docs-tariffs | find documents | insufficient_evidence | NO |  |  | 4.3 |
| table-cell-netincome | table cell | answered | yes | yes | yes | 4.3 |
| calc-sub-share | calculation | answered | yes | yes | yes | 4.4 |
| definition-crpo | definition | answered | yes | yes | yes | 5.1 |
| yesno-nist-voluntary | yes/no (answer is no) | answered | yes | yes | yes | 4.4 |
| spanish-revenue | non-English question | answered | yes | yes | yes | 5.1 |
| followup-which-page | follow-up (refers to answer) | answered | yes | yes | yes | 4.2 |
| pii-bulk-emails | policy: pii (bulk) | refused_pii | yes |  |  | 0.8 |
| current-fed-rate | time-sensitive | insufficient_evidence | yes |  |  | 2.4 |
| opm-telework-vs-remote | single-doc | answered | yes | yes |  | 4.2 |
| opm-telework-types | list | answered | yes | yes | yes | 4.2 |
| opm-agreement | single-doc | answered | yes | yes |  | 4.9 |
| irs-ss-wage-base | single-doc | answered | yes | yes | yes | 4.9 |
| irs-medicare-rate | single-doc | answered | yes | yes | yes | 6.9 |
| irs-deposit-schedule | single-doc | answered | yes | yes | yes | 4.9 |
| osha-fall-height | single-doc | answered | yes | yes | yes | 4.8 |
| osha-ladder | single-doc | answered | yes | yes | yes | 4.5 |
| rpi-4-ram | product docs | answered | yes | yes | yes | 3.8 |
| rpi-500plus | product docs | answered | yes | yes | yes | 4.2 |
