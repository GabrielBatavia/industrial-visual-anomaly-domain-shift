"""Independently verify consolidated evidence, then build a read-only Lab release."""
import json
from pathlib import Path
import numpy as np
import pandas as pd
from analysis import HERE, LAB, SOURCE, ART, digest, check_inputs, inputs, write_json


def main():
    initial=check_inputs()
    dataset=json.loads((ART/'dataset_recheck.json').read_text())
    assert dataset['decoded_images_verified']==dataset['phashes_recomputed']==1300
    assert dataset['candidate_set_matches_saved'] and dataset['candidate_pairs']==772
    validation=json.loads((ART/'validation.json').read_text())
    assert validation['status']=='validated'
    features=pd.read_csv(HERE/'FEATURE_DRIFT_RESULTS.csv')
    failures=pd.read_csv(HERE/'PAIRED_FAILURE_ANALYSIS.csv')
    results=pd.read_csv(HERE/'DOMAIN_SHIFT_RESULTS.csv')
    summaries=pd.read_csv(ART/'FEATURE_DRIFT_SUMMARY.csv')
    intervals=pd.read_csv(ART/'PAIRED_BOOTSTRAP.csv')
    associations=pd.read_csv(ART/'DRIFT_SCORE_ASSOCIATIONS.csv')
    cases=json.loads((ART/'cases.json').read_text())
    test,pred,cond,conditions=inputs()
    assert len(features)==len(failures)==13050 and len(intervals)==70
    assert (features.nn_abs_change_mean <= features.patch_l2_mean+1e-3).all()
    projection=np.load(ART/'projection.npz',allow_pickle=False)
    with np.load(ART/'measured_arrays.npz',allow_pickle=False) as arrays:
        assert list(arrays['image_ids'])==list(test.image_id)
        assert list(arrays['conditions'])==conditions
        assert arrays['raw_distances'].shape==(15,870,32,32)
        assert arrays['pooled_descriptors'].shape==(15,870,1536)
        assert np.isfinite(arrays['raw_distances']).all() and np.isfinite(arrays['pooled_descriptors']).all()
        coordinate_error=0.
        for ci,condition in enumerate(conditions):
            group=features[features.condition_id==condition].set_index('image_id').loc[test.image_id]
            assert np.array_equal(arrays['raw_distances'][ci].reshape(870,-1).max(1),group.recomputed_score.values.astype(np.float32))
            coordinates=(arrays['pooled_descriptors'][ci]-projection['mean'])@projection['axes']
            coordinate_error=max(coordinate_error,float(np.max(np.abs(coordinates-group[['pca1','pca2']].values))))
        assert coordinate_error < 1e-3
    source_table=pd.read_csv(SOURCE/'experiments/004_illumination_shift_stress_test/condition_metrics.csv').drop_duplicates('condition_id').set_index('condition_id')
    for row in results.to_dict('records'):
        expected=source_table.loc[row['condition_id']]
        assert all(row[k]==int(expected[k]) for k in ['tn','fp','fn','tp'])
    validation.update(independent_checks=dict(nn_distance_lipschitz_mean_bound=True,raw_map_max_equals_recomputed_score=True,shared_pca_coordinate_max_abs_error=coordinate_error,confusion_counts_match_historical_source=True))
    write_json(ART/'validation.json',validation)
    details={}
    for condition in conditions:
        rows=failures[failures.condition_id==condition].copy()
        clean=features[features.condition_id=='reference_1.00'][['image_id','pca1','pca2']].rename(columns={'pca1':'clean_pca1','pca2':'clean_pca2'})
        rows=rows.merge(clean,on='image_id',validate='one_to_one')
        selected=['image_id','numeric_label','original_score','shifted_score','original_pred','shifted_pred','transition','abs_score_change','patch_l2_mean','patch_cosine_mean','nn_abs_change_mean','pca1','pca2','clean_pca1','clean_pca2']
        details[condition]=rows[selected].to_dict('records')
        write_json(ART/f'condition_{condition}.json',details[condition])
    payload=dict(available=True,version=HERE.name,validation=validation,conditions=results.to_dict('records'),feature_summary=summaries.to_dict('records'),intervals=intervals.to_dict('records'),associations=associations.to_dict('records'),cases=cases,pca=dict(basis='Single previously verified normal-training-bank randomized PCA basis, reused unchanged',explained_variance_ratio=projection['explained_variance_ratio'].tolist(),proxy='Spatial mean of actual patch descriptors; not the detector image score'),limitations=['Historical test reused; exploratory results only','Unknown physical-component dependence; candidate grouping is sensitivity only','Digital transformations are not physical lighting or severity-matched families','Feature/error association does not isolate causality or defect attribution','No pixel ground truth, no mitigation or training in this phase'])
    write_json(ART/'lab_summary.json',payload)
    payload['score_extent']=[float(pred[['original_score','shifted_score']].min().min()),float(pred[['original_score','shifted_score']].max().max())]
    payload['pca_extent']={key:[float(features[key].min()),float(features[key].max())] for key in ['pca1','pca2']}
    payload['threshold']=2.3677060484886168
    write_json(ART/'lab_summary.json',payload)
    reference=results[results.condition_id=='reference_1.00'].iloc[0]
    dark=results[results.condition_id=='brightness_0.60'].iloc[0]
    bright=results[results.condition_id=='brightness_1.40'].iloc[0]
    contrast=results[results.condition_id=='contrast_1.30'].iloc[0]
    lines=['# Research findings','', '7 December 2026. All findings are exploratory and conditional on the historical image split, frozen model/bank and source-calibrated threshold.','', '## Verified pre-existing score behavior','',f'- Reference AUROC {reference.auroc:.8f}, FPR {reference.fpr:.4%} ({int(reference.fp)}/89), FNR {reference.fnr:.4%} ({int(reference.fn)}/781).',f'- brightness_0.60: AUROC {dark.auroc:.8f}, FPR {dark.fpr:.4%}, delta FPR {(dark.fpr-reference.fpr)*100:.3f} percentage points. High ranking does not preserve the source threshold decisions.',f'- brightness_1.40: AUROC {bright.auroc:.8f}, FPR {bright.fpr:.2%}; contrast_1.30: AUROC {contrast.auroc:.8f}, FPR {contrast.fpr:.2%}. Both reject all images; zero FNR alone is not useful robustness.','', '## Newly measured feature evidence','',f'- All {len(features):,} image-condition rows have aligned-patch L2/cosine measurements, native layer diagnostics and raw nearest-bank distances. Maximum reproduction error: {validation["score_error_max"]:.3g}; no prediction mismatches.','- Reference-to-reference aligned-patch L2 displacement is exactly zero. Mean nearest-distance changes satisfy the Euclidean distance-to-set bound within the fixed numerical tolerance.','- The table below reports class medians of the per-image mean 1536-D patch displacement. Layer-relative values are normalized Frobenius shifts; absolute magnitudes across native layers should not be compared as equivalent units.','', '| Condition | Class | Mean-patch L2 (median) | Cosine distance (median) | Relative layer2 | Relative layer3 |','|---|---|---:|---:|---:|---:|']
    for row in summaries[summaries.condition_id.isin(['brightness_0.60','brightness_1.40','contrast_1.30','gamma_0.70'])].to_dict('records'):
        lines.append(f'| {row["condition_id"]} | {row["class_subset"]} | {row["patch_l2_mean_median"]:.5f} | {row["patch_cosine_mean_median"]:.6f} | {row["layer2_relative_frobenius_median"]:.5f} | {row["layer3_relative_frobenius_median"]:.5f} |')
    lines += ['', '- Nonzero descriptor movement can coexist with stable classification; fixed-label stability is not feature invariance. New drift tables establish representation sensitivity, but do not identify structural defects, physical illumination effects or clipping as an isolated cause.','- DRIFT_SCORE_ASSOCIATIONS.csv reports within-class/condition associations; repeated conditions are not pooled as independent observations. Inspect the recorded effect sizes and assumptions rather than treating a small p-value as mechanism evidence.',f'- {len(cases)} automatically selected case panels preserve real identities, transformed pixels, scores, predictions and raw distance maps. Selection follows the fixed protocol and is illustrative rather than a representative prevalence estimate.','', '## What these results do not establish','', '- No physical-domain generalization, unique-component independence, pixel localization accuracy, superiority over official PatchCore, or validated mitigation efficacy.','- PCA uses one training-bank basis and image-mean proxies for every condition. Separation/overlap in two dimensions is not the scoring criterion and can hide patch-local movement.','- Severe transforms demonstrably alter/clamp pixels in actual cases. There are no expert defect-visibility annotations or matched controls to quantify loss of physically meaningful defect information.']
    (HERE/'RESEARCH_FINDINGS.md').write_text('\n'.join(lines)+'\n',encoding='utf-8')
    stats_lines=['# Statistical analysis','', 'Protocol: seed20261207,2,000 stratified paired image resamples; same resampled IDs for reference and condition. Five metrics across14 shifted conditions give70 pointwise95% percentile intervals. The point estimate is the observed difference; saved historical bootstrap means are not substituted.','', 'Exact paired McNemar tests compare newly wrong versus corrected labels within each class. Holm adjustment is across14 conditions per class. Score effect sizes are signed-rank biserial effects and median paired changes; these are not causal effects.','', 'Candidate-dependence sensitivity excludes15 existing strong train-connected test candidates without changing the source split. A separate ratio cluster bootstrap of normal FPR changes uses87 existing strong candidate components among89 normal images. These components are not physical IDs and do not fully resolve dependence.','', '| Condition | Metric | Observed delta | Pointwise95% interval |','|---|---|---:|---:|']
    for row in intervals[(intervals.condition_id.isin(['brightness_0.60','brightness_1.40','contrast_1.30'])) & intervals.metric.isin(['auroc','fpr'])].to_dict('records'):
        stats_lines.append(f'| {row["condition_id"]} | {row["metric"]} | {row["observed_delta"]:+.6f} | [{row["ci95_low"]:+.6f}, {row["ci95_high"]:+.6f}] |')
    stats_lines += ['', 'Intervals use proportions; multiply a rate difference by100 for percentage points. They are conditional on this bank, split, score precision and sampling assumptions, not simultaneous bands, physical-environment uncertainty or proof of domain shift. Class imbalance affects precision/AP interpretation; source test prevalence is not a factory prevalence estimate.','', 'All tabular analyses retain sample IDs and class denominators. Within-condition/class drift-score Spearman associations have a separate Holm family of28 exploratory associations. No p-values are formed by treating13,050 repeated measurements as independent.','', 'Files: artifacts/PAIRED_BOOTSTRAP.csv; PAIRED_TESTS.csv; CLUSTER_BOOTSTRAP_FPR.csv; CANDIDATE_EXCLUSION_SENSITIVITY.csv; DRIFT_SCORE_ASSOCIATIONS.csv. Source confidence intervals remain untouched. Numerical fixtures compare the batched bootstrap AUROC/AP implementation to sklearn, including tied scores and repeated sampled IDs.']
    stats_text='\n'.join(stats_lines)+'\n'
    for before,after in {'seed20261207,2,000':'seed 20261207, 2,000','across14':'across 14','give70':'give 70','pointwise95%':'pointwise 95%','excludes15':'excludes 15','uses87':'uses 87','among89':'among 89','by100':'by 100','of28':'of 28','treating13,050':'treating 13,050'}.items():
        stats_text=stats_text.replace(before,after)
    (HERE/'STATISTICAL_ANALYSIS.md').write_text(stats_text,encoding='utf-8')
    sources=dict(initial['sources'])
    sources.update(dataset['source_hashes'])
    for relative in ['outputs/audit002/near_duplicate_review.csv','independent_review/evidence/uncertainty.json','experiments/004_illumination_shift_stress_test/condition_metrics.csv','data/manifests/download_manifest.json','data/splits/split_config.json']:
        sources[relative]=digest(SOURCE/relative)
    files={p.relative_to(HERE).as_posix():digest(p) for p in HERE.rglob('*') if p.is_file() and '__pycache__' not in p.parts and p.name not in ['release.json','EVIDENCE_MANIFEST.md'] and not p.name.endswith('.log')}
    release=dict(version=HERE.name,status='validated',files=files,source_hashes=sources,validation=validation)
    write_json(ART/'release.json',release)
    lines=['# Evidence manifest','', 'Protected sources remain read-only. This release references source digests and generated-file digests; paths are relative to the casting source root or this version directory. SHA256 is an identity check, not a claim of scientific correctness. The private dataset and derived images must remain local.','', '## Source files','', '| Source | SHA256 |','|---|---|']
    lines += [f'| `{k}` | `{v}` |' for k,v in sources.items()]
    lines += ['', '## Generated files','', '| Relative path | SHA256 |','|---|---|']
    lines += [f'| `{k}` | `{v}` |' for k,v in files.items()]
    lines += ['',f'Release JSON SHA256: `{digest(ART/"release.json")}`. This Markdown inventory excludes itself and the release JSON from their own recursive file lists. Per-batch receipts additionally bind extraction code, protocol and input manifest; no incomplete generation is published.']
    (HERE/'EVIDENCE_MANIFEST.md').write_text('\n'.join(lines)+'\n',encoding='utf-8')
    write_json(LAB/'runtime/phase1_current.json',dict(version=HERE.name,release_sha256=digest(ART/'release.json')))
    print(json.dumps(dict(status='validated',version=HERE.name,validation=validation,cases=len(cases))),flush=True)


if __name__=='__main__': main()
