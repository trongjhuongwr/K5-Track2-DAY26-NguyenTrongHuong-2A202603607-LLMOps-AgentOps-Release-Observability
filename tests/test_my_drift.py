"""Unit tests tự viết cho Bonus B2: PSI đo drift đầu vào."""

import pytest

from lab.drift import drift_level, psi


def test_psi_identical_distributions_is_zero():
    dist = {"giao_tre": 0.4, "hang_hong": 0.3, "sai_dia_chi": 0.15, "hoan_tien": 0.1, "khac": 0.05}
    assert psi(dist, dist) == pytest.approx(0.0, abs=1e-12)


def test_psi_detects_missing_keys_and_shift():
    expected = {"giao_tre": 0.5, "hang_hong": 0.5}
    actual = {"giao_tre": 0.1, "hang_hong": 0.2, "hoan_tien": 0.7}
    val = psi(expected, actual)
    assert val > 0.2
    assert drift_level(val) == "drift"
