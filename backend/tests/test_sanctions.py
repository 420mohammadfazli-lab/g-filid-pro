"""Tests for the OFAC sanctions parser and lookup."""
from app.core.sanctions import SanctionsService, ADDRESS_RE


# A realistic fragment of an OFAC SDN row (remarks column holds the address).
SDN_SAMPLE_ROWS = [
    # Realistic: SDN remarks often contain multiple addresses.
    [
        "12345",                          # ent_num
        "EVIL FINANCE O.J.S.C.",          # SDN name
        "a.k.a. 'BAD BANK'",              # alt names
        "", "", "",
        # remarks (col index 5 in our reader leniently)
        "Digital Currency Address - XBT 149wzrF6qXXT7m7iWae2RyKrV словноFkJ; "
        "Digital Currency Address - XBT 389Sft4nJFkPGhbagk9FN4jXncA9piYTuU",
        "", "", "",
    ],
]


def _make_row(name: str, remarks: str):
    return ["1", name, "", "", "", remarks, "", "", ""]


def test_address_regex_matches_ofac_format():
    text = "Digital Currency Address - XBT 389Sft4nJFkPGhbagk9FN4jXncA9piYTuU"
    matches = ADDRESS_RE.findall(text)
    assert len(matches) == 1
    code, addr = matches[0]
    assert code.upper() == "XBT"
    assert addr == "389Sft4nJFkPGhbagk9FN4jXncA9piYTuU"


def test_address_regex_handles_comma_and_space():
    text = "Digital Currency Address - ETH, 0x7F19720A857F834887FC9A7bC0a0fBe7Fc7f8102"
    matches = ADDRESS_RE.findall(text)
    assert len(matches) == 1
    assert matches[0][0].upper() == "ETH"
    assert matches[0][1].lower().startswith("0x7f19720a")


def test_load_and_check_hit(tmp_path):
    csv_path = tmp_path / "sdn.csv"
    row = _make_row(
        "EVIL FINANCE O.J.S.C.",
        "Digital Currency Address - XBT 389Sft4nJFkPGhbagk9FN4jXncA9piYTuU",
    )
    csv_path.write_text(",".join(f'"{c}"' for c in row), encoding="utf-8")

    svc = SanctionsService()
    count = svc.load_from_file(csv_path)
    assert count == 1

    result = svc.check("389Sft4nJFkPGhbagk9FN4jXncA9piYTuU")
    assert result["sanctioned"] is True
    assert "EVIL FINANCE" in result["entity"]


def test_check_miss_returns_false(tmp_path):
    svc = SanctionsService()
    result = svc.check("1BvBMSEYstWetqTFn5Au4m4GFg7xJaNVN2")  # arbitrary
    assert result["sanctioned"] is False
    assert result["entity"] is None


def test_case_insensitive_lookup(tmp_path):
    csv_path = tmp_path / "sdn.csv"
    row = _make_row("X", "Digital Currency Address - ETH 0xABCDEF0123456789ABCDEF0123456789ABCDEF01")
    csv_path.write_text(",".join(f'"{c}"' for c in row), encoding="utf-8")

    svc = SanctionsService()
    svc.load_from_file(csv_path)
    # Lookup with different casing still hits.
    assert svc.check("0xabcdef0123456789abcdef0123456789abcdef01")["sanctioned"] is True
