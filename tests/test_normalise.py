from vatdisc.normalise import (compact_vat, vrn_core, normalise_name,
                               normalise_postcode, postcode_outward)


def test_compact_vat_variants():
    assert compact_vat("GB 123 4567 89") == "123456789"
    assert compact_vat("gb123-4567-89") == "123456789"
    assert compact_vat("XI123456789") == "123456789"
    assert compact_vat("123.4567.89") == "123456789"
    assert compact_vat(None) == ""


def test_vrn_core():
    assert vrn_core("123456789001") == "123456789"
    assert vrn_core("123456789") == "123456789"


def test_brief_example_names_normalise_close():
    a = normalise_name("J Smith Building Services Ltd")
    b = normalise_name("J. Smith Building Svcs Limited")
    assert a == "J SMITH BUILDING SERVICES"
    assert b == "J SMITH BUILDING SVCS"     # abbreviation left for fuzzy matching


def test_name_ampersand_and_the():
    assert normalise_name("The Smith & Jones Company Limited") == "SMITH AND JONES"


def test_postcode():
    assert normalise_postcode(" sw1a 1aa ") == "SW1A1AA"
    assert postcode_outward("SW1A 1AA") == "SW1A"
    assert postcode_outward("M1 1AE") == "M1"
