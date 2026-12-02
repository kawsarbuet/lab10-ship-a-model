# Lab 10 completion guide (Windows PowerShell)

## 1. GitHub first commit (important): 
Create a new repository `lab10-ship-a-model`.

From the cloned `lab10-ship-a-model` folder: open the repository root in VS Code. Do not edit bike_data.py. 

## 2. First commit must contain only the original generator:
   ```powershell
   git status
   git clone https://github.com/kawsarbuet/lab10-ship-a-model
   git branch -M main
   cd lab10-ship-a-model
   git add bike_data.py
   git commit -m "Add unchanged instructor generator"
   git show --stat HEAD
   git push
   ```
## 3. Create the environment:
   ```powershell
   conda env create -f environment.yml
   conda activate lab10-ship-a-model
   python --version
   python -m pip install -e .
   python -m pip freeze
   ```
   Python must be 3.12. Confirm exact versions against the requirements. The proposed Ruff pin was not installable here; if needed install Ruff locally and update its pin to the exact installed version. Do not change the generator. Format and lint authored code:
   ```powershell
   python -m ruff format --check .
   python -m ruff format .
   python -m ruff check . --fix
   python -m ruff check .
   python -m pytest
   ```
   Resolve any remaining lint errors manually. Initial formatting/lint verification was not possible here.
## 4. Commit configuration, data and packaging first, then training and tracking:
   ```powershell
   git add .gitignore .env.example environment.yml requirements.txt requirements-dev.txt pyproject.toml configs/ src/stationwatch/__init__.py src/stationwatch/config.py src/stationwatch/data.py
   git commit -m "Add validated configuration and fixed data split"
   git push
   git add src/stationwatch/train.py src/stationwatch/tracking.py src/stationwatch/cli.py src/stationwatch/registry.py src/stationwatch/card.py
   git commit -m "Implement tracked sweep and versioned model registry"
   git push
   git add src/stationwatch/serve.py tests/
   git commit -m "Add Gradio service and automated tests"
   git push
   ```
## 5. Experiment Reproducibility and Model Verification
   The supplied registry/reports are preliminary actual results. Move them outside the repository to a NEW backup folder (never overwrite old models), then regenerate with the required Python version. Remove any inherited STATIONWATCH_* environment overrides first unless intentional.
   ```powershell
   New-Item -ItemType Directory ../lab10-preliminary-backup
   Move-Item registry,reports ../lab10-preliminary-backup/
   python -m stationwatch.cli sweep --config configs/base.yaml
   Get-Content reports/final.json
   ```
   Compare the regenerated training fingerprint, validation metrics, candidate rankings, seed repetitions and final test metrics against the committed results. Differences in timestamps, Git commit identifiers and output paths may be expected.

   Preserve the existing model versions if the numerical results and fingerprints are reproduced successfully. Do not select or tune models based on test scores. Document any unexpected differences transparently in README.md and REPORT.md.

## 6. Start and test the Gradio app:
   ```powershell
   $env:MODEL_ROOT="registry"
   $env:MODEL_VERSION="v0002"
   python -m stationwatch.serve
   ```
   Open http://127.0.0.1:7860. Enter 8, 1, 18, 0, 23, 3, 0, 360 in feature order. Record actual probability, start line, and the response when hour=99. Stop with Ctrl+C. Then run:
   ```powershell
   $env:MODEL_VERSION="v9999"
   python -m stationwatch.serve
   $env:MODEL_VERSION="v0002"
   ```
   Record the missing-version message and save all four required pieces of evidence in `reports/app_check.txt`. The current evidence records local application verification using the Gradio browser interface and terminal in the Conda environment (Python 3.12.16 and Gradio 6.5.1). It includes the application startup message, a valid prediction, an out-of-range input validation message, and a missing-model-version message. Repeat these checks from a fresh clone before final submission.

## 7. Commit results and both versions:
   ```powershell
   git add registry/ reports/ README.md REPORT.md SETUP_AND_SUBMISSION.md
   git commit -m "Record measured results and ship two model versions"
   git push
   git status
   git log --oneline
   git ls-files registry/ reports/
   ```
## 8. Fresh-Clone Verification and Reproducibility

Clone the GitHub repository into a separate directory and create a fresh Conda environment using `environment.yml`. Ensure Python 3.12 and the required pinned dependencies are installed.

Run all three mandatory quality checks:

```bash
python -m ruff format --check .
python -m ruff check .
python -m pytest
```

To verify experiment reproducibility without overwriting committed model versions or reports, execute the sweep using separate output directories:

```bash
python -m stationwatch.cli sweep --config configs/base.yaml --registry-dir registry_recheck --runs-dir runs --reports reports_recheck
```

Compare the regenerated training fingerprint, validation metrics, candidate rankings, seed repetitions and final test metrics with the archived results. Differences in timestamps, Git commit identifiers, version identifiers and output paths may be expected.

The default sweep regenerates numerical reports in `reports/` and appends new model versions to the registry. Preserve the committed artifacts and do not commit temporary verification directories.

Start the application using the committed model version `v0002` and verify all four required application evidence items. Document any unexpected discrepancies before claiming full reproducibility.

## 9. Final Submission and Compliance Checklist

Submit only the GitHub repository URL through Blackboard before the deadline. Ensure that the repository is publicly accessible or, if private, shared exclusively with the designated instructor.

Before submission, verify the following:

- [ ] Repository name is `lab10-ship-a-model`.
- [ ] At least five meaningful Git commits are present.
- [ ] First commit contains only the original `bike_data.py`, or the existing deviation is disclosed.
- [ ] Original `bike_data.py` remains unchanged.
- [ ] At least two committed model versions contain model files, metadata and model cards.
- [ ] Training fingerprints are consistent and reproducible.
- [ ] README.md follows the required heading structure and order.
- [ ] REPORT.md contains approximately 250–400 words.
- [ ] All three mandatory quality checks pass from a fresh clone.
- [ ] Experiment sweep reproduces the archived numerical results.
- [ ] `reports/app_check.txt` contains all four required application evidence items.
- [ ] `.gitignore` excludes `.env`, `runs/` and cache directories without excluding `registry/` or `reports/`.
- [ ] No credentials, passwords or access tokens exist in Git history.
- [ ] Local and remote Git repositories are synchronized.
- [ ] GitHub repository accessibility has been verified.

Neither Hugging Face deployment nor Docker containerization is required for this lab.

**Submission URL:** https://github.com/kawsarbuet/lab10-ship-a-model
