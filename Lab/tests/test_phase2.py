"""Read-only Phase 2 contracts; corruption fixtures never edit evidence."""
import pytest
from fastapi import HTTPException
from app.api import phase2


def test_phase2_pairs_and_exact_case_identity(client):
    summary = client.get('/api/phase2/summary').json()
    assert summary['available'] and len(summary['conditions'])==21
    assert summary['validation']['total_pairs']==18270
    assert summary['validation']['decomposition_error_max']==0
    assert len(summary['cases'])==95
    original = client.get('/api/phase2/condition/reference_1.00').json()['rows']
    shifted = client.get('/api/phase2/condition/brightness_0.60').json()['rows']
    assert len(original)==len(shifted)==870
    assert {r['image_id']:r['numeric_label'] for r in original}=={r['image_id']:r['numeric_label'] for r in shifted}
    assert sum(r['transition']=='new_false_positive' for r in shifted)==29
    assert sum(r['selection_needed_for_new_FP'] for r in shifted)==19
    assert all(r['selection_increment_B']>=0 for r in shifted)
    record = summary['cases'][0]
    case = client.get('/api/phase2/case/'+record['case_id']).json()
    assert case['image_id']==record['image_id'] and len(case['raw_reference'])==32
    for key,p in [('raw_reference','p0'),('raw_shifted','p1')]:
        grid = [v for row in case[key] for v in row]
        assert grid.index(max(grid))==case[p]
    png = client.get('/api/phase2/case/'+record['case_id']+'/image')
    assert png.status_code==200 and png.content.startswith(b'\x89PNG\r\n\x1a\n')
    control = next(r for r in summary['cases'] if r['condition_id']=='ctrl_c130_smooth')
    measured = client.get('/api/phase2/case/'+control['case_id']).json()
    assert measured['target_condition']=='contrast_1.30'
    assert abs(max(v for row in measured['raw_target'] for v in row)-measured['target_decomposition']['shifted_score'])<1e-9
    assert measured['target_decomposition']['image_id']==measured['image_id']
    assert client.get('/api/phase2/case/'+control['case_id']+'/comparison').content.startswith(b'\x89PNG')
    assert client.get('/api/phase2/case/'+record['case_id']+'/comparison').status_code==404


def test_phase2_provenance_and_all_required_reports(client):
    data = client.get('/api/phase2/provenance').json()
    assert data['phase1_snapshot_files']==225
    assert data['validation']['reference_bridge_map_max_error']==0
    assert data['photometric_bridge']['historical_uint8_pairs_bitwise_equal']==13050
    assert data['environment']['batch']==32 and data['environment']['chunk']==2048
    for name in phase2.DOWNLOADS:
        response = client.get('/api/phase2/file/'+name)
        assert response.status_code==200 and len(response.content)>50,name


@pytest.mark.parametrize('path',['condition/brightness_0.61','condition/EXP004','case/not_measured','case/not_measured/image','file/tokens.json','file/lab.db','file/common.py'])
def test_phase2_rejects_unregistered_or_private_files(client,path):
    assert client.get('/api/phase2/'+path).status_code==404


def test_phase2_missing_release_state(client,monkeypatch):
    monkeypatch.setattr(phase2,'release',lambda:None)
    assert client.get('/api/phase2/summary').json()['available'] is False
    assert client.get('/api/phase2/condition/reference_1.00').status_code==404


def test_phase2_corrupt_artifact_is_withheld(client,monkeypatch):
    original = phase2.check_hash
    def fixture(path,expected):
        if path.name=='lab_summary.json': raise HTTPException(409,'Software corruption fixture')
        return original(path,expected)
    monkeypatch.setattr(phase2,'check_hash',fixture)
    assert client.get('/api/phase2/summary').status_code==409


def test_phase2_changed_phase1_snapshot_is_withheld(client,monkeypatch):
    original = phase2.check_hash
    def fixture(path,expected):
        if path.name=='EXPERIMENT_PROTOCOL.yaml': raise HTTPException(409,'Software snapshot fixture')
        return original(path,expected)
    phase2.verify_snapshot.cache_clear()
    monkeypatch.setattr(phase2,'check_hash',fixture)
    assert client.get('/api/phase2/summary').status_code==409
    phase2.verify_snapshot.cache_clear()


@pytest.mark.parametrize('path',['summary','condition/brightness_0.60','case/case_001'])
def test_phase2_never_executes_over_http(client,path):
    assert client.post('/api/phase2/'+path).status_code==405
