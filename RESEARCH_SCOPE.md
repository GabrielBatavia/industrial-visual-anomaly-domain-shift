# Canonical research scope

Effective 12 December 2026. Authority: explicit researcher correction in the current chat.

## Active identity and problem

Industrial visual anomaly detection under controlled visual domain shift, with emphasis on representation, anomaly scores and detection reliability. Primary dataset: Real-Life Industrial Dataset of Casting Product, https://www.kaggle.com/datasets/ravirajsinh45/real-life-industrial-dataset-of-casting-product . Target construction/calibration is normal-only; the pretrained backbone has prior ImageNet supervision.

Approved governance: casting remains primary; local MVTec AD 2 and acoustic MIMII-DUE are inactive. The approved final thesis title and final formal research questions are not established by this review. A working question is: how do specified digital photometric changes affect this frozen Simplified PatchCore pipeline's representations, ranking and fixed-threshold decisions? This wording is a reviewer recommendation, not supervisor approval.

## Active evidence and boundaries

Use casting_product_anomaly_detection (EXP001, reproduction A/B, AUDIT002, EXP002, EXP003, independent_review), and Lab/research_continuation/phase1_2026-12-07_v1 and phase2_2026-12-07_v1. EXP004 mitigation remains proposed and unexecuted under this review. Folder 004_illumination_shift_stress_test is EXP003, not EXP004.

Local experiments/visual_patchcore_illumination and the current files individually registered under docs are historical MVTec pilot artifacts. Their aspect-ratio, resolution, AU-PRO and ANOVA findings are excluded from active casting claims. The containers docs, experiments and Lab are shared and must not be classified wholesale as historical. MIMII-DUE is outside this visual thesis; external historical dependencies displayed by Lab do not reactivate it.

See RESEARCH_SCOPE_REGISTRY.json for verified absolute paths, classifications, purposes, dependencies and default consultation rules. Unknown artifacts receive UNRESOLVED until their contents/provenance establish a track. Do not silently promote an unresolved artifact into current evidence.

| Verified path (workspace F:/SkripsiIndo) | Status | Default use |
|---|---|---|
| casting_product_anomaly_detection | ACTIVE | Casting source, manifests, splits, experiments and reviews |
| Lab/research_continuation/phase1_2026-12-07_v1 | ACTIVE | Frozen representation and stored-grid analysis |
| Lab/research_continuation/phase2_2026-12-07_v1 | ACTIVE | Controls, scoring and dependence investigation |
| Lab | SUPPORTING | Monitoring and current/historical evidence viewer |
| docs and experiments | SUPPORTING containers | Classify individual children in registry |
| experiments/visual_patchcore_illumination | HISTORICAL | Explicit request or documented dependency |
| docs/reports, docs/results, docs/dataset_audit (registered pilot files) | HISTORICAL | MVTec pilot history; no casting metrics |
| casting_product_anomaly_detection/references | EXTERNAL_REFERENCE | Relevant literature, including MVTec publications |
| casting_product_anomaly_detection/data/raw/casting_data | HISTORICAL | Excluded augmented collection, no new holdout |

## Reopening and decision history

Historical consultation requires an explicit researcher request or a documented scientific dependency; reactivation requires a researcher decision with a dated scope update. Literature concerning MVTec AD 2 remains a legitimate EXTERNAL_REFERENCE. Do not infer dataset replacement from the presence of historical files.

Earlier reassessment incorrectly broadened the scope and used MVTec weaknesses to recommend a casting pivot. This scope correction supersedes that governance inference, while preserving old reports and numerical evidence. The new reviewer verdict is documented separately and does not itself approve experiments or a title.

Unresolved: final title/RQs, acceptable novelty standard for the university, physical component IDs/acquisition sessions, confirmatory data availability, and future mitigation authorization. No numerical results from unrelated pipelines may be combined.
