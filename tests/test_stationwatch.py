import pytest

from stationwatch.config import Config, load_config
from stationwatch.data import fingerprint, split_data
from stationwatch.registry import load_version, save_version
from stationwatch.serve import predictor
from stationwatch.tracking import best_run, log_run
from stationwatch.train import fit_model, score


@pytest.fixture(scope="module")
def fitted():
    cfg = Config()
    train, val, _ = split_data(cfg.seed)
    model = fit_model(cfg, train)
    base = score(fit_model(cfg, train, True), val, cfg.threshold)
    metrics = score(model, val, cfg.threshold)
    from dataclasses import asdict

    return model, dict(
        settings=asdict(cfg),
        fingerprint=fingerprint(train),
        baseline=base,
        validation=metrics,
        test=None,
    )


@pytest.mark.parametrize(
    "env,override,expected", [(None, None, 0.2), ("0.3", None, 0.3), ("0.3", 0.5, 0.5)]
)
def test_precedence(tmp_path, monkeypatch, env, override, expected):
    path = tmp_path / "settings.yaml"
    path.write_text("threshold: 0.2\n")
    monkeypatch.delenv("STATIONWATCH_THRESHOLD", raising=False)
    if env is not None:
        monkeypatch.setenv("STATIONWATCH_THRESHOLD", env)
    assert (
        load_config(path, {} if override is None else {"threshold": override}).threshold
        == expected
    )


def test_bad_config(monkeypatch):
    with pytest.raises(ValueError, match="threshold"):
        Config(threshold=2)
    with pytest.raises(ValueError, match="Unknown setting"):
        load_config(overrides={"thresholdd": 0.2})
    monkeypatch.setenv("STATIONWATCH_SEEDD", "42")
    with pytest.raises(ValueError, match="Unknown setting"):
        load_config()


def test_split():
    a, b, c = split_data(42)
    assert (len(a), len(b), len(c)) == (3600, 1200, 1200)
    assert not set(a.index) & set(b.index)
    assert not set(a.index) & set(c.index)
    assert not set(b.index) & set(c.index)


def test_repeat():
    cfg = Config()
    a, b, _ = split_data(cfg.seed)
    c, d, _ = split_data(cfg.seed)
    assert fingerprint(a) == fingerprint(c)
    assert fingerprint(a) != fingerprint(split_data(43)[0])
    assert score(fit_model(cfg, a), b, cfg.threshold) == score(
        fit_model(cfg, c), d, cfg.threshold
    )


def test_baseline(fitted):
    _, meta = fitted
    assert meta["validation"]["f1"] > meta["baseline"]["f1"]


def test_tracking(tmp_path):
    log_run(tmp_path, {"validation": {"f1": 0.2}})
    log_run(tmp_path, {"validation": {"f1": 0.7}})
    assert best_run(tmp_path)["validation"]["f1"] == 0.7


def test_versions(tmp_path, fitted):
    model, meta = fitted
    first = save_version(tmp_path, model, meta)
    before = (tmp_path / first / "model.joblib").read_bytes()
    second = save_version(tmp_path, model, meta)
    assert (first, second) == ("v0001", "v0002")
    assert before == (tmp_path / first / "model.joblib").read_bytes()
    assert load_version(tmp_path, first)[1]["version"] == first
    assert load_version(tmp_path, "latest")[1]["version"] == second
    with pytest.raises(ValueError, match="v9999.*Available"):
        load_version(tmp_path, "v9999")


def test_corrupt(tmp_path, fitted):
    model, meta = fitted
    name = save_version(tmp_path, model, meta)
    path = tmp_path / name / "model.joblib"
    path.write_bytes(path.read_bytes() + b"corrupt")
    with pytest.raises(ValueError, match="hash mismatch"):
        load_version(tmp_path, name)


def test_card(tmp_path, fitted):
    model, meta = fitted
    name = save_version(tmp_path, model, meta)
    card = (tmp_path / name / "MODEL_CARD.md").read_text()
    for heading in ("Intended use", "Model", "Data", "Results", "Limits"):
        assert f"## {heading}" in card
    assert "baseline F1" in card


def test_app(fitted):
    model, meta = fitted
    predict = predictor(model, meta)
    good = predict(8, 1, 18, 0, 23, 3, 0, 360)
    p = float(good.split(": ")[1].split()[0])
    assert 0 <= p <= 1
    assert "Input error" in predict(99, 1, 18, 0, 23, 3, 0, 360)
    assert "Input error" in predict(None, 1, 18, 0, 23, 3, 0, 360)
    assert "Input error" in predict(8, 1, 18, 0, 23, 24, 0, 360)
