# Sintesis temuan

12 Desember 2026, Asia/Taipei. Retrospective exploratory reanalysis; no new inference.

Sumber utama: [casting_product_anomaly_detection/experiments/001_patchcore_baseline/validation_scores.csv](/F:/SkripsiIndo/casting_product_anomaly_detection/experiments/001_patchcore_baseline/validation_scores.csv), [casting_product_anomaly_detection/experiments/004_illumination_shift_stress_test/per_image_predictions.csv](/F:/SkripsiIndo/casting_product_anomaly_detection/experiments/004_illumination_shift_stress_test/per_image_predictions.csv), [Lab/research_continuation/phase1_2026-12-07_v1/artifacts/measured_arrays.npz](/F:/SkripsiIndo/Lab/research_continuation/phase1_2026-12-07_v1/artifacts/measured_arrays.npz), [Lab/research_continuation/phase2_2026-12-07_v1/artifacts/controls](/F:/SkripsiIndo/Lab/research_continuation/phase2_2026-12-07_v1/artifacts/controls). Identitas/hashes: SOURCE_EVIDENCE_MANIFEST.json. Semua rate differences menggunakan shifted minus reference; pp=100×selisih proporsi.

Temuan utama bertahan: deltaFPR **32.58pp**, CI95% image-level **[22.47,42.70]pp**; deltaAUROC **-0.001108**, CI **[-0.003453,0.000921]**. Ini tidak membuktikan equivalence ranking. Perubahan terbesar dari interpretasi lama adalah besarnya FP inflation harus dinyatakan kondisional terhadap tau: calibration-supported observed range **5.62–46.07pp**.

Observed canonical delta FPR tetap positif pada seluruh skenario dengan range29.73–32.58pp; broad exclusion25 normal perlu kehati-hatian. Sebaliknya, deltaAUROC berubah dari negatif menjadi positif pada broad exclusion dan semua CI primary AUROC mencakup nol. Jadi arah perubahan ranking kecil tidak stabil terhadap asumsi populasi evaluasi, dan equivalence belum dibuktikan. Numerical precision yang diuji tidak mengubah keputusan utama. Interval uncertainty source-image dan candidate-group bersifat conditional heuristic, bukan estimasi tanpa asumsi tentang komponen fisik.

Phase1 full-dimensional L2/cosine/layer-relative drift dan nearest-neighbor changes tetap direct computational observations dalam extraction terdahulu, bukan identifikasi mekanisme fisik. PCA berbasis sama adalah visual supporting view. Phase2 A+B merupakan mathematical property yang terukur; korelasi drift adalah association; clipping/counterfactual tone controls merupakan hypothesis probes. Falsifikasi terbatas: clipping tidak diperlukan untuk seluruh FP inflation. Clipping masih dapat berkontribusi pada severe ranking collapse.

Technical package mendukung penulisan hasil studi deskriptif. Tidak ada evidence untuk production robustness, official method equivalence, intervention superiority atau independent confirmation. Kalibrasi exact dari original unrounded validation BLOCKED, tetapi rounded envelope konsisten dengan tau canonical sehingga tidak memblokir deskripsi terbatas. Tidak ada additional mandatory CNN experiment untuk tujuan ini; jika klaim diperluas, persetujuan protokol/data baru diperlukan.


## Jawaban keputusan penelitian

1. Finding utama tetap stabil dalam arah pada analisis yang ditentukan.
2. Besar FP inflation sensitif terhadap threshold calibration; rentang bukan satu angka universal.
3. Keputusan utama tidak berubah pada precision bounds yang diperiksa; satu tie contrast0.70 memberi AUROC discrepancy kecil.
4. Strong/broad graph dan exclusions mempertahankan arah; broad retention25 normal memperlebar ketidakpastian.
5. Calibration conditional uncertainty, image-paired differences, rounding envelope dan graph-proxy intervals dapat dihitung.
6. Ketergantungan komponen/sesi yang tak tercatat, defect visibility dan transfer fisik tetap tidak teridentifikasi.
7. Revisi klaim zero leakage, equivalence ranking, sensitivity improvement kuat, physical causality dan universal method behavior.
8. Paired digital response dan keterbatasan keputusan fixed-threshold merupakan temuan empiris bermakna dalam scope ini.
9. Kontribusi primer adalah karakterisasi terukur dengan audit sensitivitas, bukan algoritme baru.
10. Tidak ada analisis CNN mandatory tambahan untuk aim deskriptif; keterbatasan exact calibration harus disertakan.
11. Data/inference tambahan perlu hanya untuk klaim diperluas dan izin baru; judul/kontribusi S1 perlu persetujuan pembimbing.
12. Paket teknis siap mendukung draf tesis dengan batas dan verifikasi software/preservasi yang dilaporkan terpisah.
