"""Tests for annualizing overnight capacity costs."""

import pandas as pd
import pytest

from scripts.preprocess_capacity_costs import calculate_annual_cost


def _run(tmp_path, rows):
    input_file = tmp_path / "input.csv"
    output_file = tmp_path / "output.csv"
    pd.DataFrame(
        rows, columns=["scenario_key", "name", "var_name", "var_value"]
    ).to_csv(input_file, sep=";", index=False)
    calculate_annual_cost(input_file, output_file)
    return pd.read_csv(output_file, sep=";")


def test_capacity_cost_is_annuity_plus_fixom_per_component_lifetime(tmp_path):
    result = _run(
        tmp_path,
        [
            ("s1", "boiler", "lifetime", 20),
            ("s1", "boiler", "capacity_cost_overnight", 1000),
            ("s1", "boiler", "fixom_cost", 20),
            ("s1", "battery", "lifetime", 10),
            ("s1", "battery", "capacity_cost_overnight", 500),
            ("s1", "battery", "fixom_cost", 10),
            ("s1", "battery", "storage_capacity_cost_overnight", 200),
            ("s1", "battery", "storage_fixom_cost", 5),
        ],
    ).set_index(["name", "var_name"])["var_value"]

    # annuity = capex * wacc * (1 + wacc)^n / ((1 + wacc)^n - 1), wacc = 0.04
    # boiler:  1000 * 0.073582 + 20 = 93.5818
    assert result["boiler", "capacity_cost"] == pytest.approx(93.5818, abs=1e-4)
    # battery: 500 * 0.123291 + 10 = 71.6455
    assert result["battery", "capacity_cost"] == pytest.approx(71.6455, abs=1e-4)
    # battery: 200 * 0.123291 + 5 = 29.6582
    assert result["battery", "storage_capacity_cost"] == pytest.approx(
        29.6582, abs=1e-4
    )


def test_missing_costs_are_not_written_as_empty_values(tmp_path):
    # Empty cells would overwrite values from earlier datasets in the scenario
    result = _run(
        tmp_path,
        [
            ("s1", "tank", "lifetime", 40),
            ("s1", "tank", "storage_capacity_cost_overnight", 3793),
            ("s1", "tank", "storage_fixom_cost", 10.34),
        ],
    )

    assert list(result["var_name"]) == ["storage_capacity_cost"]
    assert result["var_value"].notna().all()
