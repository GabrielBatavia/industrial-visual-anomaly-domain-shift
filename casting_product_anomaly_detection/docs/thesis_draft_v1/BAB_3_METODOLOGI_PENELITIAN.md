# BAB III
# METODOLOGI PENELITIAN

> **Status Dokumen:** Draf Naskah Skripsi v2.5 (27 Desember 2026; Tindak Lanjut *Challenge* Fondasi Keputusan Sesuai Otorisasi Dospem — selaras dengan `EXP001`–`EXP006`, `RESEARCH_DECISION_LOG_02.md`, `RESEARCH_DECISION_LOG_03.md` Keputusan Lanjutan 8–18, `research_reanalysis/casting_final_reanalysis_2026-12-12_v1/`, protokol terkunci `EXP004_PROTOCOL_v1.md`, `EXP005_PROTOCOL_v1.md`, `REANALYSIS_EXP005_FNR_AT_FPR_2026-12-19.md`, `EXP006_PROTOCOL_v1.md`, dan `KEPUTUSAN_DOSPEM_CHALLENGE_V2_5_2026-12-27.md`).

---

## 3.1 Desain dan Alur Penelitian Menyeluruh (4 Tahap Berversi)

Penelitian ini dirancang sebagai studi eksperimental-mekanistik **empat tahap berversi (`EXP001`–`EXP006`, fase eksperimen dikunci pada 20 Desember 2026)** yang memisahkan secara ketat setiap eksperimen ke dalam direktori berversi dan imutabel. Setiap tahap hanya menambahkan berkas baru tanpa mengubah, menimpa, atau menghapus artefak bukti dari tahap sebelumnya. Alur lengkap penelitian ditampilkan pada Gambar 3.1.

```mermaid
flowchart TD
    A["Kurasi Dataset casting_512x512 (1.300 citra, CC BY-NC-ND 4.0)<br/>Split Tetap: Train 350N | Val 80N | Test 870 (89N, 781D)"]
    B["TAHAP 1: EXP001 & AUDIT002<br/>Baseline Simplified PatchCore (K=5.000, 1-NN L2)<br/>Reproduksi Bitwise + Audit Duplikat Dekat & Heatmap"]
    C["TAHAP 1: EXP002<br/>Investigasi Bias Fotometrik Observasional<br/>& Korelasi Intensitas/Kontras Intra-Kelas"]
    D["TAHAP 1: EXP003 + Phase 1/2 + Reanalisis Final (12 Des 2026)<br/>Uji Stres 15 Kondisi Iluminasi Digital<br/>Feature Drift, Dekomposisi A+B, Kontrol Clipping, Audit Tau"]
    E["TAHAP 2: EXP004 Blok 1–3 (Audit QA: PASS WITH NOTES)<br/>Blok 1: Mitigasi Zero-Shot M0 vs M1/M2/M3 (15 Kond.)<br/>Blok 2: Ablation Layer, K, & b=9 (9 Kond.) | Blok 3: Latensi/VRAM"]
    F["TAHAP 3: EXP005 Blok A–B (Audit QA: PASS WITH NOTES)<br/>84 Bank Adaptasi (AD1, AD2, AD3), T1 vs T2, Latensi/VRAM<br/>+ Re-analisis Read-Only FNR@FPR<=5%/10%"]
    G["TAHAP 4: EXP006 Blok 1–4 (Audit QA: LOLOS | Penguji: DITERIMA)<br/>Blok 1: Split Conformal n=60 & Graf | Blok 2: Kontrol K-Setara (7.048)<br/>Blok 3: Zona Radial & Permutasi B=1.000 | Blok 4: B4+AD1 vs AD3 & NP C6/C4"]
    H["Analisis Statistik Berpasangan, Audit Independen QA, & Penguncian Fase<br/>Bootstrap 2.000 & Sensitivitas Klaster (630 Klaster pada S3b), McNemar, Holm,<br/>7 Batasan Klaim Wajib & Integrasi Naskah v2.5"]

    A --> B --> C --> D --> E --> F --> G --> H
```
**Gambar 3.1** Diagram alur metodologi penelitian berversi empat tahap dari kurasi data (`EXP001`) hingga mitigasi/*ablation* (`EXP004`), adaptasi *memory bank* sampel normal terbatas (`EXP005`), evaluasi mekanistik kapasitas-setara, kalibrasi non-*oracle*, struktur zona radial, perbandingan sejajar `B4+AD1` vs `AD3` pada Skema A-Terkontrol dan Skema B, dan uji kelayakan ambang tunggal (`EXP006`).

---

## 3.2 Dataset, Pemisahan Data, dan Kebijakan Anti-Kebocoran

### 3.2.1 Sumber dan Karakteristik Dataset
Penelitian menggunakan koleksi tidak teraugmentasi **`casting_512x512`** dari *Real-Life Industrial Dataset of Casting Product* (Dabhi, t.t., Kaggle, versi 2), yang terdiri atas **1.300 citra** beresolusi $512 \times 512$ piksel:
- **519 citra normal** (`ok_front`), dan
- **781 citra defektif** (`def_front`).

Audit integritas (`AUDIT002`) memverifikasi bahwa seluruh 1.300 berkas JPEG tidak korup (`0` file rusak), disimpan sebagai 3-kanal RGB dengan nilai piksel identik di ketiga kanal (`max_interchannel_pixel_diff = 0`). Koleksi alternatif teraugmentasi `casting_data` ($300 \times 300$, 7.348 citra) diisolasi secara permanen sebagai arsip pasif dan tidak digunakan sama sekali. Sesuai lisensi resmi Kaggle **CC BY-NC-ND 4.0**, citra mentah maupun citra turunan hasil perturbasi tidak didistribusikan ulang; seluruh figur analitik `EXP006` murni grafik metrik abstrak tanpa citra mentah, tergeser, *crop*, maupun *overlay*.

### 3.2.2 Pembagian Data Tetap Penelitian
Penelitian menetapkan pembagian data secara deterministik melalui `scripts/create_splits.py` (`random_state=42`) dan menguncinya sejak `EXP001` di folder `data/splits/`, dengan verifikasi hash SHA-256 tidak pernah berubah hingga selesainya `EXP006` (`0` tumpang tindih `image_id` antar-split):

**Tabel 3.1 Komposisi Pembagian Tetap Data `casting_512x512` dan Perannya pada `EXP001`–`EXP006`**

| Split | Citra Normal ($y=0$) | Citra Defektif ($y=1$) | Total Citra | Peran Metodologis (`EXP001`–`EXP006`) |
| :--- | ---: | ---: | ---: | :--- |
| **`train.csv`** | 350 | 0 | 350 | Pembentukan *memory bank* dasar (`EXP001`–`EXP005` & `EXP006` Skema B), estimasi statistik mitigasi (`M1`, `M2`), sumber subset adaptasi **Skema A-EXP005** (`EXP005`); pada `EXP006` **Skema A-Terkontrol**, dipisah saling lepas (`seed=42`) menjadi `train_base_330` (330 normal untuk *base bank* & $(\mu_{330}, \sigma_{330})$) dan `train_adapt_20_s42` (20 normal) |
| **`validation.csv`** | 80 | 0 | 80 | Kalibrasi $\tau$ persentil ke-95 (utuh 80 citra untuk `EXP001`–`EXP004` & `EXP005` Skema A-EXP005; pembekuan skala *heatmap* `[1,17, 3,79]`); pada **Skema B** `EXP005` dan seluruh kalibrasi non-*oracle* `EXP006`, dipecah saling lepas menjadi `val_adapt_pool` (20) dan `val_calib_holdout` (60 untuk *split conformal* & penguncian margin $\delta$) |
| **`test.csv`** | 89 | 781 | 870 | Evaluasi diagnostik-eksploratori berpasangan (*previously exposed test set*; nol sampel untuk pelatihan, adaptasi, penguncian margin, atau kalibrasi ambang non-*oracle*; skor/label uji dipakai untuk evaluasi, seleksi eksploratori `Mbest` `EXP004`, dan diagnostik *oracle*) |
| **Total** | **519** | **781** | **1.300** | **100% koleksi tidak teraugmentasi `casting_512x512`** |

### 3.2.3 Kebijakan Anti-Kebocoran (*Anti-Leakage*), *Test Exposure*, dan Asumsi *Exchangeability*
Untuk menjaga kejelasan ilmiah, penelitian memisahkan tiga lapis independensi data secara eksplisit:
1. **Isolasi Parameter & Batas Penggunaan `test.csv`:** Pencocokan ID citra, hash berkas, dan hash piksel terdekode tidak menemukan irisan eksak yang diaudit antara seluruh subset non-uji (`train.csv`, `validation.csv`, `val_adapt_pool`, `val_calib_holdout`, `train_base_330`, `train_adapt_20_s42`) dan `test.csv`. Data uji tidak dipakai untuk membangun bank, memilih ambang keputusan non-*oracle*, atau mengunci margin `EXP006` (seluruh statistik `mu_train`, `sigma_train`, `fg_mu_train`, `fg_sigma_train`, Otsu median `116/255`, statistik terisolasi `mu_330`/`sigma_330`, `LOCKED_MARGINS_EXP006.json`, serta tertil zona radial `r1`/`r2` dihitung murni dari split non-uji). Skor dan label uji digunakan dalam evaluasi, pemilihan eksploratori `Mbest` pada `EXP004`, dan diagnostik *oracle*. Himpunan uji telah terekspos pada tahap sebelumnya. Graf kemiripan menandai kandidat *repeated capture* dengan identitas fisik komponen yang belum diketahui.
2. **Deklarasi *Previously Exposed Test Set*:** Karena hasil `test.csv` ($n = 870$) pada `EXP001`–`EXP003` telah diinspeksi secara historis untuk merumuskan desain lanjutan, seluruh evaluasi `EXP003`–`EXP004` berlabel **"Evaluasi Diagnostik-Eksploratori pada *Previously Exposed Test Set*"**, seluruh evaluasi `EXP005` berlabel **"Simulasi Adaptasi Terkontrol - Evaluasi Diagnostik-Eksploratori pada *Previously Exposed Test Set* (n=870)"**, dan seluruh evaluasi `EXP006` berlabel **"Simulasi Adaptasi Terkontrol - Evaluasi Diagnostik-Eksploratori Mekanistik pada Previously Exposed Test Set (n=870)"**.
3. **Proksi Kemiripan *Repeated Capture* & Sifat Bersyarat Batas Konformal:** Pencocokan hash kriptografis tidak menemukan duplikat eksak, namun audit `perceptual hash` (`AUDIT002`) mengidentifikasi **15 kandidat kuat *repeated capture* lintas `train`–`test`** pada kelas normal ($\text{SSIM}_0$ hingga $0{,}9405$), dan graf kemiripan `broad` pada `EXP006` menemukan keterhubungan `51/60` citra `val_calib_holdout` ke `train` serta `33/60` ke normal `test`. Graf tersebut merupakan proksi kemiripan visual (bukan bukti identitas komponen fisik). Ambang per kondisi pada `EXP006` dihitung dari 60 citra normal kalibrasi tanpa label dan skor uji: aturan peringkat ke-58 untuk $\alpha = 5\%$ memberi batas marginal $3/61$ di bawah asumsi *exchangeability* skor citra untuk model tetap, sehingga dinyatakan sebagai **sifat teoritis bersyarat** (bukan jaminan atas FPR setelah satu himpunan kalibrasi dikunci). Setelah pemutusan tautan `broad` ke `train`, hanya tersisa `9` citra sehingga ambang 5% menjadi $+\infty$ (tidak mengeluarkan alarm pada skor berhingga), yang menunjukkan keterbatasan resolusi kalibrasi pada skenario pemutusan tersebut. Dampak sensitivitas eksklusi kandidat dilaporkan secara transparan melalui `S0 / S3a / S3b`, $n_{\text{eff}}$, dan *bootstrap* komponen graf klaster (termasuk 630 klaster graf `broad` khusus pada `S3b`) tanpa menyamakannya dengan validasi komponen fisik independen.

---

## 3.3 Spesifikasi Implementasi *Simplified PatchCore* dan Verifikasi Reproduktibilitas

Model baseline (`src/models/patchcore.py`) diimplementasikan dan dikunci dengan parameter berikut:
- **Backbone:** `wide_resnet50_2` (`Wide_ResNet50_2_Weights.IMAGENET1K_V1`), mode `eval()`, seluruh parameter dibekukan 100% (`requires_grad=False`, tanpa *optimizer* atau pelatihan ulang di seluruh tahap `EXP001`–`EXP006`).
- **Jalur Prapemrosesan Citra:** Citra uint8 $\to$ `PIL.Image` RGB $\to$ `transforms.Resize((256, 256), BILINEAR)` $\to$ `ToTensor()` $\to$ `Normalize(mean=[0.485, 0.456, 0.406], std=[0.229, 0.224, 0.225])`. Pilihan konversi kembali ke `uint8` + `PIL Bilinear` pasca-transformasi fotometrik ditetapkan berdasarkan `smoke_test_exp003.py` (`RESEARCH_DECISION_LOG_02.md` Keputusan 6) karena menghilangkan artefak selisih interpolasi (`0,02739` pada `TF.resize(float32)` menjadi `0,0` terhadap `reference_1.00`).
- **Representasi *Patch*:** Ekstraksi `layer2` ($[B, 512, 32, 32]$) dan `layer3` ($[B, 1024, 16, 16]$ yang diinterpolasi bilinear ke $32 \times 32$), penggabungan kanal menjadi 1.536 dimensi (atau `layer3` tunggal 1.024 dimensi pada varian `B4`), diikuti `AvgPool2d(kernel_size=3, stride=1, padding=1)`, menghasilkan $1.024$ vektor *patch* per citra.
- **Konstruksi *Memory Bank* & Atribusi RNG:** Dari $350 \times 1.024 = 358.400$ *patch* mentah (atau $330 \times 1.024 = 337.920$ pada `train_base_330` `EXP006`), dipilih $K = 5.000$ vektor *anchor* menggunakan **heuristik *farthest-first* pada proyeksi acak Johnson–Lindenstrauss 128 dimensi** (`random_seed = 42`). Secara teknis, implementasi baseline historis (`src/models/patchcore.py:144-160`) membangkitkan generator acak pada `self.device`, sedangkan seluruh bank yang dibangun oleh prosedur `EXP006` (`scripts/exp006/exp006_core.py:543-577`) secara eksplisit memakai `torch.Generator(device="cpu")` untuk menjamin determinisme lintas perangkat.
- **Skoring & Kalibrasi $\tau$:** Jarak 1-NN $L_2$ murni (`torch.cdist` berpotongan/chunked) dengan skor citra = maksimum skor *patch*. Ambang batas $\tau$ dikalibrasi secara normal murni (persentil ke-95 linear pada `EXP001`–`EXP005`: $\tau_{\text{M0}} = 2{,}3677060485$; kuantil *split conformal* pada `EXP006`).
- **Audit Imutabilitas & Provenance:** Checkpoint `EXP001` (`patchcore_model.pt`, SHA-256 berkas `78bd69899967330ea24dce9366a858022adeb7439f51430cf1a0499a3f7f9a8c`, SHA-256 tensor bank `aeeb755bbfa1df5c5ef187525588a9a41e85eee836735f35e4430a95c881cc31`) dan `blok2_B4_Mbest_layer3_K5000.pt` (`5ae4cc648a3f91bfff03f6bc9076e4f507cb00d73c69a178e7941b97612d28a4`) hanya dimuat secara *read-only* di seluruh eksperimen lanjutan.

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
2. **Phase 2 (Dekomposisi *Moving Maximum* $A+B$ & Kontrol Fotometrik):** Menguraikan secara aljabar eksak perubahan skor citra $\Delta S(x) = A + B$, dengan $A$ sebagai perubahan jarak pada lokasi *patch* maksimum lama dan $B \ge 0$ sebagai tambahan skor akibat relokasi titik maksimum ke *patch* baru (*moving maximum*). Di samping itu, dijalankan 6 kontrol fotometrik (*smooth boundary*, *headroom*, *mean-smooth*, *floor*) pada 870 citra (5.220 evaluasi) untuk menguji apakah *hard clipping* merupakan syarat perlu bagi seluruh inflasi FP.
3. **Reanalisis Final (12 Desember 2026):** Melakukan audit ketidakpastian kalibrasi $\tau$ historis memakai amplop (*rounded-envelope*) dari presisi skor tersimpan — karena 80 skor validasi asli tanpa pembulatan dari `EXP001` tidak dapat direkonstruksi secara eksak dari arsip yang ada — disertai audit presisi numerik dan analisis sensitivitas ketergantungan kandidat `S0`–`S4b`.

---

## 3.5 Desain Eksperimen Tahap 2 — Mitigasi, *Ablation*, dan Benchmark Komputasi (`EXP004`)

Protokol **`EXP004_MITIGATION_CALIBRATION_ABLATION_2026-12-18_v1`** mengunci aturan pemilihan `Mbest` dan seluruh parameter pra-pemrosesan sebelum eksekusi (`protocol/EXP004_PROTOCOL_v1.md` & `configs/config_exp004.yaml`) dengan gerbang verifikasi *smoke test* wajib (`15/15` cek lulus).

### 3.5.1 Blok 1 — Evaluasi Mitigasi Pra-Pemrosesan Fotometrik (15 Kondisi)
Empat varian diuji pada seluruh 15 kondisi iluminasi `EXP003` dengan jalur: `shift -> mitigasi M_i -> uint8 -> PIL Resize(256,256) -> PatchCore`. Untuk `M1`–`M3`, *memory bank* baru ($K=5.000$, `layer2+layer3`, `seed=42`) dibangun dari 350 citra latih normal yang telah dimitigasi, dan $\tau_i$ dikalibrasi ulang pada persentil ke-95 dari 80 citra validasi normal yang juga dimitigasi:

**Tabel 3.2 Definisi Operasional Varian Mitigasi `EXP004` Blok 1**

| Varian | Mekanisme Pra-Pemrosesan | Parameter Terkunci (Murni dari `train.csv` Normal) |
| :--- | :--- | :--- |
| **`M0_baseline_frozen`** | Tanpa mitigasi | Checkpoint `EXP001` (*read-only*); $\tau = 2{,}3677060485$. |
| **`M1_global_zscore_align`** | Penyelarasan rerata & simpangan baku global per citra | $\mu_{\text{train}} = 0{,}5844869453$, $\sigma_{\text{train}} = 0{,}2446515565$, $\epsilon = 10^{-6}$, `clip [0, 1]`. |
| **`M2_fg_masked_align`** | Penyelarasan afin memakai statistik piksel *foreground* | Masker luminansi $\ge 116/255$ (`0,454902`); $\mu_{\text{fg,train}} = 0{,}7079234222$, $\sigma_{\text{fg,train}} = 0{,}1264724176$; *guard* anti-degenerasi (area $<5\%$ atau $>95\%$ atau $\sigma_{\text{fg}} < 0{,}02 \to$ *fallback* statistik global ke target *foreground*). |
| **`M3_clahe_controlled`** | CLAHE terkontrol pada luminansi *grayscale* uint8, direplikasi ke 3 kanal | `clipLimit = 2.0`, `tileGridSize = (8, 8)` (OpenCV). |

Pada `EXP004`, aturan pemilihan `Mbest` untuk Blok 2 dikunci sebelum eksekusi (memilih di antara `M1`–`M3` yang meminimalkan FPR rata-rata lintas 15 kondisi pada $\tau_{\text{p95}}$ masing-masing), dan **hasil uji eksploratori menentukan pilihannya** (tanpa penyetelan ulang parameter setelah pemilihan).

### 3.5.2 Blok 2 — Studi *Ablation* Arsitektur PatchCore (9 Kondisi Terkunci)
Berdasarkan aturan gerbang waktu *smoke test* (15 kondisi penuh hanya bila estimasi $\le 240$ detik/varian; log `EXP003` menunjukkan $\sim 805{,}8$ detik/varian), Blok 2 dikunci pada **9 kondisi representatif**: `reference_1.00`, `brightness_0.60`, `brightness_1.10`, `brightness_1.25`, `gamma_0.70`, `gamma_1.40`, `contrast_0.85`, `contrast_1.15`, dan `contrast_1.30`.

Sebanyak 10 varian *ablation* diuji — lima di bawah `M0` (`A1`–`A5`) dan lima di bawah `Mbest = M1` (`B3`, `B4`, `B5`, `B6`, `B2`) — menggunakan subkelas *read-only* `FlexPatchCore` tanpa mengubah `src/models/patchcore.py`:
- **Pilihan lapisan fitur:** `layer2` saja (512-d, `A1`/`B3`), `layer3` saja (1.024-d, peta $16\times 16$ di-upsample bilinear ke $32\times 32$ sebelum `AvgPool 3x3` agar jumlah *patch* tetap 1.024 dan $K=5.000$ identik, `A2`/`B4`), serta konkat `layer2+layer3` (1.536-d, baseline `M0`/`M1`).
- **Kapasitas *coreset* $K$:** $K = 1.000$ (`A3`/`B5`), $K = 5.000$ (baseline), dan $K = 10.000$ (`A4`/`B6`), semuanya dari 358.400 *patch* mentah dengan `seed=42`.
- **Mode skoring (`A5`/`B2`):** 1-NN $L_2$ murni vs **pembobotan per *patch* lokal $b=9$ yang terinspirasi Persamaan (7) Roth et al. (2022)** (`b9_density_reweight`, Pers. 2.3; bukan formulasi $\mathcal{N}_b(m^*)$ asli pada Pers. 2.2) pada *memory bank* yang sama dengan **kalibrasi ulang $\tau$** dari validasi normal menggunakan fungsi skor yang sama.

### 3.5.3 Blok 3 — Benchmark Latensi & VRAM `EXP004` (Tahap-2 PatchCore RoI Terisolasi)
> **Label Metodologis Wajib:** Blok 3 adalah **benchmark komputasi tahap-2 (PatchCore RoI) terisolasi**, **BUKAN** evaluasi akurasi deteksi multi-objek YOLO. Tidak ada model detektor YOLO yang dipasang atau diukur.

Pengukuran mencakup **96 konfigurasi**: 4 mitigasi (`M0`–`M3`) $\times$ 3 kapasitas bank ($K \in \{1.000, 5.000, 10.000\}$) $\times$ 4 beban jumlah citra ($N \in \{1, 2, 5, 10\}$) $\times$ 2 mode eksekusi (`sequential_batch1` vs `batched`), memakai 10 citra uji nyata tetap (5 normal + 5 defek, `default_rng(42)`). Setiap sel menjalankan 20 iterasi *warmup* (dibuang) + 50 iterasi terukur (total 4.800 iterasi mentah), dengan sinkronisasi GPU (`torch.cuda.synchronize()`), `torch.cuda.Event` untuk tahap *backbone* dan `cdist`, `perf_counter` untuk total/preprocessing/H2D, serta pembersihan memori `gc.collect()` dan `torch.cuda.ipc_collect()` antarkonfigurasi (*run 2* bersih pasca-audit *reference cycle* hook VRAM).

---

## 3.6 Desain Eksperimen Tahap 3 — Adaptasi *Memory Bank* Sampel Normal Terbatas (`EXP005`)

Protokol **`EXP005_MEMORY_BANK_ADAPTATION_v1`** dikunci sebelum eksekusi `test.csv` (`experiments/006_exp005_memory_bank_adaptation_v1/protocol/EXP005_PROTOCOL_v1.md`, SHA-256 `7d62b2985ef500adcea98715a7e1c9881581e0f3005f26b893bf1d4e4f0b49dc`) dengan otorisasi eksplisit peneliti (18 Desember 2026) dan lulus gerbang verifikasi *smoke test* **`16/16 PASSED`** (106,25 detik). Skenario cakupan penuh (`full_all_r3_and_ad3`) membangun dan mengevaluasi **84 bank adaptasi** beserta 2 bank referensi (`M0` & `M1`).

### 3.6.1 Sumber Sampel Adaptasi (Skema A-EXP005 vs Skema B) & Kondisi Target
Dirancang dua skema sumber sampel adaptasi nested $S_5 \subset S_{10} \subset S_{20}$ ($n \in \{5, 10, 20\}$ citra normal diberi perturbasi iluminasi target):
- **Skema A-EXP005 (Primer — `Scheme_A_train_subset`):** Diambil secara deterministik dari `train.csv` (350 normal) pada **$R = 3$ seed** (`42, 100, 2026`), sementara seluruh **80 citra `validation.csv`** dipertahankan utuh untuk kalibrasi $\tau$. Pada `EXP005`, Skema A-EXP005 menjalankan **`AD1`, `AD2`, dan `AD3`**.
- **Skema B (Sensitivitas *Unseen-Normal* — `Scheme_B_val_disjoint`):** `validation.csv` (80 normal) dipecah saling lepas (`0` irisan `image_id`/`sha256`/`decoded_pixel_hash`) menjadi **`val_adapt_pool`** (20 citra normal *unseen*, `seed=42`) dan **`val_calib_holdout`** (60 citra normal untuk kalibrasi $\tau$). Perlu ditegaskan bahwa pada `EXP005`, **Skema B menguji `AD1`**, sedangkan **`AD3` berjalan pada Skema A-EXP005** (perbandingan sejajar kedua metode pada Skema A-Terkontrol dan Skema B untuk `AD3` dan `B4+AD1` selanjutnya dilaksanakan pada Tahap 4 `EXP006`, §3.7).

Lima kondisi target kunci dipilih: `brightness_0.60`, `brightness_1.10`, `brightness_1.25`, `brightness_1.40`, dan `contrast_1.30`.

### 3.6.2 Strategi Adaptasi, Diskontinuitas Basis `B4` $\to$ `AD3`, Alasan Operasional `T1` vs `T2`, & *Guardrail* FNR
> **Klarifikasi Evolusi Protokol (`EXP004` $\to$ `EXP005` $\to$ `EXP006`):** Pada `EXP005`, protokol mengunci basis representasi 1.536-d (`M1`, `layer2+layer3`) untuk `AD3` agar setara dimensi 1:1 dengan `AD1`/`AD2` dan hanya mencakup 3 rezim kegagalan total `M1` (`FPR > 90%`, tidak termasuk `brightness_1.10`). Celah `B4 + AD1` (`M1 + layer3 + append`, 1.024-d), perbandingan sejajar pada Skema A-Terkontrol dan Skema B untuk `AD3`, serta kondisi `brightness_1.10` kemudian **ditutup pada `EXP006` Blok 4** (§3.7).

**Tabel 3.3 Ringkasan Strategi Adaptasi *Memory Bank* `EXP005` Blok A (84 Bank Adaptasi)**

| Strategi | Basis Bank (*Read-Only*) | Mekanisme Pembaruan ($n \in \{5, 10, 20\}$) | $K_{\text{total}}$ | Cakupan Bank di `EXP005` |
| :--- | :--- | :--- | :--- | :--- |
| **`AD1_append_coreset`** | `M0` (`EXP001`, $K=5.000$) | Tambah $10\%$ *minimax greedy coreset* dari $n \times 1.024$ patch target ($K_{\text{add}} \in \{512, 1.024, 2.048\}$) tanpa menghapus *anchor* lama | `5.512 / 6.024 / 7.048` | 45 bank Skema A-EXP005 ($5\times 3\times 3$ seed) + 15 bank Skema B ($5\times 3$) |
| **`AD2_fixed_budget_K5000`** | `M0` (`EXP001`, $K=5.000$) | Gabungkan `M0` + $K_{\text{add}}$, lalu kompresi ulang (*minimax greedy coreset*, JL 128-d, `seed=42`) kembali ke anggaran tetap | `5.000` (konstan) | 15 bank Skema A-EXP005 (`seed=42`, $5\times 3$) |
| **`AD3_M1_plus_append`** | `M1` (`EXP004`, $K=5.000$, 1.536-d) | Terapkan pra-pemrosesan `M1` lalu tambah $K_{\text{add}}$ *coreset* target khusus pada 3 rezim kegagalan `M1` (`b1.25`, `b1.40`, `c1.30`) | `5.512 / 6.024 / 7.048` | 9 bank Skema A-EXP005 (`seed=42`, $3\times 3$) |

Setiap bank adaptasi dievaluasi serentak pada kondisi target ($c^*$) dan kontrol wajib `reference_1.00` (plus 2 pasang *cross-shift spillover*), dengan pemisahan tegas **`T1_tau_frozen`** ($\tau$ beku *plug-in*) versus **`T2_tau_recal`** (kalibrasi ulang validasi bersih untuk retensi `reference_1.00`), *guardrail* `flag_over_permissive_fnr` (`FNR > 5,0%` atau $\Delta\text{FNR} > +2{,}0\text{ pp}$ signifikan Holm), serta dilengkapi **re-analisis *read-only* skor tersimpan `FNR@FPR<=5%/10%`** (`REANALYSIS_EXP005_FNR_AT_FPR_2026-12-19.md`) untuk mendiagnosis *calibration-domain mismatch*.

### 3.6.3 Blok B — Benchmark Latensi & VRAM `EXP005` (Tahap-2 PatchCore RoI Terisolasi)
> **Label Metodologis Wajib:** Blok B adalah **benchmark komputasi tahap-2 (PatchCore RoI) terisolasi**, **BUKAN** evaluasi akurasi deteksi multi-objek YOLO.

Blok B mengukur dampak pertumbuhan kapasitas bank $K \in \{5.000, 5.512, 6.024, 7.048\}$ pada 6 konfigurasi (`M0_K5000`, `AD1_n5_K5512`, `AD1_n10_K6024`, `AD1_n20_K7048`, `AD2_n20_K5000`, `AD3_n20_K7048`) $\times$ $N \in \{1, 10\}$ $\times$ 2 mode (`sequential_batch1` vs `batched`) = **24 sel** (1.200 iterasi terukur) memakai 10 citra uji tetap `EXP004` (`0,0 MiB` VRAM drift).

---

## 3.7 Desain Eksperimen Tahap 4 — Evaluasi Mekanistik, Kalibrasi Non-*Oracle*, Struktur Zona, dan Perbandingan Sejajar `B4+AD1` vs `AD3` (`EXP006`)

Untuk menjawab seluruh *blind spot* teoritis pasca-`EXP005` (*monotone shrinkage*, *cross-zone matching*, ketergantungan graf *repeated-capture* pada kalibrasi non-*oracle*, kesenjangan `B4+AD1` vs `AD3` termasuk `brightness_1.10`, serta kelayakan ambang tunggal Neyman–Pearson), protokol **`EXP006_MECHANISTIC_CALIBRATION_B4_ADAPTATION_v1`** dan marginnya dikunci sebelum penskoran uji untuk eksperimen tersebut (`experiments/007_exp006_mechanistic_b4_v1/protocol/EXP006_PROTOCOL_v1.md`, SHA-256 `760E58BED3C61D3B5B2A79858A37D332A1F80105193293AC8ABE094926BFA1BA`; `config_exp006.yaml`, SHA-256 `ef88326ba8c1ebe3b0d43ad29eea37ff199982398b538e5771a886bfc4db4c8b`) setelah otorisasi eksplisit peneliti (20 Desember 2026). Berbeda dari Skema A-EXP005/Skema B `EXP005` yang membandingkan `AD1`/`AD2`/`AD3` terhadap bank dasar tanpa lengan kontrol kapasitas, rancangan kapasitas-setara `EXP006` memisahkan `train_base_330` dari `train_adapt_20_s42` pada Skema A-Terkontrol (`330+20`) dan membandingkan lengan `target` terhadap kontrol berjumlah *anchor* identik ($K_{\text{total}} = 7.048$) di kedua skema (`330+20` & `350+20`). Perlu dicatat secara eksplisit adanya **penggunaan ulang (*reuse*) ganda** dalam riwayat evaluasi: (1) `870` citra `test.csv` dipakai secara eksploratori untuk memilih konfigurasi (`Mbest = M1` pada `EXP004` Blok 1 dan `B4` pada `EXP004` Blok 2); dan (2) `60` citra normal kalibrasi `val_calib_holdout` `EXP006` berasal dari partisi `80` citra normal `validation.csv` `EXP004` (`20` adaptasi + `60` kalibrasi, tanpa irisan eksak antarkeduanya) yang skornya ikut menentukan ambang kandidat saat memilih `Mbest` pada `EXP004`. Meskipun penguncian protokol dan margin sebelum penskoran `EXP006` membatasi derajat kebebasan pada tahap tersebut (dan penghitungan ambang `EXP006` tetap non-*oracle* tanpa skor uji), kunci tersebut tidak mengulang pemilihan keluarga model pada data baru; oleh karena itu, angka absolutnya berpotensi membawa optimisme seleksi (*selection optimism* / *winner's curse*) dan **arah bias pada perbandingan `B4+AD1` versus `AD3` di `brightness_1.40` tidak diketahui**.

Sebelum skoring `test.csv` dijalankan, dua gerbang praregistrasi diselesaikan secara penuh:
1. **`smoke_test_exp006.py` (`18/18` Asersi `PASSED`):** memverifikasi `0` irisan *anti-leakage* (`image_id`/`sha256`/`decoded_pixel_hash`) terhadap `test.csv` dan antara `train_base_330` vs `train_adapt_20_s42`, SHA-256 `blok2_B4_Mbest_layer3_K5000.pt` (`5ae4cc64...`), determinisme *bitwise* JL 128-d `cpu` `seed=42`, QC masker bodi `330/330` (`r1 = 0,581716`, `r2 = 0,841314`) dan `350/350` (`r1 = 0,581735`, `r2 = 0,841361`), serta `vram_cycle_drift = 0,0 MiB` (puncak alokasi `331,4 MiB`).
2. **Penguncian Margin Pra-Uji (`manifests/LOCKED_MARGINS_EXP006.json`):** terkunci sebelum skoring `test.csv` (`locked_before_test_scoring = true`, `test_csv_accessed_for_scores_or_metrics = false`) dengan statistik `M1` Skema A-Terkontrol direkomputasi murni dari `train_base_330` ($\mu_{330} = 0{,}5845926953987641$, $\sigma_{330} = 0{,}24476103285948436$, `0` kebocoran dari `train_adapt_20_s42`) dan margin $\delta_A = \delta_G = 0{,}50 \times \text{IQR}_{\text{val60, ref}}$ serta $\varepsilon_{\text{FNR}} = 0{,}0200$.

**Tabel 3.4 Ringkasan Desain Praregistrasi 4 Blok `EXP006` (`007_exp006_mechanistic_b4_v1`)**

| Blok | Pertanyaan Mekanistik / Operasional | Desain Terkunci & Kontrol Utama | Kriteria Evaluasi / Falsifikasi |
| :---: | :--- | :--- | :--- |
| **Blok 1** | Kalibrasi non-*oracle* sampel terbatas & ketergantungan graf *repeated-capture* | **Satu estimator primer terkunci:** kuantil *split conformal* atas $n = 60$ `val_calib_holdout` tergeser target ($k=\lceil(n+1)(1-\alpha)\rceil$: $k=58$ untuk $\alpha=5\%$, $k=55$ untuk $\alpha=10\%$; aturan $S \ge \tau$ memakai $\tau_{\text{conf}} = \text{nextafter}(S_{(k)}, +\infty)$ `float64`, dan $+\infty$ bila $k > n$; `192` baris). Untuk ambang bersama lintas-kondisi (`T_conf_joint_C6/C4_p5`), diambil maksimum skor antarkondisi **per citra** $M_i = \max_{c \in \mathcal{C}} S_{i,c}$ sebelum mengurutkan sehingga unit kalibrasi tetap `60` citra. Estimator lain (`linear`, `inv_weighted`, `dedup_broad_n49`) dikunci `SECONDARY_DO_NOT_SELECT_MODEL`. | Audit struktur graf `strong` & `broad` (tautan ke `train`, `val_adapt_pool`, `test` normal/defek, $n_{\text{eff}}$ pada $\rho \in \{0{,}1, 0{,}3, 0{,}5\}$, serta sisa kalibrasi putus `train`). |
| **Blok 2** | Isolasi selektivitas penyerapan pergeseran domain vs kontrol berkapasitas $K$-setara | Paralel **Skema A-Terkontrol** (`330 Base + 20 Adapt`, `M0_330`/`M1_330`/`B4_330`) dan **Skema B** (`350 Base + 20 Adapt`). Ketiga lengan primer (`target`, `clean`=`ref`, `opposite`) + pembanding sekunder `cross_clip` (`M1`/`B4`, tanpa Holm primer; status konfigurasi diwarisi dari analisis primer) memakai 20 citra sumber identik & $K_{\text{add}} = 2.048$ ($K_{\text{total}} = 7.048$, `106` lengan). | Audit vektor unik & duplikat eksak vs *base*. Status `DIDUKUNG` ditetapkan pada tingkat **30 konfigurasi primer** apabila batas bawah satu sisi $A_j^{\text{LCB95}} > \delta_A$ & $G_j^{\text{LCB95}} > \delta_G$ lolos koreksi Holm primer (per keluarga `scheme × arch`) terhadap `clean` dan `opposite`. **Gerbang komparatif non-*oracle*** pada tingkat kontras mewajibkan `FPR <= 5%` pada **kedua lengan (target dan kontrol)** serta batas atas satu sisi selisih `FNR_target - FNR_ctrl < 2 pp` pada $\tau_{\text{conf}, p5}$. |
| **Blok 3** | Diagnostik sekunder struktur zona radial invarian-rotasi & pencocokan lintas-zona pada bank tetap | Segmentasi bodi pada `reference_1.00` berpasangan — informasi diagnostik yang **tidak tersedia bagi inferensi satu citra** (Otsu terbalik + morfologi elips $5\times 5$ + `floodFill` + komponen terhubung terbesar + proyeksi grid $32\times 32$ batas $\ge 0{,}50$; QC area $\in [0{,}10, 0{,}80]$, `corners == 0`). Empat zona: `background`, `inner` ($r < r_1$), `mid` ($r_1 \le r < r_2$), `outer` ($r \ge r_2$). | Bandingkan `S_global` vs `S_same-zone` ($E_i = S_{\text{same-zone}, i} - S_{\text{global}, i}$, $T = \overline{E}_{\text{def}} - \overline{E}_{\text{norm}}$) terhadap $B = 1.000$ permutasi acak label zona di dalam `(source_image_id × role)` bervektor & kapasitas zona tetap (`seed=42`, `76` baris, $p_{\text{MC}}$ **per baris** tanpa Holm lintas baris), ditambah matriks transisi lintas-zona $4\times 4$ pada $p_0 \to p_a$. |
| **Blok 4** | Perbandingan sejajar `B4+AD1` (`1.024-d`) vs `AD3` (`1.536-d`) pada Skema A-Terkontrol dan Skema B, NP $\mathcal{C}_6$/$\mathcal{C}_4$, & sensitivitas | Perbandingan sejajar pada Skema A-Terkontrol dan Skema B untuk seluruh 5 kondisi target termasuk `brightness_1.10`, $n \in \{5, 10, 20\}$, plus 3-seed Skema A-Terkontrol (`s42`, `s100`, `s2026`).[^1] | Inferensi lintas-dimensi memakai `p_mcnemar_holm_scheme` & `p_mcnemar_holm_pair_family`, AUROC, BA, dan `ROC_diag_oracle_fpr5` (**dilarang** mengutip `p_wilcoxon_raw` lintas-dimensi). Uji kelayakan NP eksak $(L_c, U_c]$ & *gap* $g$ pada $\mathcal{C}_6$ vs $\mathcal{C}_4$ ($\alpha \in \{5\%, 10\%\}$, $\beta \in \{2\%, 5\%\}$), uji non-*oracle* `T_conf_joint_C6/C4_p5`, serta *cluster-bootstrap* `S3b` (`25` normal, `746` defek, `630` klaster graf `broad` dengan `24` klaster normal). |

[^1]: Pada Skema A-Terkontrol Blok 4 `EXP006`, hanya `s42` (`train_adapt_20_s42`) yang terpisah eksak (`0/20`) dari `train_base_330`, sedangkan `s100` beririsan **`18/20`** dan `s2026` beririsan **`16/20`** dengan `train_base_330`.

> **Catatan Transparansi Eksekusi `EXP006` (Keputusan Lanjutan 16):** Pada langkah analisis pasca-inferensi (`scripts/exp006/analyze_exp006_results.py`), terdeteksi galat impor (`NameError: name 'torch' is not defined`) dan diperbaiki dengan menambahkan `import torch` pada baris 29 yang khusus dipakai fungsi `audit_effective_capacity` (perhitungan jarak $L_2$ *anchor* tambahan ke *base bank* dan pembersihan *cache*). Auditor QA memverifikasi bahwa perbaikan tersebut tidak mengubah logika protokol, data, formula metrik, maupun hasil (status `PASS`).

---

## 3.8 Protokol Analisis Statistik dan Audit Independen QA

Nilai *p* dan interval kepercayaan dilaporkan sebagai ringkasan yang bersyarat pada koleksi, desain perbandingan, dan graf proksi ini. Klaim inferensi untuk populasi komponen fisik independen memerlukan rancangan akuisisi dengan unit komponen dan sesi yang diketahui.

Seluruh ringkasan statistik pada `EXP004`, `EXP005`, dan `EXP006` mengikuti rencana pra-registrasi dengan bobot citra yang setara (*image-weighted estimands*):
1. **Interval Kepercayaan 95% dan Resampling:** *Image-stratified paired bootstrap* dengan **`R = 2.000` resampel** (unit resampling = citra, `seed=42`, mempertahankan 89 normal & 781 defek per resampel, bobot citra setara) pada `EXP004`–`EXP005`; pada `EXP006`, digunakan *bootstrap* komponen graf klaster (`R = 2.000`, `seed=42`, rasio hitungan mempertahankan estimand berbobot citra setara), dengan **630 klaster graf `broad`** diperkenalkan khusus pada skenario **`S3b`** (`25` normal, `746` defek, `24` klaster normal). Pada gerbang Blok 2, batas *bootstrap* satu sisi mengikuti kolom CSV (`lcb95` untuk $A_j, G_j$ dan `ucb95` untuk selisih FNR).
2. **Uji Hipotesis Berpasangan & Keluarga Koreksi Multiplisitas Holm–Bonferroni:**
   - **McNemar Eksak Dua Sisi:** Menguji perubahan keputusan biner secara terpisah untuk normal (FPR) dan defek (FNR); perlu dicatat bahwa inferensi McNemar eksak berpasangan tetap mengandalkan independensi antarpasangan diskordan.
   - ***Wilcoxon Signed-Rank* Dua Sisi:** Khusus untuk perbandingan dalam ruang fitur berdimensi dan berskala identik.
   - **Keluarga Koreksi Holm–Bonferroni:** Diterapkan secara eksplisit per keluarga yang ditentukan — pada `EXP004`–`EXP005` per keluarga kontras protokol, pada `EXP006` Blok 2 per keluarga **`scheme × arch`** (khusus pembanding primer `clean`/`opposite`, tidak mencakup `cross_clip`), dan pada `EXP006` Blok 4 secara terpisah untuk keluarga **`p_mcnemar_holm_scheme`** dan **`p_mcnemar_holm_pair_family`**. Pada `EXP006` Blok 3, uji permutasi Monte Carlo $p_{\text{MC}} = (1 + \#\{T_{\text{perm}} \ge T_{\text{obs}}\}) / (B + 1)$ ($B = 1.000$) dilaporkan **per baris** tanpa koreksi Holm lintas baris.
3. **Sensitivitas Kalibrasi $\tau$, Variabilitas Seed, & *Repeated-Capture*:** Evaluasi kuantil `p90`–`p99` + 2.000 *bootstrap* validasi (`EXP004`–`EXP005`), *split conformal* $n=60$ + sensitivitas graf (`EXP006` Blok 1), variabilitas 3-seed (`42, 100, 2026`), serta tiga populasi eksklusi (`S0_full`: 89N/781D; `S3a_strong`: 74N/781D; `S3b_broad`: 25N/746D — indikatif).
4. **Re-analisis *Read-Only* Titik Operasi Domain Target (`FNR@FPR<=5%` & `10%`):** Rekomputasi `float64` atas skor tersimpan `exp005_test_scores.npz` (`REANALYSIS_EXP005_FNR_AT_FPR_2026-12-19.md`) dengan dua konvensi berdampingan (aturan empiris diskret ketat `4/89 = 4,49%` & `8/89 = 8,99%` vs persentil linear `p95`/`p90` dengan FPR aktual `5/89 = 5,62%` & `9/89 = 10,11%`), serta perluasannya ke formulasi interval Neyman–Pearson eksak $(L_c, U_c]$ bebas *ties* pada `EXP006`.
5. **Audit Independen QA (Mode *Read-Only*):**
   - `EXP004`: `875/875` input imutabel, `100/100` luaran SHA-256 $\to$ **`PASS WITH NOTES`**.
   - `EXP005`: `984/984` input imutabel, `288/288` luaran SHA-256, `0` irisan *anti-leakage*, galat rekomputasi $\le 4{,}98 \times 10^{-10}$ $\to$ **`PASS WITH NOTES`**.
   - `EXP006`: **`1.285/1.285`** input terlindungi imutabel saat audit, **`895/895`** berkas luaran (`7.113.009.659` byte) cocok SHA-256 (`0` *mismatch*), galat rekomputasi dari `.npz` $\le 4{,}971 \times 10^{-10}$ (Blok 1 `0`, Blok 2 `4,793e-10`, Blok 3 `0`, Blok 4 `4,971e-10`), `4/4` pasang figur patuh `CC BY-NC-ND 4.0` $\to$ Auditor QA **`LOLOS`**, Penguji **`DITERIMA SEBAGAI BUKTI DIAGNOSTIK-EKSPLORATORI MEKANISTIK`** dengan 7 batasan klaim wajib.

---

## 3.9 Lingkungan Perangkat Keras dan Perangkat Lunak

Seluruh eksperimen `EXP004`, `EXP005`, dan `EXP006` dieksekusi dalam lingkungan terisolasi lokal yang tercatat pada `manifests/environment_manifest.json` masing-masing:
- **GPU:** NVIDIA GeForce RTX 3050 6GB Laptop GPU (VRAM 6.144 MiB, CUDA 12.1, cuDNN 9.1.0, driver 581.86).
- **CPU & RAM:** Prosesor Intel 12 core (`torch_num_threads = 8`), RAM sistem 19,78 GiB.
- **Perangkat Lunak:** Python 3.11.9 (`.venv` lokal), PyTorch `2.5.1+cu121`, OpenCV `5.0.0`, NumPy, Pandas, SciPy, scikit-learn, Pillow, dan Matplotlib. Penyimpanan skor mentah menggunakan format CSV dan NPZ berpresisi `float64`.
