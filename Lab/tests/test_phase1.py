import pytest
from fastapi import HTTPException
from app.api import phase1


def test_validated_phase1_release_and_paired_ids(client):
    summary=client.get('/api/phase1/summary').json()
    assert summary['available'] and summary['validation']['image_condition_rows']==13050
    assert summary['validation']['prediction_mismatches']==0
    assert len(summary['conditions'])==15 and len(summary['cases'])==80
    clean=client.get('/api/phase1/condition/reference_1.00').json()['rows']
    shifted=client.get('/api/phase1/condition/brightness_0.60').json()['rows']
    assert len(clean)==len(shifted)==870
    assert {r['image_id']:r['numeric_label'] for r in clean}=={r['image_id']:r['numeric_label'] for r in shifted}
    assert all(r['patch_l2_mean']==0 for r in clean)


def test_phase1_provenance_and_actual_case_file(client):
    provenance=client.get('/api/phase1/provenance').json()
    assert provenance['environment']['frozen_parameters']
    assert provenance['environment']['batch_size']==32
    assert 'memory_shape: [5000, 1536]' in provenance['protocol']
    case=client.get('/api/phase1/case/case_001')
    assert case.status_code==200 and case.content.startswith(b'\x89PNG\r\n\x1a\n')
    assert client.get('/api/phase1/file/FEATURE_DRIFT_RESULTS.csv').status_code==200


@pytest.mark.parametrize('path',['condition/EXP004','condition/brightness_0.61','case/not_measured','file/tokens.json','file/lab.db'])
def test_phase1_has_no_unregistered_scientific_or_private_fallback(client,path):
    assert client.get('/api/phase1/'+path).status_code==404


def test_phase1_missing_release_is_explicit(client,monkeypatch):
    monkeypatch.setattr(phase1,'release',lambda:None)
    response=client.get('/api/phase1/summary')
    assert response.status_code==200 and response.json()['available'] is False
    assert client.get('/api/phase1/condition/reference_1.00').status_code==404


def test_phase1_withholds_changed_artifact_instead_of_substitution(client,monkeypatch):
    original=phase1.check_hash
    def check(path,expected):
        if path.name=='lab_summary.json': raise HTTPException(409,'Non-scientific hash-failure fixture')
        return original(path,expected)
    monkeypatch.setattr(phase1,'check_hash',check)
    assert client.get('/api/phase1/summary').status_code==409


def test_phase1_never_executes_through_http(client):
    assert client.post('/api/phase1/summary').status_code==405
