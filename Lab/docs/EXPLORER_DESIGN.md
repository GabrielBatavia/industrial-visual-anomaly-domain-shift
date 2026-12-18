# Evidence-grounded explorer design

2 December 2026 (Asia/Taipei). This enhancement implements the user's supplied Evidence-Grounded Interactive Scientific Pipeline Explorer requirements on the existing Lab. It retains the current FastAPI/SQLite, React, native branching diagram and restrained document interface.

The new request explicitly authorizes selective, isolated intermediate extraction with the existing frozen detector. This supersedes the previous no-inference restriction only for this visualization workflow. It does not authorize fitting, retraining, tuning, EXP004, research environment installation, or writing to research sources. The extractor runs separately from the web application. No HTTP request starts a model. Existing scientific environments are read only, with Python bytecode disabled. All generated assets and caches remain under Lab/runtime/visualizations.

## Evidence workflow

Inspect and hash source code, baseline configuration/checkpoint, cached ImageNet V1 weights, split membership, saved predictions and the exact EXP003 threshold provenance. Reuse the original PatchCore class and extract the pure photometric/preprocessing/scoring functions through AST, without importing the experiment script's top-level directory writes. Export a bounded teaching selection spanning training, validation, normal/defective test images and four recorded conditions. Save float32 tensors/descriptors, top-k neighbor indices/distances, raw/upsampled/smoothed maps, memory bank and an explicitly descriptive PCA projection. Preserve separate recorded and recomputed scores and disclose numerical differences. Record shape, dtype, hashes, environment, generation procedure and source references. Never infer memory-row source-image provenance that was not saved by the original fit.

## Read-only inspection

The backend serves only registered extraction generations and bounded matrix/channel/patch slices. It validates identifiers, limits and artifact hashes, exposes source excerpts and provenance, and keeps official cached results separate. Unknown images/conditions get an explicit unavailable state and a real available trace selector. Recorded maps and scores remain usable without extraction. Calibration charts derive from the actual 80 saved scores; alternative percentiles are a labeled nonpersistent mathematical sandbox.

Reusable inspectors cover dataset/split roles, photometric before/after/difference, preprocessing tensors, frozen CNN architecture/channels, alignment/descriptors, memory/PCA, nearest neighbors, linked patch scores/maps/overlays and paired threshold decisions. Selected image, condition and patch use shared URL state. Hover/focus previews expose actual small matrices, curves, shapes or evidence; click pins details. Evidence panels expose file/function/config/artifact/hash/model/experiment/sample/category and highlighted excerpts. Every existing method/protocol/stress/research-flow stage gets a mapped visual; research stages include recorded downstream metrics/statistics and limits.

## Validation and delivery

Numerically verify memory shape/hash, saved versus recomputed scores/decisions, descriptor construction, L2 minima/top-k indices, raw maximum versus image score, normalization, P95 method, counts and transform order. Test API bounds/tampering/unavailable states, UI controls and synchronized sample/patch state, responsive layouts and existing regressions in Edge. Preserve the original manifest and compare before/after discrepancies (the prior run.cmd exception stays known). Deliver coverage/evidence matrix, generated artifact inventory, verification report, reproducible browser screenshots and updated continuity records.
