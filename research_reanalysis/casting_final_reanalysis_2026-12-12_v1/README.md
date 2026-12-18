# Final casting reanalysis

12 Desember 2026, Asia/Taipei. Retrospective exploratory reanalysis; no new inference.

Scope: active casting, frozen Simplified PatchCore, previously exposed test. No model execution. Technical verdict: READY FOR THESIS DRAFTING within the bounded descriptive scope, subject to verified final software/preservation checks. Exact original validation reconstruction is BLOCKED; other authorized analyses use available stored artifacts.

- [EXECUTIVE_SUMMARY_ID.md](EXECUTIVE_SUMMARY_ID.md)
- [ANALYSIS_PROTOCOL.md](ANALYSIS_PROTOCOL.md)
- [SOURCE_EVIDENCE_MANIFEST.json](SOURCE_EVIDENCE_MANIFEST.json)
- [THRESHOLD_CALIBRATION_AUDIT.md](THRESHOLD_CALIBRATION_AUDIT.md)
- [THRESHOLD_SENSITIVITY_REPORT.md](THRESHOLD_SENSITIVITY_REPORT.md)
- [NUMERICAL_PRECISION_AUDIT.md](NUMERICAL_PRECISION_AUDIT.md)
- [PAIRED_FAILURE_ANALYSIS.md](PAIRED_FAILURE_ANALYSIS.md)
- [STATISTICAL_UNCERTAINTY_REPORT.md](STATISTICAL_UNCERTAINTY_REPORT.md)
- [DATASET_DEPENDENCE_SENSITIVITY.md](DATASET_DEPENDENCE_SENSITIVITY.md)
- [INTEGRATED_RESEARCH_FINDINGS.md](INTEGRATED_RESEARCH_FINDINGS.md)
- [FINAL_RESEARCH_CLAIM_MATRIX.md](FINAL_RESEARCH_CLAIM_MATRIX.md)
- [RESEARCH_CONTRIBUTION_PROPOSAL_ID.md](RESEARCH_CONTRIBUTION_PROPOSAL_ID.md)
- [THESIS_RESEARCH_ALIGNMENT_ID.md](THESIS_RESEARCH_ALIGNMENT_ID.md)
- [THESIS_READY_RESULTS_TABLES.md](THESIS_READY_RESULTS_TABLES.md)
- [REMAINING_RESEARCH_GAPS.md](REMAINING_RESEARCH_GAPS.md)
- [SUPERVISOR_DISCUSSION_BRIEF_ID.md](SUPERVISOR_DISCUSSION_BRIEF_ID.md)
- [FINAL_TECHNICAL_READINESS_VERDICT_ID.md](FINAL_TECHNICAL_READINESS_VERDICT_ID.md)
- [REPRODUCIBILITY_REPORT.md](REPRODUCIBILITY_REPORT.md)
- [CHANGE_MANIFEST.md](CHANGE_MANIFEST.md)

## Reproduction

Use F:/SkripsiIndo/.venv/Scripts/python.exe -B. From this package: pytest test_statistics.py test_results.py -q -p no:cacheprovider; then python run_analysis.py; python render_package.py. These scripts write only this package. Source mismatch halts analysis. For a new audited run, copy the scripts/protocol to a new versioned package rather than overwrite a delivered package. Execution logs and source hashes preserve the delivered state. Lab publication is a separate verified read-only stage; no HTTP route executes analysis.

artifacts contains complete CSV/JSON, figures contains PNG/SVG pairs and figure_manifest.json documents captions/sources. Calibration CIs, conditional test CIs and precision bounds are different analyses and must not be merged into a production guarantee. Original threshold remains unchanged.
