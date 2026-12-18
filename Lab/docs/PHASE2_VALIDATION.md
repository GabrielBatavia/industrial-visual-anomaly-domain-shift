# Phase 2 delivery and UI validation

7 December 2026, Asia/Taipei. Scope: the new mechanism section of the existing Explain page and its read-only API. Scientific evidence lives in research_continuation/phase2_2026-12-07_v1. The completed Phase 1 package is preserved.

## Scientific checks

- 225 Phase 1 files bound to a before snapshot; all 28 historical batch arrays match the consolidated float32 grids bitwise.
- All 870 test image hashes and original source hashes verified. All 13,050 historical transformed uint8 outputs independently match the original AST-isolated transformation function.
- Six fixed controls evaluated on all 870 images: 5,220 new control evaluations. An additional 870 common-path reference evaluations reproduce Phase 1 maps bitwise and all reference tensors match original preprocessing.
- All 18,270 exact score identities verified independently with zero residual and nonnegative B. Requested relocation percentages reproduced as integer counts; exact and near-tie sensitivities retained.
- Full paired class statistics, source-calibration uncertainty, strong/broad exclusion and heuristic cluster resampling, pathway associations with Holm correction, 1,300 EXIF inspections and independently reconstructed candidate graph partitions are saved.
- Nine deterministic numerical fixtures pass. The website reads a hash-bound release; it never executes scientific computations.

## Software and browser checks

Actual commands from Lab, with raw evidence under runtime/qa/:

| Command | Result / record |
|---|---|
| ..\.venv\Scripts\python.exe -B research_continuation\phase2_2026-12-07_v1\tests_numerical.py | 9 passed; phase2-numerical-tests.log |
| .\.venv\Scripts\python.exe -m pytest tests -q | 118 passed; phase2-backend-tests.log |
| .\.venv\Scripts\python.exe -m pytest tests\test_phase2.py tests\test_phase1.py -q | 25 passed after same-image comparison extension; phase2-final-api-tests.log |
| npm --prefix frontend test | 23 passed; phase2-frontend-tests.log |
| npm --prefix frontend run build | Production tsc/Vite build passed; phase2-build.log |
| .\.venv\Scripts\python.exe scripts\browser_phase2.py | 37 groups; 21 conditions, 95 case pairs, 26 same-image control comparisons, 17 report downloads; phase2/browser-report.json |
| .\.venv\Scripts\python.exe scripts\browser_phase2_comparison.py | Three open comparison layouts at 390/768/1366 and actual raw-map zoom/reset; phase2/comparison-report.json |
| .\.venv\Scripts\python.exe scripts\browser_phase1.py | All 30 groups, 15 conditions and 80 images; phase2-phase1-regression.log |
| .\.venv\Scripts\python.exe scripts\browser_scientific_explorer.py | Existing scientific inspector and 27 responsive cases pass; phase2-explorer-regression.log |
| .\.venv\Scripts\python.exe scripts\browser_chart_return.py | Exact family, metric and zoom restoration; phase2-chart-return.log |
| .\.venv\Scripts\python.exe scripts\browser_smoke.py | 20 routes and existing interactions pass; phase2-smoke.log |
| .\.venv\Scripts\python.exe scripts\capture_protected_manifest.py --verify | Before/after discrepancy sets equal; phase2-integrity-comparison.json |

No unexpected browser errors. Intentional 503 fixtures are recorded separately, and unavailable/invalid data produce explicit states. No substitute scientific result is generated. The focused interaction fixture initially used an obsolete Plotly anchor selector; the installed version uses accessible native buttons. Correcting the test to target those buttons verifies actual zoom and exact reset. This was a QA selector correction, not a scientific or product defect.

The known Vite Plotly chunk-size warning and Starlette/httpx test deprecation remain; no dependency changes were made. Before/after protected discrepancy sets contain the same 1,418 entries, including inherited run.cmd and AI_Research additions. There are zero new discrepancies and zero changed/missing baseline files under the original manifest policy. Do not rewrite that manifest or call its raw exit1 a clean zero-exception result.

## Anti Slop scoped delivery gate: PASS

- R-02, R-15, R-16, R-17, R-18, R-36, R-38 PASS: authored UI copy uses specific, measured quantities linked to actual reports; no invented testimonials, metrics or unsupported physical-causality claims. No em dashes in the new component copy.
- R-03 and mobile checklist PASS: document/main width measurements pass at 390, 768 and 1366; open same-image comparisons also fit. Tables scroll locally, input labels wrap, and raw maps stack on narrow content widths. Screenshots were inspected.
- R-23, R-24, R-26, R-35 PASS: the explicitly requested Phase 2 navigation is live; all 21 condition choices, 95 case choices, 26 control disclosures and 17 download links were exercised. Filters, empty state, reset, pagination, popup, retry and map zoom/reset work.
- R-25 and human checklist PASS within this section: existing primary #37352F, secondary #66645F and blue #276B92 on white measure 12.26:1, 5.91:1 and 5.83:1 respectively using the installed contrast checker. New input/reset boundaries use #66645F. Marker shape plus black/white outlines distinguish p0/p1 without relying on hue. This is not a whole-application accessibility certification.
- R-27, R-32, R-39 PASS: loading/error/absent/empty states are explicit; native selects, buttons and disclosures have accessible names and visible labels. Keyboard Enter opens/closes disclosures, table alternatives and downloads expose plotted quantities, and actual images have descriptive alt text. No decorative animation was added.
- R-33, R-34, R-37 PASS: changes are in repository source via patches; existing approved light document direction is retained, with no new theme toggle or redesign. Anti Slop applies during implementation by the user's session choice.
- R-40 PASS within the added media: PNG width/height attributes reserve aspect ratios and Plot reserves chart height; all media are local. No new third-party script, hero asset or unmeasured performance claim.
- Purpose and liveliness PASS: ENERGY 1 / RHYTHM 2 / MOTION 1 follow DESIGN.md. The layout follows the scientific chain; shared map ranges and common bins permit valid comparisons, native disclosures keep long provenance available, and blue links identify actions. No decorative asset, gradient, glow, icon system, font or universal card grid was added.
- C-1 through C-5 and consistency locks PASS within scope: existing typography, palette, components and spacing are retained; chart quantities have numerical alternatives, contradictory/null evidence is retained, and responsive/error/retry paths were exercised.
- Untouched blocks: unrelated pages, application shell, icons, themes and existing audit findings remain outside this change.

## Scientific limits

All results remain exploratory on inspected historical images. Image/bootstrap dependence, absent physical IDs and expert visibility labels, mean-versus-contrast residuals and the lack of a verified independent casting holdout remain. The moving-maximum decomposition is algebraic; p0 is a same-image reference diagnostic, not a target-only deployable method. No training, bank rebuilding, mitigation, threshold optimization/selection, deployed aggregation change or dataset acquisition occurred. AUD-09/AUD-19 remain outside this task.
