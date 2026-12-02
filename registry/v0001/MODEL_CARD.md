# Stationwatch v0001

## Intended use
Support a human dispatcher with a one-hour warning; not automatic dispatch.

## Model
logistic; warning threshold 0.4.
See metadata.json for complete settings and library versions.

## Data
6,000 invented station-hours; fixed stratified 60/20/20 split. Training fingerprint: `6f47de3d3e25403405c6203dea5ad28f99f41db6866d73d6b5a30c82d28b4db0`.

## Results
Validation baseline F1: 0.0000; accuracy: 0.7483.
Model validation F1: 0.6830; accuracy: 0.8383.
Validation missed empty stations: 93; false alarms: 101.
Not evaluated on test rows.

## Limits
No real stations, seasonal drift, station identifiers, live dispatch outcomes or calibration study. Do not interpret the probability as a validated real-world risk. Load only trusted, self-produced model files.
