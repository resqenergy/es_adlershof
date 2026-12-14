"""Project floor area and unit counts per building cluster per Ausschöpfungsgrad year using Bebauungsplan growth potential."""

import json

import pandas as pd

from settings import DATASETS_DIR, RAW_DIR
from utils.metadata import write_metadata

AREAS_DIR = DATASETS_DIR / "areas"
AREAS_FORECAST_DIR = DATASETS_DIR / "areas_forecast"
CONFIG_PATH = RAW_DIR / "cluster" / "area_projection.json"
TOPOLOGIES = ("central", "low_temp_central", "decentral")
UMSCHICHTUNG_YEAR = "2050"


def apply_growth(df, config):
    """Add projected Nutzfläche/Nutzeinheiten per Ausschöpfungsgrad year.

    Growth potential per Übercluster is verfügbar / gebaut - 1 (Bebauungsplan);
    each year realises its Ausschöpfungsgrad share of that potential.
    """
    if UMSCHICHTUNG_YEAR not in config["ausschoepfungsgrad"]:
        raise ValueError(
            f"ausschoepfungsgrad needs year {UMSCHICHTUNG_YEAR} for Umschichtung"
        )
    df = df.copy()

    df["Übercluster"] = df["Cluster"].map(config["cluster_to_uebercluster"])
    uebercluster = df["Übercluster"]
    unmapped = df.loc[uebercluster.isna(), "Cluster"].tolist()
    if unmapped:
        raise ValueError(f"Clusters missing in cluster_to_uebercluster: {unmapped}")

    potential_per_uebercluster = {
        name: plan["verfügbar"] / plan["gebaut"] - 1
        for name, plan in config["bebauungsplan"].items()
    }
    missing = sorted(set(uebercluster) - set(potential_per_uebercluster))
    if missing:
        raise ValueError(f"Übercluster missing in bebauungsplan: {missing}")
    potential = uebercluster.map(potential_per_uebercluster)

    for year, share in config["ausschoepfungsgrad"].items():
        factor = 1 + share * potential
        df[f"Nutzfläche_m2_{year}"] = df["Nutzfläche_m2_statusquo"] * factor
        df[f"Nutzeinheiten_{year}"] = (
            (df["Nutzeinheiten_statusquo"] * factor).round().astype(int)
        )

    # Umschichtung: buildings (1995–2001) are replaced by (ab 2002) of same type
    for old_cluster in df.loc[
        df["Cluster"].str.contains("(1995–2001)", regex=False), "Cluster"
    ].unique():
        new_cluster = old_cluster.replace("(1995–2001)", "(ab 2002)")
        old_mask = df["Cluster"] == old_cluster
        new_mask = df["Cluster"] == new_cluster
        if not new_mask.any():
            continue
        for column in (
            f"Nutzfläche_m2_{UMSCHICHTUNG_YEAR}",
            f"Nutzeinheiten_{UMSCHICHTUNG_YEAR}",
        ):
            df.loc[new_mask, column] += df.loc[old_mask, column].sum()
            df.loc[old_mask, column] = 0

    return df


def main():
    AREAS_FORECAST_DIR.mkdir(exist_ok=True)
    config = json.loads(CONFIG_PATH.read_text(encoding="utf-8"))

    inputs = [AREAS_DIR / f"total_area_and_units_{t}.csv" for t in TOPOLOGIES]
    outputs = [
        AREAS_FORECAST_DIR / f"total_area_and_units_{t}_with_forecast.csv"
        for t in TOPOLOGIES
    ]
    for input_path, output_path in zip(inputs, outputs):
        apply_growth(pd.read_csv(input_path), config).to_csv(output_path, index=False)

    write_metadata(
        AREAS_FORECAST_DIR,
        script=__file__,
        description=f"Floor area and unit counts per building cluster with growth projections to {', '.join(config['ausschoepfungsgrad'])}, derived from Bebauungsplan data.",
        inputs=[CONFIG_PATH, *inputs],
        outputs=outputs,
        params={
            "ausschoepfungsgrad": config["ausschoepfungsgrad"],
            "bebauungsplan": config["bebauungsplan"],
        },
    )


if __name__ == "__main__":
    main()
