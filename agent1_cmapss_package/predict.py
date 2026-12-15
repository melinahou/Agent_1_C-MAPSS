
import argparse
import json
import hashlib

from pathlib import Path

import numpy as np
import pandas as pd
import joblib


ROOT = Path(__file__).resolve().parent


def predict(frame):

    # --- Verify Artifact Integrity -------------------------

    hashes = json.loads(
        (ROOT / 'integrity_hashes.json').read_text()
    )

    for filename, expected_hash in hashes.items():

        actual_hash = hashlib.sha256(
            (ROOT / filename).read_bytes()
        ).hexdigest()

        if actual_hash != expected_hash:
            raise ValueError(
                f'Artifact checksum mismatch: {filename}'
            )

    # --- Load Configuration --------------------------------

    metadata = json.loads(
        (ROOT / 'model_metadata.json').read_text()
    )

    conformal = json.loads(
        (ROOT / 'conformal.json').read_text()
    )

    config = json.loads(
        (ROOT / 'agent1_config.json').read_text()
    )

    features = metadata['feature_columns']
    window = metadata['window_size']
    rul_cap = metadata['rul_cap']

    # --- Input Validation ----------------------------------

    required = ['Unit', 'Cycle'] + features

    if not set(required).issubset(frame.columns):
        raise ValueError('Missing required columns')

    g = (
        frame[required]
        .apply(pd.to_numeric, errors='raise')
        .sort_values('Cycle')
    )

    if not np.isfinite(g.to_numpy()).all():
        raise ValueError('Nonfinite input values')

    if g.Unit.nunique() != 1:
        raise ValueError('Expected a single engine')

    if len(g) < window:
        raise ValueError('Insufficient engine history')

    cycles = g.Cycle.to_numpy()
    unit = float(g.Unit.iloc[0])

    if unit < 1 or unit != np.floor(unit):
        raise ValueError('Invalid engine identifier')

    if (
        np.any(cycles < 1)
        or np.any(cycles != np.floor(cycles))
        or not np.all(np.diff(cycles) == 1)
    ):
        raise ValueError(
            'Cycles must be positive consecutive integers'
        )

    # --- Load Model & Scaler -------------------------------

    scaler = joblib.load(
        ROOT / metadata['scaler_filename']
    )

    model = joblib.load(
        ROOT / metadata['model_filename']
    )

    X = scaler.transform(
        g[features].tail(window)
    ).astype(np.float32)[None, :, :]

    # --- RUL Prediction ------------------------------------

    raw = float(
        model.predict(X.reshape(1, -1))[0]
    )

    if not np.isfinite(raw):
        raise ValueError('Nonfinite prediction')

    rul = float(np.clip(raw, 0, rul_cap))

    # --- Normalized Conformal Interval ---------------------

    edges = np.asarray(
        conformal['difficulty_internal_edges'],
        dtype=float
    )

    sigma_values = np.asarray(
        conformal['difficulty_sigma_values'],
        dtype=float
    )

    bin_index = np.digitize(rul, edges)

    sigma = float(sigma_values[bin_index])

    half = conformal['qhat'] * sigma

    lower = max(0.0, rul - half)
    upper = min(float(rul_cap), rul + half)

    # --- Escalation Rules ----------------------------------

    reason = []

    if lower <= config['warning_horizon']:
        reason.append(
            'lower_bound_below_warning_horizon'
        )

    if upper - lower > config['max_width']:
        reason.append(
            'wide_prediction_interval'
        )

    # --- Agent 1 Output Contract ---------------------------

    return {
        'agent': 'Agent 1',
        'unit': int(unit),
        'cycle': int(cycles[-1]),
        'rul': float(rul),
        'lower': float(lower),
        'upper': float(upper),
        'coverage': float(config['nominal_coverage']),
        'escalate': bool(reason),
        'reason': reason
    }


if __name__ == '__main__':

    parser = argparse.ArgumentParser()

    parser.add_argument('csv')

    args = parser.parse_args()

    result = predict(pd.read_csv(args.csv))

    print(json.dumps(result, indent=2, allow_nan=False))

