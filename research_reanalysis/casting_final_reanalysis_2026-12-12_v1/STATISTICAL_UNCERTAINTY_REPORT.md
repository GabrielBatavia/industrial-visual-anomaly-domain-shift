# Ketidakpastian perbedaan berpasangan

12 Desember 2026, Asia/Taipei. Retrospective exploratory reanalysis; no new inference.

| metric | observed | ci_low | ci_high | B | invalid |
|---|---|---|---|---|---|
| auroc | -0.00110777 | -0.00345279 | 0.000920744 | 10000 | 0 |
| fpr | 0.325843 | 0.224719 | 0.426966 | 10000 | 0 |
| fnr | -0.00512164 | -0.0102433 | -0.00128041 | 10000 | 0 |
| sensitivity | 0.00512164 | 0.00128041 | 0.0102433 | 10000 | 0 |
| specificity | -0.325843 | -0.426966 | -0.224719 | 10000 | 0 |
| balanced_accuracy | -0.160361 | -0.210922 | -0.111719 | 10000 | 0 |

10.000 stratified paired source-image resamples, seed2026121203; fixed class counts89/781. Weights sama untuk seluruh compared conditions dan metrik. CI95% percentile pointwise; tidak simultaneous dan tidak mengukur physical environment uncertainty. Degenerate draws disimpan sebagai invalid; count ada pada tabel. source-image IID adalah asumsi, bukan fakta metadata.

Delta AUROC interval meliputi0; itu bukan bukti equivalence karena tidak ada margin equivalence yang disetujui. FPR effect positif pada image bootstrap, tetapi statistik ini bukan independent confirmation. Primary dipilih oleh brief dari finding terdahulu; tidak disebut prospective primary outcome.

Semua20 comparisons ×6 effect metrics=120 interval dipertahankan. Exact McNemar per kelas adalah supplement,40 tests. p_holm_20 dikoreksi terpisah pada20 tests normal dan20 defective; raw primary p juga ada, tanpa klaim konfirmasi. Untuk defective primary, empat recovered errors dan nol new misses memberi McNemar exact p=0.125. CI bootstrap FNR tidak mencakup nol, tetapi bootstrap hanya mengulang tipe pasangan yang diamati dan tidak menciptakan harm yang belum terlihat. Ketidaksesuaian ini dipertahankan: jangan menyimpulkan sensitivitas meningkat secara meyakinkan berdasarkan CI bootstrap dekat boundary saja.

Empat block CI endpoint untuk setiap interval berada pada paired_uncertainty.csv. Ini menilai Monte Carlo error terbatas, bukan sampling/dependence yang hilang. Dataset prevalence memengaruhi precision/AP/accuracy; AUROC tidak otomatis meningkat karena imbalance.

![Effects](figures/11_secondary_effect_forest.png)
![CI comparison](figures/12_dependence_intervals.png)
