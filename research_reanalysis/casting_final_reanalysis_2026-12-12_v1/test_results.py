import json
import numpy as np
import pandas as pd
from evidence import ART,HERE,CONFIG,verify_manifest
from statistics_core import metrics

def test_primary_expected_and_pair_identity():
    d=pd.read_csv(ART/'paired_predictions.csv');g=d[d.condition_id=='brightness_0.60'];assert len(g)==870 and g.image_id.nunique()==870
    n=g[g.label==0];p=g[g.label==1]
    assert len(n)==89 and len(p)==781
    assert sum(n.transition=='new_false_positive')==29
    assert sum(n.transition=='recovered_error')==0
    assert sum(p.transition=='recovered_error')==4
    assert sum(p.transition=='new_false_negative')==0

def test_threshold_independence_and_fixed_domain():
    d=pd.read_csv(ART/'threshold_sensitivity.csv');c=json.loads((ART/'calibration.json').read_text());tau=CONFIG['tau']
    assert all(d.groupby('condition_id').auroc.nunique()==1)
    primary=d[d.domain=='calibration95'];lo,hi=c['primary_threshold_domain']
    assert primary.threshold.min()==lo and primary.threshold.max()==hi
    assert np.min(abs(primary.threshold-tau))<1e-14

def test_scenario_pairing_and_mixed_group_retention():
    d=pd.read_csv(ART/'dependence_scenarios.csv');assert len(d)==7
    assert list(d.n_normal)==[89,89,89,74,25,74,25]
    assert list(d.n_defective)==[781,781,781,781,746,781,746]
    assert all(d.invalid_draws==0)
    a=pd.read_csv(ART/'paired_uncertainty.csv');r=a[(a.condition_id=='brightness_0.60')&(a.metric=='fpr')].iloc[0]
    assert d.iloc[0].fpr_ci_low==r.ci_low
    groups=pd.read_csv(ART/'similarity_groups.csv');assert groups.mixed_labels.any()

def test_source_preservation():
    assert not verify_manifest()

def test_metric_external_crosscheck():
    from sklearn.metrics import roc_auc_score,balanced_accuracy_score,confusion_matrix
    g=pd.read_csv(ART/'paired_predictions.csv');g=g[g.condition_id=='brightness_0.60'];y=g.label.to_numpy();s=g.shifted_score.to_numpy();p=s>=CONFIG['tau']
    m=metrics(y,s,CONFIG['tau']);assert abs(m['auroc']-roc_auc_score(y,s))<1e-12
    assert abs(m['balanced_accuracy']-balanced_accuracy_score(y,p))<1e-12
    assert np.array_equal(confusion_matrix(y,p).ravel(),[m['tn'],m['fp'],m['fn'],m['tp']])
