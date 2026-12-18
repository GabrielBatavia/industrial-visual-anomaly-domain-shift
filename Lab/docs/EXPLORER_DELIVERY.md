# Evidence-grounded Scientific Pipeline Explorer delivery

Finalization completed 3 December 2026 (Asia/Taipei) after F: reconnected. The original database, active generation, numerical/source identities and protected-source comparison passed recovery checks. All 11 scientific browser groups/27 responsive cases passed again; the owned localhost service is running and the software Bridge session is completed with no pending events. See the recovery section of EXPLORER_VALIDATION.md for exact receipts.

Delivered 2 December 2026 (Asia/Taipei). Start with [actual feature channels](http://127.0.0.1:8421/explain?section=flow&flow=patchcore&view=diagram&node=backbone), [the branching pipeline](http://127.0.0.1:8421/explain?section=flow&flow=patchcore&view=diagram) or [Methodology](http://127.0.0.1:8421/methodology). Lab remains on loopback and its existing launcher/parent `run` command remains intact.

The existing application now supports actual feature/channel inspection, descriptor construction, memory rows/PCA, full-dimensional nearest neighbors, linked patch distances/maps, preprocessing/pixel arithmetic, calibration distributions/sandbox and recorded decision/research interpretation. It preserves existing functionality and the established visual language; no new frontend package, backend ML dependency or database migration was introduced.

## Requested deliverables

| # | Deliverable | Evidence / location |
| --- | --- | --- |
| 1 | Implemented enhancements | [EXPLORER_GUIDE.md](EXPLORER_GUIDE.md), this report and actual local interfaces |
| 2 | Upgraded flowcharts/nodes | Branching PatchCore: 19; four Explain note flows: 19; Methodology: six. All 44 rendered node occurrences are listed in [EXPLORER_COVERAGE.md](EXPLORER_COVERAGE.md) |
| 3 | Coverage/evidence matrix | [EXPLORER_COVERAGE.csv](EXPLORER_COVERAGE.csv), including prior/new explanation, source, available/additional artifacts, limitations, category and status |
| 4 | New components | Reusable component inventory below; architecture in [EXPLORER_DESIGN.md](EXPLORER_DESIGN.md) |
| 5 | Generated visualization artifacts | [EXPLORER_ARTIFACT_INVENTORY.md](EXPLORER_ARTIFACT_INVENTORY.md); 14 actual traces, memory/projection and immutable manifests under Lab/runtime |
| 6 | Source/provenance mapping | Inventory source-hash table, per-node matrix, API source registry and in-app Evidence and implementation inspector |
| 7 | Scientific verification | [EXPLORER_VALIDATION.md](EXPLORER_VALIDATION.md); full source/weight/checkpoint/memory identities and independent numerical receipt |
| 8 | Numerical consistency | runtime/qa/scientific-explorer/numerical-verification.json; exact source scoring-grid checks and saved-score/label comparisons |
| 9 | Remaining limits | Boundaries below, guide and validation report; unsupported stages stay explicitly unavailable |
| 10 | Screenshots/reproducible demonstrations | runtime/qa/scientific-explorer PNGs; browser_scientific_explorer.py and browser_explorer_layout.py |
| 11 | Protected original assets | Original manifest preserved; runtime/qa/explorer-integrity-comparison.json has zero new discrepancies or changed/missing baseline files under its hashing policy |

## Reusable implementation

`frontend/src/explain/science/` contains:

- **ScientificInspector.tsx:** shared scientific scope, sample/condition/patch context, missing-evidence handling, recorded/recomputed comparison and source/config/artifact/hash ledger with highlighted code.
- **MiniEvidencePreview.tsx:** actual-image/tensor/vector/map/calibration/metric hover/focus previews with real split-role examples and missing states.
- **DataInspectors.tsx:** dataset/role thumbnails and distributions; photometric comparison/difference/curves/histograms; preprocessing probes; calibration charts and percentile sandbox.
- **TensorInspectors.tsx:** frozen feature layers/channels/statistics; actual descriptor vectors/interpolation/pooling; memory matrix/PCA.
- **ScoreInspectors.tsx:** nearest-neighbor rows/arithmetic, linked distances/maps/overlays, paired decisions and baseline/robustness evaluation/statistical tables.
- **AnalysisInspectors.tsx:** actual EXP002 within-class observations and imported independent findings.
- **Visuals.tsx / FeatureComparison.tsx:** numeric rasters, bars, shared-bin distributions, paired axes, PCA query/reference view, provenance and safe source highlighting.
- **MethodologyFlow.tsx / science.css:** six-stage integration, composite-operation selection and responsive reading/scroll behavior.

The existing Flows, PipelineDiagram, PipelineCanvas, PipelineImagePicker, pipelineData and Research modules integrate these views. `backend/app/api/explorer.py` and `services/visual_evidence.py` are bounded, hash-checked, model-free readers. The existing transform API adds deterministic difference/normalization evidence. `scripts/extract_visual_evidence.py` is a separate explicitly authorized CLI, never invoked by an HTTP request; verify_visual_evidence.py and document_visual_evidence.py validate/document its outputs.

## Observed validation

- 93 backend tests passed, including 21 new artifact/math/security cases; 23 frontend tests passed. TypeScript/Vite production build passed. Existing Starlette deprecation and large Plotly/editor chunk warnings remain.
- New browser suite: 11 workflow groups, all 12 selected test traces, all four note flows and six Methodology stages; 27 initial responsive cases passed. Separate final layout suite: 30 cases including Methodology, both main/document overflow checks and readable mobile chart scrolling, all passed.
- Existing diagram regression: nine groups/eight source paths/three widths. Existing explainability: seven groups/16 responsive cases. Application smoke: 20 routes plus search/presentation return. Workspace/editor: six groups with fixtures archived. Exact chart return and all 36 projector cases passed. No page errors were recorded in these suites.
- Current generation `20261202T103127980341Z`: 14 stored traces from five actual images; 416 original context sample-forwards, not 416 new research observations. All 12 test scores match six-decimal CSV precision (maximum error 4.925e-7) and recorded labels; selected validation matches five-decimal precision (error 1.310e-6).
- Independent NumPy/PIL reconstruction matches normalized tensors, descriptor pooling and sigma=4 smoothed outputs exactly; alignment/upsampling/PCA differences are below 1e-6. The original 5,000×1,536 memory byte hash matches saved independent provenance.

Numerical findings are disclosed: batch/chunk/flatten layout can change a near-threshold result unless the recorded context is preserved; float32 norm/dot cancellation can produce a small positive training distance for identical vectors, while float64 direct arithmetic gives zero. Neither alternative calculation overwrites official outputs or chooses replacement neighbors.

## Boundaries and maintenance

All 1,300 primary images are browsable; full feature tensors are selectively available for the 14 delivered traces, not every image/condition. Historical maps remain readable where saved. Source-image/spatial ownership of memory rows was not recorded. Physical acquisition/illumination metadata and pixel-level masks are unavailable. Aspect-ratio ablations, new fitting/tuning, mitigation and EXP004 were not implemented or run. PCA is explanatory, and repeated historical test-set inspection remains exploratory.

The latest request authorizes bounded isolated frozen-model visualization extraction. All generated files/copied caches are inside Lab; the research environment was read only with bytecode disabled. No original dataset/split/source/checkpoint/result/threshold/reviewer output was changed. The unchanged previously authorized parent run.cmd remains the sole known original-manifest discrepancy (plus its count/size record). Do not report the raw integrity command as a clean zero-discrepancy exit.

The visualization store is private persistent runtime data, excluded from source control. Preserve it in local backups if needed; do not assume that older generic state bundles include this newly added store. It can be regenerated from the verified sources through the explicit CLI. The server never launches extraction. Read the guide's reproduction instructions and compare every new generation's recorded/recomputed receipt; numerical differences must remain disclosed.

No required explorer implementation remains. Separate existing issues AUD-09 (global imported-cache generation freshness) and AUD-19 (theory draft/conflict recovery) remain outside this enhancement. No commit or external publication was requested or performed.

## Screenshot and demonstration index

Under `runtime/qa/scientific-explorer/`: actual-feature-channels.png, actual-descriptor-construction.png, actual-memory-matrix.png, actual-distance-maps.png, photometric-and-preprocessing.png, actual-calibration.png, responsive-390/768/1440.png and readable-chart-390/768/1440.png. The first responsive screenshots precede the final mobile readability/grid correction; use the readable-chart images and final layout receipt for the delivered layout. Diagnostic screenshots/logs remain explicitly distinguishable from final verified outputs.

The read-only browser scripts exercise real controls/data. The verification script performs numerical arithmetic only and does not run a model. The four continuity documents record exact maintenance commands and source-protection boundaries for the next agent.
