import hashlib
import json
import re
from importlib.metadata import version
from pathlib import Path

import joblib

from .card import render_card


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def versions(root):
    return sorted(
        p.name
        for p in Path(root).glob("v*")
        if p.is_dir() and re.fullmatch(r"v\d{4,}", p.name)
    )


def save_version(root, model, metadata):
    root = Path(root)
    root.mkdir(parents=True, exist_ok=True)
    number = max((int(v[1:]) for v in versions(root)), default=0) + 1
    while True:
        name = f"v{number:04d}"
        folder = root / name
        try:
            folder.mkdir()
            break
        except FileExistsError:
            number += 1
    path = folder / "model.joblib"
    joblib.dump(model, path, compress=3)
    meta = dict(
        metadata,
        version=name,
        model_sha256=digest(path),
        libraries={
            p: version(p)
            for p in ("numpy", "pandas", "scikit-learn", "joblib", "PyYAML", "gradio")
        },
    )
    (folder / "metadata.json").write_text(json.dumps(meta, indent=2), encoding="utf-8")
    (folder / "MODEL_CARD.md").write_text(render_card(meta), encoding="utf-8")
    return name


def load_version(root, name):
    available = versions(root)
    if name == "latest" and available:
        name = available[-1]
    if name not in available:
        raise ValueError(
            f"Model version {name} not found. "
            f"Available: {', '.join(available) or 'none'}"
        )
    folder = Path(root) / name
    meta = json.loads((folder / "metadata.json").read_text(encoding="utf-8"))
    path = folder / "model.joblib"
    if digest(path) != meta["model_sha256"]:
        raise ValueError(f"Model hash mismatch for {name}; refusing to load")
    return joblib.load(path), meta
