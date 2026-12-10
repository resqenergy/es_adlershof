"""Tests for heat pump capacity potentials from low temperature potentials."""

import pandas as pd
import pytest

from scripts import calc_heat_waste_power as chwp


def test_thermal_power_is_percentile_of_heat_limit_in_mw():
    # LTP is ambient heat in MWh per hour; heat limit = ltp * cop / (cop - 1)
    ltp = pd.Series([3.0] * 19 + [30.0])
    cop = pd.Series([4.0] * 20)

    # heat limit: 19 x 4 MW, 1 x 40 MW -> 95th percentile = 4 + 0.05 * 36 = 5.8 MW
    assert chwp.calculate_thermal_power(ltp, cop, 95) == pytest.approx(5.8)


def test_thermal_power_uses_cop_per_timestep():
    ltp = pd.Series([3.0, 1.0])
    cop = pd.Series([4.0, 2.0])

    # heat limit = [4, 2] MW -> 100th percentile = 4 MW
    assert chwp.calculate_thermal_power(ltp, cop, 100) == pytest.approx(4.0)


def test_thermal_power_with_length_mismatch_raises():
    with pytest.raises(ValueError, match="length"):
        chwp.calculate_thermal_power(pd.Series([3.0, 1.0]), pd.Series([4.0]), 95)
