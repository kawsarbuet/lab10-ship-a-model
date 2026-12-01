import os
from dataclasses import dataclass, fields
from pathlib import Path

import yaml


@dataclass(frozen=True)
class Config:
    seed: int = 42
    model_type: str = "logistic"
    c: float = 1.0
    n_estimators: int = 100
    max_depth: int = 6
    threshold: float = 0.4
    runs_dir: str = "runs"
    registry_dir: str = "registry"

    def __post_init__(self):
        import math

        for key in ("seed", "n_estimators", "max_depth"):
            value = getattr(self, key)
            if type(value) is not int or value < (0 if key == "seed" else 1):
                raise ValueError(f"Invalid {key}: expected integer in range")
        if self.seed >= 2**32:
            raise ValueError("Invalid seed: must be below 2**32")
        if self.model_type not in ("logistic", "forest"):
            raise ValueError("Invalid model_type: use logistic or forest")
        for key in ("c", "threshold"):
            value = getattr(self, key)
            if (
                type(value) not in (float, int)
                or not math.isfinite(value)
                or value <= 0
            ):
                raise ValueError(f"Invalid {key}: expected positive finite number")
        if self.threshold >= 1:
            raise ValueError("Invalid threshold: must be between 0 and 1")
        for key in ("runs_dir", "registry_dir"):
            if (
                not isinstance(getattr(self, key), str)
                or not getattr(self, key).strip()
            ):
                raise ValueError(f"Invalid {key}: expected nonempty folder")


def load_config(path=None, overrides=None):
    valid = {f.name: f.type for f in fields(Config)}
    values = {}

    def merge(mapping):
        if not isinstance(mapping, dict):
            raise ValueError("Settings must be a mapping")
        for key, value in mapping.items():
            if key not in valid:
                raise ValueError(f"Unknown setting: {key}")
            values[key] = value

    if path:
        merge(yaml.safe_load(Path(path).read_text(encoding="utf-8")) or {})
    for key, value in os.environ.items():
        if key.startswith("STATIONWATCH_"):
            name = key.removeprefix("STATIONWATCH_").lower()
            if name not in valid:
                raise ValueError(f"Unknown setting: {key}")
            try:
                merge({name: valid[name](value)})
            except ValueError as exc:
                raise ValueError(f"Invalid setting: {key}") from exc
    merge(overrides or {})
    return Config(**values)
