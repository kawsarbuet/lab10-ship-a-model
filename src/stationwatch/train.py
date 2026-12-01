from bike_data import FEATURES, TARGET
from sklearn.dummy import DummyClassifier
from sklearn.ensemble import RandomForestClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import (
    accuracy_score,
    confusion_matrix,
    f1_score,
    precision_score,
    recall_score,
)
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler


def fit_model(config, train, baseline=False):
    if baseline:
        model = DummyClassifier(strategy="most_frequent")
    elif config.model_type == "logistic":
        model = make_pipeline(
            StandardScaler(),
            LogisticRegression(C=config.c, max_iter=1000, random_state=config.seed),
        )
    else:
        model = RandomForestClassifier(
            n_estimators=config.n_estimators,
            max_depth=config.max_depth,
            random_state=config.seed,
            n_jobs=1,
        )
    return model.fit(train[FEATURES], train[TARGET])


def score(model, frame, threshold):
    y = frame[TARGET]
    pred = (model.predict_proba(frame[FEATURES])[:, 1] >= threshold).astype(int)
    tn, fp, fn, tp = confusion_matrix(y, pred, labels=[0, 1]).ravel()
    return dict(
        accuracy=float(accuracy_score(y, pred)),
        f1=float(f1_score(y, pred, zero_division=0)),
        precision=float(precision_score(y, pred, zero_division=0)),
        recall=float(recall_score(y, pred, zero_division=0)),
        tn=int(tn),
        fp=int(fp),
        fn=int(fn),
        tp=int(tp),
    )
