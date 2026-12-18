import json
import pytest
from fastapi import HTTPException
from app.api import reanalysis

def test_actual_reanalysis_contract(client):
    r=client.get('/api/reanalysis/summary');assert r.status_code==200
    d=r.json();assert len(d['validation_scores'])==80 and len(d['conditions'])==21
    assert d['threshold']==2.3677060484886168
    assert len(d['scenarios'])==7
    pairs=client.get('/api/reanalysis/pairs/brightness_0.60').json()['rows']
    assert len(pairs)==870 and sum(r['transition']=='new_false_positive' for r in pairs)==29
    assert sum(r['label']==0 for r in pairs)==89
    assert len(d['claims'])>=12
    assert client.get('/api/reanalysis/artifact/ANALYSIS_PROTOCOL.md').status_code==200

@pytest.mark.parametrize('path',['pairs/EXP004','pairs/reference_1.00','artifact/config/tokens.json','artifact/../tokens.json','artifact/run_analysis.py'])
def test_reanalysis_rejects_unregistered_artifacts(client,path):
    assert client.get('/api/reanalysis/'+path).status_code in (404,403)

def test_reanalysis_tamper_fixture_rejected(tmp_path):
    file=tmp_path/'evidence.json';file.write_text('changed')
    with pytest.raises(HTTPException):reanalysis.artifact(tmp_path,{'files':{'evidence.json':'0'*64}},'evidence.json')

def test_reanalysis_missing_release(client,monkeypatch):
    monkeypatch.setattr(reanalysis,'required',lambda:(_ for _ in ()).throw(HTTPException(404,'No local release')))
    assert client.get('/api/reanalysis/summary').status_code==404
