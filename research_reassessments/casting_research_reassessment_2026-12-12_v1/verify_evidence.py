"""Read existing evidence and write audit outputs only in this new package."""
from pathlib import Path
import ast, hashlib, json, csv, collections, itertools
import numpy as np
import pandas as pd
import scipy.fftpack
from PIL import Image
from sklearn.metrics import roc_auc_score, average_precision_score
ROOT=Path(__file__).resolve().parents[2]
OUT=Path(__file__).resolve().parent
C=ROOT/'casting_product_anomaly_detection'
P1=ROOT/'Lab/research_continuation/phase1_2026-12-07_v1'
P2=ROOT/'Lab/research_continuation/phase2_2026-12-07_v1'
def sha(p):
    h=hashlib.sha256()
    with p.open('rb') as f:
        for b in iter(lambda:f.read(1024*1024),b''):h.update(b)
    return h.hexdigest()
def save(name,x): (OUT/name).write_text(json.dumps(x,indent=2,ensure_ascii=False),encoding='utf-8')
paths=[]
for root in [C,ROOT/'docs',ROOT/'experiments',P1,P2]:
    for p in root.rglob('*'):
        if p.is_file() and not any(x in p.parts for x in ['.venv','__pycache__']) and p.suffix.lower() in {'.md','.csv','.json','.yaml','.yml','.py','.pt','.npz'}:paths.append(p)
save('preservation_before.json',{str(p.relative_to(ROOT)):sha(p) for p in sorted(set(paths))})
print('Preservation snapshot complete',len(set(paths)),flush=True)
m=pd.read_csv(C/'data/manifests/dataset_manifest.csv');m=m[m.dataset_collection=='casting_512x512']
tree=ast.parse((C/'scripts/audit_dataset.py').read_text(encoding='utf-8-sig'))
fn=next(n for n in tree.body if isinstance(n,ast.FunctionDef) and n.name=='compute_phash')
ns=dict(np=np,Image=Image,scipy=__import__('scipy'))
exec(compile(ast.Module(body=[fn],type_ignores=[]),'<isolated_phash>','exec'),ns)
errors=[]; hashes=[]; pixels=[];ph=[]
for row in m.itertuples():
    p=C/row.relative_path; h=sha(p)
    with Image.open(p) as im:
        px=hashlib.sha256(np.array(im).tobytes()).hexdigest(); v=ns['compute_phash'](np.array(im.convert('L')))
    if (h,px,v)!=(row.sha256,row.decoded_pixel_hash,row.perceptual_hash): errors.append(row.image_id)
    hashes.append(h);pixels.append(px);ph.append(int(v,16))
pairs=[]; ids=list(m.image_id)
for i,j in itertools.combinations(range(len(ph)),2):
    if (ph[i]^ph[j]).bit_count()<=4:pairs.append(tuple(sorted((ids[i],ids[j]))))
old=pd.read_csv(C/'outputs/data_audit/near_duplicate_candidates.csv')
oldpairs={tuple(sorted((x.image_id_1,x.image_id_2))) for x in old.itertuples()}
splits={k:pd.read_csv(C/f'data/splits/{k}.csv') for k in ['train','validation','test']}
sets={k:set(v.image_id) for k,v in splits.items()}
save('dataset_verification.json',dict(primary_images=len(m),classes=m.ground_truth_class.value_counts().to_dict(),file_pixel_phash_mismatches=errors,duplicate_file_hashes=len(hashes)-len(set(hashes)),duplicate_pixel_hashes=len(pixels)-len(set(pixels)),pairs_screened=len(ph)*(len(ph)-1)//2,phash_candidates=len(pairs),candidate_sets_equal=set(pairs)==oldpairs,split_counts={k:len(v) for k,v in splits.items()},split_intersections={a+'_'+b:len(sets[a]&sets[b]) for a,b in itertools.combinations(sets,2)}))
print('Dataset checked',len(m),'candidates',len(pairs),flush=True)
d=pd.read_csv(C/'experiments/004_illumination_shift_stress_test/per_image_predictions.csv');rows=[];base=set(d[d.condition_id=='reference_1.00'].image_id)
for cond,g in d.groupby('condition_id',sort=False):
    y=g.numeric_label.to_numpy(); s=g.shifted_score.to_numpy();p=g.shifted_pred.to_numpy();n=y==0;z=y==1
    rows.append(dict(condition_id=cond,n=len(g),same_ids=set(g.image_id)==base,thresholds=g.fixed_threshold.nunique(),threshold=float(g.fixed_threshold.iloc[0]),auroc=roc_auc_score(y,s),average_precision=average_precision_score(y,s),fp=int(p[n].sum()),tn=int((1-p[n]).sum()),tp=int(p[z].sum()),fn=int((1-p[z]).sum()),fpr=float(p[n].mean()),fnr=float(1-p[z].mean()),balanced_accuracy=float(((1-p[n]).mean()+p[z].mean())/2),accuracy=float((p==y).mean()),prediction_rule_mismatches=int(((s>=g.fixed_threshold.to_numpy())!=p).sum())))
pd.DataFrame(rows).to_csv(OUT/'recomputed_metrics.csv',index=False)
saved=pd.read_csv(P1/'artifacts/SAVED_PER_IMAGE_SCORES.csv'); joined=d.merge(saved,on=['condition_id','image_id'],suffixes=('_old','_p1'),validate='one_to_one')
save('phase1_saved_score_comparison.json',dict(rows=len(joined),max_saved_score_difference=float(abs(joined.shifted_score_old-joined.shifted_score_p1).max()),prediction_mismatches=int((joined.shifted_pred_old!=joined.shifted_pred_p1).sum()),inference_rerun=False,meaning='Saved CSV consistency, not independent inference reproduction'))
a=np.load(P1/'artifacts/measured_arrays.npz',allow_pickle=False);raw=a['raw_distances']; conditions=list(a['conditions']); labels=splits['test'].numeric_label.to_numpy() if 'numeric_label' in splits['test'] else None
grid_scores=raw.max((2,3)); maxerr=0.;mismatches=0
for ci,cond in enumerate(conditions):
    g=d[d.condition_id==cond].set_index('image_id').loc[list(a['image_ids'])]
    maxerr=max(maxerr,float(np.abs(grid_scores[ci]-g.shifted_score.to_numpy()).max()));mismatches+=int(((grid_scores[ci]>=2.3677060484886168)!=g.shifted_pred.to_numpy()).sum())
basegrid=raw[conditions.index('reference_1.00')].reshape(870,-1).astype('float64');p0=basegrid.argmax(1);ix=np.arange(870);s0=basegrid[ix,p0];checks=[]
test=splits['test']; y=d[d.condition_id=='reference_1.00'].set_index('image_id').loc[list(a['image_ids'])].numeric_label.to_numpy()
for cond in ['brightness_0.60','brightness_1.10','brightness_1.40','contrast_1.30']:
    b=raw[conditions.index(cond)].reshape(870,-1).astype('float64');s1=b.max(1);A=b[ix,p0]-s0;B=s1-b[ix,p0];new=(y==0)&(s0<2.3677060484886168)&(s1>=2.3677060484886168)
    checks.append(dict(condition_id=cond,max_identity_residual=float(abs(s1-s0-A-B).max()),minimum_B=float(B.min()),new_fp=int(new.sum()),selection_needed_new_fp=int((new&(b[ix,p0]<2.3677060484886168)).sum())))
save('stored_grid_verification.json',dict(shape=list(raw.shape),score_error_max=maxerr,prediction_mismatches=mismatches,patch_checks=checks,inference_rerun=False))
bank=C/'experiments/001_patchcore_baseline/checkpoints/patchcore_model.pt'
import torch
ck=torch.load(bank,map_location='cpu',weights_only=False);mb=ck['memory_bank']
save('checkpoint_verification.json',dict(path=str(bank.relative_to(ROOT)),sha256=sha(bank),memory_shape=list(mb.shape),memory_bytes_sha256=hashlib.sha256(mb.numpy().tobytes()).hexdigest(),metadata_keys=list(ck),inference_rerun=False))
dec=pd.read_csv(P2/'PATCH_SCORE_DECOMPOSITION.csv')
save('phase2_table_verification.json',dict(rows=len(dec),residual_max=float(abs(dec.signed_score_change-dec.old_peak_change_A-dec.selection_increment_B).max()),min_B=float(dec.selection_increment_B.min()),independently_recomputed_from_phase1_grids=checks,controls_inference_reproduced=False))
print('Metric, stored-grid and checkpoint verification complete',flush=True)
