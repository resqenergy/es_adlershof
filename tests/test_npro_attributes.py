"""Tests for NPRO attributes per Cluster applied to NPRO scenario buildings."""

import pandas as pd

from scripts import get_demands_per_building as demands


def test_npro_attributes_override_all_subtypes_of_their_cluster(tmp_path, monkeypatch):
    pd.DataFrame(
        [
            ("Rechenzentrum", "Medien", 1000.0, 100),
            ("Büro", "Gewerbe", 1000.0, 100),
            ("Mehrfamilienhaus (ab 2002)", "Wohnen", 1000.0, 100),
        ],
        columns=["Cluster", "Übercluster", "Nutzfläche_m2_2035", "Nutzeinheiten_2035"],
    ).assign(Nutzfläche_m2_statusquo=500.0, Nutzeinheiten_statusquo=5).to_csv(
        tmp_path / "dist.csv", index=False
    )
    attributes_path = tmp_path / "npro_attributes.yaml"
    attributes_path.write_text(
        "Rechenzentrum:\n  annDemSpecHeat: 130\n"
        "Mehrfamilienhaus (ab 2002):\n  annDemSpecHeat: 50\n  shOption: both\n"
    )
    monkeypatch.setattr(demands, "AREAS_FORECAST_DIR", tmp_path)
    monkeypatch.setattr(demands, "NPRO_ATTRIBUTES_PATH", attributes_path)

    buildings = demands.get_npro_buildings("dist", "2035", "central")

    assert buildings["Rechenzentrum_existing"]["annDemSpecHeat"] == 130
    assert buildings["Rechenzentrum_new"]["annDemSpecHeat"] == 130
    assert buildings["Mehrfamilienhaus (ab 2002)"]["annDemSpecHeat"] == 50
    assert "annDemSpecHeat" not in buildings["Büro_existing"]
    assert "annDemSpecHeat" not in buildings["Büro_new"]
