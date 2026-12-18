# Evidence-grounded Scientific Pipeline Explorer

Open [the actual feature inspector](http://127.0.0.1:8421/explain?section=flow&flow=patchcore&view=diagram&node=backbone) or choose Explain the research → Method flows → Interactive pipeline. Methodology's six-stage flow now opens the same scientific inspectors. Existing Dataset, Results, Image Inspector, Scientific Review, workspace and presentation modules remain available.

## Follow an Image Through the Pipeline

1. Open the actual dataset picker. Search by filename/ID, filter split and normal/defective class, or use real pagination across all 1,300 primary images. Ground truth and dataset role remain visible. The secondary collection is excluded.
2. Choose a saved photometric condition for a test image. Training and validation branches use original/reference pixels. Changing a condition retains the same sample and selected spatial index.
3. Hover or focus a stage for an actual photograph, tensor slice, distance grid, calibration plot or recorded metric preview. Escape dismisses it. Click, touch or Enter pins the full inspector. Notes/protocol/stress/research and Methodology stages have the same three interaction levels.
4. Use the verified-trace selector for complete available intermediates. The delivered profile contains five real images and 14 stored traces: three test IDs over four conditions, plus one train and one validation reference. Other images still expose photographs and recorded predictions; missing intermediate evidence stays explicitly unavailable.
5. Choose Patch index/location. The selected index is retained in the URL across feature, descriptor, neighbor, score and map views. Click maps/bars or select the maximum-distance patch to update it. The overlay locates a feature-grid index; it is not a defect mask or exact independent pixel crop.
6. Open Evidence and implementation inspector for source/function/configuration, sample/condition, checkpoint identity, hashes, artifact path, highlighted source and scientific limitations. Open numerical verification to compare recorded and recomputed values without replacing official outputs.

## What the inspectors show

- **Dataset/splits:** actual examples for FIT/CALIBRATE/EVALUATE, counts and label access, source dimensions/path, intensity histogram, included/excluded subsets and saved overlap/integrity evidence. Similarity candidates are not verified physical-part identities.
- **Photometric/preprocessing:** original/shifted RGB, reveal slider, full-resolution histograms, transfer curve, clipping/quantization, absolute pixel differences, operator order, tensor dimensions/ranges and per-channel normalization arithmetic. Gamma uses x^gamma; contrast uses the original image mean. These are digital perturbations, not measured physical illumination.
- **Frozen features:** actual normalized input/layer2/layer3/aligned tensors, all stored channels with paging, activation statistics/distributions and same-channel differences. Shared scales are the default; independent scales are explicitly optional. Channel colors encode numbers, not RGB or named defects. The ImageNet classifier output is discarded by anomaly scoring.
- **Descriptors:** actual 1,536-component vectors viewed in bounded slices, color/value encoding, four bilinear source contributions, nine pooling inputs including padding, and reshape dimensions. Training descriptors use the same inspector; underlying backbone tensors can be opened from that view.
- **Memory:** original 5,000×1,536 float32 bank, row/column matrix slices, tensor storage size, original coreset-selection code and a projection of all 5,000 actual rows. The PCA is descriptive and does not choose neighbors. Original coreset-to-image/spatial indices were not saved.
- **Calibration:** all 80 recorded scores, histogram/ECDF/sorted/box views, linked sample selection, P95 linear interpolation, actual frozen threshold and calibration false-positive proportion. Alternative percentiles are a nonpersistent mathematical sandbox. The extracted validation sample can also open its own actual maps/features, without assigning a test outcome.
- **Neighbors/scores/maps:** actual top-five full-dimensional Euclidean neighbors, vector terms, projected query/reference view, 1,024 raw distances, raw maximum, distributions/top patches, raw/upsampled/smoothed maps, numeric inspection, overlays and paired differences. Float64 arithmetic checks and PCA are not replacement scoring. Historical NPZs remain readable; arrays never saved historically remain unavailable.
- **Decision/research:** saved ground truth/prediction/outcome, paired score/threshold axis and transitions; reference-only baseline confusion/ROC/PR; observational within-class EXP002 scatter/tables; selected-condition robustness metrics and recorded statistical tables; independent findings and review limits. Baseline and robustness are distinct operations.

Mobile tables and dense charts scroll locally. Wide scientific charts retain readable labels instead of shrinking their axes. Diagram zoom/pan is separate from normal document reading.

## Provenance and boundaries

The five visible categories are Recorded experimental artifact, Recomputed from verified implementation, Mathematically derived, Conceptual illustration, and Unavailable or not implemented. Newly extracted tensors are not relabeled as historical outputs. Original/official/local PatchCore comparisons remain linked separately. Future experiments and EXP004 remain unimplemented/unauthorized.

The new user request specifically authorizes bounded isolated frozen-model extraction. The web application remains localhost-only and model-free: browsing never starts inference. No fitting, retraining, tuning, dataset edits, research-environment installation, checkpoint changes, threshold changes or official result replacement is part of this workflow.

## Reproduce or extend the isolated artifacts

Read EXPLORER_DESIGN.md and the extractor before running. Use the already installed research Python read-only, with bytecode disabled. The original pretrained weights must already be cached; network downloads are blocked. All generated files and copied caches stay under Lab/runtime/visualizations.

```powershell
Set-Location F:\SkripsiIndo\Lab
& F:\SkripsiIndo\.venv\Scripts\python.exe -B scripts/extract_visual_evidence.py --profile teaching --device cuda --batch-context recorded
```

To extract only chosen registered IDs and conditions, use `--images ID... --conditions reference_1.00 brightness_0.60` instead of the teaching profile. Inputs are bounded to 12 selected IDs and the 15 implemented saved conditions. Non-test samples use reference only. Original context batches are needed for numerical consistency, so the delivered 14 traces required 416 sample-forwards; those context samples are not all exported or treated as new performance observations. The extractor never fits the bank or changes protected files.

Generations are immutable directories. A complete manifest is hashed before an atomic `current.json` pointer selects it. Partial generations remain unserved. Keep the original checkpoint, weights and source hashes: model/config drift invalidates the readers instead of silently presenting stale features as current evidence.

Reload Lab after selecting a newly generated artifact generation so that the catalog, source ledger and all inspectors share that generation. The visualization store is private local runtime data; preserve it in backups when needed rather than assuming older generic workspace bundles include it.

```powershell
.venv\Scripts\python.exe scripts/verify_visual_evidence.py
.venv\Scripts\python.exe scripts/document_visual_evidence.py
.venv\Scripts\python.exe -m pytest tests -q
npm --prefix frontend test
npm --prefix frontend run build
# Wait for the build to finish before browser checks.
.venv\Scripts\python.exe scripts/browser_scientific_explorer.py
.venv\Scripts\python.exe scripts/browser_explorer_layout.py
.venv\Scripts\python.exe scripts/browser_pipeline.py
.venv\Scripts\python.exe scripts/browser_explainability.py
```

The backend uses Lab's Python and NumPy/PIL only; it does not import torch or invoke the extraction CLI. Restart Lab after backend edits. Broader shared-route changes also require the existing smoke/editor/chart-return/projector checks. Verify the protected source manifest without overwriting it and compare discrepancies against the pre-task scan.

See [EXPLORER_ARTIFACT_INVENTORY.md](EXPLORER_ARTIFACT_INVENTORY.md), [EXPLORER_COVERAGE.md](EXPLORER_COVERAGE.md), [EXPLORER_VALIDATION.md](EXPLORER_VALIDATION.md) and [EXPLORER_DELIVERY.md](EXPLORER_DELIVERY.md) for the exact delivered evidence, checks and limitations.
