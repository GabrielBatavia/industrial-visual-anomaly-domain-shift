# BAB III
# METODOLOGI PENELITIAN

> **Status Dokumen:** Draf Naskah Skripsi v1 (Disusun selaras dengan `EXP001`–`EXP004`, `RESEARCH_DECISION_LOG_02.md`, `research_reanalysis/casting_final_reanalysis_2026-12-12_v1/`, dan protokol terkunci `EXP004_PROTOCOL_v1.md`).

---

## 3.1 Desain dan Alur Penelitian Menyeluruh

Penelitian ini dirancang sebagai studi eksperimental-diagnostik berjenjang yang memisahkan secara ketat setiap tahap ke dalam direktori berversi dan imutabel. Setiap tahap hanya menambahkan berkas baru tanpa mengubah, menimpa, atau menghapus artefak bukti dari tahap sebelumnya. Alur lengkap penelitian ditampilkan pada Gambar 3.1.

```mermaid
flowchart TD
    A["Kurasi Dataset casting_512x512 (1.300 citra)<br/>Split Tetap: Train 350N | Val 80N | Test 870 (89N, 781D)"]
    B["EXP001 & AUDIT002<br/>Baseline Simplified PatchCore (K=5.000, 1-NN L2)<br/>Reproduksi Bitwise + Audit Duplikat Dekat & Heatmap"]
    C["EXP002<br/>Investigasi Bias Fotometrik Observasional<br/>& Korelasi Intensitas/Kontras Intra-Kelas"]
    D["EXP003 + Phase 1/2 + Reanalisis Final (12 Des 2026)<br/>Uji Stres 15 Kondisi Iluminasi Digital<br/>Feature Drift, Dekomposisi A+B, Kontrol Clipping, Audit Tau"]
    E["EXP004 Blok 1 (15 Kondisi)<br/>Mitigasi Pra-Pemrosesan Normal-Only<br/>M0 vs M1 (Z-Score), M2 (FG-Mask), M3 (CLAHE)"]
    F["EXP004 Blok 2 (9 Kondisi Terkunci)<br/>Ablation Layer (l2/l3/l2+l3), Coreset K (1k/5k/10k),<br/>& Scoring Density Reweighting b=9"]
    G["EXP004 Blok 3<br/>Profil Latensi & VRAM Tahap-2 PatchCore RoI<br/>N in {1, 2, 5, 10} (Sequential vs Batched)"]
    H["Analisis Statistik & Audit Independen QA<br/>Bootstrap 2.000, McNemar, Wilcoxon, Holm,<br/>Sensitivitas Tau & Repeated-Capture (S0/S3a/S3b)"]

    A --> B --> C --> D --> E
    E --> F
    E --> G
    F --> H
    G --> H
```
**Gambar 3.1** Diagram alur metodologi penelitian berversi dari kurasi data (`EXP001`) hingga mitigasi, *ablation*, benchmark komputasi, dan audit independen (`EXP004`).

---

## 3.2 Dataset, Pemisahan Data, dan Kebijakan Anti-Kebocoran

### 3.2.1 Sumber dan Karakteristik Dataset
Penelitian menggunakan koleksi tidak teraugmentasi **`casting_512x512`** dari *Real-Life Industrial Dataset of Casting Product* (Dabhi, Kaggle, versi 2), yang terdiri atas **1.300 citra** beresolusi $512 \times 512$ piksel:
- **519 citra normal** (`ok_front`), dan
- **781 citra defektif** (`def_front`).

Audit integritas (`AUDIT002`) memverifikasi bahwa seluruh 1.300 berkas JPEG tidak korup (`0` file rusak), disimpan sebagai 3-kanal RGB dengan nilai piksel identik di ketiga kanal (`max_interchannel_pixel_diff = 0`). Koleksi alternatif teraugmentasi `casting_data` ($300 \times 300$, 7.348 citra) diisolasi secara permanen sebagai arsip pasif dan tidak digunakan sama sekali.

### 3.2.2 Pemisahan Data Resmi (*Official Splits*)
Pemisahan data dikunci sejak `EXP001` di `data/splits/` dan diverifikasi hash SHA-256 tidak pernah berubah hingga selesainya `EXP004` (`0` tumpang tindih `image_id` antar split):

**Tabel 3.1 Komposisi Split Resmi Dataset `casting_512x512`**

| Split | Citra Normal ($y=0$) | Citra Defektif ($y=1$) | Total Citra | Peran Metodologis |
| :--- | ---: | ---: | ---: | :--- |
| **`train.csv`** | 350 | 0 | 350 | Pembentukan *memory bank* PatchCore & estimasi statistik target mitigasi (`M1`, `M2`) |
| **`validation.csv`** | 80 | 0 | 80 | Kalibrasi ambang batas keputusan $\tau$ (persentil ke-95) & pembekuan skala *heatmap* `[1.17, 3.79]` |
| **`test.csv`** | 89 | 781 | 870 | Evaluasi diagnostik-eksploratori berpasangan (*previously exposed test set*) |
| **Total** | **519** | **781** | **1.300** | **100% koleksi tidak teraugmentasi `casting_512x512`** |

### 3.2.3 Kebijakan Anti-Kebocoran (*Anti-Leakage*) dan Deklarasi *Test Exposure*
1. **Nol Optimasi Parameter pada `test.csv`:** Seluruh *memory bank*, statistik target normalisasi (`mu_train`, `sigma_train`, `fg_mu_train`, `fg_sigma_train`, ambang Otsu median `116/255`), serta seluruh ambang batas keputusan $\tau$ dihitung secara eksklusif dari `train.csv` (350 normal) dan `validation.csv` (80 normal).
2. **Deklarasi *Previously Exposed Test Set*:** Karena hasil `test.csv` pada `EXP001`–`EXP003` telah diinspeksi untuk merumuskan hipotesis mitigasi, seluruh evaluasi pada `EXP003`, reanalisis, dan `EXP004` (termasuk pemilihan `Mbest = M1` menggunakan aturan terkunci) secara resmi diberi label **"Evaluasi Diagnostik-Eksploratori pada *Previously Exposed Test Set*"**, bukan validasi konfirmatori independen.
3. **Kejujuran Duplikat Dekat (*Repeated Capture*):** Pencocokan hash kriptografis tidak menemukan duplikat eksak (*no detected exact-duplicate leakage*). Namun, audit `perceptual hash` (`AUDIT002`) mengidentifikasi **15 kandidat kuat *repeated capture* lintas `train`–`test`** pada kelas normal ($\text{SSIM}_0$ hingga $0{,}9405$). Alih-alih mengubah split secara diam-diam, split asli dipertahankan dan dampak potensi ketergantungan tersebut diukur melalui analisis sensitivitas `S0 / S3a / S3b`.

---

## 3.3 Spesifikasi Implementasi *Simplified PatchCore* dan Verifikasi Reproduktibilitas

Model baseline (`src/models/patchcore.py`) diimplementasikan dan dikunci dengan parameter berikut:
- **Backbone:** `wide_resnet50_2` (`Wide_ResNet50_2_Weights.IMAGENET1K_V1`), mode `eval()`, seluruh parameter dibekukan (`requires_grad=False`).
- **Jalur Prapemrosesan Citra:** Citra uint8 $\to$ `PIL.Image` RGB $\to$ `transforms.Resize((256, 256), BILINEAR)` $\to$ `ToTensor()` $\to$ `Normalize(mean=[0.485, 0.456, 0.406], std=[0.229, 0.224, 0.225])`. Pilihan konversi kembali ke `uint8` + `PIL Bilinear` pasca-transformasi fotometrik ditetapkan berdasarkan `smoke_test_exp003.py` (`RESEARCH_DECISION_LOG_02.md` Keputusan 6) karena menghilangkan artefak selisih interpolasi (`0.02739` pada `TF.resize(float32)` menjadi `0.0` terhadap `reference_1.00`).
- **Representasi *Patch*:** Ekstraksi `layer2` ($[B, 512, 32, 32]$) dan `layer3` ($[B, 1024, 16, 16]$ yang diinterpolasi bilinear ke $32 \times 32$), penggabungan kanal menjadi 1.536 dimensi, diikuti `AvgPool2d(kernel_size=3, stride=1, padding=1)`, menghasilkan $1.024$ vektor *patch* per citra.
- **Konstruksi *Memory Bank*:** Dari $350 \times 1.024 = 358.400$ *patch* mentah, dipilih $K = 5.000$ vektor *anchor* (rasio efektif $1{,}395\%$) menggunakan *Minimax Greedy Coreset* dengan proyeksi acak Johnson–Lindenstrauss 128 dimensi dan `random_seed = 42`.
- **Skoring & Kalibrasi $\tau$:** Jarak 1-NN $L_2$ murni (`torch.cdist` berpotongan/chunked) dengan skor citra = maksimum skor *patch*. Ambang batas $\tau$ dikalibrasi pada persentil ke-95 (`numpy.percentile(..., method="linear")`, presisi `float64`) atas 80 skor validasi normal (`M0`: $\tau = 2.3677060485$).
- **Audit Imutabilitas & Provenance:** Checkpoint `EXP001` (`patchcore_model.pt`, SHA-256 berkas `78bd69899967330ea24dce9366a858022adeb7439f51430cf1a0499a3f7f9a8c`, SHA-256 tensor bank `aeeb755bbfa1df5c5ef187525588a9a41e85eee836735f35e4430a95c881cc31`) hanya dimuat secara *read-only* di seluruh eksperimen lanjutan.

---

## 3.4 Desain Eksperimen Karakterisasi (`EXP002`, `EXP003`, & Phase 1/2)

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

## 3.5 Desain Eksperimen Mitigasi, *Ablation*, dan Benchmark Komputasi (`EXP004`)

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

### 3.5.3 Blok 3 — Benchmark Latensi & VRAM (Tahap-2 PatchCore RoI Terisolasi)
> **Label Metodologis Wajib:** Blok 3 adalah **benchmark komputasi tahap-2 (PatchCore RoI) terisolasi**, **BUKAN** evaluasi akurasi deteksi multi-objek YOLO. Tidak ada model detektor YOLO yang dipasang atau diukur.

Pengukuran mencakup **96 konfigurasi**: 4 mitigasi (`M0`–`M3`) $\times$ 3 kapasitas bank ($K \in \{1.000, 5.000, 10.000\}$) $\times$ 4 beban jumlah citra ($N \in \{1, 2, 5, 10\}$) $\times$ 2 mode eksekusi (`sequential_batch1` vs `batched`), memakai 10 citra uji nyata tetap (5 normal + 5 defek, `default_rng(42)`). Setiap sel menjalankan 20 iterasi *warmup* (dibuang) + 50 iterasi terukur (total 4.800 iterasi mentah), dengan sinkronisasi GPU (`torch.cuda.synchronize()`), `torch.cuda.Event` untuk tahap *backbone* dan `cdist`, `perf_counter` untuk total/preprocessing/H2D, serta pembersihan memori `gc.collect()` dan `torch.cuda.ipc_collect()` antar konfigurasi (diterapkan penuh pada *run 2* setelah audit menemukan artefak *reference cycle* hook VRAM pada *run 1* yang diarsipkan dan tidak digunakan).

---

## 3.6 Protokol Analisis Statistik dan Audit Sensitivitas

Seluruh inferensi statistik pada `EXP004` mengikuti rencana terkunci:
1. **Interval Kepercayaan 95%:** *Image-stratified paired bootstrap* dengan **2.000 resampel** (`seed=42`, 89 normal & 781 defek per resampel).
2. **Uji Hipotesis Berpasangan & Koreksi Multiplisitas:** Uji McNemar eksak dua sisi (normal untuk FPR; defek untuk FNR) dan uji *Wilcoxon signed-rank* dua sisi pada selisih skor berpasangan, diikuti koreksi **Holm–Bonferroni** per keluarga kontras (`shift_vs_own_ref` 42 kontras, `vs_M0_same_condition` 45 kontras, `ablation_vs_own_baseline` 90 kontras) $\times$ jenis uji $\times$ kelas.
3. **Sensitivitas Kalibrasi $\tau$:** Evaluasi pada empat kebijakan persentil validasi (`p90`, `p95`, `p97.5`, `p99`) dilengkapi **2.000 *bootstrap* validasi** (`seed=42`) untuk memetakan CI 95% $\tau$ dan variasi FPR uji pada $\tau$ hasil *bootstrap*.
4. **Sensitivitas *Repeated-Capture*:** Evaluasi ulang pada tiga populasi dari `group_membership.csv` (Reanalisis Final 12 Desember 2026): `S0_full` (870 = 89N/781D), `S3a_strong_exclusion_image` (eksklusi 15 normal uji terhubung latih $\to$ 74N/781D), dan `S3b_broad_exclusion_image` (eksklusi 99 citra uji $\to$ 25N/746D).
5. **Audit Independen QA:** Seluruh keluaran `EXP004` diaudit secara *read-only* terhadap integritas hash 875 berkas input, 100 berkas luaran di `SHA256_MANIFEST.json`, ketiadaan `NaN`/`Inf` pada tabel utama, serta rekomputasi independen skor, $\tau$, AUROC, bootstrap CI, McNemar, Wilcoxon, dan Holm.

---

## 3.7 Lingkungan Perangkat Keras dan Perangkat Lunak

Seluruh eksperimen `EXP004` dieksekusi dalam lingkungan terisolasi lokal yang tercatat di `manifests/environment_manifest.json`:
- **GPU:** NVIDIA GeForce RTX 3050 6GB Laptop GPU (VRAM 6.144 MiB, CUDA 12.1, cuDNN 9.1.0, driver 581.86).
- **CPU & RAM:** Prosesor Intel 12 core (`torch_num_threads = 8`), RAM sistem 19,78 GiB.
- **Perangkat Lunak:** Python 3.11.9 (`.venv` lokal), PyTorch `2.5.1+cu121`, OpenCV `5.0.0`, NumPy, Pandas, SciPy, scikit-learn, Pillow, dan Matplotlib. Penyimpanan skor mentah dilakukan pada format CSV dan NPZ berpresisi `float64`.
