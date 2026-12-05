"""Wilson interval, tested against known values (every reported rate depends on it)."""

import pytest

from lab.stats import wilson


def test_zero_of_twenty():
    lo, hi = wilson(0, 20)
    assert lo == 0.0 and hi == pytest.approx(0.1611, abs=1e-3)


def test_twenty_of_twenty():
    lo, hi = wilson(20, 20)
    assert lo == pytest.approx(0.8389, abs=1e-3) and hi == 1.0


def test_half():
    lo, hi = wilson(10, 20)
    assert lo == pytest.approx(0.2993, abs=1e-3) and hi == pytest.approx(0.7007, abs=1e-3)


def test_one_of_twenty():
    lo, hi = wilson(1, 20)
    assert lo == pytest.approx(0.0089, abs=1e-3) and hi == pytest.approx(0.2361, abs=1e-3)


def test_symmetry_and_bounds():
    for k in range(21):
        lo, hi = wilson(k, 20)
        assert 0 <= lo <= k / 20 <= hi <= 1
        lo2, hi2 = wilson(20 - k, 20)
        assert lo == pytest.approx(1 - hi2) and hi == pytest.approx(1 - lo2)


def test_no_attempts():
    assert wilson(0, 0) == (0.0, 1.0)
