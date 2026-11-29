import random
import pytest
from stdnum.gb import vat as stdnum_vat

from vatdisc.checksum import is_valid_vrn, check_digits
from vatdisc.normalise import compact_vat


@pytest.mark.parametrize("raw", ["GB 980 7806 84", "GB999999973", "GB245719348"])
def test_known_valid_examples(raw):
    # 980780684: python-stdnum docstring example; 999999973: widely used HMRC test format;
    # 245719348: example from the hmrc-vat-checker README.
    assert is_valid_vrn(compact_vat(raw))


@pytest.mark.parametrize("raw", ["802311781", "123456789", "GB12345678", "ABCDEFGHI", ""])
def test_known_invalid_examples(raw):
    assert not is_valid_vrn(compact_vat(raw))


def test_branch_number_uses_first_nine_digits():
    assert is_valid_vrn("980780684001")


def test_gd_ha_rules():
    assert is_valid_vrn("GD123") and not is_valid_vrn("GD600")
    assert is_valid_vrn("HA600") and not is_valid_vrn("HA100")


def test_generated_check_digits_both_schemes():
    for first7 in ["1234567", "7654321", "9999999"]:
        assert is_valid_vrn(first7 + check_digits(first7, "mod97"))
        assert is_valid_vrn(first7 + check_digits(first7, "9755"))


def test_agrees_with_python_stdnum_on_random_numbers():
    """Cross-check the implementation against an independent open-source one."""
    rng = random.Random(42)
    nums = [f"{rng.randrange(10**9):09d}" for _ in range(50_000)]
    disagreements = [n for n in nums if is_valid_vrn(n) != stdnum_vat.is_valid(n)]
    assert disagreements == []


def test_random_pass_rate_is_low():
    """Why the checksum is a useful filter: random strings rarely pass."""
    rng = random.Random(7)
    nums = [f"{rng.randrange(10**8, 10**9):09d}" for _ in range(100_000)]
    rate = sum(is_valid_vrn(n) for n in nums) / len(nums)
    assert 0.02 < rate < 0.04   # ~3/97
