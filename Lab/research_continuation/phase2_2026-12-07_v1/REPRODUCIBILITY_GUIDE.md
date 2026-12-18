# Reproducibility

All work is isolated in this version. Protected sources and the Phase 1 package are read only. Python: F:\SkripsiIndo\.venv\Scripts\python.exe -B for scientific scripts, with the existing torch/torchvision/scipy/sklearn environment; no dependencies installed. Lab API/tests use Lab\.venv. Cached ImageNet V1 weights are verified and network downloads disabled. Environment, GPU, code/protocol/input hashes and per-batch receipts are under artifacts.

From F:\SkripsiIndo\Lab, prefix each command below with ..\.venv\Scripts\python.exe -B research_continuation\phase2_2026-12-07_v1\ . These are actual executed stages, not authorization to rerun scientific evaluations. For reproduction after separate approval use a new version directory; prepare refuses an existing manifest.

1. measure.py prepare: verify all 225 Phase 1 files, original source hashes, 28 batch arrays and 870 image hashes; freeze input/protocol/control-code digest.
2. tests_numerical.py: deterministic fixtures for transformations, matching, quantizer bounds, score identity, ties, decisions and bootstrap ties.
3. derive.py historical: reuse 13,050 historical grids and reproduce integer relocation counts.
4. measure.py photometry: 21 stimuli per image, actual PIL luma diagnostics, no detector evaluation.
5. measure.py infer: six controls plus reference bridge, original batches32/order, exact2048 cdist chunks, fixed frozen model/bank/tau. Each shard has hashes and exact progress receipts. Resume only verified identical shards; never infer progress from utilization.
6. dependence.py: reconstruct both graphs and inspect all primary EXIF records.
7. derive.py all; derive.py statistics: 18,270 decompositions/relocations/distributions, paired statistics, fixed diagnostic threshold curves, candidate sensitivity.
8. publish.py validate: independent scalar identities and table/score/image pairing checks; supplement.py; reports.py; publish.py cases; figures.py; publish.py lab_data; publish.py release.

Scientific output CSVs use 12 significant decimal digits; primary grids remain unmodified float32. Scalar differences are computed in float64. Argmax is first row-major maximum, including ties; top-k uses descending distance then row-major order, with inclusive-boundary Jaccard sensitivity. Map ranges are shared between original and shifted views. Grid positions do not validate defects. All scores use >= frozen tau, without normalization.

The hash-bound runtime pointer only exposes validated artifacts. HTTP routes are GET-only and never import the model or launch computation. Download registry prevents arbitrary source/private path access. Private image panels and NPZ files are ignored by Git. Release manifests exclude themselves to avoid recursive hashing; the pointer binds release SHA-256, and the release binds EVIDENCE_MANIFEST.md.

Logs and browser artifacts are in runtime/qa/phase2*. Final software and protected-root checks are described in VALIDATION_REPORT.md and the continuity documents. Original manifest raw exit1 is inherited; compare discrepancy sets rather than claiming no original exceptions.

The delivery sequence then runs Lab pytest, frontend tests/build, scripts/browser_phase2.py, browser_phase2_comparison.py, browser_phase1.py, browser_scientific_explorer.py, browser_chart_return.py, browser_smoke.py and the original protected-manifest verifier. No build occurs while browser QA is navigating. The before/after discrepancy comparison and actual browser JSON records populate artifacts/delivery_validation.json; the delivery addendum is appended only after those checks pass, then publish.py release refreshes the digest-bound pointer. Same-image control comparisons reuse historical target grids and pixels, with per-case assertions that target maxima match the same-image recorded score; they add no detector evaluations. Full commands/results and the scoped UI gate are in Lab/docs/PHASE2_VALIDATION.md.
