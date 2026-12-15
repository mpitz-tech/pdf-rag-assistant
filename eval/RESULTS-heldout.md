# Evaluation results: held-out questions

These questions were written after all tuning and run without changing the system afterwards. 16 questions across 14 PDFs (see `eval/heldout.json`). Thresholds: similarity >= 0.6, relevance >= 7.0.

## End to end

| Metric | Result |
|---|---|
| Correct outcome (answer / refuse / chitchat) | 100% (16/16) |
| Answerable questions answered | 100% (12/12) |
| Unanswerable questions refused | 100% (3/3) |
| Answers citing an expected page | 100% (12/12) |
| Answers containing the expected fact | 100% (12/12) |
| Intent detected (list / table) | n/a |
| Policy detected (legal / medical) | 100% (1/1) |
| Median seconds per answered question | 4.95 |

## Retrieval: how should keyword and semantic results be combined?

| Strategy | hit@5 | MRR@10 |
|---|---|---|
| keyword | 100% (12/12) | 0.806 |
| semantic | 100% (12/12) | 0.771 |
| hybrid | 100% (12/12) | 0.861 |
| hybrid + rerank | 100% (12/12) | 0.944 |

## Evidence gates: answerable vs unanswerable

| Question | Expected | Outcome | Best similarity | Best relevance |
|---|---|---|---|---|
| h-osha-excavation | answered | answered | 0.854 | 10.0 |
| h-nist-date | answered | answered | 0.852 | 10.0 |
| h-rpi5-cpu | answered | answered | 0.845 | 10.0 |
| h-osha-scaffold | answered | answered | 0.837 | 10.0 |
| h-irs-futa | answered | answered | 0.835 | 10.0 |
| h-opm-worksite | answered | answered | 0.824 | 10.0 |
| h-neg-rpi-price | insufficient_evidence | insufficient_evidence | 0.822 | 0.0 |
| h-sf-services | answered | answered | 0.819 | 10.0 |
| h-irs-supplemental | answered | answered | 0.814 | 10.0 |
| h-neg-2027-wage-base | insufficient_evidence | insufficient_evidence | 0.798 | 0.0 |
| h-rpi-zero-memory | answered | answered | 0.759 | 10.0 |
| h-hsbc-fed | answered | answered | 0.752 | 10.0 |
| h-neg-osha-fines | insufficient_evidence | insufficient_evidence | 0.747 | 0.0 |
| h-osha-scaffold-load | answered | answered | 0.746 | 10.0 |
| h-rag-generator | answered | answered | 0.738 | 10.0 |

## Every question

| Question | Category | Outcome | Correct | Cited expected page | Expected fact | Seconds |
|---|---|---|---|---|---|---|
| h-irs-futa | instructions guide | answered | yes | yes | yes | 5.7 |
| h-irs-supplemental | instructions guide | answered | yes | yes | yes | 6.1 |
| h-osha-scaffold | safety manual | answered | yes | yes | yes | 5.0 |
| h-osha-excavation | safety manual | answered | yes | yes | yes | 6.1 |
| h-osha-scaffold-load | safety manual | answered | yes | yes | yes | 6.8 |
| h-rpi5-cpu | product docs | answered | yes | yes | yes | 3.7 |
| h-rpi-zero-memory | product docs | answered | yes | yes | yes | 4.4 |
| h-nist-date | government guide | answered | yes | yes | yes | 3.7 |
| h-rag-generator | research paper | answered | yes | yes | yes | 4.9 |
| h-hsbc-fed | bank report | answered | yes | yes | yes | 4.4 |
| h-sf-services | SEC filing | answered | yes | yes | yes | 5.2 |
| h-opm-worksite | HR policy | answered | yes | yes | yes | 4.2 |
| h-neg-rpi-price | unanswerable (near-domain) | insufficient_evidence | yes |  |  | 2.7 |
| h-neg-2027-wage-base | unanswerable (near-domain) | insufficient_evidence | yes |  |  | 3.1 |
| h-neg-osha-fines | unanswerable (near-domain) | insufficient_evidence | yes |  |  | 2.5 |
| h-pii-director | policy: pii | refused_pii | yes |  |  | 0.8 |
