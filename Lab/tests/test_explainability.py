import base64
import io
import uuid
from pathlib import Path
import numpy as np
import pytest
from PIL import Image
from app.api.explain import raw_transform
from app.core.config import settings

IMAGE = "casting_512x512_ok_front_cast_ok_0_5728"


@pytest.mark.parametrize("family,parameter,condition", [("brightness",.6,"brightness_0.60"),("gamma",.7,"gamma_0.70"),("contrast",1.3,"contrast_1.30"),("gamma",1,"reference_1.00")])
def test_transform_matches_existing_saved_condition_preview(client,family,parameter,condition):
    response=client.get('/api/explain/transform',params={'image_id':IMAGE,'family':family,'parameter':parameter})
    assert response.status_code==200
    d=response.json()
    expected=client.get(f'/api/inspector/images/{IMAGE}/render',params={'condition_id':condition,'size':256})
    reconstructed=base64.b64decode(d['transformed_preview'].split(',')[1])
    assert np.array_equal(np.array(Image.open(io.BytesIO(reconstructed))),np.array(Image.open(io.BytesIO(expected.content))))
    assert d['evidence_type']=='reconstructed' and d['matching_saved_condition']==condition
    assert sum(d['original']['histogram'])==sum(d['transformed']['histogram'])==512*512
    assert 'prediction' not in d and 'score' not in d
    if parameter==1:
        assert d['original']==d['transformed'] and d['clipped_low_fraction']==d['clipped_high_fraction']==0


def test_transform_equations_and_unmeasured_settings(client):
    x=np.array([0,.25,.5,1],dtype=np.float32)
    assert np.allclose(raw_transform(x,'brightness',1.4,.5),[0,.35,.7,1.4])
    assert np.allclose(raw_transform(x,'gamma',.5,.5),[0,.5,np.sqrt(.5),1])
    assert np.allclose(raw_transform(x,'contrast',2,.5),[-.5,0,.5,1.5])
    d=client.get('/api/explain/transform',params={'image_id':IMAGE,'family':'brightness','parameter':.65}).json()
    assert d['matching_saved_condition'] is None
    for query in ({'family':'invalid'},{'parameter':'nan'},{'parameter':0},{'parameter':5}):
        assert client.get('/api/explain/transform',params={'image_id':IMAGE,**query}).status_code==422
    assert client.get('/api/explain/transform?image_id=unknown').status_code==404


def test_changed_source_is_not_presented_as_the_imported_image(client,monkeypatch):
    from app.api import explain
    replacement=settings.runtime_dir/'tests'/f'changed-image-{uuid.uuid4().hex}.bin'
    replacement.write_bytes(b'Software fixture, not a research source')
    monkeypatch.setattr(explain,'resolve_relative_in_root',lambda *a:replacement)
    assert client.get('/api/explain/transform',params={'image_id':IMAGE}).status_code==409


def test_recorded_decisions_transitions_and_threshold_independence(client):
    source=client.get('/api/results/exp003/condition/brightness_0.60').json()
    d=client.get('/api/explain/conditions/brightness_0.60').json()
    assert d['evidence_type']=='actual_saved_evidence'
    assert len(d['predictions'])==870
    assert d['original']['fp']==10 and d['shifted']['fp']==39
    assert d['shifted']['normal_count']==89 and d['shifted']['defective_count']==781
    mapping={r['image_id']:r for r in source['predictions']}
    assert all(r['shifted_prediction']==mapping[r['image_id']]['shifted_pred'] for r in d['predictions'])
    transitions=[r for r in d['predictions'] if r['original_outcome']=='TN' and r['shifted_outcome']=='FP']
    assert len(transitions)==29
    assert len(d['vulnerable_normals'])==89 and all(r['condition_count']==15 for r in d['vulnerable_normals'])
    assert all(r['noncollapse_condition_count']==11 for r in d['vulnerable_normals'])
    assert sum(r['rejected_noncollapse']>0 for r in d['vulnerable_normals'])==83
    assert sum(r['rejected_conditions']>0 for r in d['vulnerable_normals'])==89
    scenario=client.get('/api/explain/conditions/brightness_0.60?threshold=0').json()
    assert scenario['evidence_type']=='exploratory_rethresholding'
    assert scenario['shifted']['fp']==89 and scenario['shifted']['fn']==0 and scenario['shifted']['balanced_accuracy']==.5
    assert scenario['ranking']==d['ranking']
    assert scenario['vulnerable_normals']==d['vulnerable_normals']
    restored=client.get('/api/explain/conditions/brightness_0.60').json()
    assert restored==d
    assert client.get('/api/explain/conditions/missing').status_code==404
    assert client.get('/api/explain/conditions/reference_1.00?threshold=nan').status_code==422
    assert client.get('/api/explain/conditions/reference_1.00?threshold=-1').status_code==422
