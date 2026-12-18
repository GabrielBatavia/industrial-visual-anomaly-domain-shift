# Research findings

7 December 2026. All findings are exploratory and conditional on the historical image split, frozen model/bank and source-calibrated threshold.

## Verified pre-existing score behavior

- Reference AUROC 0.99733847, FPR 11.2360% (10/89), FNR 0.7682% (6/781).
- brightness_0.60: AUROC 0.99623070, FPR 43.8202%, delta FPR 32.584 percentage points. High ranking does not preserve the source threshold decisions.
- brightness_1.40: AUROC 0.42535499, FPR 100.00%; contrast_1.30: AUROC 0.86798832, FPR 100.00%. Both reject all images; zero FNR alone is not useful robustness.

## Newly measured feature evidence

- All 13,050 image-condition rows have aligned-patch L2/cosine measurements, native layer diagnostics and raw nearest-bank distances. Maximum reproduction error: 5e-07; no prediction mismatches.
- Reference-to-reference aligned-patch L2 displacement is exactly zero. Mean nearest-distance changes satisfy the Euclidean distance-to-set bound within the fixed numerical tolerance.
- The table below reports class medians of the per-image mean 1536-D patch displacement. Layer-relative values are normalized Frobenius shifts; absolute magnitudes across native layers should not be compared as equivalent units.

| Condition | Class | Mean-patch L2 (median) | Cosine distance (median) | Relative layer2 | Relative layer3 |
|---|---|---:|---:|---:|---:|
| brightness_0.60 | defective | 0.94259 | 0.024247 | 0.22928 | 0.28222 |
| brightness_0.60 | normal | 0.97615 | 0.026624 | 0.23815 | 0.29275 |
| brightness_1.40 | defective | 1.36819 | 0.055228 | 0.39055 | 0.41830 |
| brightness_1.40 | normal | 1.82527 | 0.123038 | 0.51750 | 0.56575 |
| contrast_1.30 | defective | 0.88273 | 0.022645 | 0.28926 | 0.30099 |
| contrast_1.30 | normal | 0.90932 | 0.025379 | 0.29134 | 0.30888 |
| gamma_0.70 | defective | 0.51044 | 0.007191 | 0.14480 | 0.16618 |
| gamma_0.70 | normal | 0.51016 | 0.007189 | 0.14341 | 0.16636 |

- Nonzero descriptor movement can coexist with stable classification; fixed-label stability is not feature invariance. New drift tables establish representation sensitivity, but do not identify structural defects, physical illumination effects or clipping as an isolated cause.
- DRIFT_SCORE_ASSOCIATIONS.csv reports within-class/condition associations; repeated conditions are not pooled as independent observations. Inspect the recorded effect sizes and assumptions rather than treating a small p-value as mechanism evidence.
- 80 automatically selected case panels preserve real identities, transformed pixels, scores, predictions and raw distance maps. Selection follows the fixed protocol and is illustrative rather than a representative prevalence estimate.

## What these results do not establish

- No physical-domain generalization, unique-component independence, pixel localization accuracy, superiority over official PatchCore, or validated mitigation efficacy.
- PCA uses one training-bank basis and image-mean proxies for every condition. Separation/overlap in two dimensions is not the scoring criterion and can hide patch-local movement.
- Severe transforms demonstrably alter/clamp pixels in actual cases. There are no expert defect-visibility annotations or matched controls to quantify loss of physically meaningful defect information.
