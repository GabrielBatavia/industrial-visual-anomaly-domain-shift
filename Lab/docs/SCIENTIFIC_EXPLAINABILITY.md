# Interactive scientific explainability

The later evidence-grounded upgrade adds actual selective feature/descriptor/memory/neighbor traces and a shared inspector across all flows. Read [EXPLORER_GUIDE.md](EXPLORER_GUIDE.md) and [EXPLORER_DELIVERY.md](EXPLORER_DELIVERY.md) for the current implementation. Browsing remains model-free; only the separately authorized isolated CLI performs frozen-model extraction.

Open **Scientific research → Explain the research** (`/explain`). The new layer is English and complements the existing study guide and evidence views. It does not change research artifacts, thresholds, reviewer judgments or the scientific environment.

## Dataset-linked branching diagram

See [VISUAL_PIPELINE.md](VISUAL_PIPELINE.md) for the new default PatchCore diagram: 19 stages, all 1,300 primary images, hover/focus previews, pinned source-linked details, saved conditions/predictions/maps and split-role protection. The original step-by-step mode remains available. Validation is recorded separately in [VISUAL_PIPELINE_VALIDATION.md](VISUAL_PIPELINE_VALIDATION.md).

## Follow a method

Method flows offers four clickable sequences: Simplified PatchCore, normal-only protocol, EXP003 stress test and research progression. Each stage shows its input/output, action, scientific purpose, implementation location and limits. Previous/Next and native buttons work with a keyboard. URLs retain the chosen flow/stage.

PatchCore explains frozen ImageNet features, local layer alignment/pooling, normal-memory fitting, effective coreset capacity, nearest-neighbor distance, maximum image score and separate map visualization. The spatial-lattice slider maps a descriptor index to its row/column on an actual resized image. The overlay is a conceptual indexing aid, not a feature tensor, literal pixel crop, activation map or validated localization.

The protocol explains distinct train/calibration/test roles and why target normal-only fitting still uses supervised ImageNet pretraining. The progression contrasts EXP001 baseline discrimination, AUDIT002 integrity, EXP002 associations, EXP003 paired perturbations and independent review. It does not equate a successful execution with verification or future authorization.

## Explore a pixel transformation

Choose a real test image, brightness/gamma/contrast and a bounded parameter from 0.2 to 2.0. Search narrows the first 30 displayed test images; any test ID is reachable by search or a deep link from Inspector. The original and transformed displays are 256×256 PIL Bilinear previews. The full-resolution histogram and population mean/SD describe the quantized image before that resize.

Formulas match the inspected EXP003 source: brightness multiplies; gamma uses x^gamma (below 1 brightens); contrast pivots around the original full-image mean. The interface shows the mapping curve and distinguishes strict out-of-range clipping from values quantized at 0/255. The source image's current SHA-256 must match its imported identity or the preview is withheld.

A matching saved condition links to actual recorded predictions. Arbitrary settings explicitly have no measured score, prediction or map; the app never infers one by interpolation. A generated image/histogram is labeled **Reconstructed visualization**, not an experiment output. These display operations run no model.

## Explain a saved result

Choose an EXP003 condition. By default, the view uses original recorded prediction labels, preserving decisions made before CSV score rounding. Source-recorded AUROC, class counts, FPR/FNR, fixed threshold, normalized score distributions, paired-score scatter and original→shifted transition bands are shown together. Transition buttons filter exact image IDs for Inspector drill-down; a table exposes the counts without requiring hover or color recognition.

The optional threshold controls classify six-decimal saved scores at an alternative threshold, for both original and shifted images. This is **Exploratory rethresholding**. It persists only in the URL, writes no database value and does not recalibrate or run inference. The displayed source AUROC stays unchanged because it is a ranking statistic, not a metric of that one operating threshold. Near-threshold rounding differences are disclosed. Reset restores recorded decisions.

“Explain this result” connects the observations to the ranking/operating-point distinction, reports exact class denominators and percentage-point changes, and warns about both all-positive and all-negative collapse. Conditions with a material AUROC decrease are explicitly distinguished from primarily threshold-transfer examples. No causal mechanism is inferred from the plots.

The vulnerability scope selector prevents a misleading denominator: all 15 unique saved conditions include the reference and three all-positive conditions, so all 89 normal IDs are rejected at least once. Excluding the reference and those collapse conditions leaves 11 shifted conditions, with 83/89 normal IDs rejected at least once. Both views use recorded labels regardless of the exploratory threshold. The narrower scope is descriptive, not a new robustness metric or independent confirmation.

## Compare assumptions

Comparison facets cover representation, coreset, scoring and decisions/localization across the paper, archived official code and local implementation. Source links include the paper text, official patchification/aggregation/scoring code and local model. In particular, the paper's neighborhood reweighting is not attributed to the inspected official default FAISS scoring path; local Euclidean distances are distinguished from squared L2. These are methodological explanations, not a new benchmark of implementations.

Additional controls compare normal-only reference detection with a conceptual supervised binary classifier, and baseline performance with observational association and paired robustness analysis. The alternative classifier has no invented sample counts or performance results.

## Evidence labels and limits

- **Conceptual explanation:** documented logic, dimensions and educational diagrams; no newly extracted feature values.
- **Reconstructed visualization:** deterministic transforms/previews/statistics of actual input pixels, not detector output.
- **Actual saved evidence:** cached source-recorded metrics/labels and transparent counts derived from them.
- **Exploratory rethresholding:** counterfactual labels from rounded saved scores, never presented as validated calibration.

The new endpoints read a consistent SQLite transaction per condition request. They consume the existing imported cache; this does not solve the separately tracked global cache-generation freshness finding AUD-09. The original test set remains exploratory after repeated inspection. Acquisition causes, physical lighting generalization, physical object identity, true foreground masks and defect localization are not established by these educational views. Missing historical evidence remains missing. EXP004 remains unauthorized.

Implementation: frontend/src/Explain.tsx and explain/*; backend/app/api/explain.py. API: `GET /api/explain/transform?image_id=...&family=brightness&parameter=0.6` and `GET /api/explain/conditions/{condition_id}` (optional exploratory threshold). Both are read only. No migration or dependency installation is needed.

Shareable entry points:

- `/explain?section=flow&flow=patchcore&step=2`: spatial alignment and descriptor construction.
- `/explain?section=transform&family=gamma&parameter=0.7`: gamma convention and actual-image preview.
- `/explain?section=results&condition=brightness_0.60&transition=TN-FP`: saved normal threshold crossings.
- `/explain?section=results&condition=brightness_0.60&threshold=3`: explicitly exploratory operating threshold.
- `/explain?section=compare&facet=scoring`: paper/official/local scoring differences.

Histogram bins and score-axis ranges stay fixed while exploring a threshold. A threshold outside the plotted score range is off-panel, while its count table still covers every image. An alternative threshold changes decisions, not scores or source AUROC.
