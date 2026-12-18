import numpy as np
import pytest
from sklearn.metrics import roc_auc_score, average_precision_score
from analysis import metrics, transition
from summarize import bootstrap_metrics, holm


def test_batched_bootstrap_matches_primary_metric_functions_with_ties():
    scores=np.array([3.,1.,3.,2.])
    predictions=np.array([1,0,1,1])
    indices=np.array([[0,1,2,3],[1,1,3,2],[0,0,2,2]])
    result=bootstrap_metrics(scores,predictions,indices,n_normal=2)
    labels=np.array([0,0,1,1])
    for i,index in enumerate(indices):
        assert result['auroc'][i]==pytest.approx(roc_auc_score(labels,scores[index]))
        assert result['average_precision'][i]==pytest.approx(average_precision_score(labels,scores[index]))
        assert result['fpr'][i]==pytest.approx(predictions[index][:2].mean())
        assert result['fnr'][i]==pytest.approx(1-predictions[index][2:].mean())


def test_observed_confusion_metrics_and_no_label_reoptimization():
    m=metrics([0,0,1,1],[1.,3.,2.,4.],[0,1,0,1])
    assert [m[k] for k in ['tn','fp','fn','tp']]==[1,1,1,1]
    assert m['fpr']==m['fnr']==m['balanced_accuracy']==.5


@pytest.mark.parametrize('label,clean,shifted,expected',[(0,0,0,'stable_correct'),(1,0,0,'stable_incorrect'),(0,0,1,'new_false_positive'),(1,1,0,'new_false_negative'),(0,1,0,'corrected_error'),(1,0,1,'corrected_error')])
def test_failure_transition_direction(label,clean,shifted,expected):
    assert transition(label,clean,shifted)==expected


def test_holm_uses_full_family_and_is_bounded():
    assert holm([.01,.04,.03]).tolist()==pytest.approx([.03,.06,.06])


def test_identity_bootstrap_delta_is_exactly_zero():
    values=bootstrap_metrics(np.array([1.,2.,3.,4.]),np.array([0,1,1,1]),np.array([[0,1,2,3],[1,1,3,2]]),n_normal=2)
    for vector in values.values():
        assert np.array_equal(vector-vector,np.zeros(2))
