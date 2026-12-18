
import argparse
import hashlib
import json
from pathlib import Path

import joblib
import numpy as np
import pandas as pd


ROOT = Path(__file__).resolve().parent


def predict(frame):

    # --- Artifact integrity verification -------------------

    hashes = json.loads(
        (ROOT / 'integrity_hashes.json').read_text()
    )

    for filename, expected_hash in hashes.items():
        path = ROOT / filename

        if not path.is_file():
            raise ValueError(f'Missing artifact: {filename}')

        actual_hash = hashlib.sha256(
            path.read_bytes()
        ).hexdigest()

        if actual_hash != expected_hash:
            raise ValueError(
                f'Artifact checksum mismatch: {filename}'
            )

    # --- Load configuration --------------------------------

    metadata = json.loads(
        (ROOT / 'model_metadata.json').read_text()
    )

    conformal = json.loads(
        (ROOT / 'conformal.json').read_text()
    )

    config = json.loads(
        (ROOT / 'agent1_config.json').read_text()
    )

    if any(
        item.get('artifact_version') != 'v3'
        for item in (metadata, conformal, config)
    ):
        raise ValueError('Expected v3 artifacts')

    features = list(metadata['feature_columns'])
    window = int(metadata['window_size'])
    rul_cap = int(metadata['rul_cap'])

    # --- Input validation ----------------------------------

    required = ['Unit', 'Cycle'] + features

    if not set(required).issubset(frame.columns):
        raise ValueError('Missing required columns')

    g = (
        frame[required]
        .apply(pd.to_numeric, errors='raise')
        .sort_values('Cycle')
    )

    if not np.isfinite(g.to_numpy(dtype=float)).all():
        raise ValueError('Nonfinite input values')

    if g['Unit'].nunique() != 1:
        raise ValueError('Expected a single engine')

    if len(g) < window:
        raise ValueError('Insufficient engine history')

    cycles = g['Cycle'].to_numpy(dtype=float)
    unit = float(g['Unit'].iloc[0])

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

    raw_window = g[features].tail(window)

    # --- Final XGBoost point prediction --------------------

    scaler = joblib.load(
        ROOT / metadata['scaler_filename']
    )

    model = joblib.load(
        ROOT / metadata['model_filename']
    )

    X = scaler.transform(raw_window).astype(
        np.float32
    )[None, :, :]

    raw_pred = float(
        model.predict(X.reshape(1, -1))[0]
    )

    if not np.isfinite(raw_pred):
        raise ValueError('Nonfinite prediction')

    rul = float(np.clip(raw_pred, 0, rul_cap))

    # --- Five-fold model disagreement ----------------------

    fold_predictions = []

    for i in range(1, 6):
        bundle = joblib.load(
            ROOT / 'fold_models' / f'fold_{i}.joblib'
        )

        if list(bundle['feature_columns']) != features:
            raise ValueError('Fold feature mismatch')

        if int(bundle['window_size']) != window:
            raise ValueError('Fold window mismatch')

        if int(bundle['rul_cap']) != rul_cap:
            raise ValueError('Fold RUL cap mismatch')

        X_fold = bundle['scaler'].transform(
            raw_window
        ).astype(np.float32).reshape(1, -1)

        p = float(bundle['model'].predict(X_fold)[0])

        if not np.isfinite(p):
            raise ValueError('Nonfinite fold prediction')

        fold_predictions.append(
            float(np.clip(p, 0, rul_cap))
        )

    spread = float(
        np.std(fold_predictions, ddof=1)
    )

    # --- Smooth input-dependent difficulty -----------------

    centres = np.asarray(
        conformal['difficulty_centres'],
        dtype=float
    )

    sigmas = np.asarray(
        conformal['difficulty_sigma_values'],
        dtype=float
    )

    assert (
        len(centres) == len(sigmas)
        and len(centres) >= 2
        and np.all(np.diff(centres) > 0)
    )

    smooth_sigma = float(
        max(np.interp(rul, centres, sigmas), 1.0)
    )

    combined_sigma = smooth_sigma + spread

    # --- Normalized conformal interval ---------------------

    qhat = float(conformal['qhat'])
    half_width = qhat * combined_sigma

    lower = float(max(0.0, rul - half_width))
    upper = float(min(rul_cap, rul + half_width))

    # --- Agent 1 escalation rules --------------------------

    reason = []

    if lower <= float(config['warning_horizon']):
        reason.append(
            'lower_bound_below_warning_horizon'
        )

    if spread > float(config['spread_limit']):
        reason.append('high_uncertainty')

    # --- Output contract -----------------------------------

    return {
        'agent': 'Agent 1',
        'unit': int(unit),
        'cycle': int(cycles[-1]),
        'rul': rul,
        'lower': lower,
        'upper': upper,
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

