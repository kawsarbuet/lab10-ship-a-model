# Lab 10 completion guide (Windows PowerShell)

1. Extract into a new folder, open the repository root in VS Code. Do not edit bike_data.py. Verify its SHA-256 against ORIGINAL_SHA256.txt with `Get-FileHash bike_data.py`.
2. First commit must contain only the original generator:
   ```powershell
   git status
   git clone https://github.com/kawsarbuet/lab10-ship-a-model
   git branch -M main
   cd lab10-ship-a-model
   git init -b main
   git add bike_data.py
   git commit -m "Add unchanged instructor generator"
   git show --stat HEAD
   ```
3. Create the environment:
   ```powershell
   conda env create -f environment.yml
   conda activate lab10-ship-a-model
   python --version
   python -m pip install -e .
   python -m pip freeze
   ```
   Python must be 3.12. Confirm exact versions against the requirements. The proposed Ruff pin was not installable here; if needed install Ruff locally and update its pin to the exact installed version. Do not change the generator. Format and lint authored code:
   ```powershell
   python -m ruff format .
   python -m ruff check . --fix
   python -m ruff check .
   python -m pytest
   ```
   Resolve any remaining lint errors manually. Initial formatting/lint verification was not possible here.
4. Commit configuration, data and packaging first, then training and tracking:
   ```powershell
   git add .gitignore .env.example environment.yml requirements.txt requirements-dev.txt pyproject.toml configs/ src/stationwatch/__init__.py src/stationwatch/config.py src/stationwatch/data.py
   git commit -m "Add validated configuration and fixed data split"
   git add src/stationwatch/train.py src/stationwatch/tracking.py src/stationwatch/cli.py src/stationwatch/registry.py src/stationwatch/card.py
   git commit -m "Implement tracked sweep and versioned model registry"
   git add src/stationwatch/serve.py tests/
   git commit -m "Add Gradio service and automated tests"
   ```
5. The supplied registry/reports are preliminary actual results. Move them outside the repository to a NEW backup folder (never overwrite old models), then regenerate with the required Python version. Remove any inherited STATIONWATCH_* environment overrides first unless intentional.
   ```powershell
   New-Item -ItemType Directory ../lab10-preliminary-backup
   Move-Item registry,reports ../lab10-preliminary-backup/
   python -m stationwatch.cli sweep --config configs/base.yaml
   Get-Content reports/final.json
   ```
   The log records the current Git commit; the original build used unknown. Review the validation ranking, tie rule, seed repeats and final results. Update README and REPORT to match your actual outputs and remove preliminary wording only after verification. Do not change the winner based on test scores. If numbers differ, document the difference rather than hiding it.
6. Start and test the Gradio app:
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
   Record the missing-version message. Save all four pieces of evidence to reports/app_check.txt. The supplied evidence is from a real local API check here, not your own browser.
7. Commit results and both versions (unlike Lab 09, registry weights MUST be committed):
   ```powershell
   git add registry/ reports/ README.md REPORT.md LAB_GUIDE.md ORIGINAL_SHA256.txt
   git commit -m "Record measured results and ship two model versions"
   git status
   git log --oneline
   git ls-files registry/ reports/
   ```
8. Create a GitHub repository named lab10-ship-a-model (empty, no auto README). Add your actual remote and push:
   ```powershell
   git remote add origin https://github.com/YOUR_USERNAME/lab10-ship-a-model.git
   git push -u origin main
   ```
9. Fresh clone into a different folder. Create the environment from environment.yml on a clean machine or verify the same pinned environment. Run all three mandatory checks. To reproduce without overwriting the committed versions, run the same sweep in the fresh clone with `--registry-dir registry_recheck --runs-dir runs --reports reports_recheck`; compare numerical metrics, not path/commit/version metadata. The default command regenerates reports/ and appends versions; alternatively move registry/reports outside the clone first and use the default command. Repeat the app evidence separately. Do not commit the temporary reproduction folder. Start the committed model and test it.
10. Submit the GitHub URL only in Blackboard. Public, or private shared only with hossein.pourmodheji@humber.ca. Confirm accessibility. No Hugging Face or Docker needed. Ensure five meaningful commits, two versions, exact README headings, 250–400 word report, and no credentials in Git history.
