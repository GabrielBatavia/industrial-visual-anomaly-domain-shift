# Phase 1 validation report

7 December 2026, Asia/Taipei. All commands used the existing environments. No installation, source experiment modification, training, new memory-bank fit, threshold optimization or mitigation was performed.

## Scientific checks and actual execution

- Preparation rechecked all 1,300 primary image file hashes, split coverage/disjointness/roles, labels, scores and the complete 15 × 870 paired grid. Independent decoded-pixel and pHash recomputation matched all primary records; exhaustive screening of 844,350 image pairs reproduced all 772 pHash candidates. This verifies the screening result, not physical identity.
- One authorized frozen-model extraction run evaluated the existing 15 conditions over the same 870 images, 28 batches in recorded order, batch32/cdist2048, about804 seconds of extraction. Recomputing nearest-bank distances was necessary because the saved score CSV contains image maxima, not all patch distance changes. No old experiment was overwritten or independently normalized.
- All 13,050 new scores reproduced saved six-decimal values with maximum absolute error4.9996948e-7; all predictions matched. No unsupported replacement score was used.
- Batch receipts bind protocol, source input manifest, extractor code, CSV and NPZ hashes. Independent consolidation checks all identities, array shapes/finiteness, exact reference L2 zero, raw-grid maxima versus scores and the distance-to-set displacement bound. Shared PCA coordinates reproduce from saved mean/basis with max error2.08655e-7. Reference cosine has expected float32 residuals around2.6e-8 and is not described as exact mathematical zero.
- Paired statistical execution generated70 pointwise intervals across five metrics and14 shifted conditions using2,000 stratified paired image resamples,28 class-specific exact McNemar tests with Holm adjustment, signed-rank effect sizes,15-candidate exclusion sensitivity, heuristic87-component normal FPR cluster intervals, and28 within-class/condition drift-score associations. Dependencies and exploratory scope remain explicit.
- Eighty actual case panels and three overview figures were generated. Inputs and raw grids are measured/reconstructed as labeled; there is no synthetic scientific data, segmentation metric or defect-visibility annotation.

## Tests and commands

| Check | Result | Raw evidence under Lab/runtime/qa |
|---|---|---|
| Existing research Python -B -m pytest .../tests_phase1.py -q -p no:cacheprovider |10 passed; tied-score AUROC/AP vectorization, confusion metrics, transition direction, Holm and identity-bootstrap fixtures | phase1-numerical-tests.log |
| Lab .venv Python -m pytest tests -q |103 passed | phase1-backend-tests.log |
| npm --prefix frontend test |23 passed,7 files | phase1-frontend-tests.log |
| npm --prefix frontend run build |tsc/Vite passed; final build54.16s | phase1-build.log |
| browser_phase1.py |All15 conditions,80 case panels,11 report downloads, class/transition filters, reload, native keyboard disclosures, full-resolution image popup, source section navigation, three responsive widths, unavailable/error/retry states;0 unexpected browser errors | phase1/browser-report.json; phase1-browser.log |
| browser_scientific_explorer.py |Existing scientific explorer regression passed;0 browser errors | phase1-explorer-regression.log |
| browser_smoke.py |20 existing routes, search and presentation return passed;0 browser errors | phase1-smoke.log |
| browser_chart_return.py |Exact family, metric and axis ranges restored after results drill-down | phase1-chart-return.log |
| Original protected manifest before and after |Both raw checks exit1 for inherited additions; discrepancy sets identical,0 new discrepancies,0 changed/missing baseline files | phase1-before.json; phase1-after.json; phase1-integrity-comparison.json |

Source/root .venv emitted an inherited pytest configuration warning for asyncio_default_fixture_loop_scope; Lab TestClient emitted its existing httpx deprecation warning. Build retains the known large Plotly chunk warning. No dependency changes were made to suppress warnings.

Prettier checks on the three changed frontend files and git diff --check passed. Existing user modifications were retained; no staging or commit was requested.

## Browser and visual scope

New interfaces read only the hash-verified release and protected source identities. Missing releases are explicitly unavailable; a simulated HTTP503 shows the error state and Retry recovers real evidence. The fixture's expected503 console message is recorded separately from unexpected errors. POST execution, unknown conditions/cases and private/unregistered downloads are rejected by API tests; altered artifact hashes are withheld rather than substituted.

Screenshots in runtime/qa/phase1 cover desktop,390/768/1366px layouts, the shared PCA and measured failure gallery. Static feature curves and actual panels were also inspected through local image viewing. Both document and main-container horizontal overflow are checked. Full-resolution case links support reading dense scientific panels on smaller screens. The new section retains the existing light document design and native focus/keyboard controls.

Delivery gate, scoped to the added Phase 1 interface:

- Hard Gate PASS: every new condition/case/filter/download/disclosure and full-resolution link was exercised; empty/loading/error states are present; actual data only, no synthetic metrics/media or dead navigation. Three responsive widths pass.
- Purpose Gate PASS: existing Plot/DataTable/document styles retained; curves compare recorded conditions, PCA has one shared basis/axis range, tables retain values/denominators, maps use a fixed validation scale. Design reasons are in LAB_INTEGRATION_DESIGN.md.
- Liveliness PASS: ENERGY1/RHYTHM2/MOTION1; overview, quantitative plots, paired tables, real panels and provenance have distinct scientific purposes. No decorative assets or motion were added.
- Craftsmanship PASS:103 backend,23 frontend and10 numerical tests pass; final build and actual browser checks pass. Evidence identities and all scientific limitations remain visible. This is not formal WCAG certification or a claim of exhaustive testing of the legacy application.

## Remaining scientific and reproducibility limits

Physical capture IDs, independently confirmed duplicate groups, pixel masks, camera/lighting metadata, defect-visibility ratings and causal controls remain absent. Full patch vectors are streamed, while measurements, pooled descriptors and every raw nearest-distance grid are retained. PCA and associations are exploratory; no new independent holdout is claimed. Checkpoint, bank, cached pretrained weights and score precision are separate provenance identities. Cross-hardware bitwise equivalence is not guaranteed, and earlier teaching work documented numerical batch-context sensitivity. Existing Lab AUD09/AUD19 are outside this scientific task.

The new version is separate from original experiments and the existing teaching profile. Source evidence and user changes were preserved; no commit, public deployment or research approval for EXP004 was made.
