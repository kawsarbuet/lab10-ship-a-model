import argparse
import json
from dataclasses import asdict, replace
from pathlib import Path

import pandas as pd

from .config import load_config
from .data import fingerprint, split_data
from .registry import save_version
from .tracking import code_version, log_run
from .train import fit_model, score


def sweep(config, reports="reports", save=True):
    dest = Path(reports)
    dest.mkdir(parents=True, exist_ok=True)
    train, val, test = split_data(config.seed)
    fp = fingerprint(train)
    rows = []
    models = {}

    def run(name, cfg, baseline=False):
        model = fit_model(cfg, train, baseline)
        metrics = score(model, val, cfg.threshold)
        record = dict(
            run=name,
            settings=asdict(cfg),
            fingerprint=fp,
            split_seed=config.seed,
            code_version=code_version(),
            validation=metrics,
        )
        log_run(cfg.runs_dir, record)
        rows.append(record)
        models[name] = model
        return record

    baseline = run("baseline", config, True)
    candidates = []
    for c in (0.01, 0.1, 1.0):
        candidates.append(
            run(f"logistic_c{c}", replace(config, model_type="logistic", c=c))
        )
    for depth in (3, 6, 10):
        candidates.append(
            run(
                f"forest_depth{depth}",
                replace(config, model_type="forest", max_depth=depth),
            )
        )
    best = max(candidates, key=lambda r: r["validation"]["f1"])
    cfg = replace(config, **best["settings"])
    repeat = run("repeat_same_seed", cfg)
    assert repeat["validation"] == best["validation"]
    repeats = [best["validation"]["f1"]]
    for offset in (1, 2):
        repeats.append(
            run(
                f"repeat_seed_{(cfg.seed + offset) % 2**32}",
                replace(cfg, seed=(cfg.seed + offset) % 2**32),
            )["validation"]["f1"]
        )
    low, high = min(repeats), max(repeats)
    tied = [
        r["run"]
        for r in candidates
        if best["validation"]["f1"] - r["validation"]["f1"] <= max(high - low, 0.005)
    ]
    # Winner is fixed before touching test labels. Repeats keep row IDs fixed.
    final = score(models[best["run"]], test, cfg.threshold)
    metadata = dict(
        best,
        baseline=baseline["validation"],
        test=final,
        seed_f1=repeats,
        seed_mean=sum(repeats) / 3,
        seed_range=[low, high],
        effectively_tied=tied,
    )
    if save:
        alternative = max(
            (r for r in candidates if r["run"] != best["run"]),
            key=lambda r: r["validation"]["f1"],
        )
        old = dict(alternative, baseline=baseline["validation"], test=None)
        first = save_version(config.registry_dir, models[alternative["run"]], old)
        second = save_version(config.registry_dir, models[best["run"]], metadata)
        metadata.update(comparison_version=first, shipped_version=second)
    pd.json_normalize(rows, sep=".").to_csv(dest / "results.csv", index=False)
    (dest / "final.json").write_text(json.dumps(metadata, indent=2), encoding="utf-8")
    print(json.dumps(metadata, indent=2))
    return metadata


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("command", choices=["sweep"])
    parser.add_argument("--config", default="configs/base.yaml")
    parser.add_argument("--reports", default="reports")
    parser.add_argument("--no-save", action="store_true")
    from dataclasses import fields

    from .config import Config

    for field in fields(Config):
        parser.add_argument(
            "--" + field.name.replace("_", "-"), type=field.type, default=None
        )
    args = vars(parser.parse_args())
    path = args.pop("config")
    reports = args.pop("reports")
    save = not args.pop("no_save")
    args.pop("command")
    try:
        config = load_config(path, {k: v for k, v in args.items() if v is not None})
        sweep(config, reports, save)
    except (ValueError, OSError) as exc:
        parser.error(str(exc))


if __name__ == "__main__":
    main()
