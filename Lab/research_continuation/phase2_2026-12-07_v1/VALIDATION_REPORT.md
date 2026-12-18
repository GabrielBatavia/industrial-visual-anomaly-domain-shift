# Validation report

Scientific validation completed before Lab integration. Results: {
  "status": "numerically_validated",
  "version": "phase2_2026-12-07_v1",
  "images": 870,
  "historical_conditions": 15,
  "new_controls": 6,
  "historical_pairs": 13050,
  "new_control_pairs": 5220,
  "total_pairs": 18270,
  "historical_uint8_pairs_bitwise_equal": 13050,
  "reference_bridge_images": 870,
  "reference_bridge_map_max_error": 0.0,
  "reference_bridge_tensors_bitwise_equal": true,
  "historical_score_error_max": 4.999694822593881e-07,
  "prediction_mismatches": 0,
  "decomposition_error_max": 0.0,
  "minimum_selection_increment_B": 0.0,
  "argmax_percentages_reproduced": true,
  "phase1_files_unchanged": true,
  "source_hashes_unchanged": true,
  "validated_utc": "2026-12-07T15:00:39.508901+00:00"
}

Every Phase 1 file is hashed against the before snapshot; all original source hashes match. Original float32 grids and 28 per-batch consolidations are bitwise identical. The 870 common-path reference tensors are bitwise equal to AST-isolated historical preprocessing, and reference maps reproduce Phase 1 exactly. No float-domain model input was used. All six controls retain uint8/PIL resizing, original batch/order/chunk context and exact frozen tau.

An independent scalar loop checks all 18,270 A+B identities with zero residual; B>=0. Every ID/label/condition is paired, all raw arrays finite, original score/prediction fidelity reproduced, matching residuals bounded and absent hard clipping in darkening verified. Nine numerical fixtures cover negative A/positive B, ties, quantizer bounds, matched means and tie-aware bootstrap rankings. Candidate membership partition sizes/connectivity reproduce; all 1,300 primary EXIF records inspected.

Software validation and final protected-root before/after comparison are recorded after integration in this report's delivery addendum. Until that addendum is present, no completed browser/software claim is made. The original protected manifest has inherited additions (run.cmd and AI_Research); the baseline file hashes must remain unchanged and discrepancy sets must not increase. Reports do not imply every unrecorded physical variable or every UI state has been verified.

## Delivery addendum: 7 December 2026

All required numerical and software checks completed. Nine numerical fixtures, 118 full backend tests, 25 final Phase 1/Phase 2 API tests, 23 frontend tests and the production tsc/Vite build passed. Actual Edge validation passed 37 Phase 2 groups: all 21 conditions, 95 measured source-image pairs, 26 same-image target/control comparisons, 17 downloads, URL-backed filters/reload/reset, pagination, keyboard disclosures, actual raw grids/p0/p1 and common bounds, full-size PNG, three widths, 503/retry and absent release states. A focused check additionally verifies open comparison panels at 390/768/1366 and real map zoom with exact reset. No unexpected browser errors; intentional 503 fixture messages are separately recorded.

Existing Phase 1 passes all 30 browser groups, 15 conditions and 80 images. The scientific explorer and 27 responsive inspector cases, exact chart family/metric/zoom return, and all 20 application smoke routes also pass. Screenshots and all three standalone scientific figures were visually inspected. The initial focused QA used an obsolete anchor selector for Plotly's native buttons; the corrected accessible-button selector passes. No product or scientific change was required for that fixture correction.

Protected before/after sets are identical: 1,418 inherited discrepancy entries, zero new/resolved discrepancies, zero changed/missing baseline files. The run.cmd and AI_Research additions predate Phase 2. The original raw manifest verification exits1 and remains preserved; this is not reported as zero original exceptions. The full Phase 1 before snapshot and protected source hashes remain intact.

Raw logs: runtime/qa/phase2-numerical-tests.log, phase2-backend-tests.log, phase2-final-api-tests.log, phase2-frontend-tests.log, phase2-build.log, phase2-browser.log, phase2-comparison-browser.log, phase2-phase1-regression.log, phase2-explorer-regression.log, phase2-chart-return.log, phase2-smoke.log and phase2-integrity-comparison.json. Browser JSON/screens are under runtime/qa/phase2. The structured delivery receipt is artifacts/delivery_validation.json. Detailed scoped Anti Slop delivery PASS with design/contrast/interaction evidence is in Lab/docs/PHASE2_VALIDATION.md.

Known limits remain scientific and explicit: inspected historical data, unresolved physical grouping, no expert defect-visibility ground truth, coupled output statistics in controls and no verified independent casting holdout. Existing Plotly bundle-size and Starlette/httpx deprecation warnings remain. No dependency installation, migration, training, bank fit, mitigation, threshold selection, deployed aggregation change, acquisition or public hosting occurred. No commit/staging was requested.
