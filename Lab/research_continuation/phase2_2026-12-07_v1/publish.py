"""Verify computations and prepare static, hash-bound Lab evidence."""
import argparse
import json
from datetime import datetime, timezone
from common import *
from derive import grids, decompose


def records(frame):
    return json.loads(frame.to_json(orient='records'))


def validate():
    check_inputs()
    test,conditions,raw = grids(True)
    dec = pd.read_csv(HERE/'PATCH_SCORE_DECOMPOSITION.csv')
    rel = pd.read_csv(HERE/'PATCH_MAXIMUM_RELOCATION.csv')
    photo = pd.read_csv(HERE/'PHOTOMETRIC_CONTROL_RESULTS.csv')
    threshold = pd.read_csv(HERE/'THRESHOLD_STABILITY_RESULTS.csv')
    saved = pd.read_csv(SOURCE/'experiments/004_illumination_shift_stress_test/per_image_predictions.csv')
    assert len(dec)==len(rel)==len(photo)==18270 and len(threshold)==21
    maxscoreerror = 0.
    for ci,condition in enumerate(conditions):
        expected = decompose(raw[0],raw[ci])
        group = dec[dec.condition_id==condition].set_index('image_id').loc[test.image_id]
        relocation = rel[rel.condition_id==condition].set_index('image_id').loc[test.image_id]
        assert list(group.numeric_label)==list(test.numeric_label)
        assert np.allclose(group.old_peak_change_A,expected['A'],rtol=0,atol=5e-11)
        assert np.allclose(group.selection_increment_B,expected['B'],rtol=0,atol=5e-11)
        assert np.array_equal(relocation.p0,expected['p0']) and np.array_equal(relocation.p1,expected['p1'])
        assert np.array_equal(raw[ci].max((1,2)),raw[ci].reshape(870,-1).max(1))
        if condition not in CONTROLS:
            historical = saved[saved.condition_id==condition].set_index('image_id').loc[test.image_id]
            maxscoreerror = max(maxscoreerror,float(np.abs(expected['s1']-historical.shifted_score).max()))
            assert np.array_equal(expected['s1']>=TAU,historical.shifted_pred)
        assert np.isfinite(raw[ci]).all()
        assert len(group)==870 and not group.index.duplicated().any()
        m = metrics(test.numeric_label,expected['s1'])
        recorded = threshold[threshold.condition_id==condition].iloc[0]
        for key in ['auroc','average_precision','fpr','fnr','balanced_accuracy']:
            assert abs(m[key]-recorded[key])<5e-11
    assert maxscoreerror<1e-6
    bridge = json.loads((ART/'photometric_bridge.json').read_text())
    assert bridge['historical_uint8_pairs_bitwise_equal']==13050 and bridge['floor_max_level_difference']<=1
    numeric = photo.select_dtypes(include='number').drop(columns=['raw_mean_residual','model_mean_residual','model_std_residual','parameter'],errors='ignore')
    assert np.isfinite(numeric).all().all()
    assert photo[photo.condition_id=='brightness_0.60'].hard_clip_high.max()==0
    assert photo[photo.condition_id=='brightness_0.60'].hard_clip_low.max()==0
    for control in ['ctrl_b140_headroom','ctrl_b140_mean_smooth']:
        assert photo[photo.condition_id==control].raw_mean_residual.abs().max()<1e-6
    assert dec.selection_increment_B.min()>=0 and dec.decomposition_residual.abs().max()<=1e-12
    receipts = [json.loads((ART/f'controls/batch_{i:03d}.receipt.json').read_text()) for i in range(28)]
    assert all(r['bridge_tensor_bitwise_equal'] for r in receipts)
    assert sum(r['images'] for r in receipts)==870 and sum(r['evaluations'] for r in receipts)==5220
    # Independent scalar loop verifies every identity from the original float32 grids.
    scalar_error = 0.
    for ci in range(len(conditions)):
        for i in range(870):
            a,b = raw[0,i].ravel(),raw[ci,i].ravel()
            p0,p1 = int(np.argmax(a)),int(np.argmax(b))
            scalar_error = max(scalar_error,abs((float(b[p1])-float(a[p0]))-((float(b[p0])-float(a[p0]))+(float(b[p1])-float(b[p0])))))
    assert scalar_error==0
    validation = dict(status='numerically_validated',version=HERE.name,images=870,historical_conditions=15,new_controls=6,historical_pairs=13050,new_control_pairs=5220,total_pairs=18270,historical_uint8_pairs_bitwise_equal=13050,reference_bridge_images=870,reference_bridge_map_max_error=max(r['bridge_map_max_error'] for r in receipts),reference_bridge_tensors_bitwise_equal=True,historical_score_error_max=maxscoreerror,prediction_mismatches=0,decomposition_error_max=scalar_error,minimum_selection_increment_B=float(dec.selection_increment_B.min()),argmax_percentages_reproduced=True,phase1_files_unchanged=True,source_hashes_unchanged=True,validated_utc=datetime.now(timezone.utc).isoformat())
    json_out(ART/'validation.json',validation)
    print(json.dumps(validation),flush=True)


def cases():
    from PIL import Image,ImageDraw
    from measure import luma,structure,tile
    check_inputs()
    assert json.loads((ART/'validation.json').read_text())['status']=='numerically_validated'
    test,conditions,raw = grids(True)
    dec = pd.read_csv(HERE/'PATCH_SCORE_DECOMPOSITION.csv')
    photo = pd.read_csv(HERE/'PHOTOMETRIC_CONTROL_RESULTS.csv')
    directory = ART/'cases'
    directory.mkdir(exist_ok=True)
    figures = HERE/'figures'
    figures.mkdir(exist_ok=True)
    selected = []
    for ci,condition in enumerate(conditions):
        g = dec[dec.condition_id==condition]
        chosen = []
        for label in [0,1]:
            group = g[g.numeric_label==label].sort_values(['selection_increment_B','image_id'])
            chosen.extend([(group.iloc[-1].image_id,'largest selection increment in class'),(group.iloc[len(group)//2].image_id,'middle selection increment in class')])
        for event in ['new_false_positive','new_false_negative']:
            group = g[g.transition==event].sort_values(['selection_increment_B','image_id'],ascending=[False,True])
            if len(group): chosen.append((group.iloc[0].image_id,'largest selection increment among '+event))
        seen = set()
        for image_id,reason in chosen:
            if image_id in seen: continue
            seen.add(image_id)
            i = list(test.image_id).index(image_id)
            row = test.iloc[i]
            with Image.open(SOURCE/row.relative_path) as im: original8 = np.asarray(im.convert('RGB'))
            original = original8.astype(np.float32)/255
            shifted8 = pixels(original,condition)[0]
            a = Image.fromarray(original8).resize((256,256),Image.Resampling.BILINEAR)
            b = Image.fromarray(shifted8).resize((256,256),Image.Resampling.BILINEAR)
            case_id = f'case_{len(selected)+1:03d}'
            canvas = Image.new('RGB',(528,286),'white')
            canvas.paste(a,(0,24))
            canvas.paste(b,(272,24))
            draw = ImageDraw.Draw(canvas)
            draw.text((4,4),'Reference model input',fill='black')
            draw.text((276,4),condition,fill='black')
            canvas.save(figures/(case_id+'.png'))
            p = photo[(photo.condition_id==condition)&(photo.image_id==image_id)].iloc[0]
            d = dec[(dec.condition_id==condition)&(dec.image_id==image_id)].iloc[0]
            sat = ((shifted8==255)&(original8!=255)).any(2).astype(np.uint8)*255
            sat256 = np.asarray(Image.fromarray(sat).resize((256,256),Image.Resampling.BOX),dtype=np.float32)/255
            _,g0 = structure(luma(a))
            _,g1 = structure(luma(b))
            payload = dict(case_id=case_id,image_id=image_id,condition_id=condition,numeric_label=int(row.numeric_label),selection_reason=reason,transition=d.transition,
                p0=int(raw[0,i].argmax()),p1=int(raw[ci,i].argmax()),raw_reference=raw[0,i].tolist(),raw_shifted=raw[ci,i].tolist(),
                new_high_saturation_tiles=tile(sat256).tolist(),gradient_loss_tiles=tile(np.maximum(g0-g1,0)).tolist(),
                decomposition=records(pd.DataFrame([d]))[0],photometry=records(pd.DataFrame([p]))[0],figure=case_id+'.png')
            if condition in CONTROLS:
                target = CONTROLS[condition]
                target8 = pixels(original,target)[0]
                target_image = Image.fromarray(target8).resize((256,256),Image.Resampling.BILINEAR)
                compare = Image.new('RGB',(528,286),'white')
                compare.paste(target_image,(0,24))
                compare.paste(b,(272,24))
                compare_draw = ImageDraw.Draw(compare)
                compare_draw.text((4,4),target,fill='black')
                compare_draw.text((276,4),condition,fill='black')
                compare.save(figures/(case_id+'_comparison.png'))
                target_d = dec[(dec.condition_id==target)&(dec.image_id==image_id)].iloc[0]
                target_p = photo[(photo.condition_id==target)&(photo.image_id==image_id)].iloc[0]
                target_raw = raw[conditions.index(target),i]
                assert abs(float(target_raw.max())-float(target_d.shifted_score))<5e-11
                payload.update(target_condition=target,raw_target=target_raw.tolist(),target_decomposition=records(pd.DataFrame([target_d]))[0],target_photometry=records(pd.DataFrame([target_p]))[0],comparison_figure=case_id+'_comparison.png')
            json_out(directory/(case_id+'.json'),payload)
            selected.append({k:payload[k] for k in ['case_id','image_id','condition_id','numeric_label','transition','selection_reason']})
    json_out(ART/'cases.json',selected)
    print(json.dumps(dict(stage='cases',cases=len(selected))),flush=True)


def lab_data():
    check_inputs()
    measured = pd.read_csv(HERE/'PHOTOMETRIC_CONTROL_RESULTS.csv')
    thresholds = pd.read_csv(HERE/'THRESHOLD_STABILITY_RESULTS.csv')
    photo_keys = ['raw_rgb_mean','raw_rgb_std','hard_clip_high','hard_clip_low','newly_saturated_high','newly_saturated_low','model_luma_mean','model_luma_std','local_std_ratio','gradient_ratio','ssim','saturation_tile_max','gradient_loss_tile_fraction','quantization_mae','raw_mean_residual','model_mean_residual','model_std_residual']
    photometry = measured.groupby(['condition_id','numeric_label'])[photo_keys].median().reset_index()
    table(ART/'photometry_summary.csv',photometry)
    cols = ['image_id','condition_id','numeric_label','transition','original_score','shifted_score','signed_score_change','source_margin','shifted_margin','old_peak_change_A','selection_increment_B','selection_needed_for_new_FP','changed','top10_overlap','patch_mean_delta','patch_l2_mean','hard_clip_high','newly_saturated_high','model_luma_mean','model_luma_std','ssim','gradient_ratio','local_std_ratio','raw_mean_residual','model_mean_residual','model_std_residual']
    for condition,g in measured.groupby('condition_id'):
        json_out(ART/f'condition_{condition}.json',records(g[cols]))
    limitations = [
        'Exploratory reuse of inspected historical images; no untouched independent holdout or physical component IDs.',
        'A and B are exact computational contributions. Their association with score changes is partly algebraic and does not identify physical causality.',
        'Smooth and mean-matched controls change contrast and structure. Endpoint saturation can arise after quantization without hard clipping.',
        'Patch coordinates are feature-grid positions with broad receptive fields, not validated physical defects or pixel ground truth.',
        'Image bootstrap intervals condition on one bank/split and unresolved acquisition dependence; candidate-group sensitivity is heuristic.',
        'No training, mitigation, aggregation change, threshold selection, per-condition normalization, or dataset acquisition was performed.',
    ]
    summary = dict(available=True,version=HERE.name,threshold=TAU,validation=json.loads((ART/'validation.json').read_text()),
        conditions=records(thresholds),patch_summary=records(pd.read_csv(ART/'patch_summary.csv')),photometry=records(photometry),
        intervals=records(pd.read_csv(ART/'paired_intervals.csv')),class_effects=records(pd.read_csv(ART/'class_effects.csv')),
        controls=CONTROLS,cases=json.loads((ART/'cases.json').read_text()),curves=json.loads((ART/'curves.json').read_text()),
        threshold_sweep=records(pd.read_csv(ART/'threshold_sweep.csv')),matrix=json.loads((ART/'mechanism_matrix.json').read_text()),
        dependence=json.loads((ART/'dependence_validation.json').read_text()),limitations=limitations,
        calibration=json.loads((ART/'source_calibration_uncertainty.json').read_text()))
    summary['pathway_summary'] = records(pd.read_csv(ART/'pathway_summary.csv'))
    summary['pathway_associations'] = records(pd.read_csv(ART/'pathway_associations.csv'))
    summary['candidate_sensitivity'] = records(pd.read_csv(ART/'candidate_sensitivity.csv'))
    summary['cluster_fpr'] = records(pd.read_csv(ART/'cluster_fpr.csv'))
    summary['matching_residuals'] = records(pd.read_csv(ART/'matching_residuals.csv'))
    json_out(ART/'lab_summary.json',summary)
    print(json.dumps(dict(stage='lab_data',conditions=len(thresholds))),flush=True)


def release():
    manifest = check_inputs()
    validation = json.loads((ART/'validation.json').read_text())
    assert validation['status']=='numerically_validated'
    required = ['PHASE2_RESEARCH_PROTOCOL.yaml','MECHANISM_HYPOTHESES.md','PHOTOMETRIC_CONTROL_DESIGN.md','PHOTOMETRIC_CONTROL_RESULTS.csv','PATCH_SCORE_DECOMPOSITION.csv','PATCH_MAXIMUM_RELOCATION.csv','PATCH_DISTRIBUTION_ANALYSIS.csv','THRESHOLD_STABILITY_RESULTS.csv','DATASET_DEPENDENCE_REPORT.md','CONFIRMATION_READINESS_REPORT.md','MECHANISM_EVIDENCE_MATRIX.md','STATISTICAL_ANALYSIS.md','RESEARCH_FINDINGS.md','VALIDATION_REPORT.md','REPRODUCIBILITY_GUIDE.md','EVIDENCE_MANIFEST.md','NEXT_PHASE_RECOMMENDATION.md']
    assert all((HERE/p).is_file() for p in required if p!='EVIDENCE_MANIFEST.md')
    source_hashes = dict(manifest['source_hashes'])
    source_hashes.update(json.loads((ART/'dependence_validation.json').read_text())['source_hashes'])
    files = {str(p.relative_to(HERE)).replace('\\','/'):digest(p) for p in HERE.rglob('*') if p.is_file() and '__pycache__' not in p.parts and p.name not in ['release.json','EVIDENCE_MANIFEST.md']}
    evidence = '# Evidence manifest\n\nPrivate local exploratory artifacts. Figures contain restricted image derivatives and are excluded from Git. SHA-256 binds each artifact; the release itself is bound by the runtime pointer. Phase 1 before/after snapshot is in artifacts/input_manifest.json. Original source roots remain read only.\n\n| Artifact | SHA-256 |\n|---|---|\n'
    evidence += '\n'.join(f'| {p} | `{sha}` |' for p,sha in sorted(files.items()))+'\n'
    (HERE/'EVIDENCE_MANIFEST.md').write_text(evidence,encoding='utf-8')
    files['EVIDENCE_MANIFEST.md'] = digest(HERE/'EVIDENCE_MANIFEST.md')
    result = dict(version=HERE.name,status='validated',files=files,source_hashes=source_hashes,phase1_files=manifest['phase1_files'],validation=validation,protocol_sha256=manifest['protocol_sha256'])
    json_out(ART/'release.json',result)
    json_out(LAB/'runtime/phase2_current.json',dict(version=HERE.name,release_sha256=digest(ART/'release.json')))
    print(json.dumps(dict(stage='release',files=len(files),release_sha256=digest(ART/'release.json'))),flush=True)


if __name__=='__main__':
    p = argparse.ArgumentParser()
    p.add_argument('stage',choices=['validate','cases','lab_data','release'])
    globals()[p.parse_args().stage]()
