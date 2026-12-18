"""Write findings only from completed, numerically validated measurements."""
from common import *


def markdown_table(frame):
    cols = list(frame.columns)
    def value(x):
        if pd.isna(x): return 'unavailable'
        if isinstance(x,float): return f'{x:.6g}'
        return str(x).replace('|','/')
    return '| '+' | '.join(cols)+' |\n|'+'|'.join(['---']*len(cols))+'|\n'+'\n'.join('| '+' | '.join(value(x) for x in row)+' |' for row in frame.itertuples(index=False,name=None))+'\n'


def write(name,text):
    (HERE/name).write_text(text.strip()+'\n',encoding='utf-8')


def run():
    check_inputs()
    validation = json.loads((ART/'validation.json').read_text())
    assert validation['status']=='numerically_validated'
    metrics_df = pd.read_csv(HERE/'THRESHOLD_STABILITY_RESULTS.csv')
    m = metrics_df.set_index('condition_id')
    patch = pd.read_csv(ART/'patch_summary.csv')
    photo = pd.read_csv(HERE/'PHOTOMETRIC_CONTROL_RESULTS.csv')
    photo_summary = photo.groupby(['condition_id','numeric_label'])[['hard_clip_high','hard_clip_low','newly_saturated_high','model_luma_mean','model_luma_std','gradient_ratio','local_std_ratio','ssim','raw_mean_residual','model_mean_residual','model_std_residual']].median().reset_index()
    effects = pd.read_csv(ART/'class_effects.csv')
    intervals = pd.read_csv(ART/'paired_intervals.csv')
    sensitivity = pd.read_csv(ART/'candidate_sensitivity.csv')
    dependence = json.loads((ART/'dependence_validation.json').read_text())
    primary = ['brightness_0.60','brightness_1.10','brightness_1.40','contrast_1.30']
    controls = metrics_df[metrics_df.condition_id.isin(CONTROLS)]
    assert (sensitivity[sensitivity.condition_id.isin(['brightness_1.40','contrast_1.30'])].fpr==1).all()
    control_photo = photo_summary[photo_summary.condition_id.isin(CONTROLS)]
    selected_patch = patch[patch.condition_id.isin(primary)]
    required = photo.groupby('condition_id').selection_needed_for_new_FP.sum()
    no_clip_dark = photo[photo.condition_id=='brightness_0.60']
    quant = photo[photo.condition_id=='ctrl_b140_floor']
    quant_delta = []
    for control in ['ctrl_b140_floor','ctrl_ref_floor']:
        target = CONTROLS[control]
        a = photo[photo.condition_id==control].set_index('image_id')
        b = photo[photo.condition_id==target].set_index('image_id')
        quant_delta.append(dict(control=control,target=target,median_abs_score_difference=float((a.shifted_score-b.shifted_score).abs().median()),max_abs_score_difference=float((a.shifted_score-b.shifted_score).abs().max()),prediction_differences=int(((a.shifted_score>=TAU)!=(b.shifted_score>=TAU)).sum())))
    table(ART/'quantizer_effects.csv',quant_delta)
    residuals = []
    for condition,g in photo[photo.condition_id.isin(CONTROLS)].groupby('condition_id'):
        residuals.append(dict(condition_id=condition,max_abs_raw_mean_residual=float(g.raw_mean_residual.abs().max()),median_model_mean_residual=float(g.model_mean_residual.median()),max_abs_model_mean_residual=float(g.model_mean_residual.abs().max()),median_model_std_residual=float(g.model_std_residual.median()),max_abs_model_std_residual=float(g.model_std_residual.abs().max())))
    table(ART/'matching_residuals.csv',residuals)
    smoothing = ['ctrl_b140_smooth','ctrl_c130_smooth']
    operator_evidence = '; '.join(f'{c}: AUROC {m.loc[c,"auroc"]:.6f}, FPR {m.loc[c,"fpr"]:.6f}, versus {CONTROLS[c]} AUROC {m.loc[CONTROLS[c],"auroc"]:.6f}, FPR {m.loc[CONTROLS[c],"fpr"]:.6f}' for c in smoothing)
    matrix = [
        dict(hypothesis='H1: hard clipping is necessary for FP inflation',status='Contradicted',support='Severe bright conditions do clip.',counter=f'Brightness 0.60 has no hard clipping, but FPR rises from {m.loc["reference_1.00","fpr"]:.6f} to {m.loc["brightness_0.60","fpr"]:.6f}.',alternatives='CNN representation sensitivity, patch redistribution and frozen threshold margins.',limits='Necessary cause rejected for these digital stimuli; no claim about every physical setting.'),
        dict(hypothesis='H2: the hard boundary contributes to severe failures',status='Partially supported',support=operator_evidence,counter=f'Mean-matched headroom lift has FPR {m.loc["ctrl_b140_headroom","fpr"]:.6f} without hard clipping; common mean alone does not preserve decisions.',alternatives='Output mean/std, local contrast, saturation, texture and tone-curve changes co-vary.',limits='Controlled computational boundary intervention; not isolated physical clipping causality or an effective mitigation.'),
        dict(hypothesis='H3: maximum relocation adds to new FP scores',status='Supported by the observed evidence',support=f'Exact nonnegative B and zero decomposition residual. B is necessary under the old-location diagnostic for {int(required["brightness_0.60"])}/29 new FP in brightness 0.60 and {int(required["brightness_1.10"])}/34 in brightness 1.10.',counter='Many images retain their peak, especially defective images; many severe-bright FP already cross at p0.',alternatives='A and the full patch distribution also shift; high B is partly inherent in selecting a maximum.',limits='Algebraic contribution, not causal mediation, physical movement or evidence that a different aggregation will generalize.'),
        dict(hypothesis='H4: ranking and source-threshold stability separate',status='Supported by the observed evidence',support=f'Dark brightness 0.60 AUROC {m.loc["brightness_0.60","auroc"]:.6f} with FPR {m.loc["brightness_0.60","fpr"]:.6f}; brightness 1.40 AUROC {m.loc["brightness_1.40","auroc"]:.6f} and FPR 1.',counter='Near-reference conditions can preserve both within descriptive bounds; AUROC stability is not established equivalence.',alternatives='Class-specific score movement and narrow normal margins; AUROC ignores absolute scale.',limits='Fixed source threshold and inspected test set; no target threshold selected.'),
        dict(hypothesis='H5: rounding policy explains severe failure',status='Contradicted',support='Floor perturbations produce measurable score differences.',counter=f'Brightness floor still has AUROC {m.loc["ctrl_b140_floor","auroc"]:.6f} and FPR {m.loc["ctrl_b140_floor","fpr"]:.6f}; it does not remove severe failure.',alternatives='Broader quantization or feature numerical effects remain possible beyond this bounded policy contrast.',limits='Only floor versus round, at most one source uint8 level; no unquantized float-path experiment.'),
        dict(hypothesis='H6: similarity candidates explain all failures',status='Contradicted',support='Strong and broad train-connected candidates exist and change baseline FPR estimates.',counter='Severe historical bright and contrast conditions still have FPR 1 after either exclusion; unclipped dark inflation persists.',alternatives='Unobserved acquisition dependence can remain outside either candidate graph.',limits='Candidate exclusion and cluster resampling are sensitivity analyses; components are not validated part IDs.'),
        dict(hypothesis='H7: proxies prove defect loss or physical causality',status='Not tested',support='Measured saturation/gradient/local-contrast/SSIM patterns describe the digital inputs.',counter='No expert visibility labels, defect masks, physical IDs or controlled camera/light metadata.',alternatives='Morphology, background, material/batch and CNN sensitivity.',limits='No defect-localization accuracy or physical illumination cause established.'),
        dict(hypothesis='H8: retaining p0 prevents some new threshold crossings',status='Supported by the observed evidence',support=f'Old-location diagnostic counts: {int(required["brightness_0.60"])}/29 dark new FP, {int(required["contrast_1.30"])}/79 contrast 1.30 new FP.',counter=f'Only {int(required["brightness_1.40"])}/79 severe-bright new FP require selection beyond p0.',alternatives='Both broad distance drift and extreme selection contribute.',limits='p0 requires a reference view of that same image; this diagnostic is not a deployable target-only detector or proposed mitigation.'),
    ]
    json_out(ART/'mechanism_matrix.json',matrix)
    write('MECHANISM_EVIDENCE_MATRIX.md','# Mechanism evidence matrix\n\n'+markdown_table(pd.DataFrame(matrix))+'\nStatuses refer only to observed digital stimuli. No hypothesis is promoted to a physical causal claim. Inconclusive mechanisms include the independent effects of texture loss versus tone changes after matching means: these remain intertwined. No novel architecture was tested.')
    write('RESEARCH_FINDINGS.md',f'''# Phase 2 research findings

The evidence supports multiple computational mechanisms: class-specific representation and distance drift, moving extreme patches, and a frozen decision boundary. Hard clipping is not necessary for false-positive inflation. Severe brightening also degrades ranking, so threshold-only correction cannot be assumed sufficient.

Reused evidence: 13,050 Phase 1 float32 grids, 28 verified batch artifacts, paired feature drift and source prediction records. Executed six fixed diagnostic controls on all 870 images (5,220 new control evaluations), plus 870 reference bridge evaluations. No model parameters, memory bank, threshold, split or score definition changed.

## Primary patch findings

{markdown_table(selected_patch[['condition_id','numeric_label','n','relocation_rate','robust_relocation_eps001','median_A','median_B','median_score_delta','new_fp','selection_needed_new_fp']])}

The requested preliminary percentages reproduce exactly. Every image-condition identity has zero arithmetic residual with float64 differences of stored float32 values. B is nonnegative. A can be negative. Class medians of A and B need not sum to the median score change; do not interpret a ratio of these medians as explained variance. Row-major argmax uses the first exact maximum. No exact ties occur in the measured grids; near-max set intersection at epsilon 0, 1e-6, 1e-4 and 1e-3 and tie-inclusive top-k overlap are retained in the full relocation CSV.

## Photometric controls

{markdown_table(controls[['condition_id','target','auroc','average_precision','fpr','fnr','balanced_accuracy','category','trivial_D']])}

{operator_evidence}. Smooth-boundary stimuli alter scores/ranking/decisions, but change local contrast and intensity along with saturation. The headroom and smooth-gain mean controls match raw RGB means to <1e-6, while actual post-PIL luma and contrast residuals are reported below. Neither matching a mean nor removing hard clipping establishes source-threshold robustness.

{markdown_table(pd.DataFrame(residuals))}

Darkening at 0.60 has maximum pre-boundary hard high clipping {no_clip_dark.hard_clip_high.max():.6g} and low clipping {no_clip_dark.hard_clip_low.max():.6g}, yet causes 29 new false positives. This contradicts clipping as a necessary explanation for all failures. Saturation counts after rounding remain distinct from hard pre-quantization clipping. Fractions count full-resolution RGB channels, while spatial saturation maps use any-channel masks, BOX resizing to 256 and tile means. Spatial tiles are 8x8 image pixels, not the broad receptive fields of CNN descriptors. Local contrast, Sobel gradients and SSIM are information proxies, not expert defect-visibility judgments.

{markdown_table(pd.DataFrame(quant_delta))}

{markdown_table(photo_summary[photo_summary.condition_id.isin(primary+list(CONTROLS))][['condition_id','numeric_label','hard_clip_high','newly_saturated_high','model_luma_mean','model_luma_std','gradient_ratio','local_std_ratio','ssim']])}

Global gradient magnitude can rise even while saturated regions lose texture. These measurements therefore do not support a universal monotone gradient-loss explanation. The headroom lift substantially reduces contrast; matching its mean does not isolate an exposure-only effect. The symmetric smooth boundary also changes the dark tail, which remains an alternative explanation alongside highlight compression.

## Ranking and decision behavior

{markdown_table(metrics_df[['condition_id','auroc','fpr','fnr','balanced_accuracy','category','trivial_D']])}

A uses |delta AUROC|<=0.01 and BA loss>0.02; B uses AUROC loss>0.01 and BA loss>0.02; C uses absolute changes <=0.01 and <=0.02. These prespecified descriptive bounds are not equivalence tests. D flags all-positive/all-negative trivial behavior and can coexist with another category. With 781/870 defective images, rejecting everything gives accuracy {781/870:.6f}, recall 1 and FNR 0 but specificity 0 and BA 0.5. The low FNR is not improved robustness.

## What remains unresolved

No physical part IDs, expert defect-visibility labels, spatial defect ground truth or untouched independent casting holdout is established. Computational interventions on one inspected dataset do not identify real camera/light causes. Associations involving A and B partly reflect their defining score identity. Source calibration uncertainty does not cover acquisition shifts. See the evidence matrix, statistical analysis and confirmation report for counterevidence and alternatives.
''')
    write('STATISTICAL_ANALYSIS.md',f'''# Statistical analysis

The unit is one source image paired across conditions, separately within class. Counts are 89 normal and 781 defective. The 18,270 image-condition rows are not independent observations. Seed 20261208 and 2,000 resamples are fixed in the protocol. Percentile 95% intervals are pointwise exploratory and conditional on one backbone/bank/split. No population physical-component independence is established.

Paired stratified bootstrap differences in AUROC, average precision, FPR, FNR and balanced accuracy use the same image draws for both conditions. Controls are contrasted with their fixed historical target and reference; historical conditions with reference. Class score-shift medians, A medians, B-difference medians and relocation rates receive image bootstrap intervals. Full outputs: artifacts/paired_intervals.csv and class_effects.csv. Exact paired McNemar tests use discordant correctness changes; Holm families are six new control contrasts separately within each class, and fourteen historical shifts separately within each class. No result is selected for publication based on significance.

{markdown_table(intervals[(intervals.baseline=='reference_1.00')&intervals.condition_id.isin(primary)&intervals.metric.isin(['auroc','fpr','balanced_accuracy'])][['condition_id','metric','observed_delta','ci95_low','ci95_high']])}

The prespecified new-control contrasts against each historical target are:

{markdown_table(intervals[intervals.condition_id.isin(CONTROLS)&intervals.apply(lambda r: CONTROLS.get(r.condition_id)==r.baseline,axis=1)&intervals.metric.isin(['auroc','fpr','fnr','balanced_accuracy'])][['condition_id','baseline','metric','observed_delta','ci95_low','ci95_high']])}

Class-specific effects and null/corrected transitions are retained. artifacts/associations.csv contains within-condition/class Spearman estimates for A, B, feature L2, clipping, SSIM, relocation, top10 overlap and patch-mean shift against signed score change. artifacts/pathway_summary.csv and pathway_associations.csv additionally connect actual image diagnostics with layer2/layer3 relative Frobenius drift, final descriptor L2, distance redistribution and score changes; score_distributions.csv retains class quantiles and margins. Constant vectors are explicitly unavailable with p=1 rather than fabricated correlations. Holm adjustment spans 21 conditions within each class/predictor/outcome family. These are exploratory association estimates, not causal tests; no bootstrap association interval or mediation identification is claimed. A and B are algebraically coupled to the outcome. Conditioning on newly false-positive subsets is descriptive selection, not an independent mechanistic test.

Both candidate graphs are reconstructed from the 772 reviewed pairs; the strong graph has 63 edges. Existing membership partitions and train-connectivity match exactly on all test IDs. Exclusion removes 15 normal test images under strong candidates or 64 normal and 35 defective under broad candidates. FPR ratio cluster bootstrap uses 87 or 75 heuristic normal-test groups respectively, pairing each group across conditions. These resamples do not validate the groups as physical identities. See artifacts/candidate_sensitivity.csv and cluster_fpr.csv.

Source calibration uncertainty is reused from the independent review: bootstrap 95% tau interval [2.32928,2.48583] from five-decimal normal validation scores under an image-IID assumption. The original tau remains {TAU}. Endpoint FPR sensitivity is reported for every condition; it is not a new calibration. The validation rejection count was constrained by fitting a percentile, so it is not treated as independent Bernoulli evidence at an external fixed threshold. Test-label threshold sweeps are diagnostic curves only; no optimum is calculated, selected or deployed. Class-conditional distributions use absolute score units; no condition normalization is applied.
''')
    write('DATASET_DEPENDENCE_REPORT.md',f'''# Dataset dependence

Independently reconstructed undirected components from reviewed pairs, including all 1,300 primary IDs as possible singleton nodes. Test-only saved membership partitions, component sizes and train-connectivity reproduce exactly. This checks graph bookkeeping; Phase 1 already independently reproduced all 772 pHash candidates by exhaustive comparisons.

{markdown_table(pd.DataFrame(dependence['summary']))}

The broad graph includes 50 cross-label edges; similar geometry can connect distinct components, so a transitive similarity component is not automatically a component identity. The strong graph uses the existing review's exact classification, not a new threshold selected from detector performance. Candidate labels are preserved. Broad exclusion leaves 25 normal and 746 defective test images; strong exclusion leaves 74 normal and 781 defective. The small broad normal denominator makes its sensitivity estimate especially uncertain.

{markdown_table(sensitivity[sensitivity.condition_id.isin(['reference_1.00']+primary)][['condition_id','graph','removed','n_normal','n_defective','auroc','fpr','fnr','balanced_accuracy']])}

Inspection of all 1,300 primary JPEGs finds {dependence['exif_nonempty']} with EXIF entries. The manifest records file names, hashes, labels, image measurements and split-related IDs, but no serial, acquisition-session, exposure or physical-component identity. JPEG/JFIF information is not a part ID. Filename numeric tokens are not promoted to serial numbers. Missing embedded metadata does not prove that a source-side capture ledger never existed.

Old DATASET_SOURCE.md makes stronger claims about a stable overhead LED, staging surface and uncompressed originals. Those statements are not established by the available acquisition evidence; the independent review explicitly disputes them. Preserve the old document as history and do not use it as verified camera metadata. The download manifest establishes Kaggle version 2 archive/file provenance, not component independence.

The available augmented casting_data collection is excluded historical material, not a new independent domain. Other local MVTec experiments concern other object categories and do not establish a casting holdout. The [ORAIL dataset README](https://github.com/orail-inha/Casting-impeller-dataset), checked 7 December 2026, links its annotated data to the same Kaggle source; independence is not established and no dataset was downloaded or merged. This is a review of identified project sources, not an exhaustive inventory of every disk/account.
''')
    write('CONFIRMATION_READINESS_REPORT.md','''# Confirmation readiness

Independent physical-casting confirmation is not currently established from available evidence. Repartitioning inspected historical images, excluding candidates or using a derivative annotation set cannot create an untouched holdout.

Minimum additional evidence is a trusted acquisition ledger linking images to actual component serial IDs and capture sessions, with batch/material and camera/exposure/light settings where available; expert review of defect presence/visibility under the target conditions; and a genuinely uninspected evaluation set of disjoint physical components. New collection/acquisition is outside this authorization and requires a documented purpose, overlap/license review and separate approval.

A feasible future strategy is to freeze a development/confirmation protocol before looking at new outcomes. Group all views and transformations of each verified component, assign entire components (and, where possible, acquisition sessions/batches) to development versus held-out evaluation, use only normal development calibration images to set tau, and keep defect test labels out of parameter/threshold selection. Include enough independent normal components for the desired FPR precision, with a justified sample-size calculation; 89 historical normal images are not 89 verified components. Bootstrap at the highest credible acquisition-group level and report component/session denominators.

If physical IDs cannot be recovered, use strong and broad pHash connected components as separate, explicitly heuristic grouping assumptions. Freeze those groupings before any future fitting. Such grouped resplitting would require a newly authorized bank fit and is an exploratory dependence study, not independent confirmation. Do not silently overwrite the old split/bank. Cross-label broad components must be reviewed rather than automatically merged as identical parts.

Until these requirements are met, scientific claims should remain about controlled digital stress tests on the historical dataset and one frozen Simplified PatchCore implementation. Physical-domain robustness, localization accuracy, official PatchCore equivalence and new-algorithm superiority are not established.
''')
    write('NEXT_PHASE_RECOMMENDATION.md',f'''# Next-phase recommendation

No robustness intervention is justified for deployment or a confirmatory performance claim by Phase 2 alone. No mitigation is implemented here.

If one intervention hypothesis is prioritized for a separately authorized next study, use **robust upper-tail patch aggregation** in place of a single maximum, with its rule and parameter selected on source development/normal validation data before target evaluation. This is a research priority, not a selected winning configuration: no k, percentile or threshold has been optimized on these test labels.

The measured rationale is the large positive selection increment B and low top-k overlap in normal images: p0 selection is required for {int(required['brightness_0.60'])}/29 new dark false positives, {int(required['brightness_1.10'])}/34 at brightness 1.10, and {int(required['contrast_1.30'])}/79 at contrast 1.30. These exact computational diagnostics motivate testing sensitivity to extremes. They do not prove that top-k averaging will work. No general target-only method has access to the original p0.

Counterevidence constrains that proposal: only {int(required['brightness_1.40'])}/79 severe-bright new false positives require B, and the full distance distribution and ranking also deteriorate. Aggregation alone may fail there. Smooth-boundary controls are probes that alter stimuli and do not establish a deployable illumination repair; mean matching and absence of hard clipping do not restore the frozen threshold. Threshold-only recalibration cannot be presumed to fix ranking collapse. Rounding-policy changes do not remove the severe failure.

The prerequisite is a frozen development/evaluation plan with credible grouping and an independent component/session holdout if obtainable. Without it, a follow-up aggregation study remains exploratory. Do not start it, rebuild the bank, alter deployed scoring or acquire data under the Phase 2 authorization.
''')
    write('REPRODUCIBILITY_GUIDE.md',r'''# Reproducibility

All work is isolated in this version. Protected sources and the Phase 1 package are read only. Python: F:\SkripsiIndo\.venv\Scripts\python.exe -B for scientific scripts, with the existing torch/torchvision/scipy/sklearn environment; no dependencies installed. Lab API/tests use Lab\.venv. Cached ImageNet V1 weights are verified and network downloads disabled. Environment, GPU, code/protocol/input hashes and per-batch receipts are under artifacts.

From F:\SkripsiIndo\Lab, prefix each command below with ..\.venv\Scripts\python.exe -B research_continuation\phase2_2026-12-07_v1\ . These are actual executed stages, not authorization to rerun scientific evaluations. For reproduction after separate approval use a new version directory; prepare refuses an existing manifest.

1. measure.py prepare: verify all 225 Phase 1 files, original source hashes, 28 batch arrays and 870 image hashes; freeze input/protocol/control-code digest.
2. tests_numerical.py: deterministic fixtures for transformations, matching, quantizer bounds, score identity, ties, decisions and bootstrap ties.
3. derive.py historical: reuse 13,050 historical grids and reproduce integer relocation counts.
4. measure.py photometry: 21 stimuli per image, actual PIL luma diagnostics, no detector evaluation.
5. measure.py infer: six controls plus reference bridge, original batches32/order, exact2048 cdist chunks, fixed frozen model/bank/tau. Each shard has hashes and exact progress receipts. Resume only verified identical shards; never infer progress from utilization.
6. dependence.py: reconstruct both graphs and inspect all primary EXIF records.
7. derive.py all; derive.py statistics: 18,270 decompositions/relocations/distributions, paired statistics, fixed diagnostic threshold curves, candidate sensitivity.
8. publish.py validate: independent scalar identities and table/score/image pairing checks; supplement.py; reports.py; publish.py cases; figures.py; publish.py lab_data; publish.py release.

Scientific output CSVs use 12 significant decimal digits; primary grids remain unmodified float32. Scalar differences are computed in float64. Argmax is first row-major maximum, including ties; top-k uses descending distance then row-major order, with inclusive-boundary Jaccard sensitivity. Map ranges are shared between original and shifted views. Grid positions do not validate defects. All scores use >= frozen tau, without normalization.

The hash-bound runtime pointer only exposes validated artifacts. HTTP routes are GET-only and never import the model or launch computation. Download registry prevents arbitrary source/private path access. Private image panels and NPZ files are ignored by Git. Release manifests exclude themselves to avoid recursive hashing; the pointer binds release SHA-256, and the release binds EVIDENCE_MANIFEST.md.

Logs and browser artifacts are in runtime/qa/phase2*. Final software and protected-root checks are described in VALIDATION_REPORT.md and the continuity documents. Original manifest raw exit1 is inherited; compare discrepancy sets rather than claiming no original exceptions.
''')
    write('VALIDATION_REPORT.md',f'''# Validation report

Scientific validation completed before Lab integration. Results: {json.dumps(validation,indent=2)}

Every Phase 1 file is hashed against the before snapshot; all original source hashes match. Original float32 grids and 28 per-batch consolidations are bitwise identical. The 870 common-path reference tensors are bitwise equal to AST-isolated historical preprocessing, and reference maps reproduce Phase 1 exactly. No float-domain model input was used. All six controls retain uint8/PIL resizing, original batch/order/chunk context and exact frozen tau.

An independent scalar loop checks all 18,270 A+B identities with zero residual; B>=0. Every ID/label/condition is paired, all raw arrays finite, original score/prediction fidelity reproduced, matching residuals bounded and absent hard clipping in darkening verified. Nine numerical fixtures cover negative A/positive B, ties, quantizer bounds, matched means and tie-aware bootstrap rankings. Candidate membership partition sizes/connectivity reproduce; all 1,300 primary EXIF records inspected.

Software validation and final protected-root before/after comparison are recorded after integration in this report's delivery addendum. Until that addendum is present, no completed browser/software claim is made. The original protected manifest has inherited additions (run.cmd and AI_Research); the baseline file hashes must remain unchanged and discrepancy sets must not increase. Reports do not imply every unrecorded physical variable or every UI state has been verified.
''')
    print(json.dumps(dict(stage='reports',matrix_hypotheses=len(matrix))),flush=True)


if __name__=='__main__': run()
