# Statistical analysis

The unit is one source image paired across conditions, separately within class. Counts are 89 normal and 781 defective. The 18,270 image-condition rows are not independent observations. Seed 20261208 and 2,000 resamples are fixed in the protocol. Percentile 95% intervals are pointwise exploratory and conditional on one backbone/bank/split. No population physical-component independence is established.

Paired stratified bootstrap differences in AUROC, average precision, FPR, FNR and balanced accuracy use the same image draws for both conditions. Controls are contrasted with their fixed historical target and reference; historical conditions with reference. Class score-shift medians, A medians, B-difference medians and relocation rates receive image bootstrap intervals. Full outputs: artifacts/paired_intervals.csv and class_effects.csv. Exact paired McNemar tests use discordant correctness changes; Holm families are six new control contrasts separately within each class, and fourteen historical shifts separately within each class. No result is selected for publication based on significance.

| condition_id | metric | observed_delta | ci95_low | ci95_high |
|---|---|---|---|---|
| brightness_0.60 | auroc | -0.00110777 | -0.00356824 | 0.000920744 |
| brightness_0.60 | fpr | 0.325843 | 0.235955 | 0.426966 |
| brightness_0.60 | balanced_accuracy | -0.160361 | -0.210922 | -0.116057 |
| brightness_1.10 | auroc | -0.123768 | -0.179344 | -0.0751698 |
| brightness_1.10 | fpr | 0.382022 | 0.280899 | 0.483146 |
| brightness_1.10 | balanced_accuracy | -0.190371 | -0.240933 | -0.140449 |
| brightness_1.40 | auroc | -0.571983 | -0.635811 | -0.505088 |
| brightness_1.40 | fpr | 0.88764 | 0.820225 | 0.94382 |
| brightness_1.40 | balanced_accuracy | -0.439979 | -0.47063 | -0.404991 |
| contrast_1.30 | auroc | -0.12935 | -0.177116 | -0.0859741 |
| contrast_1.30 | fpr | 0.88764 | 0.820225 | 0.94382 |
| contrast_1.30 | balanced_accuracy | -0.439979 | -0.47063 | -0.404991 |


The prespecified new-control contrasts against each historical target are:

| condition_id | baseline | metric | observed_delta | ci95_low | ci95_high |
|---|---|---|---|---|---|
| ctrl_b140_smooth | brightness_1.40 | auroc | 0.415658 | 0.359977 | 0.469783 |
| ctrl_b140_smooth | brightness_1.40 | fpr | -0.0224719 | -0.0561798 | 0 |
| ctrl_b140_smooth | brightness_1.40 | fnr | 0 | 0 | 0 |
| ctrl_b140_smooth | brightness_1.40 | balanced_accuracy | 0.011236 | 0 | 0.0280899 |
| ctrl_b140_headroom | brightness_1.40 | auroc | 0.550188 | 0.484426 | 0.612427 |
| ctrl_b140_headroom | brightness_1.40 | fpr | 0 | 0 | 0 |
| ctrl_b140_headroom | brightness_1.40 | fnr | 0 | 0 | 0 |
| ctrl_b140_headroom | brightness_1.40 | balanced_accuracy | 0 | 0 | 0 |
| ctrl_b140_mean_smooth | brightness_1.40 | auroc | 0.339755 | 0.287688 | 0.391604 |
| ctrl_b140_mean_smooth | brightness_1.40 | fpr | 0 | 0 | 0 |
| ctrl_b140_mean_smooth | brightness_1.40 | fnr | 0 | 0 | 0 |
| ctrl_b140_mean_smooth | brightness_1.40 | balanced_accuracy | 0 | 0 | 0 |
| ctrl_c130_smooth | contrast_1.30 | auroc | 0.1242 | 0.0838564 | 0.169539 |
| ctrl_c130_smooth | contrast_1.30 | fpr | -0.617978 | -0.719101 | -0.516854 |
| ctrl_c130_smooth | contrast_1.30 | fnr | 0.00384123 | 0 | 0.00896287 |
| ctrl_c130_smooth | contrast_1.30 | balanced_accuracy | 0.307068 | 0.253946 | 0.35699 |
| ctrl_b140_floor | brightness_1.40 | auroc | -0.00012948 | -0.00325138 | 0.00389914 |
| ctrl_b140_floor | brightness_1.40 | fpr | 0 | 0 | 0 |
| ctrl_b140_floor | brightness_1.40 | fnr | 0 | 0 | 0 |
| ctrl_b140_floor | brightness_1.40 | balanced_accuracy | 0 | 0 | 0 |
| ctrl_ref_floor | reference_1.00 | auroc | 0 | 0 | 0 |
| ctrl_ref_floor | reference_1.00 | fpr | 0 | 0 | 0 |
| ctrl_ref_floor | reference_1.00 | fnr | 0 | 0 | 0 |
| ctrl_ref_floor | reference_1.00 | balanced_accuracy | 0 | 0 | 0 |


Class-specific effects and null/corrected transitions are retained. artifacts/associations.csv contains within-condition/class Spearman estimates for A, B, feature L2, clipping, SSIM, relocation, top10 overlap and patch-mean shift against signed score change. artifacts/pathway_summary.csv and pathway_associations.csv additionally connect actual image diagnostics with layer2/layer3 relative Frobenius drift, final descriptor L2, distance redistribution and score changes; score_distributions.csv retains class quantiles and margins. Constant vectors are explicitly unavailable with p=1 rather than fabricated correlations. Holm adjustment spans 21 conditions within each class/predictor/outcome family. These are exploratory association estimates, not causal tests; no bootstrap association interval or mediation identification is claimed. A and B are algebraically coupled to the outcome. Conditioning on newly false-positive subsets is descriptive selection, not an independent mechanistic test.

Both candidate graphs are reconstructed from the 772 reviewed pairs; the strong graph has 63 edges. Existing membership partitions and train-connectivity match exactly on all test IDs. Exclusion removes 15 normal test images under strong candidates or 64 normal and 35 defective under broad candidates. FPR ratio cluster bootstrap uses 87 or 75 heuristic normal-test groups respectively, pairing each group across conditions. These resamples do not validate the groups as physical identities. See artifacts/candidate_sensitivity.csv and cluster_fpr.csv.

Source calibration uncertainty is reused from the independent review: bootstrap 95% tau interval [2.32928,2.48583] from five-decimal normal validation scores under an image-IID assumption. The original tau remains 2.3677060484886168. Endpoint FPR sensitivity is reported for every condition; it is not a new calibration. The validation rejection count was constrained by fitting a percentile, so it is not treated as independent Bernoulli evidence at an external fixed threshold. Test-label threshold sweeps are diagnostic curves only; no optimum is calculated, selected or deployed. Class-conditional distributions use absolute score units; no condition normalization is applied.
