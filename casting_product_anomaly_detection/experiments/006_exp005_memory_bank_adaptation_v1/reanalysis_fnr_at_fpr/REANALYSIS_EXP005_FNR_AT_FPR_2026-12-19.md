# Re-analisis Read-Only EXP005: FNR@FPR<=5% dan FNR@FPR<=10% pada Domain Target

- **Label wajib:** Simulasi Adaptasi Terkontrol — Evaluasi Diagnostik-Eksploratori pada Previously Exposed Test Set (n=870)
- **Sifat:** Rekomputasi skor tersimpan (bukan reproduksi inferensi baru) — read-only re-analysis atas scores/exp005_test_scores.npz. Tidak ada training, inferensi, atau model baru; hanya rekomputasi `float64` dari `scores/exp005_test_scores.npz`.
- **Tanggal:** 2026-12-19 (generated 2026-12-19T04:14:23.812719+00:00)
- **Populasi uji:** $n=870$ (89 normal, 781 defek), *previously exposed test set*.
- **Sumber:** `scores/exp005_test_scores.npz`, `tables/exp005_adaptation_summary.csv`, `tables/exp005_repeated_capture_sensitivity.csv`, `manifests/SHA256_MANIFEST.json` (semua read-only).
- **Catatan kondisi:** daftar permintaan memuat `brightness_0.80`, yang **tidak ada** di EXP005. Seluruh 5 kondisi target EXP005 dilaporkan: `contrast_1.30`, `brightness_0.60`, `brightness_1.10`, `brightness_1.25`, `brightness_1.40`.

## Definisi Titik Operasi
- Skor lebih tinggi = lebih anomali; prediksi anomali bila `skor >= tau` (konvensi sama dengan `exp005_core.py`).
- **Aturan utama (ketat):** $\tau_{\text{target}}$ = skor normal target teramati terendah yang menghasilkan `FPR_target <= batas` pada 89 normal uji domain target (titik empiris ROC; 5% -> 4/89 = 4.49%, 10% -> 8/89 = 8.99%). `FNR_target = FN/781` pada $\tau$ yang sama.
- **Kolom pembanding (`p_linear`):** $\tau$ = `np.percentile(normal_target, 95 atau 90, method='linear')`; ini konvensi yang dipakai tabel Penguji (FPR aktual bisa sedikit di atas 5%/10%).
- `FPR reference_1.00` = proporsi 89 normal pada kondisi `reference_1.00` yang diskor dengan bank yang sama dan melewati $\tau_{\text{target}}$. `BA` = 0.5*(TPR + TNR) dihitung pada domain target dengan $\tau_{\text{target}}$.
- Baseline `M0`/`M1` tidak punya $n$; $\tau$ dipilih dari skor normal mereka sendiri pada tiap kondisi target.

### Tabel 1. Titik operasi per kondisi, n=20 seed=42 (dan baseline M0/M1)

| Strategi | Skema | n | seed | Target | Batas | tau_target | FPR target | FNR target | FPR ref@tau | BA | AUROC |
| :--- | :--- | ---: | ---: | :--- | :---: | ---: | ---: | ---: | ---: | ---: | ---: |
| AD1_append_coreset | Scheme_A_train_subset | 20 | 42 | brightness_0.60 | FPR<=10% | 2.4079 | 8.99% | 2.30% | 3.37% | 94.35% | 0.9922 |
| AD1_append_coreset | Scheme_B_val_disjoint | 20 | 42 | brightness_0.60 | FPR<=10% | 2.4133 | 8.99% | 2.56% | 4.49% | 94.23% | 0.9932 |
| AD1_append_coreset | Scheme_A_train_subset | 20 | 42 | brightness_1.10 | FPR<=10% | 2.6045 | 8.99% | 7.94% | 0.00% | 91.54% | 0.9796 |
| AD1_append_coreset | Scheme_B_val_disjoint | 20 | 42 | brightness_1.10 | FPR<=10% | 2.5319 | 8.99% | 2.94% | 0.00% | 94.03% | 0.9883 |
| AD1_append_coreset | Scheme_A_train_subset | 20 | 42 | brightness_1.25 | FPR<=10% | 2.8641 | 8.99% | 22.92% | 0.00% | 84.05% | 0.9403 |
| AD1_append_coreset | Scheme_B_val_disjoint | 20 | 42 | brightness_1.25 | FPR<=10% | 2.8766 | 8.99% | 22.41% | 0.00% | 84.30% | 0.9259 |
| AD1_append_coreset | Scheme_A_train_subset | 20 | 42 | brightness_1.40 | FPR<=10% | 2.9302 | 8.99% | 26.12% | 0.00% | 82.45% | 0.9250 |
| AD1_append_coreset | Scheme_B_val_disjoint | 20 | 42 | brightness_1.40 | FPR<=10% | 3.0301 | 8.99% | 34.70% | 0.00% | 78.16% | 0.8958 |
| AD1_append_coreset | Scheme_A_train_subset | 20 | 42 | contrast_1.30 | FPR<=10% | 2.7113 | 8.99% | 6.91% | 0.00% | 92.05% | 0.9764 |
| AD1_append_coreset | Scheme_B_val_disjoint | 20 | 42 | contrast_1.30 | FPR<=10% | 2.5927 | 8.99% | 2.05% | 0.00% | 94.48% | 0.9894 |
| AD2_fixed_budget_K5000 | Scheme_A_train_subset | 20 | 42 | brightness_0.60 | FPR<=10% | 2.4503 | 8.99% | 0.90% | 2.25% | 95.06% | 0.9954 |
| AD2_fixed_budget_K5000 | Scheme_A_train_subset | 20 | 42 | brightness_1.10 | FPR<=10% | 2.6138 | 8.99% | 6.40% | 0.00% | 92.30% | 0.9812 |
| AD2_fixed_budget_K5000 | Scheme_A_train_subset | 20 | 42 | brightness_1.25 | FPR<=10% | 2.9064 | 8.99% | 24.20% | 0.00% | 83.41% | 0.9416 |
| AD2_fixed_budget_K5000 | Scheme_A_train_subset | 20 | 42 | brightness_1.40 | FPR<=10% | 2.9819 | 8.99% | 27.40% | 0.00% | 81.81% | 0.9233 |
| AD2_fixed_budget_K5000 | Scheme_A_train_subset | 20 | 42 | contrast_1.30 | FPR<=10% | 2.7242 | 8.99% | 4.87% | 0.00% | 93.07% | 0.9786 |
| AD3_M1_plus_append | Scheme_A_train_subset | 20 | 42 | brightness_1.25 | FPR<=10% | 2.7410 | 8.99% | 19.85% | 0.00% | 85.58% | 0.9542 |
| AD3_M1_plus_append | Scheme_A_train_subset | 20 | 42 | brightness_1.40 | FPR<=10% | 2.9315 | 8.99% | 35.21% | 0.00% | 77.90% | 0.8901 |
| AD3_M1_plus_append | Scheme_A_train_subset | 20 | 42 | contrast_1.30 | FPR<=10% | 2.4954 | 8.99% | 2.69% | 0.00% | 94.16% | 0.9895 |
| M0_baseline_frozen | baseline | 0 | 0 | brightness_0.60 | FPR<=10% | 2.4809 | 8.99% | 0.77% | 2.25% | 95.12% | 0.9962 |
| M0_baseline_frozen | baseline | 0 | 0 | brightness_1.10 | FPR<=10% | 3.1762 | 8.99% | 52.50% | 0.00% | 69.26% | 0.8736 |
| M0_baseline_frozen | baseline | 0 | 0 | brightness_1.25 | FPR<=10% | 4.0584 | 8.99% | 92.57% | 0.00% | 49.22% | 0.4932 |
| M0_baseline_frozen | baseline | 0 | 0 | brightness_1.40 | FPR<=10% | 4.3343 | 8.99% | 97.70% | 0.00% | 46.66% | 0.4254 |
| M0_baseline_frozen | baseline | 0 | 0 | contrast_1.30 | FPR<=10% | 3.0966 | 8.99% | 33.80% | 0.00% | 78.60% | 0.8680 |
| M1_global_zscore_align | baseline | 0 | 0 | brightness_0.60 | FPR<=10% | 2.3781 | 8.99% | 0.64% | 7.87% | 95.19% | 0.9976 |
| M1_global_zscore_align | baseline | 0 | 0 | brightness_1.10 | FPR<=10% | 2.6977 | 8.99% | 12.80% | 0.00% | 89.10% | 0.9445 |
| M1_global_zscore_align | baseline | 0 | 0 | brightness_1.25 | FPR<=10% | 3.4454 | 8.99% | 75.54% | 0.00% | 57.73% | 0.6905 |
| M1_global_zscore_align | baseline | 0 | 0 | brightness_1.40 | FPR<=10% | 3.6674 | 8.99% | 85.92% | 0.00% | 52.55% | 0.5728 |
| M1_global_zscore_align | baseline | 0 | 0 | contrast_1.30 | FPR<=10% | 2.9553 | 8.99% | 23.69% | 0.00% | 83.66% | 0.9292 |
| AD1_append_coreset | Scheme_A_train_subset | 20 | 42 | brightness_0.60 | FPR<=5% | 2.4609 | 4.49% | 4.10% | 1.12% | 95.70% | 0.9922 |
| AD1_append_coreset | Scheme_B_val_disjoint | 20 | 42 | brightness_0.60 | FPR<=5% | 2.4609 | 4.49% | 4.23% | 2.25% | 95.64% | 0.9932 |
| AD1_append_coreset | Scheme_A_train_subset | 20 | 42 | brightness_1.10 | FPR<=5% | 2.6691 | 4.49% | 12.93% | 0.00% | 91.29% | 0.9796 |
| AD1_append_coreset | Scheme_B_val_disjoint | 20 | 42 | brightness_1.10 | FPR<=5% | 2.6691 | 4.49% | 11.01% | 0.00% | 92.25% | 0.9883 |
| AD1_append_coreset | Scheme_A_train_subset | 20 | 42 | brightness_1.25 | FPR<=5% | 2.9319 | 4.49% | 28.43% | 0.00% | 83.54% | 0.9403 |
| AD1_append_coreset | Scheme_B_val_disjoint | 20 | 42 | brightness_1.25 | FPR<=5% | 2.9319 | 4.49% | 27.02% | 0.00% | 84.24% | 0.9259 |
| AD1_append_coreset | Scheme_A_train_subset | 20 | 42 | brightness_1.40 | FPR<=5% | 2.9855 | 4.49% | 32.27% | 0.00% | 81.62% | 0.9250 |
| AD1_append_coreset | Scheme_B_val_disjoint | 20 | 42 | brightness_1.40 | FPR<=5% | 3.1320 | 4.49% | 41.87% | 0.00% | 76.82% | 0.8958 |
| AD1_append_coreset | Scheme_A_train_subset | 20 | 42 | contrast_1.30 | FPR<=5% | 2.8184 | 4.49% | 14.21% | 0.00% | 90.65% | 0.9764 |
| AD1_append_coreset | Scheme_B_val_disjoint | 20 | 42 | contrast_1.30 | FPR<=5% | 2.7040 | 4.49% | 6.40% | 0.00% | 94.55% | 0.9894 |
| AD2_fixed_budget_K5000 | Scheme_A_train_subset | 20 | 42 | brightness_0.60 | FPR<=5% | 2.4947 | 4.49% | 1.41% | 1.12% | 97.05% | 0.9954 |
| AD2_fixed_budget_K5000 | Scheme_A_train_subset | 20 | 42 | brightness_1.10 | FPR<=5% | 2.6927 | 4.49% | 11.65% | 0.00% | 91.93% | 0.9812 |
| AD2_fixed_budget_K5000 | Scheme_A_train_subset | 20 | 42 | brightness_1.25 | FPR<=5% | 2.9592 | 4.49% | 28.17% | 0.00% | 83.67% | 0.9416 |
| AD2_fixed_budget_K5000 | Scheme_A_train_subset | 20 | 42 | brightness_1.40 | FPR<=5% | 3.0188 | 4.49% | 30.73% | 0.00% | 82.39% | 0.9233 |
| AD2_fixed_budget_K5000 | Scheme_A_train_subset | 20 | 42 | contrast_1.30 | FPR<=5% | 2.8184 | 4.49% | 11.40% | 0.00% | 92.05% | 0.9786 |
| AD3_M1_plus_append | Scheme_A_train_subset | 20 | 42 | brightness_1.25 | FPR<=5% | 2.7901 | 4.49% | 24.20% | 0.00% | 85.65% | 0.9542 |
| AD3_M1_plus_append | Scheme_A_train_subset | 20 | 42 | brightness_1.40 | FPR<=5% | 3.0103 | 4.49% | 40.97% | 0.00% | 77.27% | 0.8901 |
| AD3_M1_plus_append | Scheme_A_train_subset | 20 | 42 | contrast_1.30 | FPR<=5% | 2.5332 | 4.49% | 3.46% | 0.00% | 96.02% | 0.9895 |
| M0_baseline_frozen | baseline | 0 | 0 | brightness_0.60 | FPR<=5% | 2.5420 | 4.49% | 2.43% | 0.00% | 96.54% | 0.9962 |
| M0_baseline_frozen | baseline | 0 | 0 | brightness_1.10 | FPR<=5% | 3.8029 | 4.49% | 92.19% | 0.00% | 51.66% | 0.8736 |
| M0_baseline_frozen | baseline | 0 | 0 | brightness_1.25 | FPR<=5% | 4.2873 | 4.49% | 98.08% | 0.00% | 48.71% | 0.4932 |
| M0_baseline_frozen | baseline | 0 | 0 | brightness_1.40 | FPR<=5% | 4.6517 | 4.49% | 99.74% | 0.00% | 47.88% | 0.4254 |
| M0_baseline_frozen | baseline | 0 | 0 | contrast_1.30 | FPR<=5% | 3.6968 | 4.49% | 83.35% | 0.00% | 56.08% | 0.8680 |
| M1_global_zscore_align | baseline | 0 | 0 | brightness_0.60 | FPR<=5% | 2.4327 | 4.49% | 0.90% | 4.49% | 97.30% | 0.9976 |
| M1_global_zscore_align | baseline | 0 | 0 | brightness_1.10 | FPR<=5% | 3.1464 | 4.49% | 49.68% | 0.00% | 72.91% | 0.9445 |
| M1_global_zscore_align | baseline | 0 | 0 | brightness_1.25 | FPR<=5% | 3.7116 | 4.49% | 91.81% | 0.00% | 51.85% | 0.6905 |
| M1_global_zscore_align | baseline | 0 | 0 | brightness_1.40 | FPR<=5% | 3.9822 | 4.49% | 96.16% | 0.00% | 49.67% | 0.5728 |
| M1_global_zscore_align | baseline | 0 | 0 | contrast_1.30 | FPR<=5% | 3.0395 | 4.49% | 34.83% | 0.00% | 80.34% | 0.9292 |

### Tabel 2. Rata-rata antar-kondisi target per n (seed=42; baseline M0/M1)

| Strategi | Skema | n | #kondisi | Batas | FPR target (mean) | FNR target (mean) | FNR target (min-max) | FPR ref@tau (mean) | BA (mean) | AUROC (mean) |
| :--- | :--- | ---: | ---: | :---: | ---: | ---: | :---: | ---: | ---: | ---: |
| AD1_append_coreset | Scheme_A_train_subset | 5 | 5 | FPR<=10% | 8.99% | 21.51% | 0.77%-41.61% | 0.22% | 84.75% | 0.9227 |
| AD1_append_coreset | Scheme_B_val_disjoint | 5 | 5 | FPR<=10% | 8.99% | 22.56% | 0.64%-43.15% | 0.45% | 84.23% | 0.9136 |
| AD1_append_coreset | Scheme_A_train_subset | 10 | 5 | FPR<=10% | 8.99% | 16.39% | 0.90%-30.09% | 0.45% | 87.31% | 0.9483 |
| AD1_append_coreset | Scheme_B_val_disjoint | 10 | 5 | FPR<=10% | 8.99% | 13.88% | 0.38%-33.16% | 1.35% | 88.57% | 0.9574 |
| AD1_append_coreset | Scheme_A_train_subset | 20 | 5 | FPR<=10% | 8.99% | 13.24% | 2.30%-26.12% | 0.67% | 88.89% | 0.9627 |
| AD1_append_coreset | Scheme_B_val_disjoint | 20 | 5 | FPR<=10% | 8.99% | 12.93% | 2.05%-34.70% | 0.90% | 89.04% | 0.9585 |
| AD2_fixed_budget_K5000 | Scheme_A_train_subset | 5 | 5 | FPR<=10% | 8.99% | 22.30% | 0.64%-40.72% | 0.45% | 84.35% | 0.9155 |
| AD2_fixed_budget_K5000 | Scheme_A_train_subset | 10 | 5 | FPR<=10% | 8.99% | 17.39% | 0.64%-31.37% | 0.45% | 86.81% | 0.9473 |
| AD2_fixed_budget_K5000 | Scheme_A_train_subset | 20 | 5 | FPR<=10% | 8.99% | 12.75% | 0.90%-27.40% | 0.45% | 89.13% | 0.9640 |
| AD3_M1_plus_append | Scheme_A_train_subset | 5 | 3 | FPR<=10% | 8.99% | 31.03% | 6.66%-56.21% | 0.00% | 79.99% | 0.8916 |
| AD3_M1_plus_append | Scheme_A_train_subset | 10 | 3 | FPR<=10% | 8.99% | 26.50% | 3.84%-46.73% | 0.37% | 82.25% | 0.9206 |
| AD3_M1_plus_append | Scheme_A_train_subset | 20 | 3 | FPR<=10% | 8.99% | 19.25% | 2.69%-35.21% | 0.00% | 85.88% | 0.9446 |
| M0_baseline_frozen | baseline | 0 | 5 | FPR<=10% | 8.99% | 55.47% | 0.77%-97.70% | 0.45% | 67.77% | 0.7313 |
| M1_global_zscore_align | baseline | 0 | 5 | FPR<=10% | 8.99% | 39.72% | 0.64%-85.92% | 1.57% | 75.65% | 0.8269 |
| AD1_append_coreset | Scheme_A_train_subset | 5 | 5 | FPR<=5% | 4.49% | 25.79% | 3.07%-45.45% | 0.22% | 84.86% | 0.9227 |
| AD1_append_coreset | Scheme_B_val_disjoint | 5 | 5 | FPR<=5% | 4.49% | 46.76% | 1.66%-82.97% | 0.22% | 74.37% | 0.9136 |
| AD1_append_coreset | Scheme_A_train_subset | 10 | 5 | FPR<=5% | 4.49% | 20.92% | 1.79%-37.00% | 0.45% | 87.29% | 0.9483 |
| AD1_append_coreset | Scheme_B_val_disjoint | 10 | 5 | FPR<=5% | 4.49% | 16.72% | 0.77%-41.23% | 0.45% | 89.39% | 0.9574 |
| AD1_append_coreset | Scheme_A_train_subset | 20 | 5 | FPR<=5% | 4.49% | 18.39% | 4.10%-32.27% | 0.22% | 88.56% | 0.9627 |
| AD1_append_coreset | Scheme_B_val_disjoint | 20 | 5 | FPR<=5% | 4.49% | 18.10% | 4.23%-41.87% | 0.45% | 88.70% | 0.9585 |
| AD2_fixed_budget_K5000 | Scheme_A_train_subset | 5 | 5 | FPR<=5% | 4.49% | 37.00% | 1.15%-80.67% | 0.22% | 79.25% | 0.9155 |
| AD2_fixed_budget_K5000 | Scheme_A_train_subset | 10 | 5 | FPR<=5% | 4.49% | 19.92% | 1.15%-35.85% | 0.22% | 87.79% | 0.9473 |
| AD2_fixed_budget_K5000 | Scheme_A_train_subset | 20 | 5 | FPR<=5% | 4.49% | 16.67% | 1.41%-30.73% | 0.22% | 89.42% | 0.9640 |
| AD3_M1_plus_append | Scheme_A_train_subset | 5 | 3 | FPR<=5% | 4.49% | 40.80% | 15.88%-68.76% | 0.00% | 77.35% | 0.8916 |
| AD3_M1_plus_append | Scheme_A_train_subset | 10 | 3 | FPR<=5% | 4.49% | 30.13% | 6.66%-49.30% | 0.00% | 82.69% | 0.9206 |
| AD3_M1_plus_append | Scheme_A_train_subset | 20 | 3 | FPR<=5% | 4.49% | 22.88% | 3.46%-40.97% | 0.00% | 86.31% | 0.9446 |
| M0_baseline_frozen | baseline | 0 | 5 | FPR<=5% | 4.49% | 75.16% | 2.43%-99.74% | 0.00% | 60.17% | 0.7313 |
| M1_global_zscore_align | baseline | 0 | 5 | FPR<=5% | 4.49% | 54.67% | 0.90%-96.16% | 0.90% | 70.42% | 0.8269 |

### Tabel 3. Variabilitas seed AD1 Skema A (rata-rata antar-kondisi, R=3)

| n | Batas | FNR target mean per seed (s42 / s100 / s2026) | Rentang FNR target | FPR target mean per seed | BA mean per seed |
| ---: | :---: | :--- | :---: | :--- | :--- |
| 5 | FPR<=10% | 21.51% / 14.65% / 29.81% | 0.51%-45.97% | 8.99% / 8.99% / 8.99% | 84.75% / 88.18% / 80.60% |
| 5 | FPR<=5% | 25.79% / 18.57% / 45.74% | 1.02%-78.75% | 4.49% / 4.49% / 4.49% | 84.86% / 88.47% / 74.88% |
| 10 | FPR<=10% | 16.39% / 14.52% / 27.30% | 0.90%-40.33% | 8.99% / 8.99% / 8.99% | 87.31% / 88.25% / 81.86% |
| 10 | FPR<=5% | 20.92% / 17.06% / 45.61% | 1.28%-79.00% | 4.49% / 4.49% / 4.49% | 87.29% / 89.23% / 74.95% |
| 20 | FPR<=10% | 13.24% / 11.27% / 13.27% | 1.41%-32.78% | 8.99% / 8.99% / 8.99% | 88.89% / 89.87% / 88.87% |
| 20 | FPR<=5% | 18.39% / 15.11% / 17.95% | 2.43%-42.25% | 4.49% / 4.49% / 4.49% | 88.56% / 90.20% / 88.78% |

### Tabel 4. Skema B (`val_disjoint`) per kondisi, seed=42

| Strategi | Skema | n | seed | Target | Batas | tau_target | FPR target | FNR target | FPR ref@tau | BA | AUROC |
| :--- | :--- | ---: | ---: | :--- | :---: | ---: | ---: | ---: | ---: | ---: | ---: |
| AD1_append_coreset | Scheme_B_val_disjoint | 5 | 42 | brightness_0.60 | FPR<=10% | 2.4374 | 8.99% | 0.64% | 2.25% | 95.19% | 0.9972 |
| AD1_append_coreset | Scheme_B_val_disjoint | 5 | 42 | brightness_1.10 | FPR<=10% | 2.8614 | 8.99% | 26.12% | 0.00% | 82.45% | 0.9145 |
| AD1_append_coreset | Scheme_B_val_disjoint | 5 | 42 | brightness_1.25 | FPR<=10% | 3.0520 | 8.99% | 28.55% | 0.00% | 81.23% | 0.8866 |
| AD1_append_coreset | Scheme_B_val_disjoint | 5 | 42 | brightness_1.40 | FPR<=10% | 3.2422 | 8.99% | 43.15% | 0.00% | 73.93% | 0.8434 |
| AD1_append_coreset | Scheme_B_val_disjoint | 5 | 42 | contrast_1.30 | FPR<=10% | 2.8432 | 8.99% | 14.34% | 0.00% | 88.34% | 0.9265 |
| AD1_append_coreset | Scheme_B_val_disjoint | 10 | 42 | brightness_0.60 | FPR<=10% | 2.3885 | 8.99% | 0.38% | 6.74% | 95.31% | 0.9987 |
| AD1_append_coreset | Scheme_B_val_disjoint | 10 | 42 | brightness_1.10 | FPR<=10% | 2.6107 | 8.99% | 6.27% | 0.00% | 92.37% | 0.9863 |
| AD1_append_coreset | Scheme_B_val_disjoint | 10 | 42 | brightness_1.25 | FPR<=10% | 3.0059 | 8.99% | 25.22% | 0.00% | 82.89% | 0.9174 |
| AD1_append_coreset | Scheme_B_val_disjoint | 10 | 42 | brightness_1.40 | FPR<=10% | 3.1388 | 8.99% | 33.16% | 0.00% | 78.92% | 0.8970 |
| AD1_append_coreset | Scheme_B_val_disjoint | 10 | 42 | contrast_1.30 | FPR<=10% | 2.7102 | 8.99% | 4.35% | 0.00% | 93.33% | 0.9875 |
| AD1_append_coreset | Scheme_B_val_disjoint | 20 | 42 | brightness_0.60 | FPR<=10% | 2.4133 | 8.99% | 2.56% | 4.49% | 94.23% | 0.9932 |
| AD1_append_coreset | Scheme_B_val_disjoint | 20 | 42 | brightness_1.10 | FPR<=10% | 2.5319 | 8.99% | 2.94% | 0.00% | 94.03% | 0.9883 |
| AD1_append_coreset | Scheme_B_val_disjoint | 20 | 42 | brightness_1.25 | FPR<=10% | 2.8766 | 8.99% | 22.41% | 0.00% | 84.30% | 0.9259 |
| AD1_append_coreset | Scheme_B_val_disjoint | 20 | 42 | brightness_1.40 | FPR<=10% | 3.0301 | 8.99% | 34.70% | 0.00% | 78.16% | 0.8958 |
| AD1_append_coreset | Scheme_B_val_disjoint | 20 | 42 | contrast_1.30 | FPR<=10% | 2.5927 | 8.99% | 2.05% | 0.00% | 94.48% | 0.9894 |
| AD1_append_coreset | Scheme_B_val_disjoint | 5 | 42 | brightness_0.60 | FPR<=5% | 2.5081 | 4.49% | 1.66% | 1.12% | 96.92% | 0.9972 |
| AD1_append_coreset | Scheme_B_val_disjoint | 5 | 42 | brightness_1.10 | FPR<=5% | 3.5447 | 4.49% | 82.97% | 0.00% | 56.27% | 0.9145 |
| AD1_append_coreset | Scheme_B_val_disjoint | 5 | 42 | brightness_1.25 | FPR<=5% | 3.0915 | 4.49% | 32.65% | 0.00% | 81.43% | 0.8866 |
| AD1_append_coreset | Scheme_B_val_disjoint | 5 | 42 | brightness_1.40 | FPR<=5% | 3.2791 | 4.49% | 46.35% | 0.00% | 74.58% | 0.8434 |
| AD1_append_coreset | Scheme_B_val_disjoint | 5 | 42 | contrast_1.30 | FPR<=5% | 3.5237 | 4.49% | 70.17% | 0.00% | 62.67% | 0.9265 |
| AD1_append_coreset | Scheme_B_val_disjoint | 10 | 42 | brightness_0.60 | FPR<=5% | 2.4371 | 4.49% | 0.77% | 2.25% | 97.37% | 0.9987 |
| AD1_append_coreset | Scheme_B_val_disjoint | 10 | 42 | brightness_1.10 | FPR<=5% | 2.6539 | 4.49% | 8.83% | 0.00% | 93.34% | 0.9863 |
| AD1_append_coreset | Scheme_B_val_disjoint | 10 | 42 | brightness_1.25 | FPR<=5% | 3.0340 | 4.49% | 27.27% | 0.00% | 84.12% | 0.9174 |
| AD1_append_coreset | Scheme_B_val_disjoint | 10 | 42 | brightness_1.40 | FPR<=5% | 3.2186 | 4.49% | 41.23% | 0.00% | 77.14% | 0.8970 |
| AD1_append_coreset | Scheme_B_val_disjoint | 10 | 42 | contrast_1.30 | FPR<=5% | 2.7347 | 4.49% | 5.51% | 0.00% | 95.00% | 0.9875 |
| AD1_append_coreset | Scheme_B_val_disjoint | 20 | 42 | brightness_0.60 | FPR<=5% | 2.4609 | 4.49% | 4.23% | 2.25% | 95.64% | 0.9932 |
| AD1_append_coreset | Scheme_B_val_disjoint | 20 | 42 | brightness_1.10 | FPR<=5% | 2.6691 | 4.49% | 11.01% | 0.00% | 92.25% | 0.9883 |
| AD1_append_coreset | Scheme_B_val_disjoint | 20 | 42 | brightness_1.25 | FPR<=5% | 2.9319 | 4.49% | 27.02% | 0.00% | 84.24% | 0.9259 |
| AD1_append_coreset | Scheme_B_val_disjoint | 20 | 42 | brightness_1.40 | FPR<=5% | 3.1320 | 4.49% | 41.87% | 0.00% | 76.82% | 0.8958 |
| AD1_append_coreset | Scheme_B_val_disjoint | 20 | 42 | contrast_1.30 | FPR<=5% | 2.7040 | 4.49% | 6.40% | 0.00% | 94.55% | 0.9894 |

## Verifikasi Angka Penguji

### 2a. FNR target AD1 Skema A T2 lintas 3 seed
- FNR maksimum seluruh baris AD1 Skema A `T2_tau_recal` target = **0.896%** (7/781) pada `AD1_A_brightness_0.60_n20_s100`.
- Seluruh baris AD1 Skema A T2 target `<= 0.8963%`: **True**.
- `brightness_0.60`, n=20: seed 42: 7 FN / 774 TP = 0.896%; seed 100: 7 FN / 774 TP = 0.896%; seed 2026: 7 FN / 774 TP = 0.896%. **Identik 3 seed: True.**

### 2b. `S3b` (eksklusi luas, sisa 25 normal)

| Bank | Kondisi evaluasi | Mode tau | n normal | FP | FPR | FNR | AUROC |
| :--- | :--- | :--- | ---: | ---: | ---: | ---: | ---: |
| AD3_A_contrast_1.30_n20_s42 | contrast_1.30 | T1_tau_frozen | 25 | 6 | 24.00% | 1.47% | 0.9760 |
| AD3_A_contrast_1.30_n20_s42 | contrast_1.30 | T2_tau_recal | 25 | 9 | 36.00% | 0.67% | 0.9760 |
| AD3_A_contrast_1.30_n20_s42 | reference_1.00 | T1_tau_frozen | 25 | 0 | 0.00% | 2.41% | 0.9974 |
| AD3_A_contrast_1.30_n20_s42 | reference_1.00 | T2_tau_recal | 25 | 0 | 0.00% | 0.94% | 0.9974 |
| M0_baseline_frozen | contrast_1.30 | T1_tau_frozen | 25 | 25 | 100.00% | (lihat CSV) | 0.7922 |
| M0_baseline_frozen | reference_1.00 | T1_tau_frozen | 25 | 4 | 16.00% | (lihat CSV) | 0.9952 |

- Pembanding `S0_full`: AD3 `contrast_1.30` T1_tau_frozen FPR 13.48%, AUROC 0.9895; AD3 `contrast_1.30` T2_tau_recal FPR 22.47%, AUROC 0.9895. M0 `contrast_1.30` S0 FPR 100.00% (AUROC 0.8680); M0 `reference_1.00` S0 FPR 11.24%.
- **Terkonfirmasi:** `S3b` AD3 `contrast_1.30` n=20 T2 FPR = **36.00%** (9/25, naik dari 22.47% `S0_full`; T1 24.00% vs 13.48%); `M0 reference_1.00` FPR = **16.00%** (4/25, naik dari 11.24%); `M0 contrast_1.30` FPR = **100.00%** (25/25) dengan AUROC **0.7922** (turun dari 0.8680).

### 2c. Cek silang tabel Penguji (n=20, seed=42, domain target, T2 = p95 linear)

| Bank | Kondisi | AUROC (rekon / Penguji) | norm_med (rekon / Penguji) | tau_recal (tabel / Penguji) | FNR@FPR5 linear (rekon / Penguji) | FNR@FPR10 linear (rekon / Penguji) | FNR@FPR<=5 empiris (tau, FPR, FNR) | FNR@FPR<=10 empiris (tau, FPR, FNR) |
| :--- | :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| AD1_A_brightness_1.25_n20_s42 | brightness_1.25 | 0.9403 / 0.9403 | 2.5449 / 2.5449 | 2.3496 / 2.3496 | 27.14% / 27.14% | 21.90% / 21.90% | 2.9319, 4.49%, 28.43% | 2.8641, 8.99%, 22.92% |
| AD1_A_brightness_1.40_n20_s42 | brightness_1.40 | 0.9250 / 0.9250 | 2.5622 / 2.5622 | 2.3346 / 2.3346 | 28.55% / 28.55% | 25.35% / 25.35% | 2.9855, 4.49%, 32.27% | 2.9302, 8.99%, 26.12% |
| AD1_A_contrast_1.30_n20_s42 | contrast_1.30 | 0.9764 / 0.9764 | 2.3870 / 2.3870 | 2.3346 / 2.3346 | 11.91% / 11.91% | 6.66% / 6.66% | 2.8184, 4.49%, 14.21% | 2.7113, 8.99%, 6.91% |
| AD2_A_contrast_1.30_n20_s42 | contrast_1.30 | 0.9786 / 0.9786 | 2.4641 / 2.4641 | 2.4429 / 2.4429 | 10.12% / 10.12% | 4.23% / 4.23% | 2.8184, 4.49%, 11.40% | 2.7242, 8.99%, 4.87% |
| AD3_A_brightness_1.25_n20_s42 | brightness_1.25 | 0.9542 / 0.9542 | 2.4052 / 2.4052 | 2.4085 / 2.4085 | 23.82% / 23.82% | 19.08% / 19.08% | 2.7901, 4.49%, 24.20% | 2.7410, 8.99%, 19.85% |
| AD3_A_brightness_1.40_n20_s42 | brightness_1.40 | 0.8901 / 0.8901 | 2.4389 / 2.4389 | 2.4180 / 2.4180 | 38.16% / 38.16% | 34.19% / 34.19% | 3.0103, 4.49%, 40.97% | 2.9315, 8.99%, 35.21% |
| AD3_A_contrast_1.30_n20_s42 | contrast_1.30 | 0.9895 / 0.9895 | 2.2834 / 2.2834 | 2.3863 / 2.3863 | 2.82% / 2.82% | 1.92% / 1.92% | 2.5332, 4.49%, 3.46% | 2.4954, 8.99%, 2.69% |

- **Hasil cek silang:** seluruh angka AUROC, median normal, `tau_recal`, `p95`, dan `FNR@FPR5%/10%` (konvensi `p_linear`) cocok dalam pembulatan 2-4 desimal dengan tabel Penguji.
- Perbedaan kecil aturan empiris ketat (`<=5%/<=10%`, FPR aktual 4.49%/8.99%) vs `p95/p90 linear` (FPR aktual ~5.62%/10.11%) bersifat metodologis, bukan ketidakcocokan data.

## Integritas & Berkas
- `manifests/SHA256_MANIFEST.json`: **288/288** berkas cocok -> **PASS** (0 berkas diubah dari berkas beku EXP005).
- Tidak ada berkas `EXP001`-`EXP005` yang diubah, dipindah, atau ditulis ulang. Output hanya di folder baru `reanalysis_fnr_at_fpr/` dan salinan ringkasan di Shared.
- Berkas keluaran:
  - `reanalysis_fnr_at_fpr/exp005_fnr_at_fpr_operating_points.csv`
  - `reanalysis_fnr_at_fpr/exp005_fnr_at_fpr_summary_by_n_seed.csv`
  - `reanalysis_fnr_at_fpr/exp005_verification_checks.json`
  - `reanalysis_fnr_at_fpr/REANALYSIS_EXP005_FNR_AT_FPR_2026-12-19.md`

