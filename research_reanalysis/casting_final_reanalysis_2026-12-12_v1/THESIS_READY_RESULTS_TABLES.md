# Tabel hasil untuk draf tesis

12 Desember 2026, Asia/Taipei. Retrospective exploratory reanalysis; no new inference.

| condition_id | n_normal | n_defective | auroc | fp | tn | tp | fn | fpr | fnr | balanced_accuracy |
|---|---|---|---|---|---|---|---|---|---|---|
| reference_1.00 | 89 | 781 | 0.997338 | 10 | 79 | 775 | 6 | 0.11236 | 0.00768246 | 0.939979 |
| brightness_0.60 | 89 | 781 | 0.996231 | 39 | 50 | 779 | 2 | 0.438202 | 0.00256082 | 0.779618 |
| brightness_1.40 | 89 | 781 | 0.425355 | 89 | 0 | 781 | 0 | 1 | 0 | 0.5 |
| contrast_1.30 | 89 | 781 | 0.867988 | 89 | 0 | 781 | 0 | 1 | 0 | 0.5 |

Delta primary dan CI (proporsi, bukan persen):

| metric | observed | ci_low | ci_high |
|---|---|---|---|
| auroc | -0.00110777 | -0.00345279 | 0.000920744 |
| fpr | 0.325843 | 0.224719 | 0.426966 |
| fnr | -0.00512164 | -0.0102433 | -0.00128041 |
| sensitivity | 0.00512164 | 0.00128041 | 0.0102433 |
| specificity | -0.325843 | -0.426966 | -0.224719 |
| balanced_accuracy | -0.160361 | -0.210922 | -0.111719 |

Dependence sensitivity (delta rate dalam proporsi):

| scenario | n_normal | n_defective | candidate_groups | delta_fpr | fpr_ci_low | fpr_ci_high | delta_auroc | auroc_ci_low | auroc_ci_high | invalid_draws |
|---|---|---|---|---|---|---|---|---|---|---|
| S0_full_image | 89 | 781 | 870 | 0.325843 | 0.224719 | 0.426966 | -0.00110777 | -0.00345279 | 0.000920744 | 0 |
| S1_strong_group | 89 | 781 | 861 | 0.325843 | 0.227848 | 0.428571 | -0.00110777 | -0.00345444 | 0.000899943 | 0 |
| S2_broad_group | 89 | 781 | 688 | 0.325843 | 0.220779 | 0.43299 | -0.00110777 | -0.00352326 | 0.000994079 | 0 |
| S3a_strong_exclusion_image | 74 | 781 | 847 | 0.297297 | 0.202703 | 0.405405 | -0.00091705 | -0.00346057 | 0.00136692 | 0 |
| S3b_broad_exclusion_image | 25 | 746 | 630 | 0.32 | 0.16 | 0.52 | 0.00155496 | -0.00128686 | 0.00536193 | 0 |
| S4a_strong_exclusion_group | 74 | 781 | 847 | 0.297297 | 0.196721 | 0.407895 | -0.00091705 | -0.003502 | 0.00127723 | 0 |
| S4b_broad_exclusion_group | 25 | 746 | 630 | 0.32 | 0.148148 | 0.5 | 0.00155496 | -0.00126711 | 0.00568654 | 0 |

Tabel lengkap: observed_metrics.csv, threshold_sensitivity.csv, paired_uncertainty.csv, scenario_all_conditions.csv. Semua denominators dan precision mengikuti source. Tambahkan pernyataan retrospective exploratory di setiap penggunaan, jangan tulis sebagai validasi produksi.
