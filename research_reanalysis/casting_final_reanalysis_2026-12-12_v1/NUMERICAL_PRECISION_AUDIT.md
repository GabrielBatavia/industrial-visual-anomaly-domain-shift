# Audit presisi skor

12 Desember 2026, Asia/Taipei. Retrospective exploratory reanalysis; no new inference.

Sumber utama: [casting_product_anomaly_detection/experiments/001_patchcore_baseline/validation_scores.csv](/F:/SkripsiIndo/casting_product_anomaly_detection/experiments/001_patchcore_baseline/validation_scores.csv), [casting_product_anomaly_detection/experiments/004_illumination_shift_stress_test/per_image_predictions.csv](/F:/SkripsiIndo/casting_product_anomaly_detection/experiments/004_illumination_shift_stress_test/per_image_predictions.csv), [Lab/research_continuation/phase1_2026-12-07_v1/artifacts/measured_arrays.npz](/F:/SkripsiIndo/Lab/research_continuation/phase1_2026-12-07_v1/artifacts/measured_arrays.npz), [Lab/research_continuation/phase2_2026-12-07_v1/artifacts/controls](/F:/SkripsiIndo/Lab/research_continuation/phase2_2026-12-07_v1/artifacts/controls). Identitas/hashes: SOURCE_EVIDENCE_MANIFEST.json. Semua rate differences menggunakan shifted minus reference; pp=100×selisih proporsi.

| condition_id | max_abs_error | prediction_mismatches | auc_full | auc_rounded | ambiguous |
|---|---|---|---|---|---|
| reference_1.00 | 4.98978e-07 | 0 | 0.997338 | 0.997338 | 0 |
| brightness_0.60 | 4.99222e-07 | 0 | 0.996231 | 0.996231 | 0 |
| brightness_0.75 | 4.99786e-07 | 0 | 0.997367 | 0.997367 | 0 |
| brightness_0.90 | 4.9971e-07 | 0 | 0.997353 | 0.997353 | 0 |
| brightness_1.10 | 4.99802e-07 | 0 | 0.87357 | 0.87357 | 0 |
| brightness_1.25 | 4.99878e-07 | 0 | 0.493202 | 0.493202 | 0 |
| brightness_1.40 | 4.98993e-07 | 0 | 0.425355 | 0.425355 | 0 |
| contrast_0.70 | 4.99481e-07 | 0 | 0.998317 | 0.99831 | 0 |
| contrast_0.85 | 4.99969e-07 | 0 | 0.998417 | 0.998417 | 0 |
| contrast_1.15 | 4.99573e-07 | 0 | 0.950985 | 0.950985 | 0 |
| contrast_1.30 | 4.98642e-07 | 0 | 0.867988 | 0.867988 | 0 |
| gamma_0.70 | 4.99832e-07 | 0 | 0.995511 | 0.995511 | 0 |
| gamma_0.85 | 4.99298e-07 | 0 | 0.997051 | 0.997051 | 0 |
| gamma_1.15 | 4.99817e-07 | 0 | 0.99741 | 0.99741 | 0 |
| gamma_1.40 | 4.98428e-07 | 0 | 0.996691 | 0.996691 | 0 |
| baseline_vs_phase1_reference | 4.99664e-06 | 0 | 0.997338 | 0.997338 | 0 |

Pada contrast0.70, pembulatan menambah satu tied normal–defect pair dan mengubah AUROC sebesar−0.0000071933. Temuan reference versus brightness0.60 tidak berubah. Klaim yang tepat adalah keputusan utama tidak sensitif terhadap presisi yang diuji, bukan semua ranking di seluruh kondisi persis identik.

Skor float32 adalah maksimum stored32×32 patch grid; review tidak menghitung CNN lagi. EXP003 membulatkan6 desimal, EXP001 membulatkan5. Semua15 kondisi historical dibandingkan perID. Interval rounding setengah unit adalah±5e-7 dan±5e-6; bukan noise acak. Definitively normal bila upper<tau, anomalous bila lower>=tau; sisanya ambiguous. Equality >= diuji secara eksplisit.

cross_class_ranking_changes/ties/AUROC discrepancy dan threshold5 rounding audit tercantum lengkap di precision_comparison.csv; per-image margins/errors tersedia. Baseline vs Phase1 dapat mencakup perbedaan batch/chunk selain round5, sehingga tidak seluruh selisih ditafsir sebagai pembulatan. Full80 validation outputs BLOCKED; score envelope quantile dipakai alih-alih substitute inference. Presisi stored scores tidak mengubah klaim utama pada tau asli, tetapi itu tidak menjamin identik lintas perangkat atau batch.

![Errors](figures/08_precision_discrepancy.png)
![Ambiguity](figures/09_precision_ambiguity.png)
