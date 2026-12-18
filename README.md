# Active casting research

The current undergraduate thesis studies representation, anomaly scoring and detection reliability under controlled visual domain shift using the **Real-Life Industrial Dataset of Casting Product**. MVTec AD 2 is an inactive historical track. No officially approved final title is asserted here.

The primary collection is casting_512x512 (1,300 images). The target normal-only Simplified PatchCore pipeline uses a frozen ImageNet-pretrained WideResNet50-2, a 5,000-vector memory bank, maximum 1-NN Euclidean scoring, and source-normal P95 calibration. Existing findings concern controlled digital photometric perturbations; physical illumination robustness and a new algorithm's superiority are not established.

Start with [scope](RESEARCH_SCOPE.md), [status](RESEARCH_STATUS.md), [machine-readable registry](RESEARCH_SCOPE_REGISTRY.json), and [latest independent reassessment](research_reassessments/casting_research_reassessment_2026-12-12_v1/README.md).

| Path | Role |
|---|---|
| casting_product_anomaly_detection | Active dataset, code, EXP001–EXP003, AUDIT002, independent review |
| Lab/research_continuation/phase1_2026-12-07_v1 | Active saved-feature and reproduction evidence |
| Lab/research_continuation/phase2_2026-12-07_v1 | Active controls, patch analysis, dependence sensitivity |
| Lab | Shared monitoring and evidence inspection application |
| experiments/visual_patchcore_illumination | Historical local MVTec pilot |
| docs | Shared container; existing pilot children classified individually in registry |

The latest review verdict is **REFINE SUBSTANTIALLY**. Technical delivery is substantial; independent physical-component confirmation and final thesis claim approval remain unresolved. No EXP004 or new inference is authorized by this review. Source reports are retained as history; use the current review to resolve obsolete scope and overclaims. The replaced root README is preserved in the review's original_documentation/README.md.
