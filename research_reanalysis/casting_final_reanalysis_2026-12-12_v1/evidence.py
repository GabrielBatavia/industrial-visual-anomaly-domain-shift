from pathlib import Path
import json,hashlib,sys
import numpy as np
import pandas as pd

HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[1]
C=ROOT/'casting_product_anomaly_detection'
P1=ROOT/'Lab/research_continuation/phase1_2026-12-07_v1'
P2=ROOT/'Lab/research_continuation/phase2_2026-12-07_v1'
OLD=ROOT/'research_reassessments/casting_research_reassessment_2026-12-12_v1'
CONFIG=json.loads((HERE/'config.json').read_text());ART=HERE/'artifacts';FIG=HERE/'figures'
for d in [ART,FIG,HERE/'logs']:d.mkdir(exist_ok=True)
def digest(p):
    h=hashlib.sha256()
    with Path(p).open('rb') as f:
        for b in iter(lambda:f.read(1048576),b''):h.update(b)
    return h.hexdigest()
def dump(p,v):
    Path(p).write_text(json.dumps(v,indent=2,ensure_ascii=False,allow_nan=False),encoding='utf-8')
def read(p):return pd.read_csv(p)
def inventory():
    original=json.loads((OLD/'preservation_before.json').read_text())
    paths={ROOT/p for p in original}
    paths.update(p for p in OLD.rglob('*') if p.is_file())
    paths.update(p for p in (C/'data/raw/casting_512x512').rglob('*') if p.is_file())
    paths.update([HERE/'ANALYSIS_PROTOCOL.md',HERE/'config.json'])
    entries=[]
    for p in sorted(paths):
        entry=dict(path=str(p),relative_path=p.relative_to(ROOT).as_posix(),sha256=digest(p),bytes=p.stat().st_size)
        if p.suffix=='.csv':
            try:entry['fields']=list(pd.read_csv(p,nrows=0).columns)
            except pd.errors.EmptyDataError:entry.update(fields=[],schema_status='Empty legacy CSV; not substituted for scientific input')
        entries.append(entry)
    dump(HERE/'SOURCE_EVIDENCE_MANIFEST.json',dict(version=CONFIG['version'],sources=entries,model='Simplified PatchCore WideResNet50-2 IMAGENET1K_V1',dataset='casting_512x512',tau=CONFIG['tau'],calibration_precision='original float32 outputs; retained validation CSV rounded5dp',test_precision='float32 grid maxima, historical CSV6dp, baseline CSV5dp',protocol_sha256=digest(HERE/'ANALYSIS_PROTOCOL.md'),dependencies='Stored Phase1/Phase2 NPZ and original manifests only; no model execution'))
    return entries
def verify_manifest():
    m=json.loads((HERE/'SOURCE_EVIDENCE_MANIFEST.json').read_text())
    failures=[e['relative_path'] for e in m['sources'] if not Path(e['path']).is_file() or digest(e['path'])!=e['sha256']]
    return failures
def load_scores():
    from statistics_core import align
    test=read(C/'data/splits/test.csv');ids=list(test.image_id); y=test.numeric_label.to_numpy()
    assert len(test)==870 and sum(y==0)==89 and sum(y==1)==781 and len(set(ids))==870
    with np.load(P1/'artifacts/measured_arrays.npz',allow_pickle=False) as z:
        assert list(z['image_ids'])==ids
        names=list(z['conditions']);grids=z['raw_distances'];assert grids.shape==(15,870,32,32)
        s=grids.max((2,3)).astype(float)
    historical=read(C/'experiments/004_illumination_shift_stress_test/per_image_predictions.csv')
    errors=[]
    for i,n in enumerate(names):
        g=align(historical[historical.condition_id==n],ids)
        assert np.array_equal(g.numeric_label,y)
        assert np.allclose(g.fixed_threshold,CONFIG['tau'],rtol=0,atol=5e-7)
        errors.append(float(abs(s[i]-g.shifted_score).max()))
        assert np.array_equal(s[i]>=CONFIG['tau'],g.shifted_pred)
    extra=[]; controls=None
    for batch in sorted((P2/'artifacts/controls').glob('batch_*.npz')):
        receipt=json.loads(batch.with_suffix('.receipt.json').read_text())
        assert digest(batch)==receipt['npz_sha256'] and digest(batch.with_suffix('.csv'))==receipt['csv_sha256']
        with np.load(batch,allow_pickle=False) as z:
            if controls is None:controls=list(z['conditions'])
            assert list(z['conditions'])==controls
            extra.append((list(z['image_ids']),z['raw_distances'].max((2,3)).astype(float)))
    assert sum([p[0] for p in extra],[])==ids and len(extra)==28
    s=np.concatenate((s,np.concatenate([x[1] for x in extra],axis=1)))
    names+=controls
    assert s.shape==(21,870) and np.isfinite(s).all()
    dump(ART/'input_validation.json',dict(images=870,normal=89,defective=781,phase1_pairs=13050,controls_pairs=5220,all_conditions=names,max_csv6_error=max(errors),prediction_mismatches=0,no_inference=True))
    return test,names,s
