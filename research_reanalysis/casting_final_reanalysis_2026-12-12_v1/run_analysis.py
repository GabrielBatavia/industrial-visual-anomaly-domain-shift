import os
os.environ.setdefault('OPENBLAS_NUM_THREADS','1')
os.environ.setdefault('OMP_NUM_THREADS','1')
import json,platform,sys,time,collections
import numpy as np
import pandas as pd
from scipy.stats import binom
from sklearn.metrics import roc_auc_score
from evidence import *
from statistics_core import *

def table(name,rows):pd.DataFrame(rows).to_csv(ART/name,index=False,float_format='%.15g')
def main():
    started=time.time();print('Creating protected source manifest',flush=True);entries=inventory()
    test,names,s=load_scores();ids=list(test.image_id);y=test.numeric_label.to_numpy();tau=CONFIG['tau'];base=names.index(CONFIG['reference']);primary=names.index(CONFIG['primary'])
    print('Inputs verified; no model execution',flush=True)
    val=read(C/'experiments/001_patchcore_baseline/validation_scores.csv');vs=val.anomaly_score.to_numpy()
    validation=read(C/'data/splits/validation.csv');assert len(val)==80 and set(val.image_id)==set(validation.image_id) and set(validation.numeric_label)=={0}
    v=np.sort(vs);vrng=np.random.default_rng(CONFIG['seed_calibration']);B=CONFIG['calibration_B']
    vb=np.percentile(vs[vrng.integers(0,80,size=(B,80))],95,axis=1,method='linear')
    vb2=np.percentile(vs[np.random.default_rng(CONFIG['seed_calibration_mc']).integers(0,80,size=(B,80))],95,axis=1,method='linear')
    ci=interval(vb);ci2=interval(vb2);half=CONFIG['val_half_unit']
    lower=min(ci[0]-half,tau);upper=max(ci[1]+half,tau)
    l=int(binom.ppf(.025,80,.95));u=int(binom.ppf(.975,80,.95))+1
    order_low=float(v[l-1]) if l else '-infinity';order_high=float(v[u-1]) if u<=80 else '+infinity'
    cal=dict(n=80,tau_original=tau,quantile_from_csv=float(np.percentile(vs,95,method='linear')),difference_csv_minus_original=float(np.percentile(vs,95,method='linear')-tau),csv_quantile_rounding_envelope=[float(np.percentile(vs,95)-half),float(np.percentile(vs,95)+half)],min=float(v.min()),max=float(v.max()),quantiles={str(q):float(np.percentile(v,q)) for q in [0,25,50,75,90,95,97.5,100]},unique_scores=len(np.unique(v)),ties=80-len(np.unique(v)),above_tau=int(sum(v>=tau)),empirical_step=1/80,quantile_zero_based_index=75.05,bracketing_order_statistics_1based=[76,77],bracketing_values=[float(v[75]),float(v[76])],bracketing_spacing=float(v[76]-v[75]),bootstrap_B=B,bootstrap_ci95=ci,bootstrap_repeat_ci95=ci2,mc_endpoint_difference=[ci2[i]-ci[i] for i in [0,1]],block_ci=[interval(x) for x in np.array_split(vb,4)],order_statistic_interval=[order_low,order_high],order_ranks=[l,u],order_statistic_coverage=float(binom.cdf(u-1,80,.95)-binom.cdf(l-1,80,.95)),primary_threshold_domain=[lower,upper],secondary_domain=[float(v.min()),float(v.max())],exact_original_calibration_reconstruction='BLOCKED: original unrounded80 validation outputs not located; CSV rounded5dp',assumption='Image-IID, continuous model for order-stat interval; component identity unknown')
    dump(ART/'calibration.json',cal);table('validation_scores.csv',val.to_dict('records'));table('calibration_bootstrap.csv',[dict(replicate=i,threshold=float(x)) for i,x in enumerate(vb)])
    table('validation_upper_tail.csv',[dict(order=i+1,score=float(v[i]),margin=float(v[i]-tau)) for i in range(68,80)])
    observed=[]
    for i,n in enumerate(names):
        m=metrics(y,s[i],tau);assert abs(m['auroc']-roc_auc_score(y,s[i]))<1e-12
        observed.append(dict(condition_id=n,**m))
    table('observed_metrics.csv',observed)
    sensitivity=[];grids={}
    for domain,(lo,hi) in [('calibration95',[lower,upper]),('validation_support',[v.min(),v.max()])]:
        grid=np.unique(np.r_[np.linspace(lo,hi,CONFIG['grid_points']),tau]);grids[domain]=grid
        for t in grid:
            for i,n in enumerate(names):sensitivity.append(dict(domain=domain,threshold=float(t),condition_id=n,**metrics(y,s[i],t)))
    table('threshold_sensitivity.csv',sensitivity)
    # Empirical step endpoints are used only to bound a curve on an already fixed domain.
    curve=[]
    for domain,(lo,hi) in [('calibration95',[lower,upper]),('validation_support',[v.min(),v.max()])]:
        breaks=np.r_[s[base,y==0],s[primary,y==0]];breaks=breaks[(breaks>=lo)&(breaks<=hi)]
        points=np.unique(np.r_[lo,hi,breaks,np.nextafter(breaks,np.inf)]);points=points[(points>=lo)&(points<=hi)]
        delta=[np.mean(s[primary,y==0]>=t)-np.mean(s[base,y==0]>=t) for t in points]
        curve.append(dict(domain=domain,lower=float(lo),upper=float(hi),delta_fpr_min=float(min(delta)),delta_fpr_max=float(max(delta)),all_positive=bool(min(delta)>0),exact_empirical_step_check=True,threshold_not_selected=True))
    dump(ART/'threshold_effect_bounds.json',curve)
    print('Calibration and complete threshold curves done',flush=True)
    precision=[];ambiguities=[];hist=read(C/'experiments/004_illumination_shift_stress_test/per_image_predictions.csv')
    for i,n in enumerate(names[:15]):
        g=align(hist[hist.condition_id==n],ids);rounded=g.shifted_score.to_numpy();error=abs(s[i]-rounded);amb=ambiguity(rounded,tau,5e-7)
        p=y==1;nn=y==0
        full_order=np.sign(s[i,p,None]-s[i,nn][None,:]);round_order=np.sign(rounded[p,None]-rounded[nn][None,:])
        precision.append(dict(condition_id=n,representation='EXP003 round6 vs stored float32 max',max_abs_error=float(error.max()),median_abs_error=float(np.median(error)),minimum_margin=float(abs(s[i]-tau).min()),prediction_mismatches=int(sum((s[i]>=tau)!=(rounded>=tau))),auc_full=float(roc_auc_score(y,s[i])),auc_rounded=float(roc_auc_score(y,rounded)),auc_difference=float(roc_auc_score(y,rounded)-roc_auc_score(y,s[i])),cross_class_ranking_changes=int((full_order!=round_order).sum()),ties_full=int((full_order==0).sum()),ties_rounded=int((round_order==0).sum()),ambiguous=int(sum(amb=='ambiguous')),rounded_threshold5_prediction_mismatches=int(sum((s[i]>=tau)!=(rounded>=round(tau,5))))))
        for j,id in enumerate(ids):ambiguities.append(dict(condition_id=n,image_id=id,label=int(y[j]),score_full=float(s[i,j]),score_csv=float(rounded[j]),error=float(error[j]),margin=float(s[i,j]-tau),precision_status=str(amb[j])))
    b=align(read(C/'experiments/001_patchcore_baseline/predictions.csv'),ids)
    precision.append(dict(condition_id='baseline_vs_phase1_reference',representation='EXP0015dp vs Phase1 float32 reference; different execution batches possible',max_abs_error=float(abs(b.anomaly_score.to_numpy()-s[base]).max()),prediction_mismatches=int(sum(b.predicted_label.to_numpy()!=(s[base]>=tau))),auc_full=float(roc_auc_score(y,s[base])),auc_rounded=float(roc_auc_score(y,b.anomaly_score)),ambiguous=int(sum(ambiguity(b.anomaly_score.to_numpy(),tau,5e-6)=='ambiguous'))))
    table('precision_comparison.csv',precision);table('precision_per_image.csv',ambiguities)
    pairs=[];tt=[]
    for i,n in enumerate(names):
        if i==base:continue
        t=transitions(y,s[base],s[i],tau)
        for label in [0,1]:
            new,recovered,p=mcnemar_counts(t[y==label]);tt.append(dict(condition_id=n,label=label,new_errors=new,recovered_errors=recovered,p_raw=p,primary=n==CONFIG['primary']))
        for j,id in enumerate(ids):pairs.append(dict(condition_id=n,image_id=id,label=int(y[j]),original_score=float(s[base,j]),shifted_score=float(s[i,j]),score_difference=float(s[i,j]-s[base,j]),original_pred=int(s[base,j]>=tau),shifted_pred=int(s[i,j]>=tau),transition=str(t[j])))
    tests=pd.DataFrame(tt)
    for label in [0,1]:tests.loc[tests.label==label,'p_holm_20']=holm(tests.loc[tests.label==label,'p_raw'])
    tests.to_csv(ART/'mcnemar.csv',index=False);table('paired_predictions.csv',pairs)
    table('transition_counts.csv',pd.DataFrame(pairs).groupby(['condition_id','label','transition']).size().reset_index(name='n').to_dict('records'))
    shifted=[i for i in range(len(names)) if i!=base];w=weights(y,CONFIG['test_B'],CONFIG['seed_image']);boot=bootstrap_deltas(y,s[base],s[shifted],tau,w);unc=[]
    for k,i in enumerate(shifted):
        a=metrics(y,s[base],tau);b=metrics(y,s[i],tau)
        for j,m in enumerate(METRICS):
            low,high=interval(boot[:,k,j]);unc.append(dict(condition_id=names[i],metric=m,observed=b[m]-a[m],ci_low=low,ci_high=high,B=len(w),invalid=int(sum(~np.isfinite(boot[:,k,j]))),resampling='stratified paired source image',primary=names[i]==CONFIG['primary'],units='proportion (rate delta multiply100 for pp)',mc_block_ci=json.dumps([interval(z[:,j]) for z in np.array_split(boot[:,k,:],4)])))
    table('paired_uncertainty.csv',unc)
    print('Paired10k bootstrap and precision done',flush=True)
    manifest=read(C/'data/manifests/dataset_manifest.csv');primary_manifest=manifest[manifest.dataset_collection=='casting_512x512'];allids=list(primary_manifest.image_id)
    assert len(allids)==1300 and len(set(allids))==1300
    pairsdf=read(C/'outputs/audit002/near_duplicate_review.csv');assert len(pairsdf)==772
    ph=[int(x,16) for x in primary_manifest.perceptual_hash];screen=sum((ph[i]^ph[j]).bit_count()<=4 for i in range(1300) for j in range(i+1,1300));assert screen==772
    train=set(read(C/'data/splits/train.csv').image_id);val_ids=set(validation.image_id);testset=set(ids);cls=primary_manifest.set_index('image_id').ground_truth_class.to_dict();graphs={};gs=[];membership=[]
    for graph,edges in [('strong',pairsdf[pairsdf.classification=='Strong candidate for repeated capture of the same component']),('broad',pairsdf)]:
        mapping=graph_components(allids,list(zip(edges.image_id_1,edges.image_id_2)));graphs[graph]=mapping;components=collections.defaultdict(list)
        for id,g in mapping.items():components[g].append(id)
        for g,members in components.items():
            labels={cls[id] for id in members};splits={('train' if id in train else 'validation' if id in val_ids else 'test') for id in members}
            gs.append(dict(graph=graph,group_id=g,size=len(members),test_size=sum(id in testset for id in members),mixed_labels=len(labels)>1,cross_split=len(splits)>1,train_connected=bool(set(members)&train),splits=';'.join(sorted(splits))))
            for id in members:membership.append(dict(graph=graph,group_id=g,image_id=id,label=cls[id],split='train' if id in train else 'validation' if id in val_ids else 'test',train_connected=bool(set(members)&train)))
    table('similarity_groups.csv',gs);table('group_membership.csv',membership)
    scenario_specs=[('S0_full_image',None,False),('S1_strong_group','strong',False),('S2_broad_group','broad',False),('S3a_strong_exclusion_image','strong',True),('S3b_broad_exclusion_image','broad',True),('S4a_strong_exclusion_group','strong',True),('S4b_broad_exclusion_group','broad',True)]
    scenarios=[];effects=[];scenario_curves=[];group_stats=pd.DataFrame(gs)
    for si,(scenario,graph,exclude) in enumerate(scenario_specs):
        mapping=graphs.get(graph);connected={mapping[id] for id in train} if graph else set();mask=np.array([not exclude or mapping[id] not in connected for id in ids]);yy=y[mask];ss=s[:,mask]
        group=np.array([mapping[id] for id in np.array(ids)[mask]]) if graph else None
        cluster=('group' in scenario)
        if si==0:
            ww=w;bb=boot[:,shifted.index(primary),:]
        else:
            ww=weights(yy,CONFIG['test_B'],CONFIG['seed_cluster']+si,group if cluster else None)
            bb=bootstrap_deltas(yy,ss[base],[ss[primary]],tau,ww)[:,0,:]
        mm0=metrics(yy,ss[base],tau);mm1=metrics(yy,ss[primary],tau)
        row=dict(scenario=scenario,graph=graph or 'none',exclusion=exclude,resampling='whole candidate group (mixed labels together)' if cluster else 'stratified paired image',n_normal=int(sum(yy==0)),n_defective=int(sum(yy==1)),candidate_groups=int(len(set(group))) if group is not None else len(yy),removed=int(sum(~mask)),**{'reference_'+k:v for k,v in mm0.items()},**{'shifted_'+k:v for k,v in mm1.items()})
        for j,m in enumerate(METRICS):
            low,high=interval(bb[:,j]);row.update({f'delta_{m}':mm1[m]-mm0[m],f'{m}_ci_low':low,f'{m}_ci_high':high})
        row['invalid_draws']=int(sum(~np.isfinite(bb).all(1)));row['interval_reliable_under_proxy']=row['invalid_draws']<=CONFIG['test_B']*.05 and row['candidate_groups']>=20
        scenarios.append(row)
        for i,n in enumerate(names):
            mi=metrics(yy,ss[i],tau);effects.append(dict(scenario=scenario,condition_id=n,**mi,**{'delta_'+m:mi[m]-mm0[m] for m in METRICS}))
        for t in grids['calibration95']:
            a0=metrics(yy,ss[base],t);b0=metrics(yy,ss[primary],t);scenario_curves.append(dict(scenario=scenario,threshold=float(t),delta_fpr=b0['fpr']-a0['fpr'],delta_fnr=b0['fnr']-a0['fnr'],delta_balanced_accuracy=b0['balanced_accuracy']-a0['balanced_accuracy']))
        print(scenario,'n=',len(yy),'deltaFP=',row['delta_fpr'],flush=True)
    table('dependence_scenarios.csv',scenarios);table('scenario_all_conditions.csv',effects);table('scenario_threshold_sensitivity.csv',scenario_curves)
    gsummary=[]
    for graph,g in group_stats.groupby('graph'):
        edges=pairsdf if graph=='broad' else pairsdf[pairsdf.classification=='Strong candidate for repeated capture of the same component']
        gsummary.append(dict(graph=graph,edges=len(edges),components=len(g),nontrivial=int(sum(g['size']>1)),singletons=int(sum(g['size']==1)),largest=int(g['size'].max()),mixed_label_groups=int(g.mixed_labels.sum()),cross_split_groups=int(g.cross_split.sum()),test_groups=int(sum(g.test_size>0)),train_test_edges=int(sum(edges.is_train_test)),cross_split_edges=int(sum(edges.is_cross_split))))
    table('graph_summary.csv',gsummary)
    import torch
    cp=C/'experiments/001_patchcore_baseline/checkpoints/patchcore_model.pt';ck=torch.load(cp,map_location='cpu',weights_only=False);assert tuple(ck['memory_bank'].shape)==(5000,1536)
    dump(ART/'environment.json',dict(python=sys.version,numpy=np.__version__,pandas=pd.__version__,platform=platform.platform(),torch=torch.__version__,elapsed_seconds=time.time()-started))
    failures=verify_manifest();dump(HERE/'PRESERVATION_VERIFICATION.json',dict(source_files=len(entries),changed_or_missing=failures,all_sources_unchanged=not failures,policy='Full hash of registered artifacts, previous review package, and1300 primary image files; not entire disk',no_training_or_inference=True))
    assert not failures
    summary=dict(calibration=cal,threshold_effect_bounds=curve,metrics=observed,precision=precision,primary_uncertainty=[r for r in unc if r['primary']],scenarios=scenarios,graphs=gsummary,source_validation=dict(primary_images=1300,pairs_screened=844350,candidates=screen,memory_shape=list(ck['memory_bank'].shape),checkpoint_sha256=digest(cp)),no_inference=True)
    dump(ART/'summary.json',summary)
    print('Analysis complete; source preservation PASS',flush=True)

if __name__=='__main__':main()
