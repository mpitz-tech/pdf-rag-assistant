from app.policies import mask_pii
from app.shaping import parse_list, parse_table, structure


def test_masks_emails_and_international_phone_numbers():
    text, n = mask_pii("Contact Willem Sels willem.sels@hsbcpb.com +44 (0)207 860 5258 for details.")
    assert "hsbcpb.com" not in text and "860 5258" not in text
    assert n == 2


def test_masks_us_phone_formats_and_ssn():
    text, n = mask_pii("Call (212) 555-0199 or 212.555.0199. SSN 123-45-6789.")
    assert "555" not in text and "6789" not in text and n == 3


def test_leaves_figures_and_dates_alone():
    assert mask_pii("Three and nine months 2026 2025 2026 2025")[1] == 0
    original = "Revenue was $11.6 billion, up 13% in 2026; guidance $46.25 to $46.40 billion; 15.2B AWUs."
    assert mask_pii(original) == (original, 0)


def test_list_answer_becomes_items_with_citations():
    s = parse_list("The trends are:\n- Asia in the New World Order [2]\n- Climate Action [2][4]")
    assert s["intro"] == "The trends are:"
    assert s["items"][1] == {"text": "Climate Action", "citations": [2, 4]}


def test_table_answer_becomes_rows_keyed_by_column():
    md = "| Firm | Rates view | Source |\n|---|---|---|\n| **BlackRock** | Higher for longer | [1] |\n| JPM | Modest hikes | [3] |"
    s = parse_table(md)
    assert s["columns"] == ["Firm", "Rates view", "Source"]
    assert s["rows"][0]["Firm"] == "BlackRock"
    assert s["citations"] == [[1], [3]]


def test_factual_answers_have_no_structure():
    assert structure("Revenue was $11.6B [1].", "factual") is None
