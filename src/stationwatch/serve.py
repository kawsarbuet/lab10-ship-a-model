import math
import os

import pandas as pd
from bike_data import FEATURES

from .registry import load_version

LIMITS = [(5, 22), (0, 6), (-40, 55), (0, 20), (15, 35), (0, 35), (0, 1), (0, 719)]
INTEGER = {0, 1, 4, 5, 6, 7}


def predictor(model, meta):
    def predict(*values):
        if len(values) != 8:
            return "Input error: supply all eight values."
        clean = []
        for i, (name, value, (low, high)) in enumerate(
            zip(FEATURES, values, LIMITS, strict=True)
        ):
            try:
                value = float(value)
            except (ValueError, TypeError):
                return f"Input error: {name} is missing or not numeric."
            if (
                not math.isfinite(value)
                or not low <= value <= high
                or (i in INTEGER and not value.is_integer())
            ):
                return f"Input error: {name} must be in range {low} to {high}" + (
                    " and integral." if i in INTEGER else "."
                )
            clean.append(value)
        if clean[5] > clean[4]:
            return "Input error: bikes_now cannot exceed capacity."
        if clean[4] not in (15, 19, 23, 27, 35):
            return "Input error: capacity must be 15, 19, 23, 27 or 35."
        p = float(model.predict_proba(pd.DataFrame([clean], columns=FEATURES))[0, 1])
        decision = (
            "Warning: consider restocking"
            if p >= meta["settings"]["threshold"]
            else "No warning"
        )
        return f"Chance of running empty: {p:.4f} ({p:.2%}). {decision}."

    return predict


def main():
    import gradio as gr

    root = os.getenv("MODEL_ROOT", "registry")
    name = os.getenv("MODEL_VERSION", "v0002")
    try:
        model, meta = load_version(root, name)
    except (ValueError, OSError, KeyError) as exc:
        print(f"Startup error: {exc}", flush=True)
        return 1
    print(
        f"Stationwatch serving {meta['version']} at http://127.0.0.1:7860", flush=True
    )
    defaults = [8, 1, 18, 0, 23, 3, 0, 360]
    app = gr.Interface(
        fn=predictor(model, meta),
        inputs=[
            gr.Number(label=k, value=v) for k, v in zip(FEATURES, defaults, strict=True)
        ],
        outputs=gr.Textbox(label="Prediction"),
        title=f"Stationwatch — {meta['version']}",
    )
    app.launch(server_name="127.0.0.1", server_port=7860)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
