# Phase 2 research findings

The evidence supports multiple computational mechanisms: class-specific representation and distance drift, moving extreme patches, and a frozen decision boundary. Hard clipping is not necessary for false-positive inflation. Severe brightening also degrades ranking, so threshold-only correction cannot be assumed sufficient.

Reused evidence: 13,050 Phase 1 float32 grids, 28 verified batch artifacts, paired feature drift and source prediction records. Executed six fixed diagnostic controls on all 870 images (5,220 new control evaluations), plus 870 reference bridge evaluations. No model parameters, memory bank, threshold, split or score definition changed.

## Primary patch findings

| condition_id | numeric_label | n | relocation_rate | robust_relocation_eps001 | median_A | median_B | median_score_delta | new_fp | selection_needed_new_fp |
|---|---|---|---|---|---|---|---|---|---|
| brightness_0.60 | 1 | 781 | 0.340589 | 0.335467 | -0.029948 | 0 | -0.00841856 | 0 | 0 |
| brightness_0.60 | 0 | 89 | 0.741573 | 0.741573 | 0.0307567 | 0.0781388 | 0.1146 | 29 | 19 |
| brightness_1.10 | 1 | 781 | 0.197183 | 0.184379 | 0.0274186 | 0 | 0.0339632 | 0 | 0 |
| brightness_1.10 | 0 | 89 | 0.741573 | 0.730337 | 0.02319 | 0.0584195 | 0.103093 | 34 | 29 |
| brightness_1.40 | 1 | 781 | 0.788732 | 0.787452 | 0.208149 | 0.242623 | 0.489023 | 0 | 0 |
| brightness_1.40 | 0 | 89 | 1 | 1 | 0.270957 | 1.17301 | 1.46662 | 79 | 18 |
| contrast_1.30 | 1 | 781 | 0.419974 | 0.414853 | 0.155174 | 0 | 0.189105 | 0 | 0 |
| contrast_1.30 | 0 | 89 | 0.977528 | 0.977528 | 0.0890193 | 0.480723 | 0.593167 | 79 | 54 |


The requested preliminary percentages reproduce exactly. Every image-condition identity has zero arithmetic residual with float64 differences of stored float32 values. B is nonnegative. A can be negative. Class medians of A and B need not sum to the median score change; do not interpret a ratio of these medians as explained variance. Row-major argmax uses the first exact maximum. No exact ties occur in the measured grids; near-max set intersection at epsilon 0, 1e-6, 1e-4 and 1e-3 and tie-inclusive top-k overlap are retained in the full relocation CSV.

## Photometric controls

| condition_id | target | auroc | average_precision | fpr | fnr | balanced_accuracy | category | trivial_D |
|---|---|---|---|---|---|---|---|---|
| ctrl_b140_smooth | brightness_1.40 | 0.841013 | 0.97232 | 0.977528 | 0 | 0.511236 | B | False |
| ctrl_b140_headroom | brightness_1.40 | 0.975543 | 0.997071 | 1 | 0 | 0.5 | B | True |
| ctrl_b140_mean_smooth | brightness_1.40 | 0.76511 | 0.956336 | 1 | 0 | 0.5 | B | True |
| ctrl_c130_smooth | contrast_1.30 | 0.992188 | 0.999042 | 0.382022 | 0.00384123 | 0.807068 | A | False |
| ctrl_b140_floor | brightness_1.40 | 0.425226 | 0.865635 | 1 | 0 | 0.5 | B | True |
| ctrl_ref_floor | reference_1.00 | 0.997338 | 0.999701 | 0.11236 | 0.00768246 | 0.939979 | C | False |


ctrl_b140_smooth: AUROC 0.841013, FPR 0.977528, versus brightness_1.40 AUROC 0.425355, FPR 1.000000; ctrl_c130_smooth: AUROC 0.992188, FPR 0.382022, versus contrast_1.30 AUROC 0.867988, FPR 1.000000. Smooth-boundary stimuli alter scores/ranking/decisions, but change local contrast and intensity along with saturation. The headroom and smooth-gain mean controls match raw RGB means to <1e-6, while actual post-PIL luma and contrast residuals are reported below. Neither matching a mean nor removing hard clipping establishes source-threshold robustness.

| condition_id | max_abs_raw_mean_residual | median_model_mean_residual | max_abs_model_mean_residual | median_model_std_residual | max_abs_model_std_residual |
|---|---|---|---|---|---|
| ctrl_b140_floor | 0 | -0.00121883 | 0.00149262 | 0.000317976 | 0.000688344 |
| ctrl_b140_headroom | 1.19209e-07 | 9.06885e-05 | 0.00107837 | -0.158292 | 0.183177 |
| ctrl_b140_mean_smooth | 1.78814e-07 | 7.388e-05 | 0.000375152 | -0.0173487 | 0.024534 |
| ctrl_b140_smooth | 0.0281255 | -0.0152691 | 0.0279254 | -0.0198717 | 0.0250944 |
| ctrl_c130_smooth | 0.0185782 | 0.00449136 | 0.018446 | -0.0196572 | 0.0367352 |
| ctrl_ref_floor | 0 | 0 | 0 | 0 | 0 |


Darkening at 0.60 has maximum pre-boundary hard high clipping 0 and low clipping 0, yet causes 29 new false positives. This contradicts clipping as a necessary explanation for all failures. Saturation counts after rounding remain distinct from hard pre-quantization clipping. Fractions count full-resolution RGB channels, while spatial saturation maps use any-channel masks, BOX resizing to 256 and tile means. Spatial tiles are 8x8 image pixels, not the broad receptive fields of CNN descriptors. Local contrast, Sobel gradients and SSIM are information proxies, not expert defect-visibility judgments.

| control | target | median_abs_score_difference | max_abs_score_difference | prediction_differences |
|---|---|---|---|---|
| ctrl_b140_floor | brightness_1.40 | 0.00384974 | 0.227544 | 0 |
| ctrl_ref_floor | reference_1.00 | 0 | 0 | 0 |


| condition_id | numeric_label | hard_clip_high | newly_saturated_high | model_luma_mean | model_luma_std | gradient_ratio | local_std_ratio | ssim |
|---|---|---|---|---|---|---|---|---|
| brightness_0.60 | 0 | 0 | 0 | 0.352391 | 0.145744 | 0.602434 | 0.6027 | 0.849393 |
| brightness_0.60 | 1 | 0 | 0 | 0.322 | 0.137034 | 0.602301 | 0.602206 | 0.845786 |
| brightness_1.10 | 0 | 0.0113487 | 0.0113258 | 0.645065 | 0.26709 | 1.09154 | 1.0928 | 0.992579 |
| brightness_1.10 | 1 | 0.0042572 | 0.00421143 | 0.59004 | 0.251063 | 1.0976 | 1.09828 | 0.992537 |
| brightness_1.40 | 0 | 0.373512 | 0.379887 | 0.766602 | 0.287034 | 1.13016 | 1.15356 | 0.918952 |
| brightness_1.40 | 1 | 0.214088 | 0.22176 | 0.729113 | 0.292111 | 1.21589 | 1.24107 | 0.914641 |
| contrast_1.30 | 0 | 0.0164604 | 0.0173035 | 0.593069 | 0.303714 | 1.19844 | 1.2166 | 0.887162 |
| contrast_1.30 | 1 | 0.00870514 | 0.00905991 | 0.544019 | 0.279818 | 1.20589 | 1.22024 | 0.884633 |
| ctrl_b140_floor | 0 | 0.373512 | 0.372948 | 0.765607 | 0.287461 | 1.13173 | 1.15526 | 0.919885 |
| ctrl_b140_floor | 1 | 0.214088 | 0.214069 | 0.727866 | 0.292461 | 1.21813 | 1.24278 | 0.915657 |
| ctrl_b140_headroom | 0 | 0 | 0 | 0.766794 | 0.138334 | 0.578298 | 0.578054 | 0.860897 |
| ctrl_b140_headroom | 1 | 0 | 0 | 0.729188 | 0.133106 | 0.5929 | 0.592883 | 0.841881 |
| ctrl_b140_mean_smooth | 0 | 0 | 0 | 0.766848 | 0.270106 | 1.05576 | 1.08699 | 0.917697 |
| ctrl_b140_mean_smooth | 1 | 0 | 0 | 0.729142 | 0.274909 | 1.12603 | 1.15877 | 0.912076 |
| ctrl_b140_smooth | 0 | 0 | 0 | 0.749385 | 0.270272 | 1.05817 | 1.08819 | 0.931306 |
| ctrl_b140_smooth | 1 | 0 | 0 | 0.713917 | 0.272374 | 1.12527 | 1.15375 | 0.923765 |
| ctrl_c130_smooth | 0 | 0 | 0 | 0.591011 | 0.281541 | 1.11244 | 1.12926 | 0.970359 |
| ctrl_c130_smooth | 1 | 0 | 0 | 0.548094 | 0.260296 | 1.12868 | 1.14077 | 0.974945 |
| ctrl_ref_floor | 0 | 0 | 0 | 0.587006 | 0.242924 | 1 | 1 | 1 |
| ctrl_ref_floor | 1 | 0 | 0 | 0.536398 | 0.228368 | 1 | 1 | 1 |


Global gradient magnitude can rise even while saturated regions lose texture. These measurements therefore do not support a universal monotone gradient-loss explanation. The headroom lift substantially reduces contrast; matching its mean does not isolate an exposure-only effect. The symmetric smooth boundary also changes the dark tail, which remains an alternative explanation alongside highlight compression.

## Ranking and decision behavior

| condition_id | auroc | fpr | fnr | balanced_accuracy | category | trivial_D |
|---|---|---|---|---|---|---|
| reference_1.00 | 0.997338 | 0.11236 | 0.00768246 | 0.939979 | C | False |
| brightness_0.60 | 0.996231 | 0.438202 | 0.00256082 | 0.779618 | A | False |
| brightness_0.75 | 0.997367 | 0.191011 | 0.00512164 | 0.901934 | A | False |
| brightness_0.90 | 0.997353 | 0.0898876 | 0.00640205 | 0.951855 | C | False |
| brightness_1.10 | 0.87357 | 0.494382 | 0.00640205 | 0.749608 | B | False |
| brightness_1.25 | 0.493202 | 1 | 0 | 0.5 | B | True |
| brightness_1.40 | 0.425355 | 1 | 0 | 0.5 | B | True |
| contrast_0.70 | 0.998317 | 0.101124 | 0.00512164 | 0.946877 | C | False |
| contrast_0.85 | 0.998417 | 0.0337079 | 0.00768246 | 0.979305 | mixed | False |
| contrast_1.15 | 0.950985 | 0.808989 | 0.00128041 | 0.594865 | B | False |
| contrast_1.30 | 0.867988 | 1 | 0 | 0.5 | B | True |
| gamma_0.70 | 0.995511 | 0.0898876 | 0.00896287 | 0.950575 | C | False |
| gamma_0.85 | 0.997051 | 0.0674157 | 0.00768246 | 0.962451 | mixed | False |
| gamma_1.15 | 0.99741 | 0.11236 | 0.00640205 | 0.940619 | C | False |
| gamma_1.40 | 0.996691 | 0.179775 | 0.00384123 | 0.908192 | A | False |
| ctrl_b140_smooth | 0.841013 | 0.977528 | 0 | 0.511236 | B | False |
| ctrl_b140_headroom | 0.975543 | 1 | 0 | 0.5 | B | True |
| ctrl_b140_mean_smooth | 0.76511 | 1 | 0 | 0.5 | B | True |
| ctrl_c130_smooth | 0.992188 | 0.382022 | 0.00384123 | 0.807068 | A | False |
| ctrl_b140_floor | 0.425226 | 1 | 0 | 0.5 | B | True |
| ctrl_ref_floor | 0.997338 | 0.11236 | 0.00768246 | 0.939979 | C | False |


A uses |delta AUROC|<=0.01 and BA loss>0.02; B uses AUROC loss>0.01 and BA loss>0.02; C uses absolute changes <=0.01 and <=0.02. These prespecified descriptive bounds are not equivalence tests. D flags all-positive/all-negative trivial behavior and can coexist with another category. With 781/870 defective images, rejecting everything gives accuracy 0.897701, recall 1 and FNR 0 but specificity 0 and BA 0.5. The low FNR is not improved robustness.

## What remains unresolved

No physical part IDs, expert defect-visibility labels, spatial defect ground truth or untouched independent casting holdout is established. Computational interventions on one inspected dataset do not identify real camera/light causes. Associations involving A and B partly reflect their defining score identity. Source calibration uncertainty does not cover acquisition shifts. See the evidence matrix, statistical analysis and confirmation report for counterevidence and alternatives.
