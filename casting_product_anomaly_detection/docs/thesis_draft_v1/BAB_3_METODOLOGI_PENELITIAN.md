# BAB III
# METODOLOGI PENELITIAN

> **Status Dokumen:** Draf Naskah Skripsi v1.2 (19 Desember 2026; Disusun selaras dengan `EXP001`–`EXP005`, `RESEARCH_DECISION_LOG_02.md`, `research_reanalysis/casting_final_reanalysis_2026-12-12_v1/`, protokol terkunci `EXP004_PROTOCOL_v1.md`, protokol terkunci `EXP005_PROTOCOL_v1.md`, serta re-analisis *read-only* `REANALYSIS_EXP005_FNR_AT_FPR_2026-12-19.md`).

---

## 3.1 Desain dan Alur Penelitian Menyeluruh (3 Tahap Berversi)

Penelitian ini dirancang sebagai studi eksperimental-diagnostik tiga tahap yang memisahkan secara ketat setiap eksperimen ke dalam direktori berversi dan imutabel. Setiap tahap hanya menambahkan berkas baru tanpa mengubah, menimpa, atau menghapus artefak bukti dari tahap sebelumnya. Alur lengkap penelitian ditampilkan pada Gambar 3.1.

```mermaid
flowchart TD
    A["Kurasi Dataset casting_512x512 (1.300 citra, CC BY-NC-ND 4.0)<br/>Split Tetap: Train 350N | Val 80N | Test 870 (89N, 781D)"]
    B["TAHAP 1: EXP001 & AUDIT002<br/>Baseline Simplified PatchCore (K=5.000, 1-NN L2)<br/>Reproduksi Bitwise + Audit Duplikat Dekat & Heatmap"]
    C["TAHAP 1: EXP002<br/>Investigasi Bias Fotometrik Observasional<br/>& Korelasi Intensitas/Kontras Intra-Kelas"]
    D["TAHAP 1: EXP003 + Phase 1/2 + Reanalisis Final (12 Des 2026)<br/>Uji Stres 15 Kondisi Iluminasi Digital<br/>Feature Drift, Dekomposisi A+B, Kontrol Clipping, Audit Tau"]
    E["TAHAP 2a: EXP004 Blok 1–3 (Audit QA: PASS WITH NOTES)<br/>Blok 1: Mitigasi Zero-Shot M0 vs M1/M2/M3 (15 Kond.)<br/>Blok 2: Ablation Layer, K, & b=9 (9 Kond.) | Blok 3: Latensi/VRAM"]
    F["TAHAP 2b–3: EXP005 Blok A (84 Bank Adaptasi, CNN 100% Beku)<br/>Adaptasi Memory Bank n in {5,10,20} (AD1, AD2, AD3)<br/>Evaluasi Ganda Target vs Ref, T1 vs T2, Skema A vs B, Spillover"]
    G["TAHAP 2b–3: EXP005 Blok B<br/>Profil Latensi & VRAM Tahap-2 PatchCore RoI<br/>K in {5000, 5512, 6024, 7048}, N in {1, 10}"]
    H["Analisis Statistik Berpasangan & Audit Independen QA<br/>Bootstrap 2.000, McNemar, Wilcoxon, Holm,<br/>Guardrail FNR, Sensitivitas Tau & S0/S3a/S3b"]

    A --> B --> C --> D --> E
    E --> F
    E --> G
    F --> H
    G --> H
```
**Gambar 3.1** Diagram alur metodologi penelitian berversi tiga tahap dari kurasi data (`EXP001`) hingga mitigasi/*ablation* (`EXP004`), adaptasi *memory bank* sampel normal terbatas (`EXP005`), dan audit independen QA.

---

## 3.2 Dataset, Pemisahan Data, dan Kebijakan Anti-Kebocoran

### 3.2.1 Sumber dan Karakteristik Dataset
Penelitian menggunakan koleksi tidak teraugmentasi **`casting_512x512`** dari *Real-Life Industrial Dataset of Casting Product* (Dabhi, Kaggle, versi 2), yang terdiri atas **1.300 citra** beresolusi $512 \times 512$ piksel:
- **519 citra normal** (`ok_front`), dan
- **781 citra defektif** (`def_front`).

Audit integritas (`AUDIT002`) memverifikasi bahwa seluruh 1.300 berkas JPEG tidak korup (`0` file rusak), disimpan sebagai 3-kanal RGB dengan nilai piksel identik di ketiga kanal (`max_interchannel_pixel_diff = 0`). Koleksi alternatif teraugmentasi `casting_data` ($300 \times 300$, 7.348 citra) diisolasi secara permanen sebagai arsip pasif dan tidak digunakan sama sekali. Sesuai lisensi resmi Kaggle **CC BY-NC-ND 4.0**, citra mentah maupun citra turunan hasil perturbasi tidak didistribusikan ulang.

### 3.2.2 Pemisahan Data Resmi (*Official Splits*)
Pemisahan data dikunci sejak `EXP001` di `data/splits/` dan diverifikasi hash SHA-256 tidak pernah berubah hingga selesainya `EXP005` (`0` tumpang tindih `image_id` antar split):

**Tabel 3.1 Komposisi Split Resmi Dataset `casting_512x512`**

| Split | Citra Normal ($y=0$) | Citra Defektif ($y=1$) | Total Citra | Peran Metodologis (`EXP001`–`EXP005`) |
| :--- | ---: | ---: | ---: | :--- |
| **`train.csv`** | 350 | 0 | 350 | Pembentukan *memory bank* dasar PatchCore, estimasi statistik mitigasi (`M1`, `M2`), serta sumber subset adaptasi **Skema A** (`EXP005`, $n \in \{5, 10, 20\}$, $R=3$ seed) |
| **`validation.csv`** | 80 | 0 | 80 | Kalibrasi $\tau$ persentil ke-95 (utuh 80 citra untuk `EXP001`–`EXP004` & `EXP005` Skema A; pembekuan skala *heatmap* `[1.17, 3.79]`); pada **Skema B** `EXP005` dipecah saling lepas menjadi `val_adapt_pool` (20) dan `val_calib_holdout` (60) |
| **`test.csv`** | 89 | 781 | 870 | Evaluasi diagnostik-eksploratori berpasangan (*previously exposed test set*; nol sampel untuk pelatihan, adaptasi, atau kalibrasi $\tau$) |
| **Total** | **519** | **781** | **1.300** | **100% koleksi tidak teraugmentasi `casting_512x512`** |

### 3.2.3 Kebijakan Anti-Kebocoran (*Anti-Leakage*) dan Deklarasi *Test Exposure*
1. **Nol Optimasi Parameter & Nol Sampel Adaptasi dari `test.csv`:** Seluruh *memory bank* dasar, statistik target normalisasi (`mu_train`, `sigma_train`, `fg_mu_train`, `fg_sigma_train`, ambang Otsu median `116/255`), seluruh subset adaptasi `EXP005` ($n \in \{5, 10, 20\}$ Skema A maupun Skema B), serta seluruh ambang batas keputusan $\tau$ dihitung secara eksklusif dari `train.csv` dan `validation.csv`. Pada `EXP005`, audit otomatis dan independen memverifikasi **`0` irisan `image_id`, `0` irisan `sha256`, dan `0` irisan `decoded_pixel_hash`** antara seluruh subset adaptasi dan `test.csv`.
2. **Deklarasi *Previously Exposed Test Set*:** Karena hasil `test.csv` pada `EXP001`–`EXP003` telah diinspeksi untuk merumuskan hipotesis mitigasi dan adaptasi, seluruh evaluasi pada `EXP003`–`EXP004` diberi label **"Evaluasi Diagnostik-Eksploratori pada *Previously Exposed Test Set*"**, sedangkan seluruh evaluasi `EXP005` diberi label **"Simulasi Adaptasi Terkontrol — Evaluasi Diagnostik-Eksploratori pada *Previously Exposed Test Set* ($n = 870$)"**.
3. **Kejujuran Duplikat Dekat (*Repeated Capture*):** Pencocokan hash kriptografis tidak menemukan duplikat eksak (*no detected exact-duplicate leakage*). Namun, audit `perceptual hash` (`AUDIT002`) mengidentifikasi **15 kandidat kuat *repeated capture* lintas `train`–`test`** pada kelas normal ($\text{SSIM}_0$ hingga $0{,}9405$). Alih-alih mengubah split secara diam-diam, split asli dipertahankan dan dampak potensi ketergantungan tersebut diukur melalui analisis sensitivitas `S0 / S3a / S3b` baik pada `EXP004` maupun `EXP005`.

---

## 3.3 Spesifikasi Implementasi *Simplified PatchCore* dan Verifikasi Reproduktibilitas

Model baseline (`src/models/patchcore.py`) diimplementasikan dan dikunci dengan parameter berikut:
- **Backbone:** `wide_resnet50_2` (`Wide_ResNet50_2_Weights.IMAGENET1K_V1`), mode `eval()`, seluruh parameter dibekukan 100% (`requires_grad=False`, tanpa *optimizer* atau pelatihan ulang di seluruh tahap `EXP001`–`EXP005`).
- **Jalur Prapemrosesan Citra:** Citra uint8 $\to$ `PIL.Image` RGB $\to$ `transforms.Resize((256, 256), BILINEAR)` $\to$ `ToTensor()` $\to$ `Normalize(mean=[0.485, 0.456, 0.406], std=[0.229, 0.224, 0.225])`. Pilihan konversi kembali ke `uint8` + `PIL Bilinear` pasca-transformasi fotometrik ditetapkan berdasarkan `smoke_test_exp003.py` (`RESEARCH_DECISION_LOG_02.md` Keputusan 6) karena menghilangkan artefak selisih interpolasi (`0.02739` pada `TF.resize(float32)` menjadi `0.0` terhadap `reference_1.00`).
- **Representasi *Patch*:** Ekstraksi `layer2` ($[B, 512, 32, 32]$) dan `layer3` ($[B, 1024, 16, 16]$ yang diinterpolasi bilinear ke $32 \times 32$), penggabungan kanal menjadi 1.536 dimensi, diikuti `AvgPool2d(kernel_size=3, stride=1, padding=1)`, menghasilkan $1.024$ vektor *patch* per citra.
- **Konstruksi *Memory Bank*:** Dari $350 \times 1.024 = 358.400$ *patch* mentah, dipilih $K = 5.000$ vektor *anchor* (rasio efektif $1{,}395\%$) menggunakan *Minimax Greedy Coreset* dengan proyeksi acak Johnson–Lindenstrauss 128 dimensi dan `random_seed = 42`.
- **Skoring & Kalibrasi $\tau$:** Jarak 1-NN $L_2$ murni (`torch.cdist` berpotongan/chunked) dengan skor citra = maksimum skor *patch*. Ambang batas $\tau$ dikalibrasi pada persentil ke-95 (`numpy.percentile(..., method="linear")`, presisi `float64`) atas 80 skor validasi normal (`M0`: $\tau = 2.3677060485$).
- **Audit Imutabilitas & Provenance:** Checkpoint `EXP001` (`patchcore_model.pt`, SHA-256 berkas `78bd69899967330ea24dce9366a858022adeb7439f51430cf1a0499a3f7f9a8c`, SHA-256 tensor bank `aeeb755bbfa1df5c5ef187525588a9a41e85eee836735f35e4430a95c881cc31`) hanya dimuat secara *read-only* di seluruh eksperimen lanjutan.

---

## 3.4 Desain Eksperimen Tahap 1 — Karakterisasi (`EXP002`, `EXP003`, & Phase 1/2)

### 3.4.1 Analisis Bias Fotometrik Observasional (`EXP002`)
`EXP002` menguji apakah perbedaan statistik kecerahan dan kontras antara kelas normal dan defektif berpotensi membaurkan evaluasi. Prosedur meliputi: (a) uji beda intensitas global dan *foreground* (ambang Otsu median latih `116/255`) dengan uji Welch + koreksi Holm dan ukuran efek *Cohen's d*; (b) evaluasi baseline diagnostik fotometrik murni (`-mean_intensity` dan jarak Mahalanobis `[brightness, contrast]` dari normal latih); serta (c) analisis korelasi intra-kelas terpisah antara fitur fotometrik dan skor anomali PatchCore.

### 3.4.2 Uji Stres 15 Kondisi Iluminasi Digital (`EXP003`)
Seluruh 870 citra `test.csv` dievaluasi secara berpasangan pada model dan $\tau$ beku `EXP001` di bawah **15 kondisi fotometrik digital** (13.050 inferensi):
- **Referensi:** `reference_1.00` (identitas),
- **Keluarga *Brightness* ($\alpha$):** `0.60`, `0.75`, `0.90`, `1.10`, `1.25`, `1.40`,
- **Keluarga *Gamma* ($\gamma$):** `0.70`, `0.85`, `1.15`, `1.40`,
- **Keluarga *Contrast* ($\beta$):** `0.70`, `0.85`, `1.15`, `1.30`.

### 3.4.3 Analisis Mekanistik Lanjutan (Phase 1, Phase 2, & Reanalisis Final 12 Desember 2026)
Untuk melampaui pelaporan metrik permukaan, dilakukan tiga investigasi mekanistik atas model beku `EXP001`:
1. **Phase 1 (*Feature Drift*):** Mengukur perpindahan *patch* terpasang 1.536 dimensi ($L_2$ dan jarak kosinus) serta pergeseran norma Frobenius relatif pada `layer2` dan `layer3` di seluruh 13.050 pasangan citra–kondisi.
2. **Phase 2 (Dekomposisi *Moving Maximum* $A+B$ & Kontrol Fotometrik):** Menguraikan secara aljabar eksak perubahan skor citra $\Delta S(x) = A + B$, di mana $A$ adalah perubahan jarak pada lokasi *patch* maksimum lama dan $B \ge 0$ adalah tambahan skor akibat relokasi titik maksimum ke *patch* baru (*moving maximum*). Di samping itu, dijalankan 6 kontrol fotometrik (*smooth boundary*, *headroom*, *mean-smooth*, *floor*) pada 870 citra (5.220 evaluasi) untuk menguji apakah *hard clipping* merupakan syarat perlu bagi seluruh inflasi FP.
3. **Reanalisis Final (12 Desember 2026):** Melakukan audit ketidakpastian kalibrasi $\tau$ (*rounded-envelope* validasi, karena berkas skor mentah tak terbulatkan dari 80 validasi asli `EXP001` tidak tersimpan), audit presisi numerik, dan analisis sensitivitas ketergantungan kandidat `S0`–`S4b`.

---

## 3.5 Desain Eksperimen Tahap 2a — Mitigasi, *Ablation*, dan Benchmark Komputasi (`EXP004`)

Protokol **`EXP004_MITIGATION_CALIBRATION_ABLATION_2026-12-18_v1`** dikunci sebelum menyentuh `test.csv` (`protocol/EXP004_PROTOCOL_v1.md` & `configs/config_exp004.yaml`) dengan gerbang verifikasi *smoke test* wajib (`15/15` cek lulus).

### 3.5.1 Blok 1 — Evaluasi Mitigasi Pra-Pemrosesan Fotometrik (15 Kondisi)
Empat varian diuji pada seluruh 15 kondisi iluminasi `EXP003` dengan jalur: `shift -> mitigasi M_i -> uint8 -> PIL Resize(256,256) -> PatchCore`. Untuk `M1`–`M3`, *memory bank* baru ($K=5.000$, `layer2+layer3`, `seed=42`) dibangun dari 350 citra latih normal yang telah dimitigasi, dan $\tau_i$ dikalibrasi ulang pada persentil ke-95 dari 80 citra validasi normal yang juga dimitigasi:

**Tabel 3.2 Definisi Operasional Varian Mitigasi `EXP004` Blok 1**

| Varian | Mekanisme Pra-Pemrosesan | Parameter Terkunci (Murni dari `train.csv` Normal) |
| :--- | :--- | :--- |
| **`M0_baseline_frozen`** | Tanpa mitigasi | Checkpoint `EXP001` (*read-only*); $\tau = 2.3677060485$. |
| **`M1_global_zscore_align`** | Penyelarasan rerata & simpangan baku global per citra | $\mu_{\text{train}} = 0.5844869453$, $\sigma_{\text{train}} = 0.2446515565$, $\epsilon = 10^{-6}$, `clip [0, 1]`. |
| **`M2_fg_masked_align`** | Penyelarasan afin memakai statistik piksel *foreground* | Masker luminansi $\ge 116/255$ (`0.454902`); $\mu_{\text{fg,train}} = 0.7079234222$, $\sigma_{\text{fg,train}} = 0.1264724176$; *guard* anti-degenerasi (area $<5\%$ atau $>95\%$ atau $\sigma_{\text{fg}} < 0.02 \to$ *fallback* statistik global ke target *foreground*). |
| **`M3_clahe_controlled`** | CLAHE terkontrol pada luminansi *grayscale* uint8, direplikasi ke 3 kanal | `clipLimit = 2.0`, `tileGridSize = (8, 8)` (OpenCV). |

Aturan pemilihan `Mbest` untuk Blok 2 dikunci sebelum eksekusi: memilih di antara `M1`–`M3` yang meminimalkan FPR rata-rata lintas 15 kondisi pada $\tau_{\text{p95}}$ masing-masing (diberi label eksploratori karena memakai luaran *exposed test set*; tidak ada penyetelan parameter ulang setelah pemilihan).

### 3.5.2 Blok 2 — Studi *Ablation* Arsitektur PatchCore (9 Kondisi Terkunci)
Berdasarkan aturan gerbang waktu *smoke test* (15 kondisi penuh hanya bila estimasi $\le 240$ detik/varian; log `EXP003` menunjukkan $\sim 805{,}8$ detik/varian), Blok 2 dikunci pada **9 kondisi representatif**: `reference_1.00`, `brightness_0.60`, `brightness_1.10`, `brightness_1.25`, `gamma_0.70`, `gamma_1.40`, `contrast_0.85`, `contrast_1.15`, dan `contrast_1.30`.

Sebanyak 10 varian *ablation* diuji — lima di bawah `M0` (`A1`–`A5`) dan lima di bawah `Mbest = M1` (`B3`, `B4`, `B5`, `B6`, `B2`) — menggunakan subkelas *read-only* `FlexPatchCore` tanpa mengubah `src/models/patchcore.py`:
- **Pilihan lapisan fitur:** `layer2` saja (512-d, `A1`/`B3`), `layer3` saja (1.024-d, peta $16\times 16$ di-upsample bilinear ke $32\times 32$ sebelum `AvgPool 3x3` agar jumlah *patch* tetap 1.024 dan $K=5.000$ identik, `A2`/`B4`), serta konkat `layer2+layer3` (1.536-d, baseline `M0`/`M1`).
- **Kapasitas *coreset* $K$:** $K = 1.000$ (`A3`/`B5`), $K = 5.000$ (baseline), dan $K = 10.000$ (`A4`/`B6`), semuanya dari 358.400 *patch* mentah dengan `seed=42`.
- **Mode skoring:** 1-NN $L_2$ murni vs *local density reweighting* $b=9$ (Roth et al., 2022, Persamaan 7) pada *memory bank* yang sama (`A5`/`B2`) dengan **kalibrasi ulang $\tau$** dari validasi normal menggunakan fungsi skor $b=9$ yang sama.

### 3.5.3 Blok 3 — Benchmark Latensi & VRAM `EXP004` (Tahap-2 PatchCore RoI Terisolasi)
> **Label Metodologis Wajib:** Blok 3 adalah **benchmark komputasi tahap-2 (PatchCore RoI) terisolasi**, **BUKAN** evaluasi akurasi deteksi multi-objek YOLO. Tidak ada model detektor YOLO yang dipasang atau diukur.

Pengukuran mencakup **96 konfigurasi**: 4 mitigasi (`M0`–`M3`) $\times$ 3 kapasitas bank ($K \in \{1.000, 5.000, 10.000\}$) $\times$ 4 beban jumlah citra ($N \in \{1, 2, 5, 10\}$) $\times$ 2 mode eksekusi (`sequential_batch1` vs `batched`), memakai 10 citra uji nyata tetap (5 normal + 5 defek, `default_rng(42)`). Setiap sel menjalankan 20 iterasi *warmup* (dibuang) + 50 iterasi terukur (total 4.800 iterasi mentah), dengan sinkronisasi GPU (`torch.cuda.synchronize()`), `torch.cuda.Event` untuk tahap *backbone* dan `cdist`, `perf_counter` untuk total/preprocessing/H2D, serta pembersihan memori `gc.collect()` dan `torch.cuda.ipc_collect()` antar konfigurasi (*run 2* bersih pasca-audit *reference cycle* hook VRAM).

---

## 3.6 Desain Eksperimen Tahap 2b–3 — Adaptasi *Memory Bank* Sampel Normal Terbatas (`EXP005`)

Protokol **`EXP005_MEMORY_BANK_ADAPTATION_v1`** dikunci sebelum eksekusi `test.csv` (`experiments/006_exp005_memory_bank_adaptation_v1/protocol/EXP005_PROTOCOL_v1.md`, SHA-256 `7d62b2985ef500adcea98715a7e1c9881581e0f3005f26b893bf1d4e4f0b49dc`) dengan otorisasi eksplisit peneliti (18 Desember 2026) dan lulus gerbang verifikasi *smoke test* **`16/16 PASSED`** (106,25 detik). Karena estimasi waktu total hanya `0,604` jam ($< 3{,}5$ jam), skenario cakupan penuh (`full_all_r3_and_ad3`) diaktifkan sehingga membangun dan mengevaluasi seluruh **84 bank adaptasi** beserta 2 bank referensi (`M0` & `M1`).

### 3.6.1 Sumber Sampel Adaptasi (Skema A vs Skema B) & Kondisi Target
Untuk menjamin ketiadaan kebocoran data sekaligus menjawab potensi kritik penggunaan ulang citra latih bersih, dirancang dua skema sumber sampel adaptasi nested $S_5 \subset S_{10} \subset S_{20}$ ($n \in \{5, 10, 20\}$ citra normal diberi perturbasi iluminasi target):
- **Skema A (Primer — `Scheme_A_train_subset`):** Diambil secara deterministik dari `train.csv` (350 normal) pada **$R = 3$ seed** (`42, 100, 2026`), sementara seluruh **80 citra `validation.csv`** dipertahankan utuh untuk kalibrasi $\tau$ agar setara 1:1 dengan `EXP001`–`EXP004`.
- **Skema B (Sensitivitas *Unseen-Normal* — `Scheme_B_val_disjoint`):** `validation.csv` (80 normal) dipecah secara saling lepas (*disjoint*, `0` irisan `image_id`/`sha256`/`decoded_pixel_hash`) menjadi **`val_adapt_pool`** (20 citra normal yang belum pernah masuk ke *base bank* `EXP001`, `seed=42`) dan **`val_calib_holdout`** (60 citra normal untuk kalibrasi $\tau$).

Lima kondisi target kunci dipilih untuk mencakup seluruh spektrum kegagalan `EXP003`–`EXP004`: `brightness_0.60` (non-saturasi *Outcome A*), `brightness_1.10` (transisi saturasi ringan), `brightness_1.25` (saturasi berat, uji utama kegagalan `M1` & risiko FNR), `brightness_1.40` (saturasi ekstrem, batas fisika *clipping*), dan `contrast_1.30` (kontras ekstrem, AUROC tinggi namun FPR jenuh).

### 3.6.2 Strategi Adaptasi, Diskontinuitas Basis `B4` $\to$ `AD3`, Alasan Operasional `T1` vs `T2`, & *Guardrail* FNR
Seluruh ekstraksi fitur tetap menggunakan `wide_resnet50_2` 100% beku (`model.eval()`, `requires_grad=False`) dan jalur `PIL Bilinear` yang identik dengan `EXP001`–`EXP004`.

> **Klarifikasi Desain Protokol (`B4` `EXP004` $\to$ `AD3` `EXP005`):** Meskipun studi *ablation* `EXP004` Blok 2 mencatat `B4` (`M1 + layer3`, 1.024-d) sebagai varian ber-FPR rata-rata terendah secara deskriptif pada 9 kondisi, protokol terkunci `EXP005` secara sengaja **mengunci basis representasi 1.536-d (`M1`, `layer2+layer3`)** untuk `AD3` agar kesebandingan dimensi fitur, jumlah *patch*, dan kapasitas bank tetap 1:1 dengan `AD1` dan `AD2` (yang berbasis `M0` 1.536-d), serta memfokuskan `AD3` pada tiga rezim kegagalan total `M1` (`FPR > 90%`, tidak mencakup `brightness_1.10`). Oleh karena itu, kombinasi **`B4 + AD1` (`M1 + layer3 + append`, 1.024-d)** dan pengujian `AD3` pada `brightness_1.10` **belum diuji** dalam eksperimen ini dan dicatat secara eksplisit sebagai celah terbuka pada Bab IV dan Bab V.

**Tabel 3.3 Ringkasan Strategi Adaptasi *Memory Bank* `EXP005` Blok A (84 Bank Adaptasi)**

| Strategi | Basis Bank (*Read-Only*) | Mekanisme Pembaruan ($n \in \{5, 10, 20\}$) | $K_{\text{total}}$ | Cakupan Bank |
| :--- | :--- | :--- | :--- | :--- |
| **`AD1_append_coreset`** | `M0` (`EXP001`, $K=5.000$) | Tambah $10\%$ *minimax greedy coreset* dari $n \times 1.024$ patch target ($K_{\text{add}} \in \{512, 1.024, 2.048\}$) tanpa menghapus *anchor* lama | `5.512 / 6.024 / 7.048` | 45 bank Skema A ($5\times 3\times 3$ seed) + 15 bank Skema B ($5\times 3$) |
| **`AD2_fixed_budget_K5000`** | `M0` (`EXP001`, $K=5.000$) | Gabungkan `M0` + $K_{\text{add}}$, lalu kompresi ulang (*minimax greedy coreset*, JL 128-d, `seed=42`) kembali ke anggaran tetap | `5.000` (konstan) | 15 bank Skema A (`seed=42`, $5\times 3$) |
| **`AD3_M1_plus_append`** | `M1` (`EXP004`, $K=5.000$, 1.536-d) | Terapkan pra-pemrosesan `M1` lalu tambah $K_{\text{add}}$ *coreset* target khusus pada 3 rezim kegagalan `M1` (`b1.25`, `b1.40`, `c1.30`) | `5.512 / 6.024 / 7.048` | 9 bank Skema A (`seed=42`, $3\times 3$) |

Setiap bank adaptasi dievaluasi serentak dengan tiga aturan disiplin wajib:
1. **Evaluasi Ganda Wajib + *Spillover*:** Diuji pada kondisi target ($c^*$) **sekaligus** pada `reference_1.00` (untuk mendeteksi *forgetting*), ditambah uji diagnostik *cross-shift spillover* (`AD1` $n=20$ `seed=42`: model adaptasi `brightness_0.60` diuji pada `brightness_1.25`, dan sebaliknya).
2. **Pemisahan Tegas & Alasan Operasional Pabrik untuk `T1_tau_frozen` vs `T2_tau_recal`:** Setiap hasil dilaporkan terpisah pada **`T1_tau_frozen`** ($\tau_{\text{M0}} = 2.3677060485$ atau $\tau_{\text{M1}} = 2.4465638757$) dan **`T2_tau_recal`** (persentil ke-95 distribusi skor validasi normal bersih menggunakan bank hasil adaptasi, yakni 80 citra di Skema A dan 60 citra `val_calib_holdout` di Skema B). Secara operasional pabrik, **`T1_tau_frozen`** merepresentasikan skenario pembaruan *memory bank* *plug-in* cepat di lantai produksi tanpa menghentikan sistem untuk mengkalibrasi ulang ambang batas (menguji dampak murni perubahan bank dan menyingkap risiko degradasi `reference_1.00`, terutama ketika *anchor* referensi tergeser pada `AD2`), sedangkan **`T2_tau_recal`** merepresentasikan prosedur kalibrasi ulang ambang menggunakan arsip validasi normal bersih guna menjamin retensi kondisi referensi — karena jumlah sampel adaptasi ($n \in \{5, 10, 20\}$) terlalu kecil untuk mengestimasi kuantil ekor `p95` domain target secara stabil. Namun, kalibrasi `T2` pada domain bersih menciptakan potensi ***calibration-domain mismatch*** terhadap domain target; oleh karena itu, protokol dilengkapi rekomputasi *read-only* titik operasi target (`FNR@FPR<=5%` dan `FNR@FPR<=10%`) pada §3.7 dan §4.8.3.
3. ***Guardrail* Risiko FNR Terkunci (`flag_over_permissive_fnr`):** Dipicu (`True`) apabila `FNR > 5.0%` pada kondisi target maupun `reference_1.00`, **atau** terdapat kenaikan $\Delta\text{FNR} > +2.0\text{ pp}$ yang signifikan secara statistik (McNemar eksak defek $p_{\text{Holm}} < 0.05$) terhadap `M0`. Sebagaimana dibahas pada Bab IV, *guardrail* ini dievaluasi pada titik operasi $\tau$ bersih (`T1`/`T2`) dan wajib dibaca berdampingan dengan `FNR@FPR<=5%/10%` pada domain target.

### 3.6.3 Blok B — Benchmark Latensi & VRAM `EXP005` (Tahap-2 PatchCore RoI Terisolasi)
> **Label Metodologis Wajib:** Blok B adalah **benchmark komputasi tahap-2 (PatchCore RoI) terisolasi**, **BUKAN** evaluasi akurasi deteksi multi-objek YOLO.

Blok B mengukur dampak pertumbuhan kapasitas bank $K \in \{5.000, 5.512, 6.024, 7.048\}$ pada 6 konfigurasi (`M0_K5000`, `AD1_n5_K5512`, `AD1_n10_K6024`, `AD1_n20_K7048`, `AD2_n20_K5000`, `AD3_n20_K7048`) $\times$ $N \in \{1, 10\}$ $\times$ 2 mode (`sequential_batch1` vs `batched`) = **24 sel** (1.200 iterasi terukur, 20 warmup + 50 iterasi per sel), memakai tepat 10 citra uji tetap `EXP004` (`matches_exp004_exact = True`), sinkronisasi `torch.cuda.synchronize()` + `torch.cuda.Event`, serta pelepasan *forward hook* eksplisit (`h.remove()`) yang terverifikasi menjaga *drift* VRAM sebesar `0.0 MiB`.

---

## 3.7 Protokol Analisis Statistik dan Audit Independen QA

Seluruh inferensi statistik pada `EXP004` dan `EXP005` mengikuti rencana pra-registrasi:
1. **Interval Kepercayaan 95%:** *Image-stratified paired bootstrap* dengan **2.000 resampel** (`seed=42`, mempertahankan 89 normal & 781 defek per resampel).
2. **Uji Hipotesis Berpasangan & Koreksi Multiplisitas:** Uji McNemar eksak dua sisi (normal untuk FPR; defek untuk FNR) dan uji *Wilcoxon signed-rank* dua sisi pada skor kontinu berpasangan, diikuti koreksi **Holm–Bonferroni** per keluarga kontras $\times$ rezim $\tau$ $\times$ jenis uji $\times$ kelas (`EXP004`: `shift_vs_own_ref`, `vs_M0_same_condition`, `ablation_vs_own_baseline`; `EXP005`: 3.048 baris uji mencakup `adapted_vs_M0_on_target`, `adapted_vs_M1_on_target`, `adapted_vs_M0_on_reference`, `adapted_vs_M1_on_reference`, `sample_size_scaling`, dan `spillover`).
3. **Sensitivitas Kalibrasi $\tau$ & Variabilitas Seed:** Evaluasi kuantil validasi `p90`, `p95`, `p97.5`, `p99` beserta 2.000 *bootstrap* validasi (`seed=42`), ditambah simpangan baku antar-seed ($R=3$: `42, 100, 2026`) pada `EXP005`.
4. **Sensitivitas *Repeated-Capture*:** Evaluasi ulang pada tiga populasi dari `group_membership.csv` (Reanalisis Final 12 Desember 2026): `S0_full` (870 = 89N/781D), `S3a_strong_exclusion_image` (eksklusi 15 normal uji terhubung latih $\to$ 74N/781D), dan `S3b_broad_exclusion_image` (eksklusi 99 citra uji $\to$ 25N/746D).
5. **Re-analisis *Read-Only* Titik Operasi Domain Target (`FNR@FPR<=5%` & `FNR@FPR<=10%`):** Untuk mendiagnosis *calibration-domain mismatch* pada `T2_tau_recal` tanpa menjalankan pelatihan atau inferensi model baru, dilakukan rekomputasi *read-only* presisi `float64` atas skor tersimpan `scores/exp005_test_scores.npz` (`REANALYSIS_EXP005_FNR_AT_FPR_2026-12-19.md`, dengan verifikasi `288/288` berkas `SHA256_MANIFEST.json` `EXP005` tetap utuh). Dua konvensi titik operasi dilaporkan berdampingan: (a) **aturan empiris diskret ketat**, yakni skor normal target teramati terendah dengan `FPR_target <= batas` (`4/89 = 4.49%` untuk `<=5%`; `8/89 = 8.99%` untuk `<=10%`), serta (b) **konvensi pembanding persentil linear `p95`/`p90`** (`np.percentile(..., method='linear')`, FPR aktual ~`5.62%`/`10.11%`).
6. **Audit Independen QA (Mode *Read-Only*):** Seluruh artefak `EXP004` (`875/875` input imutabel, `100/100` luaran SHA-256) dan `EXP005` (`984/984` input imutabel, `288/288` luaran SHA-256, `0` irisan *anti-leakage*, `0` NaN/Inf, serta rekomputasi independen skor, $\tau$, FPR, FNR, AUROC, BA dengan galat $\le 4{,}98 \times 10^{-10}$) telah diaudit independen dengan putusan **`PASS WITH NOTES`**. Seluruh catatan redaksional minor audit dikoreksi langsung menggunakan tabel CSV sumber pada Bab IV.

---

## 3.8 Lingkungan Perangkat Keras dan Perangkat Lunak

Seluruh eksperimen `EXP004` dan `EXP005` dieksekusi dalam lingkungan terisolasi lokal yang tercatat pada `manifests/environment_manifest.json` masing-masing:
- **GPU:** NVIDIA GeForce RTX 3050 6GB Laptop GPU (VRAM 6.144 MiB, CUDA 12.1, cuDNN 9.1.0, driver 581.86).
- **CPU & RAM:** Prosesor Intel 12 core (`torch_num_threads = 8`), RAM sistem 19,78 GiB.
- **Perangkat Lunak:** Python 3.11.9 (`.venv` lokal), PyTorch `2.5.1+cu121`, OpenCV `5.0.0`, NumPy, Pandas, SciPy, scikit-learn, Pillow, dan Matplotlib. Penyimpanan skor mentah menggunakan format CSV dan NPZ berpresisi `float64`.
