# Statistical analysis

Protocol: seed 20261207, 2,000 stratified paired image resamples; same resampled IDs for reference and condition. Five metrics across 14 shifted conditions give 70 pointwise 95% percentile intervals. The point estimate is the observed difference; saved historical bootstrap means are not substituted.

Exact paired McNemar tests compare newly wrong versus corrected labels within each class. Holm adjustment is across 14 conditions per class. Score effect sizes are signed-rank biserial effects and median paired changes; these are not causal effects.

Candidate-dependence sensitivity excludes 15 existing strong train-connected test candidates without changing the source split. A separate ratio cluster bootstrap of normal FPR changes uses 87 existing strong candidate components among 89 normal images. These components are not physical IDs and do not fully resolve dependence.

| Condition | Metric | Observed delta | Pointwise95% interval |
|---|---|---:|---:|
| brightness_0.60 | auroc | -0.001108 | [-0.003366, +0.000978] |
| brightness_0.60 | fpr | +0.325843 | [+0.224719, +0.426966] |
| brightness_1.40 | auroc | -0.571983 | [-0.637288, -0.505496] |
| brightness_1.40 | fpr | +0.887640 | [+0.820225, +0.955056] |
| contrast_1.30 | auroc | -0.129350 | [-0.177286, -0.088043] |
| contrast_1.30 | fpr | +0.887640 | [+0.820225, +0.955056] |

Intervals use proportions; multiply a rate difference by 100 for percentage points. They are conditional on this bank, split, score precision and sampling assumptions, not simultaneous bands, physical-environment uncertainty or proof of domain shift. Class imbalance affects precision/AP interpretation; source test prevalence is not a factory prevalence estimate.

All tabular analyses retain sample IDs and class denominators. Within-condition/class drift-score Spearman associations have a separate Holm family of 28 exploratory associations. No p-values are formed by treating 13,050 repeated measurements as independent.

Files: artifacts/PAIRED_BOOTSTRAP.csv; PAIRED_TESTS.csv; CLUSTER_BOOTSTRAP_FPR.csv; CANDIDATE_EXCLUSION_SENSITIVITY.csv; DRIFT_SCORE_ASSOCIATIONS.csv. Source confidence intervals remain untouched. Numerical fixtures compare the batched bootstrap AUROC/AP implementation to sklearn, including tied scores and repeated sampled IDs.
