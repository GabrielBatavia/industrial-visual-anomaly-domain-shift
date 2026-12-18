# Transisi prediksi berpasangan

12 Desember 2026, Asia/Taipei. Retrospective exploratory reanalysis; no new inference.

Sumber utama: [casting_product_anomaly_detection/experiments/001_patchcore_baseline/validation_scores.csv](/F:/SkripsiIndo/casting_product_anomaly_detection/experiments/001_patchcore_baseline/validation_scores.csv), [casting_product_anomaly_detection/experiments/004_illumination_shift_stress_test/per_image_predictions.csv](/F:/SkripsiIndo/casting_product_anomaly_detection/experiments/004_illumination_shift_stress_test/per_image_predictions.csv), [Lab/research_continuation/phase1_2026-12-07_v1/artifacts/measured_arrays.npz](/F:/SkripsiIndo/Lab/research_continuation/phase1_2026-12-07_v1/artifacts/measured_arrays.npz), [Lab/research_continuation/phase2_2026-12-07_v1/artifacts/controls](/F:/SkripsiIndo/Lab/research_continuation/phase2_2026-12-07_v1/artifacts/controls). Identitas/hashes: SOURCE_EVIDENCE_MANIFEST.json. Semua rate differences menggunakan shifted minus reference; pp=100×selisih proporsi.

| condition_id | label | transition | n |
|---|---|---|---|
| brightness_0.60 | 0 | new_false_positive | 29 |
| brightness_0.60 | 0 | stable_correct | 50 |
| brightness_0.60 | 0 | stable_incorrect | 10 |
| brightness_0.60 | 1 | recovered_error | 4 |
| brightness_0.60 | 1 | stable_correct | 775 |
| brightness_0.60 | 1 | stable_incorrect | 2 |

Transisi dihitung dari pasangan image_id aktual, bukan disimpulkan dari confusion aggregate. Untuk normal: stable_correct=TN kedua kondisi, stable_incorrect=FP kedua, new_false_positive dan recovered_error=FP→TN. Untuk defective: stable_correct=TP kedua, stable_incorrect=FN kedua, new_false_negative dan recovered_error=FN→TP. Tabel17400 rows mencakup20 shifted/control conditions×870; ini repeated measurements, bukan17400 komponen independen.

Model/bank/threshold konsisten dengan source hashes/protocol dan stored outcomes; preprocessing selain transform mengikuti float32→clipping/round→PIL256→ImageNet normalization. Historis ini tidak memverifikasi identitas fisik. Existing panels dapat dibuka di Lab Phase2/inspector tanpa output model baru; tidak ada raw images yang didistribusikan dalam paket ini.

![Transitions](figures/10_paired_transition_matrices.png)
