import numpy as np
import pandas as pd
import pytest
from sklearn.metrics import roc_auc_score
from statistics_core import *

@pytest.mark.parametrize('s',[[0,1,2,3],[1,1,1,1],[2,1,2,1]])
def test_weighted_auc_ties_and_repeated_ids(s):
    y=np.array([0,0,1,1]);w=np.array([[1,1,1,1],[0,2,3,1]])
    result=weighted_auc(y,s,w)
    for i,weights_ in enumerate(w):
        ix=np.repeat(np.arange(4),weights_)
        assert result[i]==pytest.approx(roc_auc_score(y[ix],np.array(s)[ix]))

def test_metric_equality_and_confusion():
    m=metrics(np.array([0,0,1,1]),np.array([0,1,1,0]),1.)
    assert (m['tn'],m['fp'],m['fn'],m['tp'])==(1,1,1,1)
    assert m['auroc']==.5 and m['balanced_accuracy']==.5

def test_alignment_rejects_missing_and_duplicate():
    assert list(align(pd.DataFrame({'image_id':['b','a'],'v':[2,1]}),['a','b']).v)==[1,2]
    for frame in [pd.DataFrame({'image_id':['a']}),pd.DataFrame({'image_id':['a','a']})]:
        with pytest.raises(ValueError):align(frame,['a','b'])

def test_rounding_ambiguity():
    assert list(ambiguity([.9,1,1.1],1.,.001))==['definitely_normal','ambiguous','definitely_anomalous']

def test_bootstrap_reproducible_and_class_preserving():
    y=np.array([0,0,1,1,1]);a=weights(y,100,11);assert np.array_equal(a,weights(y,100,11))
    assert np.all(a[:,:2].sum(1)==2) and np.all(a[:,2:].sum(1)==3)
    d=bootstrap_deltas(y,np.arange(5),[np.arange(5)],2.,a)
    assert np.max(abs(d))==0

def test_mixed_graph_not_split_and_singletons():
    g=graph_components(['a','b','c','d'],[('a','b'),('b','c')]);assert g['a']==g['c']!=g['d']
    w=weights([0,1,0,1],100,11,[g[x] for x in ['a','b','c','d']])
    assert np.array_equal(w[:,0],w[:,1]) and np.array_equal(w[:,1],w[:,2])

def test_degenerate_bootstrap_and_holm():
    assert np.isnan(weighted_auc([0,1],[0,1],[[1,0]])[0])
    assert interval([np.nan,np.nan])==[None,None]
    assert np.allclose(holm([.01,.04,.03]),[.03,.06,.06])

def test_transitions_by_actual_pair():
    t=transitions(np.array([0,0,1,1]),np.array([0,1,0,1]),np.array([1,0,1,0]),.5)
    assert list(t)==['new_false_positive','recovered_error','recovered_error','new_false_negative']
    assert mcnemar_counts(t)==(2,2,1.)
