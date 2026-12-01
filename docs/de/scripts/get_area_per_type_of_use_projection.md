# Flächenprognose nach Nutzungsart

## Zweck

Projiziert die Nutzflächen und Nutzeinheiten je Gebäude-Cluster auf die Planungshorizonte 2035 und 2050, basierend auf Wachstumsfaktoren aus dem Bebauungsplan. Zusätzlich wird für 2050 ein Umschichtungseffekt modelliert: Gebäude der Baualtersklasse 1995–2001 werden vollständig auf die Klasse „ab 2002" übertragen.

## Eingaben

| Pfad | Inhalt |
|------|--------|
| `datasets/areas/total_area_and_units_central.csv` | Zusammengeführte Flächen (zentral, Status-quo) |
| `datasets/areas/total_area_and_units_low_temp_central.csv` | Zusammengeführte Flächen (Niedertemperatur, Status-quo) |
| `datasets/areas/total_area_and_units_decentral.csv` | Zusammengeführte Flächen (dezentral, Status-quo) |
| `raw/cluster/area_projection.json` | Cluster→Übercluster-Zuordnung, Bebauungsplan-Daten und Ausschöpfungsgrade |

## Ausgaben

Alle Ausgabedateien landen in `datasets/areas_forecast/`:

| Datei | Inhalt |
|-------|--------|
| `total_area_and_units_central_with_forecast.csv` | Flächenprognose für zentrale Versorgung |
| `total_area_and_units_low_temp_central_with_forecast.csv` | Flächenprognose für Niedertemperatur-Netz |
| `total_area_and_units_decentral_with_forecast.csv` | Flächenprognose für dezentrale Versorgung |

Jede Ausgabedatei enthält gegenüber den Eingaben zusätzliche Spalten:

| Spalte | Beschreibung |
|--------|-------------|
| `Übercluster` | Oberkategorie des Clusters (z. B. „Gewerbe", „Wohnen") |
| `Nutzfläche_m2_2035` | Projizierte Nutzfläche für 2035 \[m²\] |
| `Nutzeinheiten_2035` | Projizierte Nutzeinheiten für 2035 |
| `Nutzfläche_m2_2050` | Projizierte Nutzfläche für 2050 \[m²\] |
| `Nutzeinheiten_2050` | Projizierte Nutzeinheiten für 2050 |

## Parameter

Alle Parameter stehen in `raw/cluster/area_projection.json`:

- `cluster_to_uebercluster` — Zuordnung jedes Clusters zu einem Übercluster. Fehlt ein Cluster, bricht das Skript ab.
- `bebauungsplan` — verfügbare (`verfügbar`) und gebaute (`gebaut`) Fläche je Übercluster in m². Fehlt ein Übercluster, bricht das Skript ab.
- `ausschoepfungsgrad` — Anteil des Wachstumspotenzials, der je Jahr realisiert ist. Jedes Jahr erzeugt eigene Ausgabespalten; 2050 ist Pflicht.

Die verwendeten Werte stehen zusätzlich in `datasets/areas_forecast/metadata.json`.

## Algorithmus

1. Lädt die drei Flächen-CSVs aus `datasets/areas/` und die Parameter aus `raw/cluster/area_projection.json`.
2. Berechnet je Übercluster das Wachstumspotenzial: `verfügbar / gebaut - 1`.
3. Ordnet jedem Cluster über `cluster_to_uebercluster` einen Übercluster zu.
4. Berechnet die projizierten Flächen je Jahr aus `ausschoepfungsgrad`: `Nutzfläche_statusquo * (1 + Ausschöpfungsgrad * Wachstumspotenzial)`.
5. Führt für 2050 eine Umschichtung durch: Fläche und Einheiten von Einfamilienhäusern der Baualtersklasse 1995–2001 werden auf die Klasse „ab 2002" addiert, da diese Gebäude bis 2050 modernisiert oder ersetzt worden sind. Die Werte der alten Klasse werden auf 0 gesetzt.
6. Speichert die drei projizierten DataFrames als CSV in `datasets/areas_forecast/`.

## Abhängigkeiten

- **pandas** — Daten laden, transformieren und speichern.

## Ausführung

```bash
make areas_forecast
```

Setzt `make areas` als vorherigen Schritt voraus.
