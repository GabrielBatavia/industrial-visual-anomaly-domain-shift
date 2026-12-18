"""Offline Phase 2 inputs and fixed diagnostic definitions."""
import hashlib
import json
import os
from pathlib import Path
import sys

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
LAB = HERE.parents[1]
SOURCE = LAB.parent / 'casting_product_anomaly_detection'
P1 = HERE.parent / 'phase1_2026-12-07_v1'
ART = HERE / 'artifacts'
TAU = 2.3677060484886168
os.environ.setdefault('MPLCONFIGDIR', str(LAB / 'runtime/phase2-matplotlib'))

import numpy as np
import pandas as pd
from sklearn.metrics import roc_auc_score, average_precision_score

CONTROLS = {
    'ctrl_b140_smooth': 'brightness_1.40',
    'ctrl_b140_headroom': 'brightness_1.40',
    'ctrl_b140_mean_smooth': 'brightness_1.40',
    'ctrl_c130_smooth': 'contrast_1.30',
    'ctrl_b140_floor': 'brightness_1.40',
    'ctrl_ref_floor': 'reference_1.00',
}


def digest(path):
    h = hashlib.sha256()
    with Path(path).open('rb') as stream:
        for block in iter(lambda: stream.read(1048576), b''):
            h.update(block)
    return h.hexdigest()


def json_out(path, value):
    Path(path).write_text(json.dumps(value, indent=2, allow_nan=False), encoding='utf-8')


def table(path, rows):
    frame = rows if isinstance(rows, pd.DataFrame) else pd.DataFrame(rows)
    assert len(frame), 'Refusing empty scientific output'
    frame.to_csv(path, index=False, float_format='%.12g')


def inputs():
    test = pd.read_csv(SOURCE / 'data/splits/test.csv')
    a = np.load(P1 / 'artifacts/measured_arrays.npz', allow_pickle=False)
    assert list(a['image_ids']) == list(test.image_id)
    assert a['raw_distances'].dtype == np.float32
    return test, list(a['conditions']), a['raw_distances']


def metrics(y, scores):
    y, s = np.asarray(y), np.asarray(scores)
    p = s >= TAU
    tn, fp = int(((y == 0) & ~p).sum()), int(((y == 0) & p).sum())
    fn, tp = int(((y == 1) & ~p).sum()), int(((y == 1) & p).sum())
    return dict(auroc=float(roc_auc_score(y, s)), average_precision=float(average_precision_score(y, s)),
                fpr=fp/(tn+fp), fnr=fn/(tp+fn), balanced_accuracy=1-(fp/(tn+fp)+fn/(tp+fn))/2,
                tn=tn, fp=fp, fn=fn, tp=tp, n_normal=tn+fp, n_defective=tp+fn,
                accuracy=(tn+tp)/len(y), all_positive=bool(p.all()), all_negative=bool((~p).all()))


def transition(y, s0, s1):
    before, after = (s0 >= TAU) == bool(y), (s1 >= TAU) == bool(y)
    return ('stable_correct' if after else ('new_false_positive' if y == 0 else 'new_false_negative')) if before else ('corrected_error' if after else 'stable_incorrect')


def holm(p):
    order = np.argsort(p)
    answer = np.empty(len(p))
    answer[order] = np.minimum(1, np.maximum.accumulate(np.asarray(p)[order]*(len(p)-np.arange(len(p)))))
    return answer


def smooth_bound(x):
    # Evaluate each tail on its own support to avoid unnecessary exponential overflow.
    out = np.array(x, dtype=np.float32, copy=True)
    low, high = x < .2, x > .8
    out[low] = .2*np.exp((x[low]-.2)/.2)
    out[high] = 1-.2*np.exp(-(x[high]-.8)/.2)
    return out


def stimulus(original, condition):
    """Return bounded float32 RGB, pre-boundary RGB, parameter, hard-boundary flag, quantizer."""
    x = original
    if condition == 'ctrl_b140_mean_smooth':
        target = float(np.clip(1.4*x, 0, 1).mean())
        low, high = 0., 16.
        assert float(smooth_bound(low*x).mean()) <= target <= float(smooth_bound(high*x).mean())
        for _ in range(32):
            mid = (low+high)/2
            if float(smooth_bound(mid*x).mean()) < target: low = mid
            else: high = mid
        param = (low+high)/2
        raw = param*x
        return smooth_bound(raw), raw, param, False, 'round'
    if condition == 'ctrl_b140_headroom':
        mu = float(x.mean())
        target = float(np.clip(1.4*x, 0, 1).mean())
        param = (target-mu)/(1-mu) if mu < 1 else 0.
        assert 0 <= param <= 1
        raw = x+param*(1-x)
        return raw, raw, param, False, 'round'
    if condition.startswith('ctrl_'):
        param = 1.3 if condition == 'ctrl_c130_smooth' else 1.4 if condition != 'ctrl_ref_floor' else 1.
        raw = float(x.mean())+param*(x-float(x.mean())) if condition == 'ctrl_c130_smooth' else param*x
        smooth = condition.endswith('smooth')
        return (smooth_bound(raw) if smooth else np.clip(raw, 0, 1)), raw, param, not smooth, 'floor' if condition.endswith('floor') else 'round'
    family, value = condition.rsplit('_', 1)
    param = float(value)
    raw = x.copy() if family == 'reference' else param*x if family == 'brightness' else np.power(np.clip(x, 0, 1), param) if family == 'gamma' else float(x.mean())+param*(x-float(x.mean()))
    return np.clip(raw, 0, 1).astype(np.float32), raw, param, True, 'round'


def pixels(original, condition):
    bounded, raw, param, hard, quantizer = stimulus(original, condition)
    assert np.isfinite(bounded).all() and bounded.min() >= 0 and bounded.max() <= 1
    quantize = np.floor if quantizer == 'floor' else np.round
    return quantize(bounded*255).astype(np.uint8), bounded, raw, param, hard


def check_inputs():
    manifest = json.loads((ART / 'input_manifest.json').read_text())
    for relative, sha in manifest['phase1_files'].items():
        assert digest(P1 / relative) == sha, relative
    for relative, sha in manifest['source_hashes'].items():
        assert digest(SOURCE / relative) == sha, relative
    assert digest(HERE / 'PHASE2_RESEARCH_PROTOCOL.yaml') == manifest['protocol_sha256']
    assert digest(HERE / 'common.py') == manifest['control_code_sha256']
    return manifest
