from app.evidence import split_units


def test_prose_is_split_into_sentences():
    assert split_units("Revenue was $11.6B [1]. Margin was 36.4% [2].") == [
        "Revenue was $11.6B [1].", "Margin was 36.4% [2]."]


def test_list_items_and_table_rows_are_single_units():
    answer = "Key risks:\n- Rates stay high [1]\n- AI spend slows [2]\n\n| A | B |\n|---|---|\n| x [1] | y |"
    units = split_units(answer)
    assert "- Rates stay high [1]" in units and "| x [1] | y |" in units
    assert "|---|---|" not in units
