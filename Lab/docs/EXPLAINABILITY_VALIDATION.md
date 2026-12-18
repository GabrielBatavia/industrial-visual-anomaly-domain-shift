# Explainability enhancement validation

2 December 2026 (Asia/Taipei). Scope: the new English explainability layer and its contextual entry points, not a new scientific experiment or a certification of every legacy feature.

## Implementation and source checks

New read-only APIs: backend/app/api/explain.py, registered in main.py. New lazy route: frontend/src/Explain.tsx, with focused flow/content, transform, result, comparison, shared-label and decision helpers under frontend/src/explain. Contextual links were added to Results, Inspector, Theory, Methodology, Experiments and Study. Existing design, renderer, dependencies and Indonesian study content were retained. No migration or dependency installation was required.

Primary evidence inspected: local dataset/model/evaluation source, EXP003 transformation source and saved predictions/condition metadata, archived paper/official code, existing independent review and public official PatchCore source. The comparison distinguishes the paper's reweighting from the inspected official default scoring path. Current public source links and archived source links are available in the UI. No protected module was imported to execute model code.

## Executable verification

| Check | Result / evidence |
|---|---|
| Full backend suite | 72 passed, one existing Starlette/httpx deprecation warning; runtime/explain-pytest.log. |
| New API suite after fixture-path cleanup | Seven passed; runtime/explain-targeted.log. |
| Frontend tests | 14 passed across five files; runtime/explain-vitest.log. |
| Production build | TypeScript/Vite passed; existing large Plotly chunk warning retained. Explain is loaded lazily. |
| New Edge suite | Seven groups, including all 19 flow stages, local source previews, all three transform families, actual image selection, threshold reset/collapse, fixed score ranges, transition IDs, Inspector/back/reload, both vulnerability scopes, comparisons, keyboard activation and context-specific EXP001/2/3 links. |
| Responsive checks | Four sections at 390, 768, 1280 and 1920 px: 16 cases without document/main horizontal overflow. |
| Existing route smoke | 20 routes and search/presentation navigation passed with no browser errors. |
| Existing presentation regression | Exact family/metric/zoom return and 36 projector cases passed. |
| Research protection | Before/after comparison across eight roots: zero new discrepancies, zero changed or missing baseline files. |

Raw new browser evidence and screenshots are in runtime/qa/explainability/browser-report.json and its folder. Existing smoke/return/projector logs are runtime/qa/explain-smoke.log, explain-chart-return.log and explain-projector.log.

The final new suite checks 15 distinct local source previews. A three-request local observation measured medians of 124.07 ms for the condition explainer and 170.01 ms for an actual-image transformation response (including PNG data); see endpoint-timings.json. These are short local observations, not latency guarantees. The 180 ms parameter debounce limits reconstruction requests during slider interaction.

API tests compare decoded PNG pixels with the existing Inspector reconstruction for brightness, gamma, contrast and identity. Histogram sums equal 512×512 for original and transformed images. Formula boundaries, invalid/nonfinite parameters, missing IDs, unmatched settings and changed source hashes are checked without modifying real source images. Recorded decisions, 870 rows, 89/781 class denominators, 29 TN→FP crossings for brightness 0.60, 11/15-condition vulnerability scopes and threshold/AUROC separation are verified. Reset requests reproduce the recorded response, demonstrating that exploration wrote nothing back.

Frontend tests preserve recorded labels, threshold equality semantics, class denominators and source data, and exercise safe malformed deep links. Browser checks discovered and corrected a coarse slider step that rounded the saved threshold and a Windows UTF-8 edit issue affecting symbols. Score bins and ranges are fixed during rethresholding so a moved threshold does not visually change the score distribution. Both all-positive and all-negative collapse are explained. A prior test's D: SUBST assumption was replaced by an explicit injected mapping; no OS drive mapping was changed. The old projector test now polls DOM image completion without CSP-blocked string evaluation; CSP was not weakened.

Native repeated checkbox checks also exposed deferred router state reverting URL-controlled inputs during an event. The installed BrowserRouter's supported `useTransitions={false}` setting makes navigation state synchronous; route/resource guards and APIs are preserved. Repeated toggle/reset, slider/number input, all existing route smoke, editor autosave/conflict workflow and exact presentation return are checked after this change.

## Visual and interaction review

Inspected actual desktop/mobile screenshots of method stages, spatial indexing, transformed images, mapping curves/histograms, result interpretation, comparisons and mobile charts. The step layout uses stable columns rather than stretching one final stage across an entire row. Histogram opacity was increased for legibility. The existing blue accent on white measures 5.83:1 text contrast. Native buttons/selects/ranges, visible focus, text labels and table alternatives are provided; no full WCAG certification is claimed.

All interactions are working controls or navigation. Conceptual diagrams contain no fabricated activations, vectors or experimental metrics. Transformation previews identify reconstruction and disclose pre-resize histogram scope. Measured/derived source views and exploratory relabeling have separate explicit labels. Source links, reset paths, visible loading/error states, unsupported settings and interpretation limits are present. No decorative assets, external chart service, dark theme or animated simulation was introduced.

## Integrity and limits

The original manifest remains unchanged. Its raw check still reports the already-authorized, pre-task parent run.cmd addition plus its corresponding count/size difference. Those same two discrepancy records occur before and after; see runtime/qa/explainability/integrity-comparison.json. Do not describe the raw check as zero discrepancies or remove the shortcut.

No training, inference, mitigation, EXP004 or protected environment modification occurred. Histograms, clipping fractions, pixel curves and alternate decisions are deterministic educational derivations, not additional model evidence. No new causal mechanism, calibrated localization, physical lighting generalization or confirmatory holdout was established. The inherited global source-generation freshness finding AUD-09 and theory prompt conflict recovery AUD-19 were not changed. New condition requests read a consistent cache transaction; transform requests additionally verify source image identity. Existing scientific and same-user OS trust limits continue to apply.
