import hashlib

from bike_data import TARGET, make_station_hours
from sklearn.model_selection import train_test_split


def split_data(seed):
    df = make_station_hours()
    train, rest = train_test_split(
        df, test_size=0.4, stratify=df[TARGET], random_state=seed
    )
    val, test = train_test_split(
        rest, test_size=0.5, stratify=rest[TARGET], random_state=seed
    )
    return train, val, test


def fingerprint(frame):
    payload = (
        frame.sort_index()
        .to_csv(
            index=True,
            float_format="%.10g",
            lineterminator="\n",
        )
        .encode("utf-8")
    )

    return hashlib.sha256(payload).hexdigest()
