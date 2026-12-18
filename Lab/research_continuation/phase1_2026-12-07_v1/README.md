# Phase 1: verified baseline and domain-shift analysis

Version: phase1_2026-12-07_v1. Read-only Lab view: http://127.0.0.1:8421/explain?section=phase1.

Start with [research findings](RESEARCH_FINDINGS.md), then [statistical assumptions](STATISTICAL_ANALYSIS.md) and the [validation report](VALIDATION_REPORT.md). The original 870-image, 15-condition benchmark is reused; new paired descriptors, layer sensitivity and nearest-distance measurements cover all 13,050 image-condition observations. This is an exploratory frozen-model continuation, not a new holdout or mitigation study.

| Purpose | Files |
|---|---|
| Recovered state | RESEARCH_STATE_REPORT.md |
| Method fidelity and source code | BASELINE_VERIFICATION.md; artifacts/CODE_REFERENCES.csv |
| Data and leakage checks | DATASET_PROTOCOL_VALIDATION.md; artifacts/dataset_recheck.json |
| Fixed scope | EXPERIMENT_PROTOCOL.yaml; EXPERIMENT_MATRIX.csv |
| Verified saved-score results | BASELINE_RESULTS.csv; DOMAIN_SHIFT_RESULTS.csv; artifacts/SAVED_PER_IMAGE_SCORES.csv |
| Newly measured representations | FEATURE_DRIFT_RESULTS.csv; artifacts/FEATURE_DRIFT_SUMMARY.csv; measured_arrays.npz; batches/ |
| Paired decisions and cases | PAIRED_FAILURE_ANALYSIS.csv; artifacts/CASE_SELECTION.csv; figures/cases/ |
| Statistics | STATISTICAL_ANALYSIS.md and the paired bootstrap/tests/cluster/exclusion/association tables in artifacts/ |
| Reproduction and provenance | REPRODUCIBILITY_GUIDE.md; EVIDENCE_MANIFEST.md; artifacts/input_manifest.json; extraction_environment.json; release.json |
| Next research decisions | NEXT_PHASE_RECOMMENDATION.md |

The fixed bank, weights, split, threshold and original artifacts were preserved. No training or robustness improvement method was implemented. Keep the complete version, including ignored private arrays and figures, when backing up the research; Git does not include those ignored artifacts automatically.
