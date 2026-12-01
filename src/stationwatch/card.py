def render_card(meta):
    final = meta.get("test")
    result = "Not evaluated on test rows."
    if final is not None:
        result = (
            f"Test rows scored once for the chosen model. Test F1 {final['f1']:.4f}, "
            f"accuracy {final['accuracy']:.4f}, recall {final['recall']:.4f}, "
            f"precision {final['precision']:.4f}. "
            f"Missed empty stations: {final['fn']}; "
            f"false alarms: {final['fp']}."
        )
    settings = meta["settings"]
    baseline = meta["baseline"]
    validation = meta["validation"]
    return (
        f"# Stationwatch {meta['version']}\n\n"
        "## Intended use\n"
        "Support a human dispatcher with a one-hour warning; "
        "not automatic dispatch.\n\n"
        "## Model\n"
        f"{settings['model_type']}; warning threshold {settings['threshold']}.\n"
        "See metadata.json for complete settings and library versions.\n\n"
        "## Data\n"
        "6,000 invented station-hours; fixed stratified 60/20/20 split. "
        f"Training fingerprint: `{meta['fingerprint']}`.\n\n"
        "## Results\n"
        f"Validation baseline F1: {baseline['f1']:.4f}; "
        f"accuracy: {baseline['accuracy']:.4f}.\n"
        f"Model validation F1: {validation['f1']:.4f}; "
        f"accuracy: {validation['accuracy']:.4f}.\n"
        f"Validation missed empty stations: {validation['fn']}; "
        f"false alarms: {validation['fp']}.\n"
        f"{result}\n\n"
        "## Limits\n"
        "No real stations, seasonal drift, station identifiers, "
        "live dispatch outcomes or calibration study. "
        "Do not interpret the probability as a validated real-world risk. "
        "Load only trusted, self-produced model files.\n"
    )
