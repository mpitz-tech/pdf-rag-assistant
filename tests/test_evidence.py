from app.evidence import is_lead_in, remove_units, split_units


def test_prose_is_split_into_sentences():
    assert split_units("Revenue was $11.6B [1]. Margin was 36.4% [2].") == [
        "Revenue was $11.6B [1].", "Margin was 36.4% [2]."]


def test_list_items_and_table_rows_are_single_units():
    answer = "Key risks:\n- Rates stay high [1]\n- AI spend slows [2]\n\n| A | B |\n|---|---|\n| x [1] | y |"
    units = split_units(answer)
    assert "- Rates stay high [1]" in units and "| x [1] | y |" in units
    assert "|---|---|" not in units


def test_initials_do_not_end_a_sentence():
    assert split_units("Both see cuts, while J.P. Morgan expects fewer [1]. U.S. growth slows [2].") == [
        "Both see cuts, while J.P. Morgan expects fewer [1].", "U.S. growth slows [2]."]


def test_removing_a_table_row_keeps_the_table_whole():
    answer = "| A | B |\n|---|---|\n| keep [1] | x |\n| drop [2] | y |\n| keep2 [1] | z |"
    assert remove_units(answer, ["| drop [2] | y |"]) == "| A | B |\n|---|---|\n| keep [1] | x |\n| keep2 [1] | z |"


def test_list_lead_in_is_not_treated_as_a_claim():
    assert is_lead_in("The two types of telework are:")
    assert not is_lead_in("Telework has two types: situational and routine [1].")
    assert not is_lead_in("- situational (unscheduled) [1]")
