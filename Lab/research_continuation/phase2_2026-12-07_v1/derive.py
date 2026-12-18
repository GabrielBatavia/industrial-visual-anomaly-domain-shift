"""Paired patch decomposition, ranking/threshold and dependence diagnostics."""
import argparse
import json
from scipy import stats
from sklearn.metrics import roc_curve, precision_recall_curve
from common import *


def decompose(d0,d1):
    a,b = d0.reshape(len(d0),-1).astype(np.float64),d1.reshape(len(d1),-1).astype(np.float64)
    p0,p1 = a.argmax(1),b.argmax(1)
    ix = np.arange(len(a))
    s0,s1 = a[ix,p0],b[ix,p1]
    A,B = b[ix,p0]-s0,s1-b[ix,p0]
    assert np.max(np.abs((s1-s0)-(A+B))) <= 1e-12 and B.min() >= 0
    return dict(p0=p0,p1=p1,s0=s0,s1=s1,A=A,B=B,old_at_new=a[ix,p1],new_at_old=b[ix,p0])


def grids(include_controls):
    test, conditions, raw = inputs()
    if include_controls:
        extra = []
        for index,start in enumerate(range(0,870,32)):
            path = ART / f'controls/batch_{index:03d}.npz'
            receipt = json.loads(path.with_suffix('.receipt.json').read_text())
            assert digest(path) == receipt['npz_sha256']
            assert digest(path.with_suffix('.csv')) == receipt['csv_sha256']
            assert receipt['protocol_sha256'] == digest(HERE/'PHASE2_RESEARCH_PROTOCOL.yaml')
            assert receipt['extractor_sha256'] == digest(HERE/'measure.py')
            with np.load(path,allow_pickle=False) as data:
                assert list(data['image_ids']) == list(test.iloc[start:start+32].image_id)
                assert list(data['conditions']) == list(CONTROLS)
                extra.append(data['raw_distances'])
        raw = np.concatenate((raw,np.concatenate(extra,axis=1)),axis=0)
        conditions += list(CONTROLS)
    return test,conditions,raw


def patch_analysis(include_controls):
    check_inputs()
    test,conditions,raw = grids(include_controls)
    decomposition,relocation,distribution,summary = [],[],[],[]
    base = raw[0].reshape(870,-1).astype(np.float64)
    base_order = np.argsort(-base,axis=1,kind='stable')
    coords = np.column_stack(np.unravel_index(np.arange(1024),(32,32)))
    for ci,condition in enumerate(conditions):
        current = raw[ci].reshape(870,-1).astype(np.float64)
        v = decompose(raw[0],raw[ci])
        ordering = np.argsort(-current,axis=1,kind='stable')
        for i,row in test.iterrows():
            p0,p1 = int(v['p0'][i]),int(v['p1'][i])
            s0,s1,A,B = (float(v[k][i]) for k in ['s0','s1','A','B'])
            shared = dict(image_id=row.image_id,condition_id=condition,numeric_label=int(row.numeric_label),transition=transition(row.numeric_label,s0,s1))
            decomposition.append(dict(**shared,original_score=s0,shifted_score=s1,signed_score_change=s1-s0,old_peak_change_A=A,selection_increment_B=B,d1_p0=float(v['new_at_old'][i]),d0_p1=float(v['old_at_new'][i]),decomposition_residual=(s1-s0)-A-B,
                source_margin=s0-TAU,shifted_margin=s1-TAU,old_location_crosses_threshold=bool(v['new_at_old'][i]>=TAU),selection_needed_for_new_FP=bool(row.numeric_label==0 and s0<TAU and s1>=TAU and v['new_at_old'][i]<TAU)))
            r = dict(**shared,p0=p0,p1=p1,p0_row=p0//32,p0_col=p0%32,p1_row=p1//32,p1_col=p1%32,changed=p0!=p1,displacement_grid=float(np.linalg.norm(coords[p1]-coords[p0])),displacement_diagonal=float(np.linalg.norm(coords[p1]-coords[p0])/(31*np.sqrt(2))),ties_original=int((base[i]==s0).sum()),ties_shifted=int((current[i]==s1).sum()))
            for epsilon in [0,1e-6,1e-4,1e-3]:
                r['disjoint_max_sets_eps_'+str(epsilon)] = not bool(np.any((base[i]>=s0-epsilon)&(current[i]>=s1-epsilon)))
            for k in [1,5,10,25,50]:
                r[f'top{k}_overlap'] = len(np.intersect1d(base_order[i,:k],ordering[i,:k]))/k
                threshold0,threshold1 = base[i,base_order[i,k-1]],current[i,ordering[i,k-1]]
                m0,m1 = base[i]>=threshold0,current[i]>=threshold1
                r[f'top{k}_inclusive_jaccard'] = float((m0&m1).sum()/(m0|m1).sum())
            relocation.append(r)
            high = coords[ordering[i,:50]]
            d = dict(**shared,patch_mean=float(current[i].mean()),patch_std=float(current[i].std()),patch_p05=float(np.quantile(current[i],.05)),patch_median=float(np.median(current[i])),patch_p95=float(np.quantile(current[i],.95)),patch_p99=float(np.quantile(current[i],.99)),patch_max=s1,
                patch_mean_delta=float((current[i]-base[i]).mean()),patch_median_delta=float(np.median(current[i])-np.median(base[i])),patch_max_second_gap=float(s1-current[i,ordering[i,1]]),top50_dispersion=float(np.linalg.norm(high-high.mean(0),axis=1).mean()/(31*np.sqrt(2))),top50_edge_fraction=float(((high==0)|(high==31)).any(1).mean()),positive_patch_fraction=float((current[i]>base[i]).mean()))
            for k in [1,5,10,25,50]: d[f'top{k}_mean'] = float(current[i,ordering[i,:k]].mean())
            distribution.append(d)
        print(json.dumps(dict(stage='patch_analysis',condition=condition,images=870,decomposition_error=float(np.abs(v['s1']-v['s0']-v['A']-v['B']).max()))),flush=True)
    df,rf,pf = pd.DataFrame(decomposition),pd.DataFrame(relocation),pd.DataFrame(distribution)
    for (condition,label),g in df.groupby(['condition_id','numeric_label'],sort=False):
        r = rf[(rf.condition_id==condition)&(rf.numeric_label==label)]
        p = pf[(pf.condition_id==condition)&(pf.numeric_label==label)]
        summary.append(dict(condition_id=condition,numeric_label=int(label),n=len(g),relocation_rate=float(r.changed.mean()),robust_relocation_eps001=float(r['disjoint_max_sets_eps_0.001'].mean()),median_displacement=float(r.displacement_diagonal.median()),median_A=float(g.old_peak_change_A.median()),median_B=float(g.selection_increment_B.median()),median_score_delta=float(g.signed_score_change.median()),median_patch_mean_delta=float(p.patch_mean_delta.median()),new_fp=int((g.transition=='new_false_positive').sum()),new_fn=int((g.transition=='new_false_negative').sum()),selection_needed_new_fp=int(g.selection_needed_for_new_FP.sum()),exact_ties=int((r.ties_shifted>1).sum()),median_top10_overlap=float(r.top10_overlap.median())))
    # Compare independently with the user's rounded percentages; assertions use integer counts.
    expected = {'brightness_0.60':(66,266),'brightness_1.10':(66,154),'brightness_1.40':(89,616),'contrast_1.30':(87,328)}
    for c,counts in expected.items():
        for label,count in enumerate(counts):
            selected = rf[(rf.condition_id==c)&(rf.numeric_label==label)]
            assert selected.changed.sum() == count,(c,label,int(selected.changed.sum()),count)
    table(HERE/'PATCH_SCORE_DECOMPOSITION.csv',df)
    table(HERE/'PATCH_MAXIMUM_RELOCATION.csv',rf)
    table(HERE/'PATCH_DISTRIBUTION_ANALYSIS.csv',pf)
    table(ART/'patch_summary.csv',summary)
    json_out(ART/'patch_validation.json',dict(pairs=len(df),max_decomposition_error=float(df.decomposition_residual.abs().max()),min_B=float(df.selection_increment_B.min()),user_counts_reproduced=expected,source_dtype=str(raw.dtype),first_max_rule='row-major first, float32 values evaluated as float64',exact_reference_identity=bool((df[df.condition_id=='reference_1.00'][['old_peak_change_A','selection_increment_B']]==0).all().all())))


def bootstrap_metrics(scores,indices):
    sampled = scores[indices]
    ranks = stats.rankdata(sampled,axis=1,method='average')
    auroc = (ranks[:,89:].sum(1)-781*782/2)/(89*781)
    order = np.argsort(-sampled,axis=1,kind='stable')
    s = np.take_along_axis(sampled,order,axis=1)
    y = (order>=89).astype(int)
    tp = y.cumsum(1)
    endpoints = np.column_stack((s[:,:-1]!=s[:,1:],np.ones(len(s),dtype=bool)))
    previous = np.maximum.accumulate(np.where(endpoints,tp,0),axis=1)
    previous = np.column_stack((np.zeros(len(s)),previous[:,:-1]))
    ap = (((tp-previous)/781)*(tp/np.arange(1,871))*endpoints).sum(1)
    pred = sampled>=TAU
    fpr,fnr = pred[:,:89].mean(1),1-pred[:,89:].mean(1)
    return dict(auroc=auroc,average_precision=ap,fpr=fpr,fnr=fnr,balanced_accuracy=1-(fpr+fnr)/2)


def statistics():
    check_inputs()
    test,conditions,raw = grids(True)
    score = raw.max((2,3)).astype(np.float64)
    y = test.numeric_label.to_numpy()
    reorder = np.r_[np.flatnonzero(y==0),np.flatnonzero(y==1)]
    rng = np.random.default_rng(20261208)
    indices = np.column_stack((rng.integers(0,89,(2000,89)),rng.integers(89,870,(2000,781))))
    boot = [bootstrap_metrics(s[reorder],indices) for s in score]
    dec = pd.read_csv(HERE/'PATCH_SCORE_DECOMPOSITION.csv')
    rel = pd.read_csv(HERE/'PATCH_MAXIMUM_RELOCATION.csv')
    dist = pd.read_csv(HERE/'PATCH_DISTRIBUTION_ANALYSIS.csv')
    photo = pd.read_csv(ART/'photometry.csv')
    feature = pd.concat([pd.read_csv(ART/f'controls/batch_{i:03d}.csv') for i in range(28)],ignore_index=True)
    table(ART/'control_feature_drift.csv',feature)
    historical = pd.read_csv(P1/'FEATURE_DRIFT_RESULTS.csv').rename(columns={'patch_l2_mean':'patch_l2_mean'})
    features = pd.concat([historical[['image_id','condition_id','patch_l2_mean']],feature[['image_id','condition_id','patch_l2_mean']]])
    allrows = dec.merge(photo,on=['image_id','condition_id','numeric_label'],validate='one_to_one').merge(features,on=['image_id','condition_id'],validate='one_to_one').merge(rel[['image_id','condition_id','changed','top10_overlap']],on=['image_id','condition_id'],validate='one_to_one').merge(dist[['image_id','condition_id','patch_mean_delta','top50_dispersion']],on=['image_id','condition_id'],validate='one_to_one')
    table(HERE/'PHOTOMETRIC_CONTROL_RESULTS.csv',allrows)
    output,intervals,class_effects,tests,assoc,sensitivity,clusters,curves,sweep = [],[],[],[],[],[],[],[],[]
    source_uncertainty = json.loads((SOURCE/'independent_review/evidence/uncertainty.json').read_text())
    tau_low,tau_high = source_uncertainty['threshold_bootstrap95_rounded_input']
    validation = pd.read_csv(SOURCE/'experiments/001_patchcore_baseline/validation_scores.csv')
    thresholds = np.unique(np.r_[np.linspace(min(float(score.min()),float(validation.anomaly_score.min()))-.01,max(float(score.max()),float(validation.anomaly_score.max()))+.01,101),TAU])
    membership = pd.read_csv(SOURCE/'independent_review/tables/candidate_graph_membership.csv')
    reference = metrics(y,score[0])
    for ci,condition in enumerate(conditions):
        current = metrics(y,score[ci])
        auc_delta,ba_delta = current['auroc']-reference['auroc'],current['balanced_accuracy']-reference['balanced_accuracy']
        category = 'A' if abs(auc_delta)<=.01 and ba_delta<-.02 else 'B' if auc_delta<-.01 and ba_delta<-.02 else 'C' if abs(auc_delta)<=.01 and abs(ba_delta)<=.02 else 'mixed'
        output.append(dict(condition_id=condition,target=CONTROLS.get(condition,'reference_1.00'),evidence='new_control' if condition in CONTROLS else 'reused_phase1',**current,auroc_delta=auc_delta,ba_delta=ba_delta,category=category,trivial_D=current['all_positive'] or current['all_negative'],fpr_at_source_tau_low=float((score[ci,y==0]>=tau_low).mean()),fpr_at_source_tau_high=float((score[ci,y==0]>=tau_high).mean())))
        target = CONTROLS.get(condition,'reference_1.00')
        ti = conditions.index(target)
        for key,values in boot[ci].items():
            for baseline in dict.fromkeys(['reference_1.00',target]):
                bi = conditions.index(baseline)
                low,high = np.quantile(values-boot[bi][key],[.025,.975])
                intervals.append(dict(condition_id=condition,baseline=baseline,metric=key,observed_delta=current[key]-metrics(y,score[bi])[key],ci95_low=float(low),ci95_high=float(high),resamples=2000,assumptions='paired stratified image bootstrap; unresolved physical dependence; exploratory pointwise'))
        group_all = allrows[allrows.condition_id==condition].set_index('image_id').loc[test.image_id]
        for label in [0,1]:
            m = y==label
            g = group_all[m]
            targetscore = score[ti,m]
            delt = score[ci,m]-targetscore
            bix = rng.integers(0,int(m.sum()),size=(2000,int(m.sum())))
            low,high = np.quantile(np.median(delt[bix],axis=1),[.025,.975])
            targetB = dec[(dec.condition_id==target)&(dec.numeric_label==label)].set_index('image_id').loc[test[m].image_id].selection_increment_B.to_numpy()
            deltaB = g.selection_increment_B.to_numpy()-targetB
            blo,bhi = np.quantile(np.median(deltaB[bix],axis=1),[.025,.975])
            alo,ahi = np.quantile(np.median(g.old_peak_change_A.to_numpy()[bix],axis=1),[.025,.975])
            rlo,rhi = np.quantile(g.changed.to_numpy(dtype=float)[bix].mean(1),[.025,.975])
            class_effects.append(dict(condition_id=condition,baseline=target,numeric_label=label,n=int(m.sum()),median_score_delta=float(np.median(delt)),median_score_delta_ci_low=float(low),median_score_delta_ci_high=float(high),median_A=float(g.old_peak_change_A.median()),median_A_ci_low=float(alo),median_A_ci_high=float(ahi),relocation_rate=float(g.changed.mean()),relocation_rate_ci_low=float(rlo),relocation_rate_ci_high=float(rhi),median_B_delta=float(np.median(deltaB)),median_B_delta_ci_low=float(blo),median_B_delta_ci_high=float(bhi),resamples=2000))
            before,after = (targetscore>=TAU)==bool(label),(score[ci,m]>=TAU)==bool(label)
            b,c = int((before&~after).sum()),int((~before&after).sum())
            tests.append(dict(condition_id=condition,baseline=target,numeric_label=label,n=int(m.sum()),newly_wrong=b,corrected=c,mcnemar_p=float(stats.binomtest(min(b,c),b+c,.5).pvalue) if b+c else 1.))
            for predictor in ['old_peak_change_A','selection_increment_B','patch_l2_mean','hard_clip_high','ssim','changed','top10_overlap','patch_mean_delta']:
                xx,yy = g[predictor].astype(float).to_numpy(),g.signed_score_change.to_numpy()
                if np.ptp(xx)==0 or np.ptp(yy)==0:
                    rho,p = None,1.
                else:
                    value = stats.spearmanr(xx,yy)
                    rho,p = float(value.statistic),float(value.pvalue)
                assoc.append(dict(condition_id=condition,numeric_label=label,n=len(g),predictor=predictor,outcome='signed_score_change',spearman_rho=rho,p=p,scope='within condition/class; A and B share the score identity, association is not independent causation'))
            if label==0:
                initially_correct = g[g.original_score<TAU]
                for event in ['new_false_positive','stable_correct']:
                    q = initially_correct[initially_correct.transition==event]
                    if len(q): class_effects.append(dict(condition_id=condition,baseline='reference_1.00',numeric_label=0,n=len(q),subset=event,median_A=float(q.old_peak_change_A.median()),median_B=float(q.selection_increment_B.median()),relocation_rate=float(q.changed.mean()),selection_needed_count=int(q.selection_needed_for_new_FP.sum())))
        for graph in ['strong_candidates','all_phash_candidates']:
            member = membership[membership.graph==graph].set_index('image_id')
            connected = set(member[member.connected_to_train.astype(str).str.lower()=='true'].index)
            keep = ~test.image_id.isin(connected).to_numpy()
            sensitivity.append(dict(condition_id=condition,graph=graph,removed=int((~keep).sum()),**metrics(y[keep],score[ci,keep])))
            normalids = test[y==0].image_id
            groups = np.asarray([str(member.loc[i,'component']) if i in member.index else i for i in normalids])
            unique = np.unique(groups)
            counts = np.array([(groups==g).sum() for g in unique])
            delta = (score[ci,y==0]>=TAU).astype(int)-(score[0,y==0]>=TAU).astype(int)
            totals = np.array([delta[groups==g].sum() for g in unique])
            draws = rng.integers(0,len(unique),(2000,len(unique)))
            lo,hi = np.quantile(totals[draws].sum(1)/counts[draws].sum(1),[.025,.975])
            clusters.append(dict(condition_id=condition,graph=graph,normal_groups=len(unique),fpr_delta=current['fpr']-reference['fpr'],ci95_low=float(lo),ci95_high=float(hi),resamples=2000,assumptions='heuristic components, not physical identities; paired ratio cluster bootstrap'))
        fpr,tpr,_ = roc_curve(y,score[ci],drop_intermediate=False)
        precision,recall,_ = precision_recall_curve(y,score[ci],drop_intermediate=False)
        curves.append(dict(condition_id=condition,roc_fpr=fpr.tolist(),roc_tpr=tpr.tolist(),pr_precision=precision.tolist(),pr_recall=recall.tolist()))
        for tau in thresholds:
            p = score[ci]>=tau
            fpr = float(p[y==0].mean())
            fnr = float((~p[y==1]).mean())
            sweep.append(dict(condition_id=condition,threshold=float(tau),fpr=fpr,fnr=fnr,balanced_accuracy=1-(fpr+fnr)/2,scope='retrospective diagnostic only; no selected optimum or deployed threshold'))
        print(json.dumps(dict(stage='statistics',condition=condition,auroc=current['auroc'],fpr=current['fpr'],category=category)),flush=True)
    # Separate the six prespecified control comparisons from historical families.
    tf = pd.DataFrame(tests)
    for label in [0,1]:
        for control in [False,True]:
            ix = tf.index[(tf.numeric_label==label)&tf.condition_id.isin(CONTROLS).eq(control)&tf.condition_id.ne('reference_1.00')]
            tf.loc[ix,'holm_p'] = holm(tf.loc[ix,'mcnemar_p'].to_numpy())
            tf.loc[ix,'holm_family'] = f'{6 if control else 14} conditions, class {label}'
    af = pd.DataFrame(assoc)
    for (label,predictor),g in af.groupby(['numeric_label','predictor']):
        af.loc[g.index,'holm_p'] = holm(g.p.to_numpy())
        af.loc[g.index,'holm_family'] = f'21 conditions, class {label}, predictor {predictor}'
    table(HERE/'THRESHOLD_STABILITY_RESULTS.csv',output)
    for name,data in [('paired_intervals',intervals),('class_effects',class_effects),('paired_tests',tf),('associations',af),('candidate_sensitivity',sensitivity),('cluster_fpr',clusters),('threshold_sweep',sweep)]: table(ART/(name+'.csv'),data)
    json_out(ART/'curves.json',curves)
    json_out(ART/'source_calibration_uncertainty.json',source_uncertainty)


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('stage',choices=['historical','all','statistics'])
    stage = parser.parse_args().stage
    if stage == 'statistics': statistics()
    else: patch_analysis(stage=='all')
