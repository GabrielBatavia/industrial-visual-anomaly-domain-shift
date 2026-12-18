# Scientific explorer verification and validation

## Post-reconnection confirmation, 3 December 2026 (Asia/Taipei)

After F: returned, the original project and generation `20261202T103127980341Z` were confirmed. Read-only database quick_check returned `ok` and 1,300 registered images (runtime/qa/explorer-restored-database.json). The independent numerical/source/artifact verifier passed again without model extraction (explorer-restored-numerical.log). Lab's owned loopback service was restarted; the catalog served all 14 traces and the full scientific browser suite passed all 11 groups/27 responsive cases again (explorer-restored-browser.log).

The restored protected scan has zero new discrepancies, zero changed baseline files and zero missing baseline files relative to the pre-task scan. The known prior run.cmd/count-size exception is unchanged; the raw verifier correctly still exits 1. Receipts: explorer-integrity-restored.json and explorer-integrity-restored-comparison.json. Software Bridge session 8239b96bfc6e4e9f947f98f7a8b56988 is durably completed with zero pending/conflicted/quarantined events (explorer-completion.json). The results below retain their original 2 December test provenance; no model inference was repeated during recovery.

2 December 2026 (Asia/Taipei). Evidence is from the actual local application and the selected frozen-detector visualization artifacts. This is not a full experimental replication or new physical-lighting/localization validation.

## Numerical consistency

Current generation: `20261202T103127980341Z`. The independent NumPy/PIL verifier checks 12 original source hashes, 16 generated tensor/projection file hashes, the extractor and cached original weight hashes, the saved bank byte hash, all 14 selected traces and projection consistency. Raw receipt: `runtime/qa/scientific-explorer/numerical-verification.json`; command: `.venv/Scripts/python.exe scripts/verify_visual_evidence.py`.

| Check | Observed maximum absolute difference / result |
| --- | --- |
| Saved test scores vs recomputed (12 traces, four conditions) | 4.92431640797264e-7; all 12 recorded decisions match |
| Saved five-decimal validation score vs recomputed | 1.3095855710965054e-6; no test prediction assigned |
| Normalized inputs, full tensors | 0 |
| Bilinear layer3 alignment, independent NumPy formula | 1.4528632164001465e-7 |
| Nine-input pooling / flattened descriptors | 0 |
| Raw grid minima vs extracted nearest distances | Exact equality |
| Raw maximum vs recomputed image score | Exact equality |
| Upsampling, independent NumPy formula | 4.4517219066619873e-7 |
| Gaussian sigma=4 smoothing, independent separable reflect formula | 0 |
| Actual PCA coordinates reconstructed from saved axes/mean | 8.344650268554688e-7 |
| PCA axes orthonormality | 2.384185791015625e-7 |
| Original bank shape / byte hash | 5,000×1,536 float32; `aeeb755bbfa1df5c5ef187525588a9a41e85eee836735f35e4430a95c881cc31` matches saved independent provenance |

The original checkpoint SHA-256 `78bd69899967330ea24dce9366a858022adeb7439f51430cf1a0499a3f7f9a8c` and cached V1 weights are verified independently. Exact calibration threshold is `2.3677060484886168`, read from EXP003 checkpoint provenance. Alternative quantiles use the rounded 80-value CSV and are never substituted for it; the recorded validation proportion at/above the frozen threshold is 4/80 (5%).

Two numerical findings were investigated rather than hidden:

1. A batch-one diagnostic gave the near-threshold defective image `cast_def_0_1567` a score about 2.3677306, flipping its recorded FN to a recomputed TP. Reusing the actual EXP003 batch32/order/chunk2048 and original flatten-before-slice layout yields 2.367642402648926, matching the six-decimal recorded 2.367642 and FN label. Baseline training/validation use original batch16/predict chunk1024. Failed/incomplete intermediate generations were never published; previous diagnostics remain retained.
2. Float64 direct Euclidean arithmetic differs from the original float32 norm/dot cdist calculation. Across test traces, maximum patch-level difference is about 5.3753e-5. A training query identical to a memory row has mathematical distance zero but original float32 distance about 0.00873464 due to cancellation. The verifier reports this and checks squared differences against an explicit conservative float32 accumulation envelope. It does not replace distances, choose different neighbors or claim exact real-number arithmetic. Source-conformance is separately checked by equality with the original scoring grid and by the saved score/label comparisons.

## Automated and browser checks

| Check | Command / raw output | Result |
| --- | --- | --- |
| Full backend suite | `python -m pytest tests -q` using Lab .venv; runtime/qa/explorer-all-backend-tests.log | 93 passed; existing Starlette TestClient deprecation warning |
| Focused API/security coverage | tests/test_visual_explorer.py + test_explainability.py, included in full suite; initial focused output runtime/qa/explorer-api-tests.log | 28 cases covered in the final full run (initial focused run had 27): tensor/normalization/interpolation/pooling/neighbor/map/calibration/memory, bounds, missing states, artifact/source-image hash corruption, path registry and no web execution endpoint |
| Frontend component checks | `npm --prefix frontend test`; runtime/qa/explorer-frontend-tests.log | 23 passed across seven files, including all-node mapping, source-specific preview scope, malformed index controls, five categories and inert highlighted source markup |
| Production build | `npm --prefix frontend run build`; runtime/qa/explorer-build.log | TypeScript/Vite passed; existing large Plotly/editor chunk warning remains |
| New scientific explorer | scripts/browser_scientific_explorer.py; runtime/qa/scientific-explorer/browser-report.json | 11 groups passed; all four note flows/19 stages, six Methodology stages, feature/descriptor/memory/neighbor/maps/pixels/calibration, all 12 test traces, missing/history paths and 27 responsive cases; no page errors/HTTP 5xx |
| Existing branching diagram | scripts/browser_pipeline.py; runtime/qa/explorer-pipeline-regression.log and pipeline/report.json | Nine groups/eight linked sources/three widths passed; legacy conceptual-index check upgraded to actual descriptor values |
| Existing explainability | scripts/browser_explainability.py; runtime/qa/explorer-explainability-regression.log | Seven groups and 16 responsive cases passed; no browser errors |
| Main application | scripts/browser_smoke.py; runtime/qa/explorer-smoke.log | 20 routes, global search and presentation drill-down/return passed; no browser errors |
| Workspace/editor | scripts/browser_workflows.py; runtime/qa/explorer-editor-regression.log | Six workflow groups passed; software fixture pages archived |
| Exact chart return | scripts/browser_chart_return.py; runtime/qa/explorer-chart-return.log | Passed with exact saved chart ranges/state |

Final layout/readable-axis checks passed 30 cases (including Methodology) with no main/document overflow, and dense mobile charts retain readable locally scrollable axes. All 36 projector cases also passed. Receipts: runtime/qa/explorer-layout.log, scientific-explorer/layout-report.json and explorer-projector-regression.log.

Browser findings fixed: explicit accessible select labels/unique test targets; safe DOM image-load polling under the existing CSP; delayed calibration-data readiness; missing-map test selection updated because a formerly missing case now has genuine generated evidence; provenance badge versus missing-panel style collision; baseline/reference versus selected-shift scope; readable local-scrolling mobile axes; and zero-minimum grid children preventing nearest-neighbor tables from widening the main document. CSP was not relaxed. No failed test was converted into an artificial scientific success.

## Performance and practical limits

The delivered generation occupies 151,538,817 bytes including its manifest. Artifacts are selectively generated, compressed, bounded and loaded by requested layer/channel/patch; memory reads use a read-only NumPy mapping. The reader caches a small number of verified tensor archives and source hashes by file metadata. Actual observed local cold feature-slice request was about 0.419 s and patch-slice request about 0.127 s in this session; these are individual local observations, not a benchmark or service guarantee. The web server imports no model and does not consume GPU inference resources for browsing.

Only 14 selected traces are generated; the 1,300-image picker is not a claim of complete tensor coverage. Source-image provenance for coreset rows, pixel masks, physical illumination/acquisition metadata, unsupported aspect-ratio experiments and future EXP004 remain unavailable. Original historical scores/labels/reviewer verdicts stay authoritative. Global imported-cache freshness AUD-09 and theory draft-conflict recovery AUD-19 are unchanged separate limitations.

## Protected research integrity

Before/after: runtime/qa/explorer-integrity-before.json and explorer-integrity-after.json; comparison: explorer-integrity-comparison.json. Both raw manifest checks return exit 1 for the same previously authorized parent run.cmd plus its root count/size difference. Comparison shows zero new discrepancies, zero changed baseline files and zero missing baseline files under the manifest's recorded full-hash/bounded-census/sample policy. The original manifest was not overwritten.

No original dataset, split, source, checkpoint, official result, threshold, reviewer output or research environment was modified. The latest user request explicitly authorized selective frozen-model visualization extraction; 416 context sample-forwards produced 14 stored traces in isolated Lab runtime. No fitting, training, tuning, new research experiment, EXP004, browser model-execution endpoint or public binding was introduced.
