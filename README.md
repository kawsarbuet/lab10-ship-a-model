# stationwatch: will this station run out of bikes?

Model card: [registry/v0002/MODEL_CARD.md](registry/v0002/MODEL_CARD.md)

Run (PowerShell): `$env:MODEL_ROOT="registry"; $env:MODEL_VERSION="v0002"; python -m stationwatch.serve`

## What it does
Stationwatch estimates the probability of a station running empty within the next hour, using eight station-hour features. A warning at probability >= 0.4 supports a human dispatcher; it is not an automatic dispatch system.

## How to run it
From the repository root, using a Conda-enabled terminal:

```powershell
conda env create -f environment.yml
conda activate lab10-ship-a-model
python -m pip install -e .
python -c "import sklearn, gradio, yaml; print('Imports OK')"
# Reproduce using the separate-output command below before replacing any reports.
$env:MODEL_ROOT="registry"
$env:MODEL_VERSION="v0002"
python -m stationwatch.serve
```

The archive includes two committed model versions and numerical reports. To reproduce without overwriting these versions, run the fixed sweep from a fresh clone with separate output directories:

```powershell
python -m stationwatch.cli sweep --config configs/base.yaml --registry-dir registry_recheck --runs-dir runs --reports reports_recheck
```

Compare the regenerated numerical reports and fingerprints with the archived reports. The default sweep appends new model versions if the registry already exists; for a clean default run, first move the existing `registry/` and `reports/` to a new backup directory outside the repository. Clear unintended `STATIONWATCH_*` overrides before running. Do not tune after inspecting test scores. See [SETUP_AND_SUBMISSION.md](SETUP_AND_SUBMISSION.md) for the Git workflow and fresh-clone checks. The published application evidence has been updated and the local training fingerprint now matches the archived model versions and final report. Full fresh-clone sweep verification remains a separate check.

```powershell
python -m ruff format --check .
python -m ruff check .
python -m pytest
```

The default command for recreating numerical reports (after backing up existing outputs if required) is:

```powershell
python -m stationwatch.cli sweep --config configs/base.yaml
```

## Configuration
A frozen `Config` validates settings at construction. Precedence (weakest first): defaults, YAML, `STATIONWATCH_*` environment variables, explicit CLI options. Unknown settings and invalid values fail clearly. Example: `python -m stationwatch.cli sweep --config configs/forest.yaml --threshold 0.4 --seed 42`. The sweep always compares both model families; the config provides shared settings and defaults. The grid uses C = 0.01, 0.1, 1.0 and forest depth = 3, 6, 10. `.env.example` documents environment variables; it is not automatically loaded. Set variables in the shell. Never commit `.env`. Use the same seed and threshold for exact reproduction.

## Data and split
`make_station_hours()` with default arguments produces 6,000 invented rows: 4,491 negatives and 1,509 positives. The original generator is unchanged. One stratified split (seed 42) produces 3,600 training, 1,200 validation and 1,200 test rows. All candidates and seed repeats use identical rows; the repeat changes model initialization only, not the split. The separate split test confirms that changing the split seed changes the fingerprint. The training fingerprint is SHA-256 of the sorted indexed training CSV (float format `%.10g`, UTF-8 encoding, explicit LF line endings). The previous discrepancy was diagnosed by serializing the same seed-42 training rows with LF and CRLF:

| Evidence | Training SHA-256 |
|---|---|
| Archived reports and registry / LF diagnostic | `6f47de3d3e25403405c6203dea5ad28f99f41db6866d73d6b5a30c82d28b4db0` |
| Earlier Windows sweep / CRLF diagnostic (historical) | `15d552254636bcba32c047f51a5e4476aacff8e6248326c5cd559cd551d8ee88` |

The diagnostic reproduced both hashes, confirming that platform-dependent CSV line endings caused the discrepancy. `src/stationwatch/data.py` now explicitly sets `lineterminator="\n"`. Local verification after the correction returned `True` for the fingerprint comparisons against v0001, v0002 and `reports/final.json`. The canonical seed-42 fingerprint is the LF hash above. No training records, model settings or archived model files needed to change for this correction. Historical hashes remain intact for traceability. The archived generator's SHA-256 matches `ORIGINAL_SHA256.txt` (an optional integrity reference).

To check the corrected fingerprint and split-seed repeatability from the repository root:

```powershell
python -c "from stationwatch.data import split_data, fingerprint; a=fingerprint(split_data(42)[0]); b=fingerprint(split_data(42)[0]); c=fingerprint(split_data(43)[0]); print('Fingerprint:', a); print('Same seed matches:', a==b); print('Different seed differs:', a!=c)"
```

The expected fingerprint is the canonical LF hash above, and both Boolean checks should return `True`. Full fresh-clone sweep reproduction remains to be verified.

## Experiments
Positive-class F1 is the selection metric because the majority classifier misses all empty stations despite high accuracy. Logistic regression uses training-only scaling. Random Forest uses 100 trees. The same 0.4 warning threshold applies throughout. Every run appends settings, split seed, training fingerprint, Git commit (or unknown), and validation metrics to `runs/runs.jsonl`. The current sweep is exported to `reports/results.csv`. No test score is logged during selection.

| Candidate | Validation accuracy | Positive F1 |
|---|---:|---:|
| Majority | 0.7483 | 0.0000 |
| Logistic C=0.01 | 0.8400 | 0.6779 |
| Logistic C=0.1 | 0.8400 | 0.6863 |
| Logistic C=1.0 | 0.8383 | 0.6830 |
| Forest depth=3 | 0.8300 | 0.6577 |
| Forest depth=6 | 0.8267 | 0.6698 |
| Forest depth=10 | 0.8317 | 0.6742 |

Logistic C=0.1 won by validation F1. Seeds 42, 43 and 44 on the same split yielded F1 0.6863 each; repeating seed 42 gave identical metrics. Treat candidates within the greater of seed range width or 0.005 F1 as practically tied: C=0.1 and C=1.0. The highest observed F1 breaks that tie, not a claim of statistical superiority. Test rows were scored once in the initial sweep, only for the chosen model.

| Final test measure | Value |
|---|---:|
| Accuracy | 0.8458 |
| F1 | 0.6912 |
| Precision | 0.6970 |
| Recall | 0.6854 |
| True negatives | 808 |
| False positives | 90 |
| False negatives | 95 |
| True positives | 207 |

See [final.json](reports/final.json), [results.csv](reports/results.csv) and [REPORT.md](REPORT.md).

### Experiment reconciliation

The previously reviewed run log contained 20 records: ten original records with code version `unknown`, and ten newer records with commit `7d5810641cc78347918a031aaae1ff8e298942a6`. All ten corresponding validation metric dictionaries match exactly, including the seed repeats. The archived CSV and final JSON carry `unknown` and the original LF fingerprint. The historical CRLF hash in the newer log is now explained by the line-ending diagnostic; the corrected local fingerprint matches both registry versions and final JSON. The newer log contains validation metrics only, so it cannot independently confirm the newer held-out test scores. The table above therefore reports the archived test results, not a newly verified test evaluation. Preserve the validation-selected winner and compare regenerated JSON, CSV, registry metadata and model cards from a fresh clone before claiming complete Python 3.12 reproduction. Historical log entries should not be edited.

## Versions
- v0001: runner-up logistic C=1.0, validation only.
- v0002: selected logistic C=0.1, validation and final test metrics.

Each version contains model.joblib, metadata.json and generated MODEL_CARD.md. Saves allocate a new directory, never overwrite existing ones. Loading checks SHA-256 before deserialization. Joblib uses pickle: **never load model files from other people or untrusted sources**, because deserialization can execute arbitrary code. A matching hash only verifies integrity against metadata, not authenticity. The metadata records library versions, data fingerprint and settings. Both archived model files match the SHA-256 values recorded in their metadata (verified directly from the ZIP). Their metadata carries the canonical LF fingerprint and code version `unknown` (permitted by the lab); the newer log alone does not establish that these model files were regenerated.

## Running the app
Set `MODEL_ROOT` and `MODEL_VERSION` as shown above; the app explicitly serves v0002 on port 7860. It returns the probability and a warning; validates all eight values, integer fields and bikes <= capacity. Bounds are chosen for this demo (temperature -40 to 55 C, rain 0 to 20 mm; other fields match the generator's domain). A nonexistent version gives a clear message listing available versions. [app_check.txt](reports/app_check.txt) now records local verification in Python 3.12.16 and Gradio 6.5.1, with all four required evidence items:

| Check | Recorded response |
|---|---|
| Startup | `Stationwatch serving v0002 at http://127.0.0.1:7860` |
| Valid prediction | Probability 0.8175 (81.75%); restocking warning |
| Invalid hour = 99 | `Input error: hour must be in range 5 to 22 and integral.` |
| Missing model v9999 | Missing-version error listing v0001 and v0002 |

Feature order: `hour, weekday, temp_c, rain_mm, capacity, bikes_now, event_nearby, minutes_since_restock`. The published evidence records valid input `8, 1, 18, 0, 23, 3, 0, 360` and invalid input `99, 1, 18, 0, 23, 3, 0, 360`. Local browser screenshots corroborate the prediction and invalid-hour response. The startup and missing-version messages and Gradio version are recorded in the published evidence file; they have not been independently rerun in this review. Restore `v0002` after testing `v9999`. The sweep creates `results.csv` and `final.json`; app evidence is captured separately.

For Windows CMD rather than PowerShell:

```cmd
set MODEL_ROOT=registry
set MODEL_VERSION=v0002
python -m stationwatch.serve
```

## Tests
The supplied test file contains ten test functions and twelve collected cases because the configuration precedence test has three parameter combinations. Coverage includes invalid settings, split sizes and disjoint rows, seed reproducibility, baseline comparison, tracking, versioned saving/loading, damaged model rejection, model card headings and application input validation (including missing input).

Earlier local terminal evidence confirms Python **3.12.16** in Conda environment `lab10-ship-a-model` and **12 passed in 16.68s**. The official environment requires Python 3.12, so the observed local version is compliant. The published application evidence records Gradio 6.5.1, matching the pinned version. Check all installed dependency pins with `python -m pip freeze`. Ruff format/lint and fresh-clone execution remain unverified in the supplied evidence; run all three checks from a fresh clone before submission.

The previously reviewed archive has seven commits and both model versions and all three required reports are tracked. However, the root commit added README and .gitignore; `bike_data.py` was added alone in the next commit. This differs from the instructor's first-commit requirement. Do not rewrite published history without checking with the instructor. The optional original checksum file is untracked. The instructor's generator is excluded from Ruff to preserve its bytes.

## Limitations
All rows are invented, not real station histories. No station IDs, temporal holdout, real weather drift, dispatch outcomes or probability calibration study. The test model missed 95 of 302 empty stations and raised 90 false alarms. Validate on real operations data before relying on it. The current results are for the supplied synthetic data and a fixed threshold, not proof of operational savings.
