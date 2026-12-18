# PROTOKOL EXP004 v1 - Mitigasi Fotometrik, Kalibrasi Ambang, dan Ablation PatchCore

- **ID eksperimen:** `EXP004_MITIGATION_CALIBRATION_ABLATION_2026-12-18_v1`
- **Tanggal penguncian:** 18 Desember 2026 (sebelum eksekusi pada test set)
- **Otorisasi:** otorisasi eksplisit peneliti (pengguna) melalui Aslab; pelaksana: researcherLab; protokol disusun bersama Aslab dan researcherP.
- **Status bukti:** seluruh hasil pada 870 citra `test.csv` berlabel **"Evaluasi Diagnostik-Eksploratori pada Previously Exposed Test Set"**. Bukan validasi konfirmatori yang belum tersentuh, bukan jaminan produksi, dan bukan akurasi multi-objek YOLO.
- **Isolasi:** direktori baru `experiments/005_exp004_mitigation_calibration_ablation_2026-12-18_v1/`; seluruh artefak EXP001-EXP003, `outputs/audit002/`, `data/splits/`, `src/models/patchcore.py`, `Lab/research_continuation/`, dan `research_reanalysis/` hanya dibaca dan diverifikasi hash-nya tidak berubah.

## 1. Latar Belakang dan Pertanyaan

EXP003 menunjukkan kerapuhan operasional PatchCore beku (`tau=2.367706`) di bawah pergeseran fotometrik digital: FPR normal melonjak asimetris (mis. `brightness_0.60` -> 43,82% dengan AUROC hampir tetap) sementara FNR tetap rendah. EXP004 menguji tiga jalur perbaikan/penjelasan:

1. **Blok 1 (P0):** apakah penyelarasan fotometrik sederhana (global z-score, foreground-masked alignment, CLAHE terkontrol) dengan bank memori dan ambang baru dapat menahan lonjakan FPR tanpa merusak AUROC bersih?
2. **Blok 2 (P1):** komponen mana yang menentukan sensitivitas (layer2 vs layer3 vs konkat; ukuran coreset K; scoring 1-NN vs density reweighting `b=9`)?
3. **Blok 3 (P2):** berapa biaya latensi dan VRAM PatchCore untuk 1, 2, 5, 10 citra/RoI pada RTX 3050 Laptop 6GB?

## 2. Data, Split, dan Kebijakan Anti-Bocor

- Dataset: `casting_512x512` (Kaggle Casting Product, CC BY-NC-ND 4.0), 1.300 citra 512x512 RGB/grayscale identik kanal. Tidak ada citra turunan yang didistribusikan ulang.
- Split resmi `data/splits/`: latih 350 normal, validasi 80 normal, uji 870 (89 normal, 781 defek). Tidak diubah.
- Seluruh statistik target mitigasi dan seluruh `tau` hanya berasal dari `train.csv` (350 normal) dan `validation.csv` (80 normal). Tidak ada tuning parameter atau pemilihan `tau` memakai `test.csv`.
- `tau` = persentil ke-95 (`numpy.percentile`, interpolasi linear) atas 80 skor validasi normal berpresisi `float64`.
- Pemilihan kandidat mitigasi terbaik (`Mbest`) untuk Blok 2 memakai aturan yang dikunci di `configs/config_exp004.yaml` (FPR rata-rata terendah lintas 15 kondisi, tie-break FPR maksimum, AUROC referensi, indeks varian). Karena memakai outcomes test yang sudah terekspos, pemilihan ini dilabeli eksploratori dan parameter M1-M3 tidak diubah lagi.

## 3. Pipeline Citra (identik dengan EXP001/EXP003 pada jalur akhir)

`citra asli uint8 -> float32/255 -> apply_illumination_shift (EXP003) -> mitigasi M_i (float32 [0,1]) -> np.round(x*255).astype(uint8) -> PIL.Image RGB -> transforms.Resize((256,256), BILINEAR) -> ToTensor -> Normalize(ImageNet) -> PatchCore`

15 kondisi iluminasi identik EXP003:
`reference_1.00`; brightness `0.60, 0.75, 0.90, 1.10, 1.25, 1.40`; gamma `0.70, 0.85, 1.15, 1.40`; contrast `0.70, 0.85, 1.15, 1.30`.

## 4. Blok 1 - Mitigasi (P0, 15 Kondisi)

| Varian | Ide | Definisi operasional |
| :--- | :--- | :--- |
| `M0_baseline_frozen` | Baseline beku EXP001 | Tanpa mitigasi. Checkpoint EXP001 dimuat read-only; `tau` validasi dihitung ulang sebagai verifikasi. |
| `M1_global_zscore_align` | Samakan mean-std global tiap citra | `y = clip((x - mean(x)) / (std(x) + 1e-6) * sigma_train + mu_train, 0, 1)`; `mean/std` dihitung atas semua piksel & kanal citra; `mu_train=0.584486945271492`, `sigma_train=0.24465155648333686` (rata-rata 350 statistik per-citra normal latih). |
| `M2_fg_masked_align` | Samakan mean-std foreground | Mask foreground: luminansi (kanal 0) `>= 116.0/255` (ambang Otsu median latih EXP002, dikunci). `mu_fg, sigma_fg` citra dihitung atas piksel foreground; affine yang sama diterapkan ke seluruh piksel: `y = clip((x - mu_fg)/(sigma_fg + 1e-6) * fg_sigma_train + fg_mu_train, 0, 1)`; target `fg_mu_train=0.7079234222003392`, `fg_sigma_train=0.1264724176483495`. Guard anti-degenerate: bila area foreground `< 5%` atau `> 95%` atau `sigma_fg < 0.02`, fallback ke statistik global citra dengan target foreground yang sama (jumlah fallback dicatat). |
| `M3_clahe_controlled` | Kontras lokal terbatas | CLAHE `cv2.createCLAHE(clipLimit=2.0, tileGridSize=(8,8))` pada luminansi grayscale uint8; hasil uint8 direplikasi ke 3 kanal identik. |

Konstruksi bank untuk M1-M3: citra latih normal dimitigasi lebih dulu, lalu bank baru dibangun dengan `PatchCore` (`wide_resnet50_2`, `layer2+layer3`, `K=5000`, `dimension_reduction=128`, `seed=42`, minimax greedy coreset + JL). Bank EXP001 tidak dipakai ulang untuk M1-M3 karena distribusi fiturnya berubah. `tau_i` dikalibrasi pada validasi normal yang juga dimitigasi. Checkpoint tiap varian disimpan di `checkpoints/`.

## 5. Blok 2 - Ablation (P1, 9 Kondisi Terkunci)

Aturan cakupan: 15 kondisi penuh hanya bila estimasi smoke test `<= 240` detik per varian. Log EXP003 menunjukkan 13.050 inferensi = 805,8 detik (~53,7 detik/kondisi), sehingga 15 kondisi ~13,4 menit/varian > 4 menit. Maka **9 kondisi representatif dikunci**: `reference_1.00`, `brightness_0.60`, `brightness_1.10`, `brightness_1.25`, `gamma_0.70`, `gamma_1.40`, `contrast_0.85`, `contrast_1.15`, `contrast_1.30`.

Faktor yang diuji:
- **Layer:** `layer2` saja (512-d), `layer3` saja (1024-d), `layer2+layer3` (1536-d, baseline). Untuk `layer3` saja, peta 16x16 di-upsample bilinear ke 32x32 sebelum AvgPool 3x3 agar grid 32x32, jumlah patch 1.024, dan K identik dengan baseline; hanya hierarki fitur yang berubah.
- **Coreset:** `K in {1000, 5000, 10000}`, `seed=42`; jumlah patch mentah 350 x 1.024 = 358.400 untuk semua varian.
- **Scoring:** `1nn_L2` (skor citra = max jarak L2 minimum antar patch) vs `b9_density_reweight` (Roth et al. CVPR 2022 Eq. 7): untuk tiap patch uji dengan jarak `d_1 <= ... <= d_9` ke 9 tetangga terdekat di bank, `s = (1 - exp(d_1)/sum_{j=1..9} exp(d_j)) * d_1 = (1 - 1/sum_j exp(d_j - d_1)) * d_1`; skor citra = max patch `s`. `tau` untuk scoring baru dikalibrasi ulang dari validasi normal dengan scoring yang sama.

Daftar varian (rinci di config): di bawah `M0`: `A1 layer2 K5000`, `A2 layer3 K5000`, `A3 K1000`, `A4 K10000` (bank baru), `A5 b=9 K5000` (bank M0 dipakai ulang, skor dihitung ulang). Di bawah `Mbest`: `B3 layer2 K5000`, `B4 layer3 K5000`, `B5 K1000`, `B6 K10000` (bank baru), `B2 b=9 K5000` (bank Mbest dipakai ulang). Baseline pembanding: M0 (untuk A) dan Mbest (untuk B) dari Blok 1.

## 6. Blok 3 - Benchmark Latensi & VRAM (P2)

- Subjek: PatchCore tahap-2 terisolasi untuk `N in {1, 2, 5, 10}` citra asli `casting_512x512`; mode `sequential_batch1` (N panggilan batch 1) vs `batched` (satu panggilan batch N).
- Konfigurasi: mitigasi `M0..M3` x `K in {1000, 5000, 10000}`, arsitektur `layer2+layer3`, scoring 1-NN.
- Sumber citra: 10 citra uji nyata tetap (5 normal + 5 defek, `seed=42`); N<10 memakai urutan tetap yang sama. Beban komputasi 10 citra, **bukan** adegan 10 objek dan **bukan** deteksi YOLO.
- Prosedur per konfigurasi x N x mode: 20 warmup (dibuang) + 50 iterasi terukur; `torch.cuda.synchronize()` tiap iterasi; `torch.cuda.Event(enable_timing=True)` untuk backbone dan cdist; `perf_counter` untuk total, preprocessing PIL, dan H2D; `torch.cuda.reset_peak_memory_stats()` sebelum loop terukur; laporkan median, mean, std, p95 (ms), throughput RoI/s, peak VRAM allocated/reserved (MiB).
- Label wajib: "Benchmark komputasi tahap-2 (PatchCore RoI) terisolasi; BUKAN akurasi deteksi multi-objek YOLO". Detektor YOLO tidak terpasang dan tidak diukur.

## 7. Rencana Statistik (dikunci)

- Metrik primer: FPR, FNR, AUROC, Balanced Accuracy; selisih berpasangan DeltaFPR, DeltaFNR, DeltaAUROC, DeltaBA.
- Metrik sekunder: AP, Accuracy, Precision, Recall, Specificity, F1, TN/FP/FN/TP, mean/median skor normal & defek, fraksi piksel clipping pasca-mitigasi, jumlah fallback guard M2.
- CI 95%: 2.000 resampel bootstrap berpasangan terstratifikasi kelas, `seed=42`; indeks resampel yang sama dipakai untuk vektor skor yang dibandingkan.
- Uji: McNemar eksak dua sisi pada pasangan diskordan (normal untuk FPR; defek untuk FNR); Wilcoxon signed-rank dua sisi pada selisih skor berpasangan (normal dan defek terpisah); Holm-Bonferroni per keluarga (jenis kontras x jenis uji x kelas).
- Keluarga kontras: (a) `shift_vs_own_ref`: kondisi tergeser vs `reference_1.00` milik varian yang sama untuk M1-M3 (14 kondisi x 3 varian = 42); (b) `vs_M0_same_condition`: M1-M3 vs M0 pada kondisi yang sama (15 kondisi x 3 varian = 45); (c) `ablation_vs_own_baseline`: varian ablation vs baseline dasarnya pada 9 kondisi. Holm dihitung dalam tiap keluarga.
- Sensitivitas `tau`: p90, p95, p97.5, p99 dari skor validasi 80 normal; 2.000 bootstrap validasi (`seed=42`) untuk CI `tau` dan FPR uji normal pada `.tau` hasil bootstrap.
- Sensitivitas repeated capture: `S0_full` (870), `S3a_strong_exclusion_image` (keluaran 15 normal uji pada grup strong yang terhubung latih; sisa 74 normal + 781 defek), `S3b_broad_exclusion_image` (keluaran 99 citra uji pada grup broad yang terhubung latih; sisa 25 normal + 746 defek), memakai `group_membership.csv` dari reanalisis final 12 Des 2026.

## 8. Artefak Wajib

1. `protocol/EXP004_PROTOCOL_v1.md`, `configs/config_exp004.yaml`
2. `manifests/environment_manifest.json`, `manifests/INPUT_HASHES_BEFORE.json`, `manifests/INPUT_IMMUTABILITY_AUDIT.json`, `manifests/SHA256_MANIFEST.json`
3. `logs/smoke_test_exp004.json`, `logs/stage_timings.json`
4. `checkpoints/*.pt`, `scores/val_scores_float64.npz`, `scores/exp004_test_scores.csv` dan `.npz`
5. `tables/exp004_blok1_mitigation_summary.csv`, `exp004_blok1_paired_tests_holm.csv`, `exp004_tau_calibration_sensitivity.csv`, `exp004_repeated_capture_sensitivity.csv`, `exp004_blok2_ablation_summary.csv`, `exp004_blok2_ablation_deltas_holm.csv`, `exp004_blok3_latency_vram_benchmark.csv`, `exp004_blok3_latency_raw_iterations.csv`, `exp004_quality_stats.csv`
6. `figures/*.png` (300 DPI) + `*.svg`
7. `EXP004_REPORT_ID.md`

## 9. Larangan Keras

- Tidak mengubah/menimpa/memindahkan/menghapus artefak EXP001-EXP004 historis, `outputs/audit002/`, `data/splits/`, `src/models/patchcore.py`, `Lab/research_continuation/`, `research_reanalysis/`, `RESEARCH_SCOPE.md`, `RESEARCH_STATUS.md`, atau riwayat Git.
- Tidak melakukan tuning hyperparameter atau memilih `tau` memakai `test.csv`.
- Tidak mencampur metrik lintas pipeline tanpa label varian eksplisit.
- Tidak mengklaim validasi konfirmatori untouched, jaminan produksi, atau akurasi multi-objek YOLO.
- Tidak menulis file besar ke drive C:\ dan tidak mendistribusikan citra turunan `casting_512x512`.

## 10. Definition of Done

1. Audit imutabilitas: hash SHA-256 checkpoint EXP001 dan `data/splits/*.csv` identik sebelum vs sesudah; `git status` tidak menunjukkan perubahan baru pada file historis terproteksi.
2. Smoke test lulus: M0 mereproduksi EXP003 `reference_1.00` (0 flip, max abs diff `<= 1e-4`), determinisme coreset seed 42 terverifikasi, tanpa OOM, estimasi waktu total tercatat.
3. Seluruh artefak wajib lengkap, non-kosong, tanpa NaN/Inf pada tabel metrik utama, tercatat di `SHA256_MANIFEST.json`.
4. Semua uji berpasangan memuat p mentah dan `p_Holm`, CI 95% (2.000 bootstrap), sensitivitas `tau` dan repeated capture, serta label eksploratori.
5. Laporan akhir ke Aslab memuat status, angka kunci tiap blok dengan presisi sumber dan CI 95%, waktu eksekusi total, peak VRAM, lokasi laporan dan manifest, serta anomali teknis bila ada.
