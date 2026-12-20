
# Shared, dataset-agnostic Agent 1 utilities (Revision 8 draft).
import numpy as np
import pandas as pd

def add_rul_target(df, cap=125):
    out = df.copy()
    out['RUL_true'] = out.groupby('Unit')['Cycle'].transform('max') - out['Cycle']
    out['RUL'] = out['RUL_true'].clip(0, cap)
    assert (out['RUL_true'] >= 0).all()
    assert (out.groupby('Unit')['RUL'].last() == 0).all()
    return out

def sample_endpoints(meta, n_per_engine, rng, min_end_cycle=1, short_cutoff=None):
    # One or more distinct endpoints per engine; optional guaranteed short CV history.
    # With min_end_cycle=WINDOW_SIZE and no short_cutoff this reproduces the FD001 policy.
    units = meta['Unit'].to_numpy()
    cycles = meta['End_Cycle'].to_numpy()
    idx = []
    for unit in np.sort(meta['Unit'].unique()):
        cand = np.flatnonzero((units == unit) & (cycles >= min_end_cycle))
        if not len(cand):
            raise ValueError(f'No eligible endpoint for engine {unit}')
        k = min(n_per_engine, len(cand))
        if short_cutoff is not None and k > 1:
            short = cand[cycles[cand] < short_cutoff]
            if len(short):
                first = int(rng.choice(short))
                idx.append(first)
                cand = cand[cand != first]
                k -= 1
        idx.extend(rng.choice(cand, size=k, replace=False).tolist())
    return np.asarray(idx, dtype=int)

def fit_smooth_difficulty(pred, actual, n_bins=5):
    pred, actual = np.asarray(pred, float), np.asarray(actual, float)
    assert len(pred) == len(actual) and len(pred) > 0
    assert np.isfinite(pred).all() and np.isfinite(actual).all()
    edges = np.unique(np.quantile(pred, np.linspace(0, 1, n_bins + 1)[1:-1]))
    bins = np.digitize(pred, edges)
    residual = np.abs(actual - pred)
    centres, sigmas, counts = [], [], []
    for i in range(len(edges) + 1):
        m = bins == i
        if m.any():
            centres.append(float(np.median(pred[m])))
            sigmas.append(max(float(residual[m].mean()), 1.0))
            counts.append(int(m.sum()))
    assert np.all(np.diff(centres) > 0)
    return np.asarray(centres), np.asarray(sigmas), counts

def smooth_sigma(pred, centres, values):
    return np.maximum(np.interp(np.asarray(pred, float), centres, values), 1.0)

def conformal_quantile(scores, alpha=0.10):
    s = np.sort(np.asarray(scores, float))
    assert len(s) and np.isfinite(s).all() and (s >= 0).all()
    rank = int(np.ceil((len(s) + 1) * (1 - alpha)))
    return (float(s[rank - 1]) if rank <= len(s) else np.inf), rank

def intervals(pred, sigma_values, qhat, cap=125):
    pred, sig = np.asarray(pred, float), np.asarray(sigma_values, float)
    assert pred.shape == sig.shape and np.isfinite(pred).all()
    assert np.isfinite(sig).all() and (sig > 0).all() and qhat >= 0
    return np.clip(pred - qhat * sig, 0, cap), np.clip(pred + qhat * sig, 0, cap)

def interval_metrics(y, lo, hi):
    y, lo, hi = map(lambda x: np.asarray(x, float), (y, lo, hi))
    assert y.shape == lo.shape == hi.shape and len(y)
    return {'PICP': float(np.mean((y >= lo) & (y <= hi))),
            'MPIW': float(np.mean(hi - lo))}

def coverage_by_band(y, lo, hi, bands=(0, 25, 50, 75, 100, 126)):
    y, lo, hi = map(np.asarray, (y, lo, hi))
    rows = []
    for a, b in zip(bands[:-1], bands[1:]):
        m = (y >= a) & (y < b)
        rows.append({'RUL_band': f'[{a},{b})', 'n': int(m.sum()),
                     **(interval_metrics(y[m], lo[m], hi[m]) if m.any()
                        else {'PICP': np.nan, 'MPIW': np.nan})})
    return pd.DataFrame(rows)

def agent1_output(unit, cycle, rul, lo, hi, spread, spread_limit,
                  warning_horizon=50, alpha=0.10):
    reason = []
    if lo <= warning_horizon:
        reason.append('lower_bound_below_warning_horizon')
    if spread > spread_limit:
        reason.append('high_uncertainty')
    return {'agent': 'Agent 1', 'unit': int(unit), 'cycle': int(cycle),
            'rul': float(rul), 'lower': float(lo), 'upper': float(hi),
            'coverage': float(1 - alpha), 'escalate': bool(reason), 'reason': reason}
