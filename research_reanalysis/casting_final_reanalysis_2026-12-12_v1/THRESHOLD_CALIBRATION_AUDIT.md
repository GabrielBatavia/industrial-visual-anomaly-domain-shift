# Kalibrasi threshold dan batas sampel

12 Desember 2026, Asia/Taipei. Retrospective exploratory reanalysis; no new inference.

Sumber utama: [casting_product_anomaly_detection/experiments/001_patchcore_baseline/validation_scores.csv](/F:/SkripsiIndo/casting_product_anomaly_detection/experiments/001_patchcore_baseline/validation_scores.csv), [casting_product_anomaly_detection/experiments/004_illumination_shift_stress_test/per_image_predictions.csv](/F:/SkripsiIndo/casting_product_anomaly_detection/experiments/004_illumination_shift_stress_test/per_image_predictions.csv), [Lab/research_continuation/phase1_2026-12-07_v1/artifacts/measured_arrays.npz](/F:/SkripsiIndo/Lab/research_continuation/phase1_2026-12-07_v1/artifacts/measured_arrays.npz), [Lab/research_continuation/phase2_2026-12-07_v1/artifacts/controls](/F:/SkripsiIndo/Lab/research_continuation/phase2_2026-12-07_v1/artifacts/controls). Identitas/hashes: SOURCE_EVIDENCE_MANIFEST.json. Semua rate differences menggunakan shifted minus reference; pp=100×selisih proporsi.

Threshold asli dipertahankan **2.367706048488617**, aturan score>=tau. Source run_baseline_experiment.py memakai float32 model output→Python float→NumPy float64 array dan np.percentile(...,95), default linear, sebelum export round(score,5). Untuk80 observasi, indeks zero-based75,05 adalah0,95X76+0,05X77. Validation hanya normal, IDs cocok dengan split.

CSV memberi **2.367703000**, selisih **-3.04848862e-06** dari tau. Selisih masuk envelope pembulatan [2.3676980000000003, 2.367708]. Exact original80 full-precision scores belum ditemukan: rekonstruksi exact BLOCKED, bootstrap dan sensitivitas dari rounded CSV COMPLETE dengan asumsi terdokumentasi.

Ada80 skor unik,4 skor>=tau; resolusi empiris1/80=1,25pp. Rentang skor[2.12196,2.56269], X76/X77=[2.36756, 2.37042]; spacing=0.00286. Ini tidak menjamin5% FPR test. n kecil membatasi tail dan komponen IID belum diketahui.

Bootstrap20.000, seed2026121201 memberi percentile95% CI **[2.32928, 2.48583]**. Seed independen2026121202 memberi[2.32928, 2.48583]; endpoint differences[0.0, 0.0]. Empat block endpoints[[2.3293635, 2.48583], [2.32928, 2.48583], [2.32928, 2.48583], [2.32928, 2.48583]]. Kesamaan endpoint tidak menghilangkan sampling/dependence uncertainty; bootstrap empiris bersifat diskrit.

Order-statistic interval memakai X72 dan X80 = [2.33095, 2.56269], cakupan binomial aktual0.965082 di bawah asumsi continuous IID. Ini estimasi uncertainty population95th quantile, bukan jaminan FPR produksi. Calibration uncertainty berbeda dari test-bootstrap conditional on tau. Lihat artifacts/calibration.json dan validation_upper_tail.csv.

![Validation](figures/01_validation_distribution.png)
![Upper tail](figures/02_validation_upper_tail.png)
![Bootstrap](figures/03_calibration_bootstrap.png)

Metode: [NumPy percentile](https://numpy.org/doc/stable/reference/generated/numpy.percentile.html), [SciPy bootstrap](https://docs.scipy.org/doc/scipy/reference/generated/scipy.stats.bootstrap.html). Versi runtime lokal ada pada environment.json; dokumen web bukan klaim versi yang diinstal.
