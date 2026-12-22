"""R9.1: read-only FD004 development/calibration failure analysis.

Requires pandas, numpy and matplotlib. No model fitting, test data, or model
inference. Uses only train_FD004.txt, the saved development OOF/calibration
tables, and the original frozen preprocessing state. Outputs to a NEW directory.
"""
import argparse
import hashlib
import io
import json
from pathlib import Path
import zipfile

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

CASES = [17, 105, 185]
PLOT_SENSORS = ['Sensor_4', 'Sensor_11', 'Sensor_15']
TRAIN_SHA = '27ef6160b6a1dcb2613a88de9c239f763b223f02cdc41dc5cdedc5dc189b6218'
FROZEN = 'fd004_frozen_draft/'
CV = 'CV_results/'

def sha(b):
    return hashlib.sha256(b).hexdigest()

def git_blob(b):
    return hashlib.sha1(f'blob {len(b)}\0'.encode() + b).hexdigest()

def main(train, results, out):
    train, results, out = map(Path, (train, results, out))
    if train.name != 'train_FD004.txt':
        raise ValueError('Only train_FD004.txt is accepted.')
    if out.exists():
        raise FileExistsError('Use a new output directory; no overwrite.')
    if results.is_dir() and out.resolve().is_relative_to((results / FROZEN).resolve()):
        raise ValueError('Never write inside the frozen artifact directory.')
    tb = train.read_bytes()
    assert sha(tb) == TRAIN_SHA, 'Training file differs from approved source'
    archive = zipfile.ZipFile(results) if results.is_file() else None
    def read(path):
        return archive.read(path) if archive else (results / path).read_bytes()
    def load(path): return json.loads(read(path))
    def frame(path): return pd.read_csv(io.BytesIO(read(path)), float_precision='round_trip')

    manifest = load(FROZEN + 'integrity_hashes.json')
    assert len(manifest) == 23
    for name, digest in manifest.items():
        assert sha(read(FROZEN + name)) == digest, name
    frozen_meta = load(FROZEN + 'run_metadata.json')
    assert frozen_meta['training_sha256'] == TRAIN_SHA
    assert not frozen_meta['official_test_accessed']
    assert frozen_meta['model']['name'] == 'LSTM / tuned 2'
    state = load(FROZEN + 'final/normalizer.json')
    meta = load(FROZEN + 'final/metadata.json')
    conf = load(FROZEN + 'conformal.json')
    dev_ids = set(frozen_meta['development_units'])
    cal_ids = set(frozen_meta['calibration_units'])
    assert len(dev_ids) == 199 and len(cal_ids) == 50 and not dev_ids & cal_ids
    assert set(state['fit_units']) == dev_ids
    assert set(CASES) <= cal_ids
    assert meta['window'] == 30
    W = meta['window']
    oof_path = CV + 'difficulty_oof_predictions.csv'
    cal_path = CV + 'calibration_endpoints.csv'
    # Match the saved Revision 8 source files on GitHub (read and verified).
    assert git_blob(read(oof_path)) == '3e6302f76c5af5ab5880e9abdae936c6a00b87a1'
    assert git_blob(read(cal_path)) == '488c4e9042cbacc5790c91d2b28fe8d272b96f79'
    oof, cal = frame(oof_path), frame(cal_path)
    assert len(oof) == 1990 and set(oof.Unit) == dev_ids
    assert not oof.duplicated(['Unit', 'End_Cycle']).any()
    assert (oof.groupby('Unit').size() == 10).all()
    assert len(cal) == 50 and set(cal.Unit) == cal_ids and cal.Unit.is_unique
    high = oof[oof.Predicted_RUL >= 115]
    high_error = high.Predicted_RUL - high.Actual_RUL
    critical_high = high[high.Actual_RUL <= 50]
    oof_summary = {
        'OOF_Endpoints': len(oof), 'Development_Engines': oof.Unit.nunique(),
        'Critical_OOF_Endpoints': int((oof.Actual_RUL <= 50).sum()),
        'Predicted_RUL_GE_115': len(high), 'Engines_With_Prediction_GE_115': high.Unit.nunique(),
        'Pred_GE_115_Actual_LE_50': len(critical_high),
        'Min_Actual_RUL_When_Pred_GE_115': high.Actual_RUL.min(),
        'Max_Overestimate_When_Pred_GE_115': high_error.max(),
    }
    # Reconstruct regime assignments and sensor transformations from frozen state;
    # no KMeans fit, no recalibration.
    op, sensors = state['op_cols'], state['sensor_cols']
    cols = ['Unit', 'Cycle'] + op + sensors
    raw = pd.read_csv(io.BytesIO(tb), sep=r'\s+', names=cols, header=None)
    assert len(raw) == 61249 and raw.Unit.nunique() == 249
    assert set(raw.Unit) == dev_ids | cal_ids
    assert not raw.duplicated(['Unit', 'Cycle']).any()
    raw = raw.sort_values(['Unit', 'Cycle']).reset_index(drop=True)
    raw['RUL'] = raw.groupby('Unit').Cycle.transform('max') - raw.Cycle
    ops = (raw[op].to_numpy(dtype=float) - state['op_mean']) / state['op_std']
    centres = np.asarray(state['centres'])
    reg = np.argmin(((ops[:, None, :] - centres[None, :, :]) ** 2).sum(axis=2), axis=1)
    raw['Regime'] = reg
    norm = raw.copy()
    values = raw[sensors].to_numpy(dtype=float, copy=True)
    for k in range(len(centres)):
        m = reg == k
        values[m] = (values[m] - np.array(state['mean'][str(k)])) / np.array(state['scale'][str(k)])
    norm[sensors] = values
    dev = norm[norm.Unit.isin(dev_ids)]
    assert dev.Regime.value_counts().sort_index().to_dict() == {
        int(k): v for k, v in state['regime_counts'].items()}
    # Verify endpoint true RUL values against the source before analysis.
    life = raw.groupby('Unit').Cycle.max()
    for data in [cal, oof]:
        truth = np.minimum(meta['rul_cap'], data.Unit.map(life) - data.End_Cycle)
        np.testing.assert_array_equal(truth, data.Actual_RUL)
    ad = {r['unit']: r for r in load(CV + 'agent1_calibration_outputs.json')}
    case_rows, sensor_rows, regime_rows = [], [], []
    windows = {}
    for u in CASES:
        c = cal.loc[cal.Unit == u].iloc[0]
        end, true = int(c.End_Cycle), int(c.Actual_RUL)
        history = norm[(norm.Unit == u) & (norm.Cycle <= end)]
        win = history.tail(W)
        assert len(win) == W and win.Cycle.iloc[-1] == end
        windows[u] = win
        # Comparison: exactly one full window per development engine ending
        # at the same actual RUL; descriptive diagnostic, not model selection.
        refs = []
        for unit, g in dev.groupby('Unit'):
            e = int(life[unit]) - true
            w = g.loc[g.Cycle.between(e - W + 1, e)]
            if len(w) == W:
                refs.append(w)
        assert len(refs) == 199
        feats = meta['features']
        ref_means = pd.DataFrame([w[feats].mean() for w in refs])
        ref_changes = pd.DataFrame([w[feats].tail(10).mean() - w[feats].head(10).mean() for w in refs])
        for sensor in feats:
            early, late = win[sensor].head(10).mean(), win[sensor].tail(10).mean()
            ch = late - early
            changes = ref_changes[sensor]
            means = ref_means[sensor]
            sensor_rows.append({
                'Unit': u, 'Sensor': sensor, 'Matched_Development_Engines': len(refs),
                'Case_Mean': win[sensor].mean(), 'Dev_Mean_Median': means.median(),
                'Dev_Mean_P05': means.quantile(.05), 'Dev_Mean_P95': means.quantile(.95),
                'First_10_Mean': early, 'Last_10_Mean': late, 'Change_Last10_Minus_First10': ch,
                'Dev_Change_Min': changes.min(), 'Dev_Change_P05': changes.quantile(.05),
                'Dev_Change_Median': changes.median(), 'Dev_Change_P95': changes.quantile(.95),
                'Dev_Change_Max': changes.max(),
                'Outside_Dev_Change_Range': bool(ch < changes.min() or ch > changes.max())
            })
        cc = win.Regime.value_counts().reindex(range(6), fill_value=0)
        hc = history.Regime.value_counts().reindex(range(6), fill_value=0)
        rc = pd.concat(refs).Regime.value_counts().reindex(range(6), fill_value=0)/len(refs)
        for k in range(6):
            regime_rows.append({'Unit': u, 'Regime': k, 'History_Count': int(hc[k]),
                                'Window_Count': int(cc[k]), 'Matched_Dev_Mean_Count': rc[k]})
        row = c.to_dict()
        row.update({'Lifetime': int(life[u]), 'Endpoint_Regime': int(win.Regime.iloc[-1]),
                    'Escalate': bool(ad[u]['escalate']), 'Reasons': ';'.join(ad[u]['reason']),
                    'Overestimate': c.Predicted_RUL - c.Actual_RUL,
                    'Matched_Development_Engines': len(refs)})
        case_rows.append(row)

    # Raw and normalized evidence for the same-regime transition in unit 185.
    r185 = raw[(raw.Unit == 185) & raw.Cycle.isin([196,197])].sort_values('Cycle')
    n185 = norm.loc[r185.index]
    assert len(r185) == 2 and r185.Regime.nunique() == 1
    transition = []
    for c in op + sensors:
        aa, bb = r185[c].to_numpy()
        na, nb = n185[c].to_numpy()
        transition.append({'Variable': c, 'Raw_196': aa, 'Raw_197': bb, 'Raw_Delta': bb-aa,
                           'Normalized_196': na if c in sensors else None,
                           'Normalized_197': nb if c in sensors else None,
                           'Normalized_Delta': nb-na if c in sensors else None,
                           'Regime': int(r185.Regime.iloc[0])})

    out.mkdir(parents=True, exist_ok=False)
    pd.DataFrame([oof_summary]).to_csv(out/'r91_oof_summary.csv', index=False)
    pd.DataFrame(case_rows).to_csv(out/'r91_case_summary.csv', index=False)
    pd.DataFrame(sensor_rows).to_csv(out/'r91_sensor_change_summary.csv', index=False)
    pd.DataFrame(regime_rows).to_csv(out/'r91_regime_counts.csv', index=False)
    pd.DataFrame(transition).to_csv(out/'r91_unit185_transition.csv', index=False)
    np.testing.assert_allclose(np.array([conf['qhat']]), [2.446385048171081])

    # One publication-style multipanel figure, no information after the endpoint.
    plt.rcParams.update({'figure.figsize':(6,4),'axes.titlesize':13,'axes.labelsize':11,
                         'xtick.labelsize':10,'ytick.labelsize':10,
                         'legend.fontsize':9,'grid.alpha':.3,'savefig.dpi':300})
    fig, axs = plt.subplots(2, 2, figsize=(6, 4))
    ax = axs[0,0]
    mat = np.array([windows[u].Regime.value_counts().reindex(range(6),fill_value=0).values for u in CASES])
    im = ax.imshow(mat, cmap='Blues', vmin=0, vmax=10, aspect='auto')
    ax.set_xticks(range(6), labels=range(6)); ax.set_yticks(range(3), labels=[str(u) for u in CASES])
    for i in range(3):
        for j in range(6):
            ax.text(j,i,str(mat[i,j]),ha='center',va='center',fontsize=9,
                    color='white' if mat[i,j]>6 else 'black')
    ax.set(title='(a) Window regimes',xlabel='Regime',ylabel='Unit')
    colors = ['#0072B2','#D55E00','#009E73']
    for ax,u,label in zip(axs.flat[1:],CASES,['b','c','d']):
        w = windows[u]
        for s,col in zip(PLOT_SENSORS,colors):
            ax.plot(w.Cycle,w[s],color=col,lw=1.15,label=s.replace('Sensor_','S'))
        if u == 185:
            ax.axvline(197, color='0.25', linestyle='--',linewidth=1)
        ax.axhline(0,color='0.65',lw=.6)
        ax.set(title=f'({label}) Unit {u}',xlabel='Cycle',ylabel='Sensor z-score')
        ax.set_ylim(-4,4)
        ax.set_yticks([-4,0,4])
        ax.grid(alpha=.3)
    handles, labels = axs[0,1].get_legend_handles_labels()
    fig.legend(handles,labels,ncol=3,loc='upper center',frameon=False,bbox_to_anchor=(.5,1.005))
    fig.tight_layout(rect=(0,0,1,.93),pad=.7,w_pad=1,h_pad=.8)
    for ext in ['png','pdf','svg']:
        fig.savefig(out/f'r91_case_analysis.{ext}', dpi=300)
    plt.close(fig)
    # Recheck original hashes after diagnostic analysis.
    for name, digest in manifest.items():
        assert sha(read(FROZEN + name)) == digest, name
    assert sha(train.read_bytes()) == TRAIN_SHA
    report = {'training_sha256': TRAIN_SHA, 'frozen_files_verified': len(manifest),
              'source_oof_git_blob':git_blob(read(oof_path)),
              'source_calibration_git_blob':git_blob(read(cal_path)),
              'qhat_unchanged': conf['qhat'], 'spread_limit_unchanged':conf['spread_limit'],
              'frozen_artifacts_unchanged':True,
              'official_test_accessed':False,'retraining_performed':False,
              'recalibration_performed':False,
              'fault_mode_labels_available':False,
              'note':'Exploratory calibration-case analysis; no modification or selection based on calibration.'}
    (out/'r91_integrity_check.json').write_text(json.dumps(report,indent=2)+'\n')
    if archive: archive.close()
    print(pd.DataFrame([oof_summary]).to_string(index=False))
    print(pd.DataFrame(case_rows)[['Unit','End_Cycle','Actual_RUL','Predicted_RUL','Lower_RUL','Upper_RUL','Endpoint_Regime','Escalate']].to_string(index=False))
    print('R9.1 READ-ONLY DIAGNOSTICS: PASSED; frozen hashes unchanged; official test not accessed.')

if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--train', required=True, type=Path)
    p.add_argument('--results', required=True, type=Path, help='Revision 8 results directory or original ZIP')
    p.add_argument('--output', required=True, type=Path, help='New diagnostic output directory')
    args=p.parse_args()
    main(args.train,args.results,args.output)
