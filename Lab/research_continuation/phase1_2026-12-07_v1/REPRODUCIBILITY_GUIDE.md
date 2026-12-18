# Reproducibility guide

Run from F:\SkripsiIndo using the existing research Python with `-B` (no bytecode writes to protected source directories). No installation, download, fit, threshold tuning or protected source write is required. Lab's separate environment is used for server/API/browser tests.

```powershell
.\.venv\Scripts\python.exe -B Lab/research_continuation/phase1_2026-12-07_v1/analysis.py prepare
.\.venv\Scripts\python.exe -B Lab/research_continuation/phase1_2026-12-07_v1/validate_dataset.py
.\.venv\Scripts\python.exe -B Lab/research_continuation/phase1_2026-12-07_v1/analysis.py extract
.\.venv\Scripts\python.exe -B Lab/research_continuation/phase1_2026-12-07_v1/summarize.py statistics
.\.venv\Scripts\python.exe -B Lab/research_continuation/phase1_2026-12-07_v1/summarize.py finalize
.\.venv\Scripts\python.exe -B Lab/research_continuation/phase1_2026-12-07_v1/plot_figures.py
.\.venv\Scripts\python.exe -B Lab/research_continuation/phase1_2026-12-07_v1/publish.py
.\.venv\Scripts\python.exe -B -m pytest Lab/research_continuation/phase1_2026-12-07_v1/tests_phase1.py -q -p no:cacheprovider
```

These are the stages actually used, not an instruction to rerun a verified completed version unnecessarily. `prepare` refuses an already prepared directory. For a scientifically justified new run, create a new version first, fix its protocol before evaluation, and preserve this version. A partial extraction may resume only with matching protocol/input/extractor identities. Final consolidation verifies every batch receipt and source hash. Never edit analysis.py during extraction.

The original model class is imported read-only with bytecode disabled. Only named pure definitions of the EXP003 module are AST-isolated; the module itself has top-level mkdir side effects and must not be imported. torch.load uses weights_only=True. Checkpoint tensor bytes and cached official V1 weights are checked against saved digests. No network fallback is allowed.

Recorded test order/batch32, float32, contiguous full-batch descriptor flattening and cdist chunks2048 are preserved. This matters numerically near the threshold. Every new score is checked against the six-decimal historical CSV within1e-6, and every prediction must match the recorded label before publishing. A mismatch is retained as diagnostic evidence and blocks validated publication; it never replaces the official result.

Outputs retain per-image quantitative measurements, raw32×32 nearest-bank grids and spatial-mean1536-D descriptors in compressed per-batch and consolidated NPZ files. Full per-patch1536-D tensors for all13,050 observations would add roughly82GB and are intentionally streamed rather than all persisted. Re-extraction from pinned inputs is needed for a new question requiring every original patch vector. The saved quantitative rows are not synthetic replacements for those tensors.

The figure refinement stage reads validated tables only: it separates drift curves by transformation family and fixes common PCA axis ranges as well as a common basis. It does not rerun a model or change scientific values.

PCA is reused from the verified existing normal-training-bank projection, with one mean/basis for all observations. It was a seed42 rank-search6,5-iteration randomized PCA with two displayed axes. The actual axes, training-bank coordinates and variance ratios are retained in artifacts/projection.npz. PCA of spatial means is explicitly a visualization proxy; detector scores and drift are measured in original spaces.

Environment receipt: artifacts/extraction_environment.json records exact Python/PyTorch/torchvision/NumPy/pandas/CUDA/GPU and weights identity. Preparation, extraction, statistics and numerical test logs are under Lab/runtime/qa/phase1-*.log. The scientific protocol is EXPERIMENT_PROTOCOL.yaml. Result file meanings and distinctions are documented in BASELINE_VERIFICATION.md, DATASET_PROTOCOL_VALIDATION.md and STATISTICAL_ANALYSIS.md.

For non-model verification, run the numerical fixtures and inspect batch receipts, validation.json, source hashes and EVIDENCE_MANIFEST.md. Do not call prepare/extract merely to open Lab. The Lab API reads the validated release; it has no execution endpoint. The teaching explorer's existing current.json is not changed.

Privacy: keep source images, transformed images, maps and exports local. figures/ and artifacts/ are ignored for Git by this version's .gitignore; do not stage private generated media or runtime pointers.
