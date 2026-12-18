# Laporan EXP004 - Mitigasi Fotometrik, Kalibrasi Ambang, dan Ablation PatchCore

- **ID eksperimen:** `EXP004_MITIGATION_CALIBRATION_ABLATION_2026-12-18_v1`
- **Tanggal eksekusi:** 18 Desember 2026 (waktu lokal +08:00)
- **Protokol terkunci:** `protocol/EXP004_PROTOCOL_v1.md` dan `configs/config_exp004.yaml` (keduanya dikunci sebelum evaluasi test set; hash dicatat di `manifests/environment_manifest.json` dan `logs/smoke_test_exp004.json`)
- **Status bukti:** seluruh angka pada 870 citra `test.csv` di laporan ini adalah **"Evaluasi Diagnostik-Eksploratori pada Previously Exposed Test Set"**. Ini bukan validasi konfirmatori pada data yang belum tersentuh, bukan jaminan performa produksi, dan bukan akurasi deteksi multi-objek YOLO.
- **Status eksekusi:** selesai (Blok 1, 2, 3, analisis statistik, audit imutabilitas, manifest SHA-256).
- **Catatan angka:** pemisah desimal memakai titik mengikuti berkas CSV sumber; persentase ditulis dengan tanda `%`. Nilai penuh tersedia di tabel CSV/NPZ.

---

## 1. Ringkasan Eksekutif

1. **Blok 1 (mitigasi, 15 kondisi).** Dari tiga mitigasi yang diuji dengan bank memori dan `tau` validasi baru masing-masing, **M1 (global z-score alignment)** memberi perbaikan terbesar dan paling konsisten pada FPR normal: FPR rata-rata lintas 15 kondisi turun dari **38.13% (M0)** menjadi **24.42% (M1)**, AUROC rata-rata naik dari **0.9055** ke **0.9390**, dan Balanced Accuracy rata-rata naik dari **0.8071** ke **0.8731**. Pada `reference_1.00`, FPR turun dari **11.24%** (CI 95% 5.62-18.01%) menjadi **2.25%** (CI 95% 0.00-5.62%) dengan FNR naik tipis dari **0.77%** ke **1.15%** (selisih FPR -8.99 pp, CI 95% -16.85 s.d. -2.25 pp). M1 juga menurunkan FPR pada seluruh 15 kondisi (14 kondisi lebih sedikit error normal, 1 kondisi sama), tetapi **tidak mampu** menahan kondisi jenuh-terang/berkontras tinggi: `brightness_1.25` FPR 97.75% (AUROC 0.6905), `brightness_1.40` FPR 100% (AUROC 0.5728), `contrast_1.30` FPR 93.26% (AUROC 0.9292), karena clipping ke `[0,1]` setelah standardisasi.
2. **M2 (foreground-masked alignment)** gagal pada pergeseran gelap: guard anti-degenerate aktif pada **153 dari 870 citra** di `brightness_0.60` (0 di 14 kondisi lain, 0 di validasi), menghasilkan FPR **100%** dan AUROC **0.6139** di kondisi itu; FPR rata-rata 15 kondisi justru memburuk menjadi **45.69%**. M2 hanya unggul tipis pada AUROC referensi (**0.9982** vs 0.9976 M1) dan FPR referensi 5.62%.
3. **M3 (CLAHE terkontrol)** menurunkan FPR rata-rata menjadi **31.24%**, tetapi menaikkan FNR rata-rata menjadi **1.57%** (tertinggi) dan menurunkan AUROC rata-rata ke **0.8700**; pada `brightness_1.10` dan `contrast_1.15` AUROC lebih buruk dari M0, dan AUROC terendah 0.2786 (`brightness_1.40`).
4. **Pemilihan Mbest (aturan terkunci):** `M1_global_zscore_align` terpilih karena FPR rata-rata 15 kondisi terendah (24.42%; M2 45.69%, M3 31.24%). Karena aturan ini memakai luaran test set yang sudah terekspos, pemilihan dilabeli eksploratori; parameter M1-M3 tidak diubah setelah pemilihan.
5. **Blok 2 (ablation, 9 kondisi terkunci).** Di bawah M0, `layer3` saja (A2) menurunkan FPR rata-rata 9 kondisi dari **46.19%** ke **24.59%** dan menaikkan AUROC rata-rata dari **0.9078** ke **0.9609** (FPR `contrast_1.15` 80.90% -> 7.87%; `contrast_1.30` 100% -> 69.66%; `brightness_1.10` 49.44% -> 23.60%), dengan konsekuensi kenaikan FNR (rata-rata 0.43% -> 1.85%; 3.07% di referensi, McNemar defek p_Holm=0.00304). Di bawah Mbest=M1, `B4 layer3 K5000` memberi FPR rata-rata terendah **24.09%** dan AUROC rata-rata tertinggi **0.9558** (FPR referensi 1.12%, AUROC 0.9981; `brightness_1.10` 14.61%, `contrast_1.15` 7.87%). Pola konsisten: **layer3** lebih tahan terhadap pergeseran kontras/brightness tinggi daripada layer2 atau konkat; **K=10000** menaikkan AUROC bersih dan menurunkan FNR tetapi tidak menurunkan FPR pergeseran secara berarti; **scoring density-reweight `b=9`** dengan `tau` yang dikalibrasi ulang **tidak memberi perbaikan** (FPR rata-rata 47.07% vs 46.19% di bawah M0; 29.21% vs 28.09% di bawah M1; tidak ada kontras McNemar normal yang signifikan setelah Holm).
6. **Blok 3 (latensi & VRAM, benchmark tahap-2 PatchCore RoI terisolasi; BUKAN akurasi multi-objek YOLO).** Untuk M0 K=5000, N=10 citra: mode sequential batch-1 median **396.76 ms** (p95 430.50 ms) vs batched **325.84 ms** (p95 350.78 ms), speedup **1.22x** (30.69 RoI/s). Mitigasi menambah biaya preprocessing: pada N=10 batched K=5000 total median M1 435.00 ms, M3 467.69 ms, M2 516.53 ms (vs M0 325.84 ms). Berlaku 96/96 konfigurasi `ok`. Puncak VRAM run benchmark tervalidasi: **716.74 MiB allocated / 932.0 MiB reserved** (K=10000); puncak tercatat pada smoke test (model + seluruh data uji): **1207.1 MiB allocated / 2026.0 MiB reserved**, jauh di bawah 4096 MiB.
7. **Sensitivitas & audit.** M1 tetap memiliki FPR rata-rata terendah pada semua kebijakan `tau` (p90-p99: 29.66%, 24.42%, 23.90%, 22.02%). Pola peringkat M1 > M3 > M0 > M2 pada FPR stabil pada skenario repeated-capture S0/S3a/S3b. Audit imutabilitas **PASS**: 0 dari 875 berkas input berubah, SHA-256 checkpoint EXP001 dan `data/splits/*.csv` identik, tidak ada baris `git status` baru di luar direktori EXP004.

---

## 2. Protokol, Pipeline, dan Kepatuhan

### 2.1 Ringkasan desain terkunci

- **Data:** `casting_512x512`; split resmi tetap: latih 350 normal, validasi 80 normal, uji 870 (89 normal, 781 defek).
- **Anti-bocor:** seluruh statistik target mitigasi dan seluruh `tau` hanya berasal dari train/validation normal. `tau` = persentil ke-95 (`numpy.percentile`, interpolasi linear) atas 80 skor validasi normal berpresisi `float64`.
- **Pipeline:** citra asli uint8 -> float32/255 -> `apply_illumination_shift` (15 kondisi EXP003) -> mitigasi M_i (float32 [0,1]) -> uint8 -> PIL RGB -> Resize(256,256) bilinear -> ToTensor -> Normalize(ImageNet) -> PatchCore (`wide_resnet50_2`, `layer2+layer3`, K=5000, reduksi dimensi 128, seed 42, coreset minimax greedy + JL, skor 1-NN L2).
- **M0:** checkpoint EXP001 dimuat read-only (SHA-256 `78bd69899967330ea24dce9366a858022adeb7439f51430cf1a0499a3f7f9a8c`); `tau` dihitung ulang sebagai verifikasi.
- **M1:** `y = clip((x - mean(x))/(std(x)+1e-6)*sigma_train + mu_train, 0, 1)`; `mu_train=0.584486945271492`, `sigma_train=0.24465155648333686`.
- **M2:** mask foreground luminansi `>= 116.0/255`; affine statistik foreground diterapkan ke seluruh piksel dengan target `fg_mu_train=0.7079234222003392`, `fg_sigma_train=0.1264724176483495`; guard `area_fg < 5%` atau `> 95%` atau `fg_sd < 0.02` -> fallback ke statistik global citra dengan target foreground yang sama.
- **M3:** CLAHE `clipLimit=2.0, tileGridSize=(8,8)` pada kanal luminansi grayscale uint8, direplikasi ke 3 kanal.
- **Blok 2:** 9 kondisi terkunci (`reference_1.00`, `brightness_0.60`, `brightness_1.10`, `brightness_1.25`, `gamma_0.70`, `gamma_1.40`, `contrast_0.85`, `contrast_1.15`, `contrast_1.30`) setelah keputusan cakupan dari smoke test; 10 varian ablation (A1-A5 di bawah M0; B3, B4, B5, B6, B2 di bawah Mbest). Untuk `layer3` saja, peta 16x16 di-upsample bilinear ke 32x32 sebelum AvgPool 3x3 (1.024 patch, K identik). `b=9` mengikuti Roth et al. (2022) Eq. 7 dengan `tau` dikalibrasi ulang pada validasi.
- **Blok 3:** N in {1,2,5,10}, sequential batch-1 vs batched batch-N, 20 warmup + 50 iterasi terukur, `torch.cuda.synchronize()` tiap iterasi, 10 citra uji nyata tetap (5 normal + 5 defek, `numpy.default_rng(42)`, urutan tetap), mitigasi M0-M3 x K in {1000,5000,10000}. **Benchmark komputasi tahap-2 (PatchCore RoI) terisolasi; BUKAN akurasi deteksi multi-objek YOLO.**
- **Statistik:** FPR, FNR, AUROC, Balanced Accuracy + selisih berpasangan dengan CI 95% bootstrap stratifikasi kelas 2.000 resampel berpasangan (seed 42); McNemar eksak dua sisi dan Wilcoxon signed-rank dua sisi; Holm-Bonferroni per keluarga x jenis uji x kelas; sensitivitas `tau` p90/p95/p97.5/p99 + bootstrap validasi; sensitivitas repeated-capture S0/S3a/S3b.

### 2.2 Pemeriksaan smoke test (sebelum Blok 1)

`logs/smoke_test_exp004.json` berstatus **PASSED** (50.28 s): 15/15 cek lulus, termasuk:
- hash bank memori M0 sama dengan EXP001 (`aeeb755bbfa1df5c5ef187525588a9a41e85eee836735f35e4430a95c881cc31`);
- `tau` M0 hasil hitung ulang = 2.3677060484886168 (selisih 0.0 terhadap nilai beku);
- M0 pada 80 validasi cocok dengan CSV EXP001 (selisih maks 0.0);
- M0 pada `reference_1.00` (870 uji) mereproduksi EXP003: selisih absolut maks `4.99e-7`, **0 flip**; terhadap prediksi EXP001 0.0, 0 flip;
- `FlexPatchCore` untuk konkat layer2+layer3 identik dengan `PatchCore` (selisih 0.0);
- determinisme coreset seed 42 terverifikasi bitwise;
- VRAM smoke peak 1207.1 MiB allocated / 2026.0 MiB reserved (< 4096 MiB);
- estimasi 870 citra referensi 34.09 s; keputusan cakupan Blok 2 (9 kondisi) cocok dengan config.

### 2.3 Audit imutabilitas input

`manifests/INPUT_IMMUTABILITY_AUDIT.json` (juga diringkas di `SHA256_MANIFEST.json`) berstatus **PASS**:
- 875 berkas input di-hash sebelum eksekusi (535.36 MiB); sesudah eksekusi: **0 berubah, 0 hilang**;
- checkpoint EXP001 dan `data/splits/*.csv` tidak berubah;
- `git HEAD` sebelum dan sesudah sama (`89d461b7775c26dd67af872863667bb8f8ea27b4`);
- 1 baris `git status` baru, seluruhnya berada di dalam direktori EXP004 (0 baris baru di luar cakupan izin).

---

## 3. Blok 1 - Mitigasi Fotometrik (15 Kondisi, 4 Varian)

### 3.1 Ringkasan agregat lintas 15 kondisi

| Varian | `tau` p95 (val) | FPR rata-rata | FPR maks | FNR rata-rata | AUROC rata-rata | AUROC min | Balanced Acc. rata-rata |
| :--- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| M0_baseline_frozen | 2.3677060485 | 0.3813 (38.13%) | 1.0000 | 0.0046 (0.46%) | 0.9055 | 0.4254 | 0.8071 |
| M1_global_zscore_align | 2.4465638757 | **0.2442 (24.42%)** | 1.0000 | 0.0096 (0.96%) | **0.9390** | 0.5728 | **0.8731** |
| M2_fg_masked_align | 2.4098824739 | 0.4569 (45.69%) | 1.0000 | 0.0050 (0.50%) | 0.9072 | **0.6022** | 0.7690 |
| M3_clahe_controlled | 2.6065608144 | 0.3124 (31.24%) | 1.0000 | 0.0157 (1.57%) | 0.8700 | 0.2786 | 0.8360 |

### 3.2 FPR per kondisi (15 kondisi; nilai dalam %)

| Kondisi | M0 FPR | M1 FPR | M2 FPR | M3 FPR |
| :--- | ---: | ---: | ---: | ---: |
| reference_1.00 | 11.24 | **2.25** | 5.62 | 7.87 |
| brightness_0.60 | 43.82 | **2.25** | 100.00 | 24.72 |
| brightness_0.75 | 19.10 | **2.25** | 100.00 | 13.48 |
| brightness_0.90 | 8.99 | **2.25** | 38.20 | 6.74 |
| brightness_1.10 | 49.44 | **29.21** | 33.71 | 53.93 |
| brightness_1.25 | 100.00 | 97.75 | 98.88 | 98.88 |
| brightness_1.40 | 100.00 | 100.00 | 100.00 | 100.00 |
| gamma_0.70 | 8.99 | **2.25** | 15.73 | 3.37 |
| gamma_0.85 | 6.74 | **2.25** | 10.11 | 5.62 |
| gamma_1.15 | 11.24 | **4.49** | 15.73 | 6.74 |
| gamma_1.40 | 17.98 | **6.74** | 49.44 | 10.11 |
| contrast_0.70 | 10.11 | **2.25** | 11.24 | 3.37 |
| contrast_0.85 | 3.37 | **2.25** | 12.36 | 3.37 |
| contrast_1.15 | 80.90 | **16.85** | 19.10 | 31.46 |
| contrast_1.30 | 100.00 | **93.26** | 75.28 | 98.88 |

### 3.3 AUROC per kondisi

| Kondisi | M0 AUROC | M1 AUROC | M2 AUROC | M3 AUROC |
| :--- | ---: | ---: | ---: | ---: |
| reference_1.00 | 0.9973 | 0.9976 | **0.9982** | 0.9925 |
| brightness_0.60 | 0.9962 | **0.9976** | 0.6139 | 0.9861 |
| brightness_0.75 | 0.9974 | **0.9976** | 0.8823 | 0.9907 |
| brightness_0.90 | 0.9974 | 0.9976 | 0.9884 | 0.9928 |
| brightness_1.10 | 0.8736 | **0.9445** | 0.9421 | 0.8002 |
| brightness_1.25 | 0.4932 | 0.6905 | **0.7020** | 0.3312 |
| brightness_1.40 | 0.4254 | 0.5728 | **0.6022** | 0.2786 |
| gamma_0.70 | 0.9955 | 0.9953 | **0.9966** | 0.9928 |
| gamma_0.85 | 0.9971 | 0.9970 | 0.9952 | 0.9936 |
| gamma_1.15 | 0.9974 | **0.9975** | 0.9947 | 0.9938 |
| gamma_1.40 | 0.9967 | 0.9958 | 0.9705 | 0.9937 |
| contrast_0.70 | 0.9983 | 0.9976 | 0.9971 | 0.9949 |
| contrast_0.85 | 0.9984 | 0.9976 | 0.9951 | 0.9946 |
| contrast_1.15 | 0.9510 | 0.9777 | **0.9831** | 0.9129 |
| contrast_1.30 | 0.8680 | 0.9292 | **0.9472** | 0.8015 |

### 3.4 Metrik primer pada `reference_1.00` (dengan CI 95% bootstrap)

| Varian | FPR [CI 95%] | FNR [CI 95%] | AUROC [CI 95%] | BA | AP | Precision | Recall | TN/FP/FN/TP |
| :--- | :--- | :--- | :--- | ---: | ---: | ---: | ---: | :--- |
| M0 | 0.1124 [0.0562, 0.1801] | 0.0077 [0.0026, 0.0141] | 0.9973 [0.9949, 0.9991] | 0.9400 | 0.9997 | 0.9873 | 0.9923 | 79/10/6/775 |
| M1 | 0.0225 [0.0000, 0.0562] | 0.0115 [0.0051, 0.0192] | 0.9976 [0.9953, 0.9993] | 0.9830 | 0.9997 | 0.9974 | 0.9885 | 87/2/9/772 |
| M2 | 0.0562 [0.0112, 0.1124] | 0.0077 [0.0026, 0.0154] | 0.9982 [0.9964, 0.9995] | 0.9681 | 0.9998 | 0.9936 | 0.9923 | 84/5/6/775 |
| M3 | 0.0787 [0.0334, 0.1348] | 0.0205 [0.0115, 0.0307] | 0.9925 [0.9872, 0.9964] | 0.9504 | 0.9991 | 0.9909 | 0.9795 | 82/7/16/765 |

Metrik sekunder terpilih (AP, Accuracy, Precision, Recall, Specificity, F1, mean/median skor) tersedia lengkap di `tables/exp004_blok1_mitigation_summary.csv`. Contoh: pada `contrast_1.15`, AP M0 0.9902 vs M1 0.9960, M3 0.9799; pada `brightness_0.60`, AP M2 turun ke 0.9319 dengan specificity 0.0000.

### 3.5 Selisih berpasangan terhadap M0 pada kondisi yang sama (dengan CI 95%)

| Varian | Kondisi | Delta FPR (pp) [CI 95%] | Delta AUROC [CI 95%] | Delta BA |
| :--- | :--- | :--- | :--- | ---: |
| M1 | reference_1.00 | -8.99 [-16.85, -2.25] | +0.0002 [-0.0020, +0.0025] | +0.0430 |
| M1 | brightness_0.60 | -41.57 [-52.81, -30.34] | +0.0013 [-0.0013, +0.0038] | +0.2034 |
| M1 | brightness_0.75 | -16.85 [-25.84, -7.87] | +0.0002 [-0.0020, +0.0022] | +0.0811 |
| M1 | brightness_1.10 | -20.22 [-28.09, -12.36] | +0.0710 [+0.0457, +0.1011] | +0.0992 |
| M1 | brightness_1.25 | -2.25 [-5.62, 0.00] | +0.1973 [+0.1614, +0.2324] | +0.0112 |
| M1 | brightness_1.40 | 0.00 [0.00, 0.00] | +0.1475 [+0.1007, +0.1935] | 0.0000 |
| M1 | gamma_1.40 | -11.24 [-20.22, -3.37] | -0.0009 [-0.0046, +0.0022] | +0.0536 |
| M1 | contrast_1.15 | -64.04 [-74.16, -53.93] | +0.0267 [+0.0131, +0.0458] | +0.3164 |
| M1 | contrast_1.30 | -6.74 [-12.36, -2.25] | +0.0612 [+0.0394, +0.0898] | +0.0337 |
| M2 | reference_1.00 | -5.62 [-11.24, 0.00] | +0.0009 [-0.0007, +0.0028] | +0.0281 |
| M2 | brightness_0.60 | +56.18 [+46.07, +66.29] | -0.3824 [-0.4457, -0.3216] | -0.2796 |
| M2 | brightness_0.75 | +80.90 [+71.91, +88.76] | -0.1151 [-0.1483, -0.0854] | -0.4019 |
| M2 | gamma_1.40 | +31.46 [+20.22, +43.82] | -0.0262 [-0.0406, -0.0139] | -0.1573 |
| M2 | contrast_1.15 | -61.80 [-70.79, -51.69] | +0.0321 [+0.0152, +0.0546] | +0.3064 |
| M2 | contrast_1.30 | -24.72 [-34.83, -15.73] | +0.0793 [+0.0536, +0.1108] | +0.1210 |
| M3 | reference_1.00 | -3.37 [-11.24, +4.49] | -0.0049 [-0.0094, -0.0012] | +0.0105 |
| M3 | brightness_0.60 | -19.10 [-30.34, -7.87] | -0.0101 [-0.0165, -0.0049] | +0.0904 |
| M3 | brightness_1.10 | +4.49 [-1.12, +11.24] | -0.0733 [-0.0951, -0.0523] | -0.0263 |
| M3 | contrast_1.15 | -49.44 [-60.67, -38.20] | -0.0381 [-0.0625, -0.0190] | +0.2440 |
| M3 | contrast_1.30 | -1.12 [-3.37, 0.00] | -0.0665 [-0.0957, -0.0392] | +0.0056 |

Tabel delta lengkap seluruh 60 baris ada di `tables/exp004_blok1_mitigation_summary.csv`. Catatan interpretasi: pada `reference_1.00`, CI bootstrap delta FPR M1 vs M0 tidak memuat nol, tetapi uji McNemar eksak normal (b=2 error baru vs c=10 error hilang) memberi `p_raw=0.0386`, `p_Holm=1.0` dalam keluarga `vs_M0_same_condition` (45 kontras) - keduanya dilaporkan apa adanya; bukti terkuat M1 terletak pada kondisi tergeser (lihat 3.6).

### 3.6 Uji berpasangan dan koreksi Holm

Rekap jumlah kontras signifikan (`p_Holm < 0.05`) dari `tables/exp004_blok1_paired_tests_holm.csv`:

| Keluarga kontras | Uji | Kelas | n | Signifikan Holm | p_Holm < 0.001 |
| :--- | :--- | :--- | ---: | ---: | ---: |
| shift_vs_own_ref (M1-M3) | McNemar eksak | normal | 42 | 20 | 17 |
| shift_vs_own_ref (M1-M3) | McNemar eksak | defek | 42 | 3 | 0 |
| shift_vs_own_ref (M1-M3) | Wilcoxon | normal | 42 | 30 | 27 |
| shift_vs_own_ref (M1-M3) | Wilcoxon | defek | 42 | 35 | 34 |
| vs_M0_same_condition | McNemar eksak | normal | 45 | 12 | 10 |
| vs_M0_same_condition | McNemar eksak | defek | 45 | 6 | 1 |
| vs_M0_same_condition | Wilcoxon | normal | 45 | 40 | 36 |
| vs_M0_same_condition | Wilcoxon | defek | 45 | 45 | 43 |

Detail penting:
- **M1 vs M0 (normal, McNemar eksak):** 14 dari 15 kondisi lebih sedikit error normal; tidak ada kondisi yang lebih banyak error. Signifikan setelah Holm pada `brightness_0.60` (b=1, c=38; p_raw=1.46e-10, p_Holm=5.82e-09), `brightness_0.75` (b=2, c=17; p_Holm=0.0255), `brightness_1.10` (b=0, c=18; p_Holm=0.000275), `contrast_1.15` (b=1, c=58; p_Holm=8.95e-15). Referensi: b=2, c=10, p_raw=0.0386, p_Holm=1.
- **M1 vs M0 (defek):** arah berlawanan tipis - M1 menambah error defek di 11 kondisi (mis. `gamma_0.70` b=9, c=1, p_raw=0.0215; `brightness_0.60` b=7, c=0, p_raw=0.0156), tetapi **tidak ada** yang signifikan setelah Holm (p_Holm terkecil 0.547).
- **M1 shift vs referensi sendiri (normal):** signifikan setelah Holm pada `brightness_1.10` (b=24, c=0; p_Holm=3.34e-06), `brightness_1.25` (85, 0; 2.12e-24), `brightness_1.40` (87, 0; 5.43e-25), `contrast_1.15` (13, 0; 0.0061), `contrast_1.30` (81, 0; 2.9e-23) - yaitu kondisi jenuh-terang/kontras tinggi yang tidak dapat dipulihkan M1.
- **M2 shift vs referensi (normal):** signifikan pada 9 kondisi termasuk `brightness_0.60` (84, 0; 4.14e-24), `brightness_0.75` (84, 0; 4.14e-24), `brightness_0.90` (29, 0; 1.08e-07), `gamma_1.40` (39, 0; 1.09e-10), `contrast_1.30` (62, 0; 1.39e-17).
- **M3 shift vs referensi (normal):** signifikan pada 6 kondisi: `brightness_0.60` (18, 3; p_Holm=0.0358), `brightness_1.10` (41, 0; 2.82e-11), `brightness_1.25` (81, 0; 2.9e-23), `brightness_1.40` (82, 0; 1.49e-23), `contrast_1.15` (21, 0; 2.48e-05), `contrast_1.30` (81, 0; 2.9e-23).
- Uji Wilcoxon pada selisih skor berpasangan signifikan pada mayoritas besar kontras, menunjukkan distribusi skor bergeser sistematis; ini tidak sama dengan perubahan keputusan pada `tau` sehingga McNemar tetap menjadi rujukan utama untuk FPR/FNR.

### 3.7 Kualitas pra-pemrosesan: clipping dan fallback guard

Dari `tables/exp004_quality_stats.csv` (rata-rata atas 15 kondisi, skala test 870 citra):

| Varian | Fraksi piksel clip-low rata-rata | Fraksi clip-high rata-rata | Clip-high maks (1 kondisi) | Total fallback guard test |
| :--- | ---: | ---: | ---: | ---: |
| M0 | 0.0109 | 0.0302 | 0.2545 | 0 |
| M1 | 0.0035 | 0.0028 | 0.0119 | 0 |
| M2 | 0.0836 | 0.0046 | 0.0078 | **153** |
| M3 | 0.0000 | 0.0307 | 0.2613 | 0 |

Catatan: fraksi clipping dihitung pada array float32 pasca-mitigasi sebelum kuantisasi uint8; pada kondisi ekstrem nilai sebelum clip bisa jauh di luar `[0,1]`, sehingga angka rata-rata ini hanya indikator relatif. Fallback M2 seluruhnya terjadi di `brightness_0.60` (153/870 citra = 17.59%; 0 di validasi dan 0 di 14 kondisi uji lain), dengan fraksi clip-low rata-rata 0.3868 pada kondisi tersebut. Ini menjelaskan lonjakan FPR M2 di `brightness_0.60`: ambang Otsu tetap 116/255 menganggap area foreground sangat kecil saat citra digelapkan, guard mengaktifkan statistik global dengan target statistik foreground, dan distribusi fitur hasilnya tidak lagi cocok dengan bank memori M2 (AUROC pun jatuh ke 0.6139, jadi bukan sekadar pergeseran ambang).

---

## 4. Pemilihan Mbest

`logs/blok1_selection.json` mencatat aturan terkunci: di antara M1, M2, M3 pilih FPR rata-rata terendah lintas 15 kondisi pada `tau_p95` masing-masing; tie-break FPR maksimum, AUROC referensi, indeks varian.

| Kandidat | FPR rata-rata 15 kondisi | FPR maks | AUROC `reference_1.00` | FPR `reference_1.00` | `tau` p95 |
| :--- | ---: | ---: | ---: | ---: | ---: |
| **M1_global_zscore_align (terpilih)** | **0.2442** | 1.0000 | 0.9976 | 0.0225 | 2.4466 |
| M2_fg_masked_align | 0.4569 | 1.0000 | 0.9982 | 0.0562 | 2.4099 |
| M3_clahe_controlled | 0.3124 | 1.0000 | 0.9925 | 0.0787 | 2.6066 |

Mbest = `M1_global_zscore_align`. Sesuai protokol, pemilihan ini memakai luaran test set yang sudah terekspos sehingga dilabeli eksploratori; tidak ada penyetelan ulang parameter M1 setelah pemilihan.

---

## 5. Blok 2 - Ablation Layer, Ukuran Coreset, dan Scoring (9 Kondisi)

### 5.1 Ringkasan agregat 9 kondisi (dengan CI 95% pada FPR referensi)

| Peran | Varian | `tau` | FPR rata-rata | FPR maks | FPR `reference_1.00` [CI 95%] | FNR rata-rata | AUROC rata-rata | AUROC min | AUROC ref | BA rata-rata |
| :--- | :--- | ---: | ---: | ---: | :--- | ---: | ---: | ---: | ---: | ---: |
| Baseline A | M0_baseline_frozen | 2.3677 | 0.4619 (46.19%) | 1.0000 | 0.1124 [0.0562, 0.1801] | 0.0043 | 0.9078 | 0.4932 | 0.9973 | 0.7669 |
| Ablation A1 | M0_layer2_K5000 | 1.5188 | 0.4070 | 1.0000 | 0.0337 [0.0000, 0.0787] | 0.0114 | 0.8645 | 0.4053 | 0.9960 | 0.7908 |
| Ablation A2 | M0_layer3_K5000 | 1.9260 | 0.2459 | 0.9551 | 0.0337 [0.0000, 0.0787] | 0.0185 | 0.9609 | 0.7607 | 0.9980 | 0.8678 |
| Ablation A3 | M0_layer23_K1000 | 2.8919 | 0.3308 | 0.9888 | 0.0337 [0.0000, 0.0787] | 0.0652 | 0.8944 | 0.5237 | 0.9765 | 0.8020 |
| Ablation A4 | M0_layer23_K10000 | 2.2776 | 0.3708 | 1.0000 | 0.0674 [0.0225, 0.1236] | 0.0058 | 0.9091 | 0.4875 | 0.9983 | 0.8117 |
| Ablation A5 | M0_b9_K5000 | 2.1390 | 0.4707 | 1.0000 | 0.1236 [0.0562, 0.1910] | 0.0043 | 0.9047 | 0.4772 | 0.9974 | 0.7625 |
| Baseline B | M1_global_zscore_align (Mbest) | 2.4466 | 0.2809 (28.09%) | 0.9775 | 0.0225 [0.0000, 0.0562] | 0.0091 | 0.9473 | 0.6905 | 0.9976 | 0.8550 |
| Ablation B3 | Mbest_layer2_K5000 | 1.5377 | 0.2971 | 0.9775 | 0.0337 [0.0000, 0.0674] | 0.0127 | 0.9452 | 0.7360 | 0.9970 | 0.8451 |
| Ablation B4 | Mbest_layer3_K5000 | 1.8974 | **0.2409** | 0.9775 | 0.0112 [0.0000, 0.0337] | 0.0139 | **0.9558** | 0.7225 | 0.9981 | 0.8726 |
| Ablation B5 | Mbest_layer23_K1000 | 2.8594 | 0.3146 | 0.9775 | 0.0674 [0.0225, 0.1236] | 0.0289 | 0.9194 | 0.5891 | 0.9862 | 0.8283 |
| Ablation B6 | Mbest_layer23_K10000 | 2.2793 | 0.2921 | 0.9663 | 0.0225 [0.0000, 0.0562] | 0.0065 | 0.9537 | 0.7267 | 0.9989 | 0.8507 |
| Ablation B2 | Mbest_b9_K5000 | 2.2099 | 0.2921 | 0.9775 | 0.0337 [0.0000, 0.0787] | 0.0084 | 0.9432 | 0.6652 | 0.9976 | 0.8497 |

Catatan: baseline A (M0) dan baseline B (M1) di sini dihitung pada 9 kondisi yang sama, sehingga angka agregatnya berbeda dari tabel 15 kondisi di Bagian 3.

### 5.2 FPR per kondisi untuk 10 varian ablation (9 kondisi terkunci; %)

| Kondisi | A1 l2 | A2 l3 | A3 K1k | A4 K10k | A5 b9 | B3 l2 | B4 l3 | B5 K1k | B6 K10k | B2 b9 |
| :--- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| reference_1.00 | 3.37 | 3.37 | 3.37 | 6.74 | 12.36 | 3.37 | **1.12** | 6.74 | 2.25 | 3.37 |
| brightness_0.60 | 8.99 | 8.99 | 5.62 | 13.48 | 44.94 | 3.37 | **1.12** | 6.74 | 2.25 | 3.37 |
| brightness_1.10 | 53.93 | 23.60 | 42.70 | 44.94 | 49.44 | 28.09 | 14.61 | 29.21 | 33.71 | 30.34 |
| brightness_1.25 | 98.88 | 95.51 | 97.75 | 98.88 | 100.00 | 97.75 | 97.75 | 97.75 | 96.63 | 97.75 |
| gamma_0.70 | 0.00 | 2.25 | 1.12 | 5.62 | 8.99 | 10.11 | 1.12 | 8.99 | 5.62 | 4.49 |
| gamma_1.40 | 12.36 | 7.87 | 7.87 | 11.24 | 21.35 | 6.74 | 10.11 | 16.85 | 10.11 | 10.11 |
| contrast_0.85 | 0.00 | 2.25 | 0.00 | 3.37 | 6.74 | 3.37 | 1.12 | 6.74 | 2.25 | 3.37 |
| contrast_1.15 | 88.76 | **7.87** | 40.45 | 49.44 | 79.78 | 21.35 | 7.87 | 22.47 | 16.85 | 16.85 |
| contrast_1.30 | 100.00 | 69.66 | 98.88 | 100.00 | 100.00 | 93.26 | 82.02 | 87.64 | 93.26 | 93.26 |

Pembanding pada kondisi yang sama: M0 11.24 / 43.82 / 49.44 / 100.00 / 8.99 / 17.98 / 3.37 / 80.90 / 100.00; M1 2.25 / 2.25 / 29.21 / 97.75 / 2.25 / 6.74 / 2.25 / 16.85 / 93.26.

### 5.3 AUROC per kondisi untuk 10 varian ablation

| Kondisi | A1 l2 | A2 l3 | A3 K1k | A4 K10k | A5 b9 | B3 l2 | B4 l3 | B5 K1k | B6 K10k | B2 b9 |
| :--- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| reference_1.00 | 0.9960 | 0.9980 | 0.9765 | 0.9983 | 0.9974 | 0.9970 | 0.9981 | 0.9862 | **0.9989** | 0.9976 |
| brightness_0.60 | 0.9934 | 0.9947 | 0.9745 | 0.9984 | 0.9964 | 0.9970 | 0.9981 | 0.9862 | **0.9989** | 0.9976 |
| brightness_1.10 | 0.7829 | 0.9552 | 0.8626 | 0.8796 | 0.8705 | 0.9299 | **0.9615** | 0.9104 | 0.9488 | 0.9388 |
| brightness_1.25 | 0.4053 | 0.7607 | 0.5237 | 0.4875 | 0.4772 | 0.7360 | 0.7225 | 0.5891 | **0.7267** | 0.6652 |
| gamma_0.70 | 0.9960 | 0.9968 | 0.9712 | 0.9959 | 0.9947 | 0.9921 | **0.9971** | 0.9770 | 0.9976 | 0.9955 |
| gamma_1.40 | 0.9959 | 0.9965 | 0.9799 | 0.9971 | 0.9967 | 0.9966 | 0.9967 | 0.9874 | **0.9977** | 0.9957 |
| contrast_0.85 | 0.9964 | 0.9979 | 0.9822 | 0.9987 | 0.9983 | 0.9970 | 0.9981 | 0.9862 | **0.9989** | 0.9976 |
| contrast_1.15 | 0.8791 | 0.9880 | 0.9319 | 0.9498 | 0.9459 | 0.9688 | 0.9846 | 0.9502 | **0.9796** | 0.9755 |
| contrast_1.30 | 0.7356 | **0.9599** | 0.8472 | 0.8771 | 0.8649 | 0.8922 | 0.9450 | 0.9018 | 0.9361 | 0.9250 |

Pembanding pada kondisi yang sama: M0 0.9973 / 0.9962 / 0.8736 / 0.4932 / 0.9955 / 0.9967 / 0.9984 / 0.9510 / 0.8680; M1 0.9976 / 0.9976 / 0.9445 / 0.6905 / 0.9953 / 0.9958 / 0.9976 / 0.9777 / 0.9292.

### 5.4 Selisih terhadap baseline sendiri (9 kondisi; CI 95% bootstrap)

| Varian | Delta FPR rata-rata vs baseline | Delta AUROC rata-rata vs baseline | Delta FPR `reference_1.00` [CI 95%] | Delta FPR `contrast_1.15` [CI 95%] | Delta AUROC `brightness_1.25` [CI 95%] |
| :--- | ---: | ---: | :--- | :--- | :--- |
| A1 vs M0 | -5.49 pp | -0.0433 | -7.87 [-14.61, -1.12] | +7.87 [0.00, +16.85] | -0.0879 [-0.1322, -0.0427] |
| A2 vs M0 | -21.60 pp | +0.0531 | -7.87 [-15.73, 0.00] | -73.03 [-82.02, -64.04] | +0.2675 [+0.2308, +0.3058] |
| A3 vs M0 | -13.11 pp | -0.0134 | -7.87 [-14.61, -2.25] | -40.45 [-50.56, -30.34] | +0.0305 [+0.0059, +0.0547] |
| A4 vs M0 | -9.11 pp | +0.0014 | -4.49 [-10.11, 0.00] | -31.46 [-41.57, -20.22] | -0.0057 [-0.0146, +0.0030] |
| A5 vs M0 | +0.87 pp | -0.0031 | +1.12 [-2.25, +5.62] | -1.12 [-6.74, +4.49] | -0.0160 [-0.0235, -0.0083] |
| B3 vs M1 | +1.62 pp | -0.0021 | +1.12 [-3.37, +5.62] | +4.49 [-3.37, +12.36] | +0.0455 [-0.0026, +0.0935] |
| B4 vs M1 | -4.00 pp | +0.0085 | -1.12 [-3.37, 0.00] | -8.99 [-15.73, -2.25] | +0.0320 [+0.0131, +0.0507] |
| B5 vs M1 | +3.37 pp | -0.0279 | +4.49 [-1.12, +11.24] | +5.62 [-1.12, +13.48] | -0.1014 [-0.1268, -0.0767] |
| B6 vs M1 | +1.12 pp | +0.0064 | 0.00 [-4.49, +4.49] | 0.00 [-5.62, +5.62] | +0.0362 [+0.0185, +0.0536] |
| B2 vs M1 | +1.12 pp | -0.0041 | +1.12 [0.00, +3.37] | 0.00 [-3.37, +3.37] | -0.0253 [-0.0366, -0.0147] |

Tabel delta lengkap seluruh 108 baris ada di `tables/exp004_blok2_ablation_summary.csv` kolom `*_ci95_low/high`. Selisih terhadap M0 pada kondisi yang sama untuk varian B juga tersedia di tabel yang sama (`delta_*_vs_M0_same_condition`): B4 vs M0 pada 9 kondisi: delta FPR rata-rata -22.10 pp, delta AUROC rata-rata +0.0480; B6 vs M0: -16.98 pp, +0.0459; B2: -16.98 pp, +0.0354.

### 5.5 Uji berpasangan Blok 2 dan koreksi Holm

Keluarga `ablation_vs_own_baseline` (10 varian x 9 kondisi = 90 kontras per uji x kelas), dari `tables/exp004_blok2_ablation_deltas_holm.csv`:

| Uji | Kelas | n | Signifikan Holm | p_Holm < 0.001 |
| :--- | :--- | ---: | ---: | ---: |
| Wilcoxon signed-rank | normal | 90 | 90 | 90 |
| Wilcoxon signed-rank | defek | 90 | 90 | 90 |
| McNemar eksak | normal | 90 | 10 | 9 |
| McNemar eksak | defek | 90 | 18 | 14 |

McNemar normal yang signifikan setelah Holm (semuanya arah "fewer errors" kecuali disebutkan):
- **A1 vs M0:** `brightness_0.60` (b=2, c=33; p_Holm=3.12e-06).
- **A2 vs M0:** `brightness_0.60` (0, 31; 8.1e-08), `brightness_1.10` (0, 23; 1.98e-05), `contrast_1.15` (0, 65; 4.88e-18), `contrast_1.30` (0, 27; 1.28e-06).
- **A3 vs M0:** `brightness_0.60` (0, 34; 1.04e-08), `contrast_1.15` (1, 37; 2.5e-08).
- **A4 vs M0:** `brightness_0.60` (1, 28; 9.39e-06), `contrast_1.15` (2, 30; 2.02e-05).
- **B4 vs M1:** `brightness_1.10` (0, 13; 0.0198).
- **A5, B2, B3, B5, B6:** tidak ada kontras normal yang signifikan setelah Holm.

McNemar defek yang signifikan setelah Holm (semuanya arah "more errors" - varian ablation lebih banyak melewatkan defek):
- **A1 vs M0:** `contrast_0.85` (b=15, c=0; p_Holm=0.00452).
- **A2 vs M0:** `reference_1.00` (19, 1; 0.00304), `gamma_0.70` (25, 1; 6.68e-05), `contrast_0.85` (19, 1; 0.00304), `contrast_1.15` (14, 0; 0.00891).
- **A3 vs M0:** 7 kondisi: `reference_1.00` (73, 0; 1.86e-20), `brightness_0.60` (61, 0; 7.55e-17), `brightness_1.10` (43, 0; 1.96e-11), `gamma_0.70` (93, 0; 1.82e-26), `gamma_1.40` (42, 0; 3.87e-11), `contrast_0.85` (82, 0; 3.68e-23), `contrast_1.15` (28, 0; 6.26e-07).
- **B5 vs M1:** 6 kondisi: `reference_1.00` (21, 1; 0.000877), `brightness_0.60` (21, 1; 0.000877), `brightness_1.10` (19, 0; 0.000309), `gamma_0.70` (31, 4; 0.000284), `contrast_0.85` (21, 1; 0.000877), `contrast_1.15` (21, 1; 0.000877).
- **B3, B4, B6, A4, A5, B2:** tidak ada kontras defek yang signifikan setelah Holm (mis. B4 vs M1 di `reference_1.00`: M1 9 FN vs B4 14 FN; p_Holm tidak signifikan).

### 5.6 Pembacaan efek faktor (deskriptif, eksploratori)

- **Layer.** `layer3` saja konsisten paling tahan terhadap pergeseran kontras/brightness tinggi, baik di atas M0 (A2: FPR rata-rata 24.59%, AUROC 0.9609 vs M0 46.19%, 0.9078) maupun di atas M1 (B4: FPR 24.09%, AUROC 0.9558 vs M1 28.09%, 0.9473). `layer2` saja memberi AUROC terendah di antara ketiganya pada kondisi tergeser (A1 0.8645; B3 0.9452, dengan FPR `contrast_1.15` 88.76% / 21.35%). Konkat `layer2+layer3` berada di antaranya; keunggulannya adalah AUROC referensi tinggi (0.9983-0.9989 pada K=10000) dan FNR rendah, tetapi FPR pergeseran lebih buruk daripada `layer3`.
- **Ukuran coreset K.** K=1000 (A3/B5) menurunkan FPR di beberapa kondisi (berkat `tau` validasi yang jauh lebih tinggi, 2.89/2.86) tetapi membayar dengan FNR besar (rata-rata 6.52% / 2.89%; 10.12% / 3.71% di referensi) dan penurunan AUROC (0.8944 / 0.9194). K=10000 (A4/B6) menaikkan AUROC referensi ke 0.9983/0.9989 dan menurunkan FNR (rata-rata 0.58%/0.65%), tetapi FPR pergeseran tidak lebih baik dari K=5000 pada baseline yang sama (A4 37.08% vs A2 24.59%; B6 29.21% vs M1 28.09% / B4 24.09%).
- **Scoring `b=9`.** Dengan kalibrasi `tau` ulang pada validasi, density-reweight `b=9` tidak memperbaiki FPR pergeseran maupun AUROC dibanding 1-NN L2 pada bank yang sama: A5 47.07% / AUROC 0.9047 vs M0 46.19% / 0.9078; B2 29.21% / 0.9432 vs M1 28.09% / 0.9473. Perbedaan keputusan normal tidak signifikan setelah Holm di semua 9 kondisi untuk kedua perbandingan. Pada `brightness_0.60`, A5 bahkan menaikkan FPR 43.82% -> 44.94% dan pada `gamma_1.40` 17.98% -> 21.35%.
- **Kombinasi terbaik secara deskriptif:** B4 (`M1 + layer3 + K=5000 + 1-NN`) memiliki FPR rata-rata terendah (24.09%) dan AUROC rata-rata tertinggi (0.9558) di antara 10 varian ablation, dengan FPR referensi 1.12% (CI 0.00-3.37%), FNR referensi 1.79% (14 FN vs 9 FN M1; tidak signifikan setelah Holm), dan FNR rata-rata 1.39%. Karena tidak ada aturan pemilihan "ablation terbaik" yang dikunci dan semua angka berasal dari test set terekspos, klaim ini murni eksploratori dan tidak boleh dibaca sebagai resep final terkonfirmasi.

---

## 6. Blok 3 - Benchmark Latensi & VRAM (Tahap-2 PatchCore RoI Terisolasi)

> **Label wajib:** ini adalah *benchmark komputasi tahap-2 (PatchCore RoI) terisolasi* untuk 10 citra uji nyata (5 normal + 5 defek, `default_rng(42)`, urutan tetap). Ini **BUKAN** akurasi deteksi multi-objek YOLO; detektor YOLO tidak dipasang dan tidak diukur. Beban 10 citra = 10 panggilan/citra PatchCore, bukan adegan 10 objek.

Sumber: `tables/exp004_blok3_latency_vram_benchmark.csv` (96 baris, status `ok` 96/96; run 2 setelah perbaikan artefak VRAM - lihat Bagian 9) dan `tables/exp004_blok3_latency_raw_iterations.csv` (4.800 baris = 96 sel x 50 iterasi terukur; 20 warmup dibuang).

### 6.1 M0, K=5000: sequential batch-1 vs batched per N (ms, median; p95 dalam ms)

| N citra | Sequential batch-1 median (p95) | Batched median (p95) | Per-RoI batched | Throughput batched (RoI/s) | Speedup batched | Peak VRAM alloc/reserved batched (MiB) |
| ---: | :--- | :--- | ---: | ---: | ---: | :--- |
| 1 | 38.64 (53.76) | 39.24 (47.43) | 39.24 | 25.48 | 0.98x | 374.27 / 424.0 |
| 2 | 80.60 (91.60) | 67.34 (75.80) | 33.67 | 29.70 | 1.20x | 417.01 / 474.0 |
| 5 | 196.25 (214.35) | 163.88 (182.07) | 32.78 | 30.51 | 1.20x | 504.39 / 594.0 |
| 10 | 396.76 (430.50) | 325.84 (350.78) | 32.58 | 30.69 | 1.22x | 581.63 / 682.0 |

Dekomposisi M0 K=5000, N=10 batched: total 325.84 ms = preprocessing+mitigasi 151.00 ms + H2D 1.53 ms + backbone 102.61 ms + cdist 67.86 ms + lain-lain 1.15 ms. Pada sequential N=10: total 396.76 ms = preprocessing 149.47 + H2D 3.67 + backbone 169.35 + cdist 65.14 + lain-lain 7.96. Batching menghemat terutama waktu backbone (169.35 -> 102.61 ms) dan H2D; preprocessing tetap dominan (~46% total batched).

### 6.2 Semua mitigasi x K pada N=10 batched (median total ms, p95, throughput, peak VRAM)

| Mitigasi | K | Median total (ms) | p95 (ms) | Throughput (RoI/s) | Preprocessing median (ms) | Backbone median (ms) | cdist median (ms) | Peak alloc / reserved (MiB) |
| :--- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | :--- |
| M0 | 1000 | 268.98 | 293.55 | 37.18 | 153.26 | 94.83 | 16.70 | 476.58 / 672.0 |
| M0 | 5000 | 325.84 | 350.78 | 30.69 | 151.00 | 102.61 | 67.86 | 581.63 / 682.0 |
| M0 | 10000 | 399.10 | 428.57 | 25.06 | 161.96 | 105.93 | 131.34 | 716.74 / 932.0 |
| M1 | 1000 | 375.59 | 405.76 | 26.62 | 254.36 | 100.47 | 17.67 | 476.58 / 672.0 |
| M1 | 5000 | 435.00 | 485.16 | 22.99 | 261.94 | 100.65 | 67.93 | 581.63 / 682.0 |
| M1 | 10000 | 502.07 | 528.75 | 19.92 | 262.58 | 103.27 | 130.36 | 716.74 / 932.0 |
| M2 | 1000 | 451.64 | 495.65 | 22.14 | 333.26 | 100.56 | 17.25 | 476.58 / 672.0 |
| M2 | 5000 | 516.53 | 604.24 | 19.36 | 330.81 | 110.72 | 73.78 | 581.63 / 682.0 |
| M2 | 10000 | 639.46 | 767.42 | 15.64 | 364.98 | 115.83 | 143.55 | 716.74 / 932.0 |
| M3 | 1000 | 423.66 | 496.78 | 23.60 | 295.94 | 105.36 | 18.48 | 476.58 / 672.0 |
| M3 | 5000 | 467.69 | 534.16 | 21.38 | 281.85 | 107.53 | 71.11 | 581.63 / 682.0 |
| M3 | 10000 | 523.73 | 599.57 | 19.09 | 271.58 | 111.10 | 137.11 | 716.74 / 932.0 |

### 6.3 Semua mitigasi x K pada N=1 sequential (median total ms, p95, preprocessing, peak VRAM)

| Mitigasi | K | Median total (ms) | p95 (ms) | Preprocessing median (ms) | Peak alloc / reserved (MiB) |
| :--- | ---: | ---: | ---: | ---: | :--- |
| M0 | 1000 | 32.80 | 41.23 | 14.55 | 322.04 / 340.0 |
| M0 | 5000 | 38.64 | 53.76 | 14.46 | 374.27 / 424.0 |
| M0 | 10000 | 46.61 | 52.45 | 14.26 | 452.20 / 514.0 |
| M1 | 1000 | 41.55 | 55.33 | 23.50 | 322.04 / 360.0 |
| M1 | 5000 | 47.60 | 57.90 | 24.31 | 374.27 / 424.0 |
| M1 | 10000 | 56.12 | 68.32 | 25.39 | 452.20 / 514.0 |
| M2 | 1000 | 52.39 | 63.20 | 32.59 | 322.04 / 360.0 |
| M2 | 5000 | 56.44 | 74.16 | 31.70 | 374.27 / 424.0 |
| M2 | 10000 | 71.66 | 90.11 | 35.68 | 452.20 / 514.0 |
| M3 | 1000 | 48.76 | 59.49 | 25.18 | 322.04 / 360.0 |
| M3 | 5000 | 51.97 | 88.18 | 26.77 | 374.27 / 424.0 |
| M3 | 10000 | 66.07 | 95.48 | 28.24 | 452.20 / 514.0 |

### 6.4 Perbandingan sequential vs batched pada K=5000 (median total ms; speedup = sequential/batched)

| Mitigasi | N=1 seq / batch | N=2 seq / batch | N=5 seq / batch | N=10 seq / batch | Speedup N=10 |
| :--- | :--- | :--- | :--- | :--- | ---: |
| M0 | 38.64 / 39.24 (0.98x) | 80.60 / 67.34 (1.20x) | 196.25 / 163.88 (1.20x) | 396.76 / 325.84 (1.22x) | 1.22x |
| M1 | 47.60 / 50.03 (0.95x) | 98.60 / 89.48 (1.10x) | 255.37 / 213.92 (1.19x) | 507.22 / 435.00 (1.17x) | 1.17x |
| M2 | 56.44 / 58.20 (0.97x) | 115.91 / 109.67 (1.06x) | 298.13 / 261.58 (1.14x) | 617.12 / 516.53 (1.19x) | 1.19x |
| M3 | 51.97 / 54.93 (0.95x) | 110.23 / 101.94 (1.08x) | 283.62 / 244.84 (1.16x) | 598.65 / 467.69 (1.28x) | 1.28x |

### 6.5 Temuan biaya

- **Batching** baru menguntungkan mulai N>=2; pada N=1 batched sedikit lebih lambat (0.95-0.98x). Pada N=10 K=5000 speedup 1.17-1.28x.
- **Biaya mitigasi** terutama di preprocessing CPU (PIL + numpy/OpenCV) dan pada N=1 sequential K=5000 menaikkan total median dari 38.64 ms (M0) menjadi 47.60 ms (M1, +23%), 51.97 ms (M3, +34%), 56.44 ms (M2, +46%). Pada N=10 batched K=5000: M1 435.00 ms (+33.5% vs M0), M3 467.69 ms (+43.5%), M2 516.53 ms (+58.5%). Komponen backbone dan cdist hampir tidak berubah antar mitigasi (K sama).
- **Ukuran bank K** menaikkan cdist: pada N=10 batched M0, cdist 16.70 ms (K=1000) -> 67.86 ms (K=5000) -> 131.34 ms (K=10000); total 268.98 -> 325.84 -> 399.10 ms.
- **VRAM** tumbuh dengan K dan N; puncak global run 2: **716.74 MiB allocated / 932.0 MiB reserved** (semua mitigasi, K=10000). Pola peak allocated per (mitigasi, K) identik antar mitigasi karena beban aktivasi didominasi backbone + K; mitigasi hanya menambah sedikit baseline. Tidak ada OOM. Sebagai pembanding, smoke test mencatat 1207.1 MiB allocated / 2026.0 MiB reserved saat model dan seluruh data uji dimuat sekaligus.

---

## 7. Sensitivitas Kalibrasi `tau` (p90, p95, p97.5, p99)

Sumber: `tables/exp004_tau_calibration_sensitivity.csv` (4 varian x 4 kebijakan x 15 kondisi = 240 baris), plus 2.000 bootstrap validasi (seed 42) untuk CI `tau` dan FPR normal uji pada `tau` hasil bootstrap.

### 7.1 Rata-rata lintas 15 kondisi per kebijakan `tau`

| Varian | Kebijakan | `tau` | FPR rata-rata | FNR rata-rata | BA rata-rata |
| :--- | :--- | ---: | ---: | ---: | ---: |
| M0 | p90 | 2.3310 | 0.4569 | 0.0032 | 0.7699 |
| M0 | p95 | 2.3677 | 0.3813 | 0.0046 | 0.8071 |
| M0 | p97.5 | 2.3911 | 0.3446 | 0.0057 | 0.8249 |
| M0 | p99 | 2.5020 | 0.2464 | 0.0218 | 0.8659 |
| M1 | p90 | 2.3920 | 0.2966 | 0.0056 | 0.8489 |
| M1 | p95 | 2.4466 | **0.2442** | 0.0096 | 0.8731 |
| M1 | p97.5 | 2.4583 | 0.2390 | 0.0105 | 0.8753 |
| M1 | p99 | 2.5260 | **0.2202** | 0.0265 | 0.8767 |
| M2 | p90 | 2.3528 | 0.5296 | 0.0026 | 0.7339 |
| M2 | p95 | 2.4099 | 0.4569 | 0.0050 | 0.7690 |
| M2 | p97.5 | 2.4237 | 0.4434 | 0.0055 | 0.7755 |
| M2 | p99 | 2.4510 | 0.4172 | 0.0073 | 0.7878 |
| M3 | p90 | 2.5607 | 0.3798 | 0.0096 | 0.8053 |
| M3 | p95 | 2.6066 | 0.3124 | 0.0157 | 0.8360 |
| M3 | p97.5 | 2.6837 | 0.2667 | 0.0394 | 0.8470 |
| M3 | p99 | 2.7833 | 0.2360 | 0.1022 | 0.8309 |

M1 tetap memiliki FPR rata-rata terendah pada keempat kebijakan `tau`. Menaikkan `tau` ke p99 menurunkan FPR M3 ke 23.60% dan M0 ke 24.64%, tetapi FNR M3 melonjak ke 10.22% (BA turun dari 0.8360 ke 0.8309) dan FNR M0 naik ke 2.18%; M1 p99 FNR 2.65%. Sensitivitas `tau` tidak mengubah kesimpulan peringkat.

### 7.2 `tau` p95 di `reference_1.00` dengan bootstrap validasi (2.000 resampel, seed 42)

| Varian | `tau` p95 | CI 95% `tau` (bootstrap val) | FPR pada `tau` bootstrap [CI 95%] | Rata-rata FPR 15 kondisi pada `tau` bootstrap | FNR |
| :--- | ---: | :--- | :--- | ---: | ---: |
| M0 | 2.36771 | [2.32936, 2.48583] | 0.1124 [0.0112, 0.1685] | 0.1174 | 0.0077 |
| M1 | 2.44656 | [2.38864, 2.49034] | 0.0225 [0.0112, 0.0674] | 0.0328 | 0.0115 |
| M2 | 2.40988 | [2.35159, 2.43889] | 0.0562 [0.0449, 0.1124] | 0.0703 | 0.0077 |
| M3 | 2.60656 | [2.55926, 2.77243] | 0.0787 [0.0112, 0.1348] | 0.0752 | 0.0205 |

(Catatan: CI FPR di kolom bootstrap berbeda dari CI FPR observasional di Bagian 3.4 karena sampel `tau` ikut bervariasi.) Contoh kondisi tergeser pada p95: `brightness_0.60` FPR pada `tau` bootstrap - M0 0.4382 [0.0787, 0.6067]; M1 0.0225 [0.0112, 0.0674]; M2 1.0000 [1.0000, 1.0000]; M3 0.2472 [0.0449, 0.4494].

---

## 8. Sensitivitas Repeated-Capture (S0 / S3a / S3b)

Sumber: `tables/exp004_repeated_capture_sensitivity.csv` (4 varian x 3 skenario x 15 kondisi = 180 baris), memakai grup strong/broad dari `research_reanalysis/casting_final_reanalysis_2026-12-12_v1/artifacts/group_membership.csv` (15 dan 99 citra uji dieksklusi).

| Skenario | Normal / defek | Varian | FPR rata-rata 15 kondisi | AUROC rata-rata | BA rata-rata | FPR `reference_1.00` [CI 95%] |
| :--- | :--- | :--- | ---: | ---: | ---: | :--- |
| S0_full (870) | 89 / 781 | M0 | 0.3813 | 0.9055 | 0.8071 | 0.1124 [0.0562, 0.1801] |
| | | M1 | **0.2442** | **0.9390** | **0.8731** | 0.0225 [0.0000, 0.0562] |
| | | M2 | 0.4569 | 0.9072 | 0.7690 | 0.0562 [0.0112, 0.1124] |
| | | M3 | 0.3124 | 0.8700 | 0.8360 | 0.0787 [0.0334, 0.1348] |
| S3a_strong_exclusion_image | 74 / 781 | M0 | 0.3856 | 0.9102 | 0.8049 | 0.1351 [0.0676, 0.2162] |
| | | M1 | **0.2369** | **0.9434** | **0.8767** | 0.0135 [0.0000, 0.0405] |
| | | M2 | 0.4486 | 0.9132 | 0.7732 | 0.0676 [0.0135, 0.1351] |
| | | M3 | 0.3099 | 0.8741 | 0.8372 | 0.0811 [0.0270, 0.1486] |
| S3b_broad_exclusion_image | 25 / 746 | M0 | 0.4187 | 0.9003 | 0.7887 | 0.1600 [0.0400, 0.3200] |
| | | M1 | **0.2667** | **0.9355** | **0.8618** | 0.0400 [0.0000, 0.1200] |
| | | M2 | 0.5387 | 0.9043 | 0.7285 | 0.1200 [0.0000, 0.2800] |
| | | M3 | 0.3493 | 0.8602 | 0.8180 | 0.1200 [0.0000, 0.2400] |

Peringkat FPR dan AUROC konsisten di ketiga skenario: M1 > M3 > M0 > M2 untuk FPR; M1 > M2 > M0 > M3 untuk AUROC. Pada `brightness_0.60`: S0 M0 0.4382, M1 0.0225, M2 1.0000, M3 0.2472; S3a M0 0.4324, M1 0.0135, M2 1.0000, M3 0.2297; S3b M0 0.4800, M1 0.0400, M2 1.0000, M3 0.2800. Karena S3b hanya menyisakan 25 normal, CI-nya lebar (mis. M1 referensi 0.0400 [0.0000, 0.1200]) dan angka S3b harus dibaca sebagai indikasi, bukan estimasi presisi.

---

## 9. Anomali Teknis, Perbaikan, dan Keterbatasan

1. **Kegagalan Blok 1 M1 percobaan pertama (bug skrip, bukan bug metode).** Setelah bank M1 selesai dibangun (48.36 s), penyimpanan NPZ gagal dengan `UnboundLocalError: cannot access local variable 'layers'` karena variabel `layers` belum diinisialisasi di `run_variant` sebelum baris penyimpanan. Skrip diperbaiki (inisialisasi `layers = ["layer2","layer3"]` di awal fungsi). M1, M2, M3 dijalankan ulang dari awal; M0 dari percobaan pertama tetap valid (selesai 639.01 s). Tidak ada perubahan protokol, config, atau hyperparameter. Biaya tambahan: 48.36 s bank M1 gagal + bank M1 dihitung ulang (39.44 s dalam rerun). Bank M1 final tersimpan di `checkpoints/blok1_M1_global_zscore_align.pt` (hash bank di `scores/raw/blok1_M1_global_zscore_align.npz`).
2. **Chain runner salah mendeteksi exit code Blok 2.** Runner PowerShell mencetak "skipping blok3 because blok2 failed" karena ekspresi exit code tidak terbaca, padahal Blok 2 selesai normal (penanda `EXP004 BLOK 2 finished in 4968.8s`, 10/10 NPZ, stderr kosong). Blok 3 diluncurkan manual tak lama setelahnya. Tidak ada dampak data.
3. **Artefak VRAM kumulatif pada Blok 3 run 1 (diarsipkan, tidak dilaporkan).** Run 1 (11:56-12:23 lokal, 1609.4 s) menghasilkan latensi yang valid, tetapi pengukuran VRAM-nya terkontaminasi: hook forward pada `FlexPatchCore`/`PatchCore` membentuk reference cycle, sehingga `del model; torch.cuda.empty_cache()` antar konfigurasi tidak melepaskan model sebelumnya; alokasi baseline tumbuh dari ~294 MiB (konfigurasi pertama) sampai ~2657 MiB (konfigurasi terakhir). Skrip diperbaiki dengan `gc.collect()` sebelum reset baseline dan setelah tiap konfigurasi (+ `torch.cuda.ipc_collect()` antar model). Seluruh 96 sel Blok 3 diukur ulang (run 2, 12:24-12:50 lokal, 1524.3 s) dan hanya tabel run 2 yang dilaporkan di `tables/`. File run 1 diarsipkan di `logs/blok3_run1_vram_cumulative_artifact_benchmark.csv` dan `logs/blok3_run1_vram_cumulative_artifact_raw_iterations.csv`, dengan catatan `logs/blok3_vram_rerun_note.md`. Latensi run 1 dan run 2 berbeda sedikit (variasi beban GPU), jadi angka latensi dilaporkan hanya dari run 2.
4. **GPU bersama (shared).** RTX 3050 Laptop 6GB dipakai bersama proses lain selama sebagian eksekusi (snapshot `nvidia_smi` di `manifests/environment_manifest.json`: 1688 MiB terpakai proses lain, driver 581.86). Waktu per kondisi pada run akurasi bervariasi (smoke M0 referensi 34.09 s vs 38-72 s per kondisi pada Blok 1-2), sehingga total waktu Blok 1-2 bukan ukuran compute murni. Blok 3 run 2 dijalankan tanpa beban GPU signifikan dari pihak kita, tetapi tetap GPU laptop bersama dan non-RTOS; angka latensi bersifat indikatif untuk perangkat ini.
5. **Keterbatasan M1 (clipping).** Standardisasi global diikuti `clip(0,1)` memotong piksel terang; pada `brightness_1.25`/`1.40` dan `contrast_1.30` citra sudah jenuh sebelum/sesudah normalisasi sehingga informasi defek hilang (AUROC 0.69/0.57/0.93). M1 memperbaiki FPR tanpa merusak AUROC di kondisi lain, tetapi tidak menyelesaikan saturasi highlight.
6. **Keterbatasan M2 (guard fallback).** Ambang Otsu tetap 116/255 pada gambar yang digelapkan membuat area foreground <5% pada 153 citra `brightness_0.60`; guard fallback ke statistik global dengan target statistik foreground justru mendorong distribusi menjauh dari bank memori (FPR 100%, AUROC 0.6139). M2 juga memburuk pada `brightness_0.75` (FPR 100%, AUROC 0.8823) tanpa fallback - kelemahan desain target statistik foreground pada pergeseran gelap.
7. **Keterbatasan M3 (CLAHE).** CLAHE memperbaiki kontras lokal tetapi mengubah tekstur/bintik permukaan yang menjadi sinyal anomali PatchCore: AUROC turun di mayoritas kondisi tergeser (rata-rata 0.8700, terendah 0.2786) dan FNR naik dua kali lipat lebih (rata-rata 1.57%; 2.05% di referensi; 10.22% pada p99). Pada `brightness_1.10` dan `contrast_1.15`, FPR dan AUROC lebih buruk dari M0.
8. **Keterbatasan Blok 2.** Hanya 9 dari 15 kondisi yang diuji (sesuai keputusan cakupan dari smoke test); 6 kondisi lain (`brightness_0.75`, `brightness_0.90`, `brightness_1.40`, `gamma_0.85`, `gamma_1.15`, `contrast_0.70`) belum diukur untuk ablation. Keputusan 9 kondisi memakai estimasi waktu dari EXP003/smoke, bukan hasil test ablation.
9. **Keterbatasan inferensial.** Seluruh pengujian pada test set yang sudah terekspos di EXP001/EXP003; `Mbest` dipilih dengan outcomes test; tidak ada split validasi baru yang belum tersentuh. Nilai p dan CI adalah diagnostik eksploratori, bukan inferensi konfirmatori. Test set sangat tidak seimbang (89 normal vs 781 defek): satu citra normal = 1.12 pp FPR, sehingga CI FPR lebar dan beberapa perbedaan tidak signifikan setelah Holm meski delta poin besar.
10. **Lingkungan.** `pyarrow` dan `skimage` tidak terpasang; data skor disimpan sebagai CSV + NPZ (`float64`) alih-alih Parquet. `cv2` 5.0.0, `torch` 2.5.1+cu121, Python 3.11.9, RAM 19.78 GB, 8 thread torch (detail lengkap di `manifests/environment_manifest.json`).

---

## 10. Definition of Done - Status

| Kriteria DoD | Status | Bukti |
| :--- | :--- | :--- |
| Audit imutabilitas: hash EXP001 & splits identik; tidak ada perubahan baru file terproteksi | **PASS** | `manifests/INPUT_IMMUTABILITY_AUDIT.json` (`n_changed_after=0`, `exp001_checkpoint_unchanged=True`, `splits_unchanged=True`, `git_status_new_lines_outside_exp004=0`) |
| Smoke test lulus: M0 mereproduksi EXP003 (0 flip, max abs diff <= 1e-4), determinisme coreset, tanpa OOM, estimasi waktu | **PASSED** | `logs/smoke_test_exp004.json` (15/15 cek; max abs diff 4.99e-7; 0 flip; determinisme bitwise; VRAM 1207.1/2026.0 MiB) |
| Seluruh artefak wajib lengkap, non-kosong, tanpa NaN/Inf pada tabel metrik utama, tercatat di manifest SHA-256 | **PASS** | `manifests/SHA256_MANIFEST.json` (lihat ringkasan di bawah) |
| Uji berpasangan memuat p mentah & p_Holm, CI 95% (2.000 bootstrap), sensitivitas `tau` & repeated capture, label eksploratori | **PASS** | `tables/exp004_blok1_paired_tests_holm.csv` (348 baris), `exp004_blok2_ablation_deltas_holm.csv` (360 baris), `exp004_tau_calibration_sensitivity.csv` (240 baris), `exp004_repeated_capture_sensitivity.csv` (180 baris); kolom `evaluation_label` ada di tabel ringkasan |
| Laporan akhir ke Aslab: status, angka kunci tiap blok + CI 95%, waktu total, peak VRAM, lokasi laporan & manifest, anomali | **PASS** | pesan akhir 3 baris ke Aslab; laporan ini; manifest |

### 10.1 Artefak dan lokasi

Direktori akar EXP004: `F:\SkripsiIndo\casting_product_anomaly_detection\experiments\005_exp004_mitigation_calibration_ablation_2026-12-18_v1\`

- **Protokol & config terkunci:** `protocol\EXP004_PROTOCOL_v1.md`, `configs\config_exp004.yaml`
- **Manifest:** `manifests\environment_manifest.json`, `manifests\INPUT_HASHES_BEFORE.json`, `manifests\INPUT_IMMUTABILITY_AUDIT.json`, `manifests\SHA256_MANIFEST.json`
- **Log:** `logs\smoke_test_exp004.json`, `logs\stage_timings.json`, `logs\blok1_selection.json`, `logs\blok1_console.log`, `logs\blok1_rerun_console.log`, `logs\blok2_console.log`, `logs\blok3_console.log`, `logs\blok3_rerun_console.log`, `logs\blok3_vram_rerun_note.md`, `logs\blok3_run1_vram_cumulative_artifact_*.csv` (arsip), `logs\blok3_roi_images.json`, `logs\blok3_*_meta_*.json`, `logs\analysis_full.log`
- **Checkpoint (15 berkas `.pt`):** EXP001 read-only untuk M0; 3 bank Blok 1 (`blok1_M1_global_zscore_align.pt`, `blok1_M2_fg_masked_align.pt`, `blok1_M3_clahe_controlled.pt`); 8 bank Blok 2 (`blok2_A1..A4`, `blok2_B3..B6`; A5/B2 memakai ulang bank M0/M1); 4 bank auxiliary Blok 3 (`latency_M2/M3_K1000/K10000.pt`; M1 K1000/K10000 memakai ulang bank `blok2_B5`/`blok2_B6`) - total 15 berkas di direktori `checkpoints\`.
- **Skor:** `scores\val_scores_float64.npz` (80 skor validasi normal M0 + seluruh varian baru; bukan pemulihan log EXP001 yang hilang), `scores\exp004_test_scores.csv` dan `scores\exp004_test_scores.npz` (870 citra x 15 kondisi x 4 varian mitigasi = 52.200 baris; catatan: varian ablation Blok 2 disimpan terpisah di `scores\raw\blok2_*.npz`, 9 kondisi masing-masing), `scores\raw\blok1_*.npz` (4) dan `scores\raw\blok2_*.npz` (10).
- **Tabel utama (`tables\`):** `exp004_blok1_mitigation_summary.csv`, `exp004_blok1_paired_tests_holm.csv`, `exp004_tau_calibration_sensitivity.csv`, `exp004_repeated_capture_sensitivity.csv`, `exp004_blok2_ablation_summary.csv`, `exp004_blok2_ablation_deltas_holm.csv`, `exp004_blok2_aggregate_by_variant.csv`, `exp004_blok3_latency_vram_benchmark.csv`, `exp004_blok3_latency_raw_iterations.csv`, `exp004_quality_stats.csv`
- **Gambar (`figures\`, PNG 300 DPI + SVG):** `fig1_blok1_fpr_auroc_15conditions`, `fig2_blok2_ablation_tradeoff`, `fig3_blok3_latency_vram_profile`, `fig3b_blok3_vram_profile`, `fig4_tau_calibration_sensitivity`, `fig5_repeated_capture_sensitivity`
- **Skrip (aditif, hanya di `scripts\exp004\`):** `exp004_core.py`, `smoke_test_exp004.py`, `run_exp004_mitigation.py`, `run_exp004_ablation_and_latency.py`, `analyze_exp004_results.py`
- **Laporan ini:** `EXP004_REPORT_ID.md`

### 10.2 Ringkasan manifest SHA-256

`manifests\SHA256_MANIFEST.json` (dibangun ulang setelah laporan ini ditulis) memuat seluruh berkas luaran EXP004 (kecuali manifest itu sendiri dan berkas `*.tmp`) beserta SHA-256 dan ukuran; status artefak wajib, audit NaN/Inf tabel utama, jumlah checkpoint, jumlah varian ablation, status smoke test, dan audit imutabilitas input diringkas di dalamnya. Ringkasan akhir (nilai persis ada di berkas manifest):
- seluruh artefak wajib ada dan non-kosong (`all_required_present=true`), termasuk `EXP004_REPORT_ID.md`;
- audit NaN/Inf tabel metrik utama: `finite_all=true` (Catatan: kolom non-metrik seperti `discriminant_b/c` untuk baris Wilcoxon atau selisih ablation yang tidak terdefinisi untuk baris baseline memang dibiarkan kosong/NaN dan dilaporkan di `nonfinite_by_column`, bukan bagian dari metrik utama);
- 4/4 raw Blok 1, 10/10 raw Blok 2, 15 checkpoint, 96/96 baris benchmark berstatus `ok`;
- `input_immutability_audit.status = PASS`.

---

## 11. Waktu Eksekusi dan Puncak VRAM

- **Wall-clock aktual** dari mulai Blok 1 (18-12-2026 09:14:49 lokal) sampai analisis penuh selesai (12:57:21 lokal): **3 jam 42 menit 32 detik (13.352 s)**, belum termasuk penulisan laporan dan manifest akhir (~1-2 menit).
- **Total waktu tahap komputasi berhasil:** smoke 50.28 s + Blok 1 M0 639.01 s + Blok 1 rerun M1-M3 2.658.41 s + Blok 2 4.968.78 s + Blok 3 run 2 1.524.34 s = **9.840,82 s (2 jam 44 menit 0,8 detik)**. Termasuk percobaan gagal M1 (48.36 s) dan Blok 3 run 1 yang diarsipkan (1.609.44 s) total stage tercatat = **11.498,62 s (3 jam 11 menit 39 detik)**. Analisis statistik penuh memerlukan ~104-110 s per run (tiga run penuh + manifest-only).
- **Rincian stage:** smoke 50.28 s; Blok 1 M0 639.01 s (0 train + 634.73 test + load/val); M1 rerun 743.39 s (39.44 bank + 700.49 test); M2 965.69 s (41.96 bank + 919.50 test); M3 943.57 s (49.42 bank + 889.66 test); Blok 2 4.968.78 s (10 varian, 9 kondisi masing-masing; bank build 20.73-84.19 s per bank); Blok 3 run 2 1.524.34 s (96 sel + 6 bank build latency 21.0-67.3 s).
- **Puncak VRAM tercatat:** smoke test **1207.1 MiB allocated / 2026.0 MiB reserved**; benchmark Blok 3 run 2 **716.74 MiB allocated / 932.0 MiB reserved** (K=10000). Keduanya < 4096 MiB dan jauh di bawah 6144 MiB total GPU. Tidak ada OOM pada seluruh run final.
- **GPU:** NVIDIA GeForce RTX 3050 6GB Laptop GPU (6144 MiB, CUDA 12.1, cuDNN 9.1.0), CPU Intel 12 core, RAM 19.78 GB, PyTorch 2.5.1+cu121, Python 3.11.9.

---

## 12. Implikasi Eksploratori untuk Penelitian Lanjutan (Bukan Klaim Konfirmatori)

1. **M1 (global mean-std alignment) adalah kandidat mitigasi default yang paling seimbang** untuk pergeseran fotometrik non-saturasi: FPR turun konsisten, AUROC bersih terjaga, FNR hanya naik tipis, biaya preprocessing +23% pada N=1 / +33% pada N=10 batched K=5000, tanpa tambahan VRAM berarti. Namun M1 harus dipasangkan dengan deteksi saturasi/clipping (atau strategi lain) untuk kondisi over-exposure/kontras tinggi yang tidak dapat dipulihkan oleh standardisasi + clip.
2. **`layer3` sebagai fitur tunggal menjanjikan untuk ketahanan pergeseran**, terutama bila digabung dengan M1 (B4: FPR rata-rata 9 kondisi 24.09%, AUROC 0.9558), tetapi ada trade-off FNR defek yang perlu diuji pada validasi baru sebelum dipertimbangkan sebagai konfigurasi final; hasil ini belum konfirmatori.
3. **Density-reweight `b=9` bukan solusi untuk pergeseran fotometrik** pada setelan ini; kalibrasi `tau` ulang tidak menyelamatkan FPR. Klaim tersebut terbatas pada varian yang diuji (bank K=5000, `layer2+layer3`, `tau` p95 validasi).
4. **M2 dan M3 sebaiknya tidak dilanjutkan tanpa revisi desain**: M2 membutuhkan ambang/guard yang sadar-pencahayaan dan target statistik yang konsisten; M3 merusak sinyal tekstur anomali.
5. Langkah berikut yang disarankan (di luar cakupan EXP004): protokol konfirmatori dengan validasi baru yang belum tersentuh (atau cross-validation terkunci), uji M1+layer3 dengan aturan pemilihan yang ditetapkan sebelum melihat test, dan benchmark latensi end-to-end bersama detektor YOLO bila relevan (bukan bagian dari EXP004).

---

*Laporan ini dihasilkan sebagai bagian dari `EXP004_MITIGATION_CALIBRATION_ABLATION_2026-12-18_v1`. Semua angka pada 870 citra `test.csv` berlabel "Evaluasi Diagnostik-Eksploratori pada Previously Exposed Test Set".*
