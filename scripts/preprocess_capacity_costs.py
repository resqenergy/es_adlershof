"""Module to calculate capacity costs from overnight capacity costs."""

from pathlib import Path
import pandas as pd

from utils.economics import annuity
from settings import DATASETS_DIR, RAW_DIR, logger
from utils.metadata import write_metadata

TECHNOLOGY_OUTPUT_DIR = DATASETS_DIR / "technology_capacity_cost"
TECHNOLOGY_OUTPUT_DIR.mkdir(exist_ok=True)

SOLAR_OUTPUT_DIR = DATASETS_DIR / "solar_thermal"
SOLAR_OUTPUT_DIR.mkdir(exist_ok=True)

WACC = 0.04


def calculate_annual_cost(
    input_file: Path, output_file: Path, scenario_key: str = "scenario_key"
) -> None:
    """Calculate capacity costs from overnight capacity costs."""
    # Read the costs and efficiencies
    df = pd.read_csv(input_file, sep=";")

    # Results list
    capacity_costs = []

    # Group by scenario and name (technology)
    # Exclude rows where scenario_key is ALL for the calculations
    calc_df = df[df[scenario_key] != "ALL"]
    grouped = calc_df.groupby([scenario_key, "name"])

    for (scenario, name), group in grouped:
        # Get values: ignore empty entries first, so that a duplicate row
        # without a value does not shadow a filled one
        filled = group[group["var_value"].notna() & (group["var_value"] != "")]
        duplicated = filled[filled.duplicated("var_name", keep=False)]
        if not duplicated.empty:
            logger.warning(
                f"Duplicate entries for {scenario}/{name}: "
                f"{sorted(duplicated['var_name'].unique())}. Using the first one."
            )
        var_values = filled.drop_duplicates("var_name").set_index("var_name")[
            "var_value"
        ]

        # Lifetime: lifetime
        lifetime = None
        if "lifetime" in var_values:
            val = var_values["lifetime"]
            if pd.notna(val) and val != "":
                lifetime = int(val)
        if lifetime is None:
            continue

        for suffix in ("", "storage_"):
            if f"{suffix}capacity_cost_overnight" not in var_values:
                continue
            val = var_values[f"{suffix}capacity_cost_overnight"]
            if pd.isna(val) or val == "":
                continue

            capex = float(val)
            ann_capex = annuity(capex, lifetime, WACC)

            # Add fix operational costs
            if f"{suffix}fixom_cost" not in var_values:
                continue
            val = var_values[f"{suffix}fixom_cost"]
            if pd.isna(val) or val == "":
                continue
            fixom = float(val)

            # Long format: only computed values are written, as empty cells
            # would overwrite values from datasets applied earlier
            capacity_costs.append(
                {
                    scenario_key: scenario,
                    "name": name,
                    "var_name": f"{suffix}capacity_cost",
                    "var_value": ann_capex + fixom,
                }
            )

    # Convert to DataFrame and save
    res_df = pd.DataFrame(capacity_costs)
    res_df.to_csv(output_file, index=False, sep=";")
    logger.info(f"Saved results to {output_file}")


if __name__ == "__main__":
    kww_input = DATASETS_DIR / "technology_cost" / "kww_technikkatalog.csv"
    kww_output = TECHNOLOGY_OUTPUT_DIR / "kww_technikkatalog_capacity_cost.csv"
    tech_input = DATASETS_DIR / "technology_data" / "cost.csv"
    tech_output = TECHNOLOGY_OUTPUT_DIR / "technology_cost.csv"
    solar_input = RAW_DIR / "solar_thermal" / "solar_thermal_parameters.csv"
    solar_output = SOLAR_OUTPUT_DIR / "solar_thermal_capacity_cost.csv"

    calculate_annual_cost(kww_input, kww_output, scenario_key="scenario")
    calculate_annual_cost(tech_input, tech_output, scenario_key="scenario")
    calculate_annual_cost(solar_input, solar_output)

    write_metadata(
        TECHNOLOGY_OUTPUT_DIR,
        script=__file__,
        description="Annualized capacity costs for district heating technologies, computed from overnight CAPEX, lifetime, WACC, and fixed O&M costs.",
        inputs=[kww_input],
        outputs=[kww_output],
        params={"wacc": WACC},
        sources=[],
    )
    write_metadata(
        TECHNOLOGY_OUTPUT_DIR,
        script=__file__,
        description="Annualized capacity costs for components.",
        inputs=[tech_input],
        outputs=[tech_output],
        params={"wacc": WACC},
        sources=[],
    )
    write_metadata(
        SOLAR_OUTPUT_DIR,
        script=__file__,
        description="Annualized capacity costs for solar thermal collectors, computed from overnight CAPEX, lifetime, WACC, and fixed O&M costs.",
        inputs=[solar_input],
        outputs=[solar_output],
        params={"wacc": WACC},
        sources=[],
    )
