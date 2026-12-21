"""Tests for melting raw technology CSV data into long format."""

import io

import pandas as pd

from scripts.prepare_technologies import melt_years_with_sources

RAW_CSV = """var_name;name;2025;2035;2050;unit;source_2025;source_2035;source_2050
efficiency;battery_large;0.9;0.91;0.92;;src_a;;"DEA; storage"
"""


def test_melt_years_with_sources_from_csv_headers():
    raw = pd.read_csv(io.StringIO(RAW_CSV), sep=";")

    result = melt_years_with_sources(raw)

    assert list(result["scenario"]) == [
        "scenario_2025",
        "scenario_2035",
        "scenario_2050",
    ]
    assert list(result["var_value"]) == [0.9, 0.91, 0.92]
    assert result["source"].tolist()[0] == "src_a"
    assert pd.isna(result["source"].tolist()[1])
    assert result["source"].tolist()[2] == "DEA; storage"
    assert set(result.columns) == {
        "var_name",
        "name",
        "unit",
        "var_value",
        "source",
        "scenario",
    }
