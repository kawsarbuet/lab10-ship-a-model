# Stationwatch v0002

## Intended use
Support a human dispatcher with a one-hour warning; not automatic dispatch.

## Model
logistic; warning threshold 0.4.
See metadata.json for complete settings and library versions.

## Data
6,000 invented station-hours; fixed stratified 60/20/20 split. Training fingerprint: `6f47de3d3e25403405c6203dea5ad28f99f41db6866d73d6b5a30c82d28b4db0`.

## Results
Validation baseline F1: 0.0000; accuracy: 0.7483.
Model validation F1: 0.6863; accuracy: 0.8400.
Validation missed empty stations: 92; false alarms: 100.
Test rows scored once for the chosen model. Test F1 0.6912, accuracy 0.8458, recall 0.6854, precision 0.6970. Missed empty stations: 95; false alarms: 90.

## Limits
No real stations, seasonal drift, station identifiers, live dispatch outcomes or calibration study. Do not interpret the probability as a validated real-world risk. Load only trusted, self-produced model files.
