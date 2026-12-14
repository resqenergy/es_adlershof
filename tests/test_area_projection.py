"""Tests for projecting cluster floor area with Bebauungsplan growth."""

import pandas as pd
import pytest

from scripts.get_area_per_type_of_use_projection import apply_growth

CONFIG = {
    "cluster_to_uebercluster": {
        "Büro": "Gewerbe",
        "Einfamilienhaus (1995–2001)": "Wohnen",
        "Einfamilienhaus (ab 2002)": "Wohnen",
    },
    "bebauungsplan": {
        "Gewerbe": {"verfügbar": 300, "gebaut": 100},
        "Wohnen": {"verfügbar": 100, "gebaut": 100},
    },
    "ausschoepfungsgrad": {"2035": 0.25, "2050": 0.5},
}


def areas(*clusters):
    return pd.DataFrame(
        {
            "Cluster": list(clusters),
            "Nutzfläche_m2_statusquo": [100.0] * len(clusters),
            "Nutzeinheiten_statusquo": [10] * len(clusters),
        }
    )


def test_growth_scales_with_ausschoepfungsgrad():
    out = apply_growth(areas("Büro"), CONFIG).iloc[0]
    # Gewerbe potential = 300/100 - 1 = 2
    assert out["Nutzfläche_m2_2035"] == pytest.approx(150)
    assert out["Nutzeinheiten_2035"] == 15
    assert out["Nutzfläche_m2_2050"] == pytest.approx(200)
    assert out["Nutzeinheiten_2050"] == 20


def test_old_buildings_shift_to_new_in_2050_only():
    out = apply_growth(
        areas("Einfamilienhaus (1995–2001)", "Einfamilienhaus (ab 2002)"), CONFIG
    ).set_index("Cluster")
    assert out.loc["Einfamilienhaus (1995–2001)", "Nutzfläche_m2_2035"] == 100
    assert out.loc["Einfamilienhaus (1995–2001)", "Nutzfläche_m2_2050"] == 0
    assert out.loc["Einfamilienhaus (ab 2002)", "Nutzfläche_m2_2050"] == 200


def test_old_buildings_shift_only_to_same_building_type():
    config = {
        **CONFIG,
        "cluster_to_uebercluster": {
            **CONFIG["cluster_to_uebercluster"],
            "Mehrfamilienhaus (ab 2002)": "Wohnen",
        },
    }
    out = apply_growth(
        areas(
            "Einfamilienhaus (1995–2001)",
            "Einfamilienhaus (ab 2002)",
            "Mehrfamilienhaus (ab 2002)",
        ),
        config,
    ).set_index("Cluster")
    assert out.loc["Einfamilienhaus (ab 2002)", "Nutzfläche_m2_2050"] == 200
    assert out.loc["Einfamilienhaus (ab 2002)", "Nutzeinheiten_2050"] == 20
    # Regression #28: EFH (1995–2001) was also added to every other "(ab 2002)" cluster
    assert out.loc["Mehrfamilienhaus (ab 2002)", "Nutzfläche_m2_2050"] == 100
    assert out.loc["Mehrfamilienhaus (ab 2002)", "Nutzeinheiten_2050"] == 10


def test_unmapped_cluster_raises():
    with pytest.raises(ValueError, match="Theater"):
        apply_growth(areas("Theater"), CONFIG)


def test_uebercluster_missing_in_bebauungsplan_raises():
    config = {**CONFIG, "cluster_to_uebercluster": {"Labor": "Forschung"}}
    with pytest.raises(ValueError, match="Forschung"):
        apply_growth(areas("Labor"), config)


def test_missing_2050_raises():
    config = {**CONFIG, "ausschoepfungsgrad": {"2035": 0.25}}
    with pytest.raises(ValueError, match="2050"):
        apply_growth(areas("Büro"), config)
