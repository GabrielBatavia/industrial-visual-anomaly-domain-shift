# Active casting research

## Project overview

In automated visual inspection, a change in how a part appears in a photo can affect whether it is flagged as defective. This undergraduate project uses Simplified PatchCore to study how controlled changes in brightness and contrast affect defect detection in cast parts.

In the paired stress test, some digital changes increased false alarms on normal parts at a fixed decision threshold. The findings are exploratory and apply to digitally altered images from the study dataset. Performance under physical lighting changes in a production setting remains unverified.

[Read the stress-test report](casting_product_anomaly_detection/experiments/004_illumination_shift_stress_test/EXP003_REPORT_ID.md) · [See the current research status](RESEARCH_STATUS.md)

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

The 12 December 2026 reassessment verdict was **REFINE SUBSTANTIALLY**. The experimental phase was closed on 20 December 2026, and work is now focused on the thesis manuscript. Technical delivery is substantial; independent physical-component confirmation and final thesis claim approval remain unresolved. No EXP004 or new inference is authorized by this review. Source reports are retained as history; use the current review to resolve obsolete scope and overclaims. The replaced root README is preserved in the review's original_documentation/README.md.
