import pytest
from normalize_phone import normalize_phone


#  VALID CASES (3)
def test_valid_with_country_code():
    assert normalize_phone("+9779812345678") == "+9779812345678"


def test_valid_with_leading_zero():
    assert normalize_phone("09812345678") == "+9779812345678"


def test_valid_plain_10_digits():
    assert normalize_phone("9812345678") == "+9779812345678"


#  INVALID CASES (3)
def test_invalid_too_short():
    with pytest.raises(ValueError):
        normalize_phone("9812345")


def test_invalid_wrong_start():
    with pytest.raises(ValueError):
        normalize_phone("9612345678")


def test_invalid_random_string():
    with pytest.raises(ValueError):
        normalize_phone("abcdefg")


#  EDGE CASES (2)
def test_edge_spaces_and_dashes():
    assert normalize_phone("98-12 34-56 78") == "+9779812345678"


def test_edge_empty_string():
    with pytest.raises(ValueError):
        normalize_phone("")
