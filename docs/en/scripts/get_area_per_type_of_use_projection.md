# Area forecast by usage type

## Purpose

Projects usable floor area and usage units per building cluster onto the planning horizons 2035 and 2050, based on growth factors derived from the zoning plan. For 2050, an additional reallocation effect is modeled: buildings of construction age class 1995–2001 are fully shifted to the "2002 and later" class.

## Inputs

| Path | Content |
|------|--------|
| `datasets/areas/total_area_and_units_central.csv` | Merged areas (central, status quo) |
| `datasets/areas/total_area_and_units_low_temp_central.csv` | Merged areas (low temperature, status quo) |
| `datasets/areas/total_area_and_units_decentral.csv` | Merged areas (decentral, status quo) |
| `raw/cluster/area_projection.json` | Cluster→super-cluster mapping, zoning plan data and Ausschöpfungsgrad per year |

## Outputs

All output files end up in `datasets/areas_forecast/`:

| File | Content |
|-------|--------|
| `total_area_and_units_central_with_forecast.csv` | Area forecast for central supply |
| `total_area_and_units_low_temp_central_with_forecast.csv` | Area forecast for low-temperature network |
| `total_area_and_units_decentral_with_forecast.csv` | Area forecast for decentral supply |

Each output file contains additional columns compared to the inputs:

| Column | Description |
|--------|-------------|
| `Übercluster` | Super-category of the cluster (e.g. "commercial", "residential") |
| `Nutzfläche_m2_2035` | Projected usable floor area for 2035 \[m²\] |
| `Nutzeinheiten_2035` | Projected usage units for 2035 |
| `Nutzfläche_m2_2050` | Projected usable floor area for 2050 \[m²\] |
| `Nutzeinheiten_2050` | Projected usage units for 2050 |

## Parameters

All parameters live in `raw/cluster/area_projection.json`:

- `cluster_to_uebercluster` — maps each cluster to a super-cluster (Übercluster). A missing cluster aborts the script.
- `bebauungsplan` — available (`verfügbar`) and built (`gebaut`) area per super-cluster in m², from the zoning plan (Bebauungsplan). A missing super-cluster aborts the script.
- `ausschoepfungsgrad` — Ausschöpfungsgrad (realisation share): share of the growth potential realised per year. Each year produces its own output columns; 2050 is required (reallocation).

The values used are also recorded in `datasets/areas_forecast/metadata.json`.

## Algorithm

1. Loads the three area CSVs from `datasets/areas/` and the parameters from `raw/cluster/area_projection.json`.
2. Computes the growth potential per super-cluster: `verfügbar / gebaut - 1`.
3. Assigns each cluster to a super-cluster via `cluster_to_uebercluster`.
4. Computes the projected areas per year in `ausschoepfungsgrad`: `Nutzfläche_statusquo * (1 + Ausschöpfungsgrad * growth potential)`.
5. Performs a reallocation for 2050: the area and units of single-family houses in the 1995–2001 construction age class are added to the "2002 and later" class, since these buildings will have been modernized or replaced by 2050. The values of the old class are set to 0.
6. Saves the three projected DataFrames as CSV in `datasets/areas_forecast/`.

## Dependencies

- **pandas** — loading, transforming, and saving data.

## Execution

```bash
make areas_forecast
```

Requires `make areas` as a preceding step.
