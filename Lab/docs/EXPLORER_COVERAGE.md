# Visualization coverage and evidence matrix

2 December 2026 (Asia/Taipei). The complete machine-readable matrix is [EXPLORER_COVERAGE.csv](EXPLORER_COVERAGE.csv), including previous explanation, new visualization, implementation, available/additional artifacts, limits, category and status.

There are 44 rendered scientific node occurrences: 19 branching nodes, 19 nodes across four Explain note flows, and six Methodology stages. Shared operations reuse the same inspectors. The research journey graph remains a navigation/concept map; its evidence-linked destinations are retained rather than presenting it as a computational trace.

| Flowchart | Node | Scientific visualization | Provenance |
| --- | --- | --- | --- |
| Branching PatchCore diagram | Source dataset | Real gallery, source tree/path, dimensions, histograms, class counts | recorded / derived |
| Branching PatchCore diagram | Keep split roles | Real gallery, source tree/path, dimensions, histograms, class counts | recorded / derived |
| Branching PatchCore diagram | Train normals | Before/after RGB, transfer curve, difference, histograms, dtype/shape/range and normalized pixel probes | recomputed / derived |
| Branching PatchCore diagram | Training descriptors | Actual vector slices, color encoding, four bilinear inputs, nine pooling inputs and reshape; underlying feature channels | recomputed / derived |
| Branching PatchCore diagram | Normal memory bank | Actual matrix/row/column values, storage requirements, coreset code and 5,000-row PCA | recorded / derived |
| Branching PatchCore diagram | Validation normals | 80-score histogram, ECDF, sorted points, boxplot, percentile calculation/reset and validation responses | recorded / derived / recomputed |
| Branching PatchCore diagram | Validation scores | 80-score histogram, ECDF, sorted points, boxplot, percentile calculation/reset and validation responses | recorded / derived / recomputed |
| Branching PatchCore diagram | Freeze P95 threshold | 80-score histogram, ECDF, sorted points, boxplot, percentile calculation/reset and validation responses | recorded / derived / recomputed |
| Branching PatchCore diagram | Test images | Real gallery, source tree/path, dimensions, histograms, class counts | recorded / derived |
| Branching PatchCore diagram | Photometric condition | Before/after RGB, transfer curve, difference, histograms, dtype/shape/range and normalized pixel probes | recomputed / derived |
| Branching PatchCore diagram | Prepare model input | Before/after RGB, transfer curve, difference, histograms, dtype/shape/range and normalized pixel probes | recomputed / derived |
| Branching PatchCore diagram | Extract features | Actual layer/channel grids, shared/independent scales, distributions, differences and statistics | recomputed |
| Branching PatchCore diagram | Align + aggregate | Actual vector slices, color encoding, four bilinear inputs, nine pooling inputs and reshape; underlying feature channels | recomputed / derived |
| Branching PatchCore diagram | Patch distances | Actual top-five rows/distances, vector terms, original/shifted neighbor changes and PCA query view | recomputed / derived |
| Branching PatchCore diagram | Image anomaly score | All 1,024 actual distances, distributions, top patches and raw max | recorded or recomputed |
| Branching PatchCore diagram | Score >= threshold? | Paired score/threshold axis, margin, ground truth, recorded outcome and transition | recorded / derived margin |
| Branching PatchCore diagram | Predicted normal | Paired score/threshold axis, margin, ground truth, recorded outcome and transition | recorded / derived margin |
| Branching PatchCore diagram | Predicted defective | Paired score/threshold axis, margin, ground truth, recorded outcome and transition | recorded / derived margin |
| Branching PatchCore diagram | Visualize distances | Raw/upsampled/smoothed maps, shared scale, overlay opacity, numeric patch values and difference | recorded or recomputed / derived difference |
| PatchCore notes | Prepare image | Before/after RGB, transfer curve, difference, histograms, dtype/shape/range and normalized pixel probes | recomputed / derived |
| PatchCore notes | Extract frozen features | Actual layer/channel grids, shared/independent scales, distributions, differences and statistics | recomputed |
| PatchCore notes | Align/aggregate | Actual vector slices, color encoding, four bilinear inputs, nine pooling inputs and reshape; underlying feature channels | recomputed / derived |
| PatchCore notes | Build normal memory | Actual matrix/row/column values, storage requirements, coreset code and 5,000-row PCA | recorded / derived |
| PatchCore notes | Compare with memory | Actual top-five rows/distances, vector terms, original/shifted neighbor changes and PCA query view | recomputed / derived |
| PatchCore notes | Score/decide | Paired score/threshold axis, margin, ground truth, recorded outcome and transition | recorded / derived margin |
| Normal-only protocol | Fix identities/splits | Real gallery, source tree/path, dimensions, histograms, class counts | recorded / derived |
| Normal-only protocol | Fit training normals | Actual matrix/row/column values, storage requirements, coreset code and 5,000-row PCA | recorded / derived |
| Normal-only protocol | Calibrate validation normals | 80-score histogram, ECDF, sorted points, boxplot, percentile calculation/reset and validation responses | recorded / derived / recomputed |
| Normal-only protocol | Evaluate/interpret | Reference confusion counts, ROC/PR, scores and links to saved uncertainty | recorded / derived |
| EXP003 stress flow | Freeze reference | Paired score/threshold axis, margin, ground truth, recorded outcome and transition | recorded / derived margin |
| EXP003 stress flow | Transform original pixels | Before/after RGB, transfer curve, difference, histograms, dtype/shape/range and normalized pixel probes | recomputed / derived |
| EXP003 stress flow | Use same detector | Actual layer/channel grids, shared/independent scales, distributions, differences and statistics | recomputed |
| EXP003 stress flow | Compare paired outcomes | Selected-condition confusion metrics, ranking-versus-decision explanation and actual paired statistical tables | recorded / derived |
| Research progression | EXP001 baseline | Reference confusion counts, ROC/PR, scores and links to saved uncertainty | recorded / derived |
| Research progression | AUDIT002 integrity | Imported findings/claims/insights, verdict/source inspection and limitations | recorded / unavailable future work |
| Research progression | EXP002 associations | Actual within-class intensity/score scatter, variables and saved correlation/test/interval tables | recorded / derived plotting |
| Research progression | EXP003 paired stress | Selected-condition confusion metrics, ranking-versus-decision explanation and actual paired statistical tables | recorded / derived |
| Research progression | Review before next experiment | Imported findings/claims/insights, verdict/source inspection and limitations | recorded / unavailable future work |
| Methodology | Acquisition/integrity/splits | Real gallery, source tree/path, dimensions, histograms, class counts | recorded / derived |
| Methodology | Photometric/preprocessing | Before/after RGB, transfer curve, difference, histograms, dtype/shape/range and normalized pixel probes | recomputed / derived |
| Methodology | Frozen features/descriptors | Actual layer/channel grids, shared/independent scales, distributions, differences and statistics | recomputed |
| Methodology | Coreset memory | Actual matrix/row/column values, storage requirements, coreset code and 5,000-row PCA | recorded / derived |
| Methodology | Scoring/calibration/maps | 80-score histogram, ECDF, sorted points, boxplot, percentile calculation/reset and validation responses | recorded / derived / recomputed |
| Methodology | Paired evaluation/verification | Selected-condition confusion metrics, ranking-versus-decision explanation and actual paired statistical tables | recorded / derived |

All nodes expose hover/focus previews, a pinned detailed inspector and an evidence/implementation section. Methodology's composite nodes additionally select preprocessing versus transform, features versus descriptors, scoring versus calibration/maps/decision, and baseline/association/robustness/review. Unsupported intermediate traces explicitly remain unavailable; the real available-trace selector never creates data.

The algorithm diagram separates fitting, calibration and test roles. A selected test image never becomes a memory-bank/calibration input. Memory/PCA and validation distributions are global recorded references, not recomputed from the selected test image. Source/implementation categories, original/official/local comparison, and future-work limitations stay explicit.
