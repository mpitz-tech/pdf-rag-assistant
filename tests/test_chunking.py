from app.chunking import chunk_document, chunk_page, split_sentences
from app.pdf_extract import Page, _clean, remove_boilerplate


def _long_text(n_sentences=60):
    return " ".join(f"Sentence number {i} talks about topic {i % 7} in some detail." for i in range(n_sentences))


def test_short_page_stays_one_chunk():
    assert chunk_page("Q3 revenue grew 13% year over year.") == ["Q3 revenue grew 13% year over year."]


def test_long_page_respects_target_size():
    chunks = chunk_page(_long_text(), target=100, overlap=20, short_page=50)
    assert len(chunks) > 3
    assert all(len(c.split()) <= 110 for c in chunks)


def test_neighbouring_chunks_overlap():
    chunks = chunk_page(_long_text(), target=100, overlap=20, short_page=50)
    first_tail = chunks[0].split(".")[-2].strip()  # last full sentence of chunk 1
    assert first_tail in chunks[1]


def test_table_text_without_punctuation_is_cut_by_words():
    table = " ".join(str(n) for n in range(1000))
    assert all(len(p.split()) <= 300 for p in split_sentences(table))


def test_chunks_never_cross_pages_and_ids_carry_page():
    pages = [Page(1, _long_text()), Page(2, "Short page with enough words to be kept as one chunk.")]
    chunks = chunk_document("doc1", "Doc", pages)
    assert {c.page for c in chunks} == {1, 2}
    assert all(c.id.startswith(f"doc1:{c.page}:") for c in chunks)


def test_near_empty_pages_are_skipped():
    assert chunk_document("d", "Doc", [Page(1, "Table of Contents")]) == []


def test_boilerplate_repeated_on_most_pages_is_removed():
    pages = [f"Real content about {w}\nCONFIDENTIAL footer page {i}/4" for i, w in enumerate(["rates", "tariffs", "AI", "bonds"])]
    cleaned = remove_boilerplate(pages)
    assert all("footer" not in p for p in cleaned)
    assert all("Real content" in p for p in cleaned)


def test_hyphenated_line_breaks_are_rejoined():
    assert _clean("infor-\nmation retrieval") == "information retrieval"


def test_table_of_contents_dot_leaders_are_collapsed():
    assert _clean("Telework Agreement ............................ 8") == "Telework Agreement 8"
    assert _clean("Training . . . . . . . . 10") == "Training 10"
    assert _clean("Rates rose... then fell. U.S. growth was 2.5%.") == "Rates rose... then fell. U.S. growth was 2.5%."
