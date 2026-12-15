import numpy as np

from app.search import BM25, rrf_fuse, tokenize, top_ranked

DOCS = [
    "Salesforce revenue grew 13% to $11.6 billion in the third quarter.",
    "The Federal Reserve held interest rates steady amid sticky inflation.",
    "Retrieval-augmented generation combines a retriever with a generator.",
    "Inflation expectations and interest rates drive bond yields.",
]


def test_tokenize_keeps_numbers_and_drops_stopwords():
    assert tokenize("What is the revenue of 11.6 billion?") == ["revenue", "11.6", "billion"]


def test_bm25_ranks_exact_term_match_first():
    bm25 = BM25(DOCS)
    assert bm25.search("salesforce revenue", 3)[0][0] == 0
    assert bm25.search("retrieval generator", 3)[0][0] == 2


def test_bm25_rare_terms_outweigh_common_ones():
    bm25 = BM25(DOCS)
    # "interest rates" appears in two docs; "sticky" in one, so that doc should win.
    assert bm25.search("sticky interest rates", 3)[0][0] == 1


def test_bm25_returns_nothing_for_unknown_terms():
    assert BM25(DOCS).search("zebra", 3) == []


def test_top_ranked_skips_zero_scores():
    assert top_ranked(np.array([0.0, 2.0, 1.0]), 5) == [(1, 2.0), (2, 1.0)]


def test_rrf_rewards_items_ranked_by_both_lists():
    keyword = [(1, 9.0), (2, 5.0), (3, 1.0)]
    semantic = [(4, 0.9), (2, 0.8), (1, 0.1)]
    fused = [idx for idx, _ in rrf_fuse([keyword, semantic])]
    assert fused[0] in (1, 2)           # both appear high in both lists
    assert set(fused) == {1, 2, 3, 4}
    assert fused.index(3) > fused.index(2)
