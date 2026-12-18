"""Class distributions and associations along the measured representation pathway."""
from scipy import stats
from common import *


def run():
    check_inputs()
    photo = pd.read_csv(HERE/'PHOTOMETRIC_CONTROL_RESULTS.csv')
    dist = pd.read_csv(HERE/'PATCH_DISTRIBUTION_ANALYSIS.csv')
    features = pd.read_csv(P1/'FEATURE_DRIFT_RESULTS.csv')
    old = features[['condition_id','image_id','layer2_l2_mean','layer2_relative_frobenius','layer3_l2_mean','layer3_relative_frobenius']]
    new = pd.read_csv(ART/'control_feature_drift.csv').rename(columns={'layer2_relative_frobenius':'layer2_relative_frobenius','layer3_relative_frobenius':'layer3_relative_frobenius'})
    allfeatures = pd.concat([old,new[old.columns]],ignore_index=True)
    df = photo.merge(allfeatures,on=['image_id','condition_id'],validate='one_to_one').merge(dist[['image_id','condition_id','patch_mean','patch_p95','patch_max_second_gap','top50_edge_fraction']],on=['image_id','condition_id'],validate='one_to_one')
    summary,associations,distributions = [],[],[]
    metrics = ['layer2_l2_mean','layer2_relative_frobenius','layer3_l2_mean','layer3_relative_frobenius','patch_l2_mean','patch_mean_delta','old_peak_change_A','selection_increment_B','signed_score_change','hard_clip_high','newly_saturated_high','gradient_ratio','ssim']
    for (condition,label),g in df.groupby(['condition_id','numeric_label']):
        summary.append(dict(condition_id=condition,numeric_label=int(label),n=len(g),**{'median_'+k:float(g[k].median()) for k in metrics}))
        for key in ['original_score','shifted_score','signed_score_change','source_margin','shifted_margin','patch_mean','patch_p95','patch_max_second_gap','top50_edge_fraction']:
            values = g[key].to_numpy()
            distributions.append(dict(condition_id=condition,numeric_label=int(label),metric=key,n=len(g),mean=float(values.mean()),std=float(values.std()),p05=float(np.quantile(values,.05)),p25=float(np.quantile(values,.25)),median=float(np.median(values)),p75=float(np.quantile(values,.75)),p95=float(np.quantile(values,.95)),min=float(values.min()),max=float(values.max())))
        for x,y in [('newly_saturated_high','layer2_relative_frobenius'),('newly_saturated_high','layer3_relative_frobenius'),('gradient_ratio','patch_l2_mean'),('ssim','patch_l2_mean'),('patch_l2_mean','patch_mean_delta'),('patch_l2_mean','selection_increment_B'),('layer2_relative_frobenius','signed_score_change'),('layer3_relative_frobenius','signed_score_change')]:
            constant = np.ptp(g[x])==0 or np.ptp(g[y])==0
            result = None if constant else stats.spearmanr(g[x],g[y])
            associations.append(dict(condition_id=condition,numeric_label=int(label),n=len(g),predictor=x,outcome=y,spearman_rho=None if result is None else float(result.statistic),p=1. if result is None else float(result.pvalue),scope='exploratory within-condition/class association; no mediation or physical causality identified'))
    af = pd.DataFrame(associations)
    for (label,x,y),g in af.groupby(['numeric_label','predictor','outcome']):
        af.loc[g.index,'holm_p'] = holm(g.p.to_numpy())
        af.loc[g.index,'holm_family'] = f'21 conditions, class {label}, {x} to {y}'
    table(ART/'pathway_summary.csv',summary)
    table(ART/'pathway_associations.csv',af)
    table(ART/'score_distributions.csv',distributions)
    print('Pathway: 42 class-condition summaries, 336 association estimates, 378 distribution summaries',flush=True)


if __name__=='__main__': run()
