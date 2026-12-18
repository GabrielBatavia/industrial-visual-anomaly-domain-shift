# BAB IV
# HASIL DAN PEMBAHASAN

> **Status Dokumen:** Draf Naskah Skripsi v1 (Berbasis Bukti Teraudit `EXP001`–`EXP004` dan Audit Independen `AUDIT_EXP004_2026-12-18.md`, verdict **`PASS WITH NOTES`**).  
> **Label Evaluasi Wajib:** Seluruh hasil pengujian pada 870 citra `test.csv` (`EXP003`, Reanalisis Final 12 Desember 2026, dan `EXP004`) merupakan **"Evaluasi Diagnostik-Eksploratori pada *Previously Exposed Test Set*"** — bukan validasi konfirmatori pada himpunan uji yang belum tersentuh (*untouched confirmatory holdout*) dan bukan jaminan performa lini produksi nyata. Angka desimal pada tabel mengikuti presisi berkas CSV/NPZ sumber.

---

## 4.1 Hasil Baseline, Reproduktibilitas, dan Audit Integritas (`EXP001` & `AUDIT002`)

Model baseline *Simplified PatchCore* (`M0_baseline_frozen`: `wide_resnet50_2` beku, `layer2+layer3` 1.536 dimensi, $K = 5.000$ *anchor* atau rasio efektif $1{,}395\%$ dari 358.400 *patch* latih, skor 1-NN $L_2$ murni) menghasilkan ambang batas kalibrasi validasi persentil ke-95 (dari 80 citra normal `validation.csv`) sebesar **$\tau_{\text{M0}} = 2.3677060485$**.

Pada kondisi bersih asli (`reference_1.00`, 870 citra uji: 89 normal dan 781 defek), baseline `M0` mencapai kinerja pemeringkatan yang sangat tinggi, namun sudah menunjukkan laju alarm palsu operasional di atas target nominal $5\%$:
- **AUROC:** `0.99734` (CI 95% `[0.9949, 0.9991]`), **Average Precision (AP):** `0.99970`.
- **FPR:** **`11.24%`** (`10/89` normal ditolak keliru; CI 95% `[5.62%, 18.01%]`).
- **FNR:** **`0.77%`** (`6/781` defek terlewat; CI 95% `[0.26%, 1.41%]`).
- ***Balanced Accuracy* (BA):** `0.9400` (`0.93998`), **Akurasi:** `0.98161`, **Precision:** `0.9873`, **Recall:** `0.9923`, dengan matriks konfusi `TN = 79, FP = 10, FN = 6, TP = 775`.

Verifikasi audit independen (`AUDIT002`) memastikan integritas teknis baseline:
1. **Reproduktibilitas Bitwise:** Inferensi ulang checkpoint `EXP001` menghasilkan `0` pembalikan prediksi (*max abs diff* $= 4.997 \times 10^{-6}$). Pembangunan ulang *memory bank* dari nol menghasilkan matriks `[5000, 1536]` yang **identik secara bitwise** (`max_abs_diff = 0.0`, `0` flip), dengan SHA-256 berkas checkpoint `78bd69899967330ea24dce9366a858022adeb7439f51430cf1a0499a3f7f9a8c`.
2. **Audit Duplikat Dekat & Peta Panas:** Tidak ditemukan duplikat eksak (*no detected exact-duplicate leakage*), tetapi teridentifikasi **15 kandidat kuat *repeated capture* lintas `train`–`test`** pada kelas normal ($\text{SSIM}_0$ hingga `0.9405`). Skala warna peta panas dibekukan dari 80 peta validasi normal (`vmin = 1.17`, `vmax = 3.79`) untuk menghilangkan bias normalisasi per-citra; karena tidak tersedia masker cacat tingkat piksel, peta panas hanya digunakan sebagai inspeksi deskriptif, bukan ukuran akurasi lokalisasi.

---

## 4.2 Hasil Analisis Bias Fotometrik Observasional (`EXP002`)

Investigasi `EXP002` menemukan adanya perbedaan kecerahan yang sangat nyata antara kelas normal dan defektif dalam dataset `casting_512x512`:
- Rerata intensitas global citra normal lebih terang sebesar $+10{,}40$ tingkat keabuan dibandingkan citra defektif (**`148.953 ± 9.064`** vs **`138.557 ± 8.568`**, *Cohen's d* $= 1.186$, uji Welch $p_{\text{Holm}} = 5.12 \times 10^{-79}$). Perbedaan serupa bertahan pada area *foreground* komponen (`180.53` vs `170.28`, $d = 0.959$).
- Sinyal pembaur fotometrik ini memungkinkan baseline sederhana `-mean_intensity` mencapai AUROC eksploratori `0.81925` tanpa melihat tekstur cacat sama sekali; namun pada ambang validasi persentil ke-95, baseline fotometrik tersebut lumpuh secara operasional (FNR `86.68%`, BA `56.10%`). Model referensi normal berbasis Mahalanobis `[brightness, contrast]` juga hanya menghasilkan AUROC `0.77788` (BA `61.47%`).
- Pada analisis korelasi terhadap skor PatchCore, korelasi gabungan negatif ($r = -0.1242$) merupakan artefak pembauran antar-kelas. Ketika dianalisis secara terpisah di dalam masing-masing kelas, **kontras (`std_intensity`) dan kecerahan *foreground* berkorelasi positif kuat dengan skor PatchCore** baik pada kelas normal ($r = +0.4256$, $n=89$) maupun kelas defektif ($r = +0.4139$, $n=781$).

Temuan `EXP002` memberi implikasi penting bagi interpretasi `EXP003`–`EXP004`: karena citra normal bawaan dataset lebih dekat ke batas atas rentang intensitas 8-bit (`255`), transformasi pencerahan multiplikatif ($\alpha > 1$) akan menjenuhkan piksel kelas normal jauh lebih cepat daripada kelas defektif.

---

## 4.3 Kerapuhan Baseline di Bawah Pergeseran Iluminasi Digital (`EXP003`, Phase 1/2, & Reanalisis Final)

Evaluasi berpasangan model beku `M0` (`tau = 2.367706`) pada 15 kondisi fotometrik digital (13.050 inferensi) mengungkap bahwa **sensitivitas cacat (FNR) selalu tetap $\le 0.90\%$ di seluruh 15 kondisi**, sedangkan kegagalan operasional muncul secara tajam dalam bentuk **ledakan laju alarm palsu (FPR)** melalui dua rezim berbeda (Tabel 4.1).

**Tabel 4.1 Ringkasan Kinerja Baseline Beku `M0` pada Kondisi Kunci `EXP003` (`n = 870`, 89 Normal / 781 Defek)**

| Kondisi Iluminasi | AUROC | FPR (%) | FNR (%) | BA | TN / FP / FN / TP | Kategori Perilaku |
| :--- | ---: | ---: | ---: | ---: | :--- | :--- |
| `reference_1.00` | 0.99734 | 11.24 | 0.77 | 0.9400 | 79 / 10 / 6 / 775 | Referensi |
| `brightness_0.60` | 0.99623 | **43.82** | 0.26 | 0.7796 | 50 / 39 / 2 / 779 | Rezim 1: Inflasi FP tanpa kolaps AUROC |
| `brightness_0.75` | 0.99737 | 19.10 | 0.51 | 0.9019 | 72 / 17 / 4 / 777 | Rezim 1: Inflasi FP moderat |
| `brightness_0.90` | 0.99735 | 8.99 | 0.64 | 0.9519 | 81 / 8 / 5 / 776 | Stabil |
| `brightness_1.10` | 0.87357 | **49.44** | 0.64 | 0.7496 | 45 / 44 / 5 / 776 | Transisi saturasi *highlight* |
| `brightness_1.25` | **0.49320** | **100.00** | 0.00 | 0.5000 | 0 / 89 / 0 / 781 | Rezim 2: Kolaps AUROC & penolakan trivial |
| `brightness_1.40` | **0.42535** | **100.00** | 0.00 | 0.5000 | 0 / 89 / 0 / 781 | Rezim 2: Kolaps AUROC & penolakan trivial |
| `gamma_0.70` | 0.99551 | 8.99 | 0.90 | 0.9506 | 81 / 8 / 7 / 774 | Stabil (tanpa *clipping*) |
| `gamma_1.40` | 0.99669 | 17.98 | 0.38 | 0.9082 | 73 / 16 / 3 / 778 | Inflasi FP ringan |
| `contrast_0.85` | 0.99842 | **3.37** | 0.77 | 0.9793 | 86 / 3 / 6 / 775 | Penurunan FP (kompresi kontras ringan) |
| `contrast_1.15` | 0.95098 | **80.90** | 0.13 | 0.5949 | 17 / 72 / 1 / 780 | Amplifikasi kontras & saturasi awal |
| `contrast_1.30` | **0.86799** | **100.00** | 0.00 | 0.5000 | 0 / 89 / 0 / 781 | Amplifikasi kontras ekstrem (trivial) |

### 4.3.1 Analisis Mekanistik dan Temuan Reanalisis Final (12 Desember 2026)
1. **Pemisahan Pemeringkatan dan Keputusan (*Outcome A*):** Pada `brightness_0.60`, AUROC bertahan pada `0.99623` ($\Delta\text{AUROC} = -0.001108$, CI 95% `[-0.003453, +0.000921]` — tidak membuktikan kesetaraan *ranking*), tetapi pergeseran skor citra normal sebesar $+0.11449$ ($p_{\text{Holm}} = 3.57 \times 10^{-15}$) mendorong 29 citra normal dari TN menjadi FP sehingga **$\Delta\text{FPR} = +32.58\text{ pp}$** (CI 95% `[22.47, 42.70]` pp; BA turun $-0.1604$). Reanalisis 12 Desember 2026 menegaskan bahwa arah inflasi FP bertahan pada seluruh rentang ketidakpastian kalibrasi $\tau$ validasi (*rounded-envelope*, karena skor validasi mentah tak terbulatkan dari `EXP001` tidak tersimpan sehingga rekonstruksi eksak berstatus `BLOCKED`), namun besarnya bergantung kuat pada $\tau$ (*calibration-supported observed range* `5.62–46.07 pp`).
2. **Dekomposisi *Moving Maximum* & Falsifikasi Terbatas *Hard Clipping* (Phase 1 & 2):**
   - Pengukuran Phase 1 menunjukkan perpindahan representasi *patch* 1.536-d yang nyata pada semua kondisi (misalnya median pergeseran $L_2$ pada `brightness_0.60` normal `0.97615`, dan melonjak pada `brightness_1.40` normal `1.82527` jauh melampaui defek `1.36819`).
   - Dekomposisi aljabar eksak Phase 2 ($\Delta S = A + B$) memperlihatkan bahwa pada `brightness_0.60` normal, lokasi *patch* maksimum berpindah pada `74.16%` citra dan **19 dari 29 FP baru membutuhkan kontribusi relokasi $B$** (median $A = +0.0308$, median $B = +0.0781$).
   - Kondisi `brightness_0.60` memiliki **`hard_clip_high = 0` dan `hard_clip_low = 0`**, namun tetap memicu 29 FP baru. Hal ini memberikan **falsifikasi terbatas** bahwa *hard clipping* bukan syarat perlu bagi seluruh inflasi FP. Sebaliknya, pada kondisi terang ekstrem (`brightness_1.40`), penghilangan *hard clipping* lewat kontrol kurva halus (`ctrl_b140_smooth`) memulihkan AUROC dari `0.42535` ke `0.84101`, tetapi FPR tetap `97.75%` — membuktikan bahwa pada pencerahan ekstrem, baik *clipping* maupun pergeseran distribusi intensitas bersama-sama berperan merusak keandalan ambang tetap.
3. **Peringatan atas FNR $0\%$ Trivial:** Pada `brightness_1.25`, `brightness_1.40`, dan `contrast_1.30`, FNR menjadi `0.00%` semata-mata karena model menolak **100% citra uji** (`FP = 89/89`, `BA = 0.5000`), sehingga FNR nol pada kondisi ini tidak boleh ditafsirkan sebagai ketahanan deteksi cacat.

---

## 4.4 Hasil Mitigasi Pra-Pemrosesan Fotometrik (`EXP004` Blok 1 — 15 Kondisi)

Sebelum eksekusi penuh `EXP004`, *smoke test* lulus `15/15` cek (`M0` mereproduksi `EXP003` `reference_1.00` dengan selisih maks `4.99e-7` dan `0` flip; determinisme *coreset* `seed=42` terverifikasi *bitwise*). Tabel 4.2 dan Tabel 4.3 merangkum kinerja keempat varian mitigasi pada 15 kondisi iluminasi.

**Tabel 4.2 Ringkasan Agregat `EXP004` Blok 1 Lintas 15 Kondisi (*Evaluasi Diagnostik-Eksploratori pada Previously Exposed Test Set*)**

| Varian Mitigasi | $\tau_{\text{p95}}$ (Val) | FPR Rata-Rata (%) | FPR Maks (%) | FNR Rata-Rata (%) | AUROC Rata-Rata | AUROC Min | BA Rata-Rata |
| :--- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| `M0_baseline_frozen` | 2.3677 | 38.13 | 100.00 | 0.46 | 0.9055 | 0.4254 | 0.8071 |
| **`M1_global_zscore_align`** | **2.4466** | **24.42** | 100.00 | 0.96 | **0.9390** | 0.5728 | **0.8731** |
| `M2_fg_masked_align` | 2.4099 | 45.69 | 100.00 | 0.50 | 0.9072 | **0.6022** | 0.7690 |
| `M3_clahe_controlled` | 2.6066 | 31.24 | 100.00 | 1.57 | 0.8700 | 0.2786 | 0.8360 |

**Tabel 4.3 Perbandingan FPR (%) dan AUROC per Kondisi pada 15 Kondisi Iluminasi (`EXP004` Blok 1)**

| Kondisi | M0 FPR (%) | M1 FPR (%) | M2 FPR (%) | M3 FPR (%) | M0 AUROC | M1 AUROC | M2 AUROC | M3 AUROC |
| :--- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| `reference_1.00` | 11.24 | **2.25** | 5.62 | 7.87 | 0.9973 | 0.9976 | **0.9982** | 0.9925 |
| `brightness_0.60` | 43.82 | **2.25** | 100.00 | 24.72 | 0.9962 | **0.9976** | 0.6139 | 0.9861 |
| `brightness_0.75` | 19.10 | **2.25** | 100.00 | 13.48 | 0.9974 | **0.9976** | 0.8823 | 0.9907 |
| `brightness_0.90` | 8.99 | **2.25** | 38.20 | 6.74 | 0.9974 | **0.9976** | 0.9884 | 0.9928 |
| `brightness_1.10` | 49.44 | **29.21** | 33.71 | 53.93 | 0.8736 | **0.9445** | 0.9421 | 0.8002 |
| `brightness_1.25` | 100.00 | 97.75 | 98.88 | 98.88 | 0.4932 | 0.6905 | **0.7020** | 0.3312 |
| `brightness_1.40` | 100.00 | 100.00 | 100.00 | 100.00 | 0.4254 | 0.5728 | **0.6022** | 0.2786 |
| `gamma_0.70` | 8.99 | **2.25** | 15.73 | 3.37 | 0.9955 | 0.9953 | **0.9966** | 0.9928 |
| `gamma_0.85` | 6.74 | **2.25** | 10.11 | 5.62 | 0.9971 | 0.9970 | 0.9952 | 0.9936 |
| `gamma_1.15` | 11.24 | **4.49** | 15.73 | 6.74 | 0.9974 | **0.9975** | 0.9947 | 0.9938 |
| `gamma_1.40` | 17.98 | **6.74** | 49.44 | 10.11 | 0.9967 | 0.9958 | 0.9705 | 0.9937 |
| `contrast_0.70` | 10.11 | **2.25** | 11.24 | 3.37 | 0.9983 | 0.9976 | 0.9971 | 0.9949 |
| `contrast_0.85` | 3.37 | **2.25** | 12.36 | 3.37 | 0.9984 | 0.9976 | 0.9951 | 0.9946 |
| `contrast_1.15` | 80.90 | **16.85** | 19.10 | 31.46 | 0.9510 | 0.9777 | **0.9831** | 0.9129 |
| `contrast_1.30` | 100.00 | 93.26 | **75.28** | 98.88 | 0.8680 | 0.9292 | **0.9472** | 0.8015 |

### 4.4.1 `M1` (*Global Z-Score Alignment*) sebagai Mitigasi Parsial Terbaik di Rentang Moderat
Sesuai aturan pemilihan terkunci, **`M1_global_zscore_align`** terpilih sebagai `Mbest` secara eksploratori dengan penurunan FPR rata-rata paling besar dan paling konsisten:
- **Perbaikan Agregat & Kondisi Bersih:** FPR rata-rata 15 kondisi turun sebesar `13.71 pp` dari **`38.13%`** (`M0`) menjadi **`24.42%`** (`M1`), AUROC rata-rata naik dari **`0.9055`** ke **`0.9390`**, dan *Balanced Accuracy* rata-rata meningkat dari **`0.8071`** ke **`0.8731`**. Pada kondisi bersih `reference_1.00`, FPR turun dari **`11.24%`** (`[5.62, 18.01%]`) menjadi **`2.25%`** (`[0.00, 5.62%]`, $\Delta\text{FPR} = -8.99\text{ pp}$ CI `[-16.85, -2.25]` pp; McNemar normal $p_{\text{raw}} = 0.0386$, $p_{\text{Holm}} = 1.0$) dengan kenaikan FNR yang sangat kecil dari `0.77%` (`6` FN) menjadi `1.15%` (`9` FN) dan AUROC tetap terjaga (`0.9976`).
- **Signifikansi Uji Berpasangan (McNemar + Holm):** `M1` menurunkan jumlah error normal pada 14 dari 15 kondisi (1 kondisi imbang di `brightness_1.40`), dan perbaikan tersebut **signifikan secara statistik setelah koreksi Holm–Bonferroni** pada empat kondisi pergeseran utama:
  - `brightness_0.60`: FPR `43.82% -> 2.25%` ($\Delta = -41.57\text{ pp}$ CI `[-52.81, -30.34]`, $p_{\text{Holm}} = 5.82 \times 10^{-9}$),
  - `brightness_0.75`: FPR `19.10% -> 2.25%` ($\Delta = -16.85\text{ pp}$ CI `[-25.84, -7.87]`, $p_{\text{Holm}} = 0.0255$),
  - `brightness_1.10`: FPR `49.44% -> 29.21%` ($\Delta = -20.22\text{ pp}$ CI `[-28.09, -12.36]`, $p_{\text{Holm}} = 2.75 \times 10^{-4}$),
  - `contrast_1.15`: FPR `80.90% -> 16.85%` ($\Delta = -64.04\text{ pp}$ CI `[-74.16, -53.93]`, $p_{\text{Holm}} = 8.95 \times 10^{-15}$).
- **Keamanan terhadap FNR:** Berdasarkan verifikasi audit terhadap `exp004_blok1_paired_tests_holm.csv`, `M1` memang sedikit menambah error defek pada **12 kondisi** (dan 3 kondisi sama: `brightness_1.25`, `brightness_1.40`, `contrast_1.30`), namun **tidak ada satu pun yang signifikan setelah koreksi Holm** ($p_{\text{Holm}} \ge 0.547$, terkecil `0.546875` pada `brightness_0.60`), dengan FNR rata-rata tetap di bawah $1\%$ (`0.96%`).

### 4.4.2 Batas Kegagalan Fisik di Saturasi Tinggi (`brightness >= 1.25`, `contrast 1.30`)
Keunggulan `M1` secara tegas bersifat **parsial pada rentang fotometrik moderat non-saturasi**. Pada tiga kondisi saturasi/kontras ekstrem, `M1` tetap mengalami kolaps operasional:
- `brightness_1.25`: FPR **`97.75%`** (AUROC `0.6905`, meski naik $+0.1973$ dari `M0`),
- `brightness_1.40`: FPR **`100.00%`** (AUROC `0.5728`, meski naik $+0.1475$ dari `M0`),
- `contrast_1.30`: FPR **`93.26%`** (AUROC `0.9292`).

Secara teoretis dan empiris, hal ini memperlihatkan **batas kegagalan fisik akibat *clipping***: begitu paparan berlebih atau penguatan kontras memotong intensitas piksel ke batas jenuh `[0, 1]`, sinyal masukan permukaan logam telah hilang secara permanen (*irreversible information loss*). Penyelarasan statistik global (`M1`) hanya dapat memulihkan pergeseran afin yang belum terpotong, tetapi tidak mungkin merekonstruksi gradien tekstur yang sudah rata di nilai saturasi `1.0`.

### 4.4.3 Bukti Komparatif Kegagalan Desain `M2` dan `M3`
Kegagalan `M2` dan `M3` memberikan pelajaran desain yang penting bagi rekayasa pra-pemrosesan deteksi anomali:
1. **Kerapuhan Ambang Tetap pada `M2` (*Foreground-Masked Alignment*):** Karena masker *foreground* memakai ambang Otsu tetap dari data latih bersih (`116/255`), ketika citra digelapkan (`brightness_0.60`), area piksel di atas ambang tersebut menyusut hingga di bawah batas aman $5\%$ pada **153 dari 870 citra (17.59%)** (`0` *fallback* di validasi dan 14 kondisi lain). *Guard fallback* yang menerapkan statistik global ke target *foreground* justru mendorong distribusi fitur menjauhi *memory bank* `M2` (fraksi *clip-low* rata-rata `0.3868`), meruntuhkan `brightness_0.60` menjadi **FPR `100.00%` dan AUROC `0.6139`** (serta `brightness_0.75` FPR `100.00%`, AUROC `0.8823`). Akibatnya, FPR rata-rata 15 kondisi `M2` justru memburuk menjadi **`45.69%`** (lebih buruk dari `M0` `38.13%`).
2. **Distorsi Tekstur Mikro oleh `M3` (CLAHE Terkontrol):** Meskipun `M3` menurunkan FPR rata-rata ke `31.24%`, pemerataan histogram lokal CLAHE mengubah tekstur permukaan logam dan memperkuat *noise* latar/permukaan yang justru menjadi sinyal utama fitur *patch* PatchCore. Akibatnya, `M3` menghasilkan **AUROC rata-rata terendah (`0.8700`, minimum `0.2786` di `brightness_1.40`)** dan **FNR rata-rata tertinggi (`1.57%`; `2.05%` pada `reference_1.00`)**, bahkan memperburuk AUROC maupun FPR pada `brightness_1.10` dibandingkan baseline `M0`.

---

## 4.5 Hasil *Ablation* Komponen PatchCore (`EXP004` Blok 2 — 9 Kondisi Terkunci)

> **Catatan Cakupan Wajib:** Sesuai aturan gerbang *smoke test* ($>240$ detik/varian), Blok 2 hanya mengevaluasi **9 dari 15 kondisi iluminasi** (`reference_1.00`, `brightness_0.60`, `1.10`, `1.25`, `gamma_0.70`, `1.40`, `contrast_0.85`, `1.15`, `1.30`). Oleh karena itu, angka rata-rata `M0` (`46.19%`) dan `M1` (`28.09%`) pada Tabel 4.4 dihitung pada 9 kondisi yang sama dan tidak boleh dibandingkan langsung dengan angka rata-rata 15 kondisi pada Tabel 4.2.

**Tabel 4.4 Ringkasan *Ablation* `EXP004` Blok 2 Lintas 9 Kondisi Terkunci (*Evaluasi Diagnostik-Eksploratori*)**

| Peran | Varian | $\tau_{\text{p95}}$ | FPR Rata-Rata (%) | FPR Ref (%) [CI 95%] | FNR Rata-Rata (%) | AUROC Rata-Rata | AUROC Ref | BA Rata-Rata |
| :--- | :--- | ---: | ---: | :--- | ---: | ---: | ---: | ---: |
| Baseline A | `M0_baseline_frozen` | 2.3677 | 46.19 | 11.24 `[5.62, 18.01]` | 0.43 | 0.9078 | 0.9973 | 0.7669 |
| Ablation A1 | `M0_layer2_K5000` | 1.5188 | 40.70 | 3.37 `[0.00, 7.87]` | 1.14 | 0.8645 | 0.9960 | 0.7908 |
| Ablation A2 | `M0_layer3_K5000` | 1.9260 | 24.59 | 3.37 `[0.00, 7.87]` | 1.85 | **0.9609** | 0.9980 | 0.8678 |
| Ablation A3 | `M0_layer23_K1000` | 2.8919 | 33.08 | 3.37 `[0.00, 7.87]` | 6.52 | 0.8944 | 0.9765 | 0.8020 |
| Ablation A4 | `M0_layer23_K10000` | 2.2776 | 37.08 | 6.74 `[2.25, 12.36]` | 0.58 | 0.9091 | 0.9983 | 0.8117 |
| Ablation A5 | `M0_b9_K5000` | 2.1390 | 47.07 | 12.36 `[5.62, 19.10]` | 0.43 | 0.9047 | 0.9974 | 0.7625 |
| Baseline B | `M1_global_zscore_align` | 2.4466 | 28.09 | 2.25 `[0.00, 5.62]` | 0.91 | 0.9473 | 0.9976 | 0.8550 |
| Ablation B3 | `M1_layer2_K5000` | 1.5377 | 29.71 | 3.37 `[0.00, 6.74]` | 1.27 | 0.9452 | 0.9970 | 0.8451 |
| **Ablation B4** | **`M1_layer3_K5000`** | **1.8974** | **24.09** | **1.12 `[0.00, 3.37]`** | **1.39** | **0.9558** | **0.9981** | **0.8726** |
| Ablation B5 | `M1_layer23_K1000` | 2.8594 | 31.46 | 6.74 `[2.25, 12.36]` | 2.89 | 0.9194 | 0.9862 | 0.8283 |
| Ablation B6 | `M1_layer23_K10000` | 2.2793 | 29.21 | 2.25 `[0.00, 5.62]` | 0.65 | 0.9537 | **0.9989** | 0.8507 |
| Ablation B2 | `M1_b9_K5000` | 2.2099 | 29.21 | 3.37 `[0.00, 7.87]` | 0.84 | 0.9432 | 0.9976 | 0.8497 |

Tiga temuan arsitektural kunci muncul secara konsisten dari Tabel 4.4:
1. **Keunggulan Ketahanan `layer3` dan Sinergi Deskriptif `M1 + layer3` (`B4`):**
   - Fitur lapisan lebih dalam (`layer3`) jauh lebih tahan terhadap pergeseran kontras dan kecerahan dibandingkan `layer2` maupun penggabungan `layer2+layer3`. Di bawah `M0`, `A2` (`layer3`) menurunkan FPR rata-rata 9 kondisi dari `46.19%` ke `24.59%` (misalnya `contrast_1.15` turun drastis `80.90% -> 7.87%`, $p_{\text{Holm}} = 4.88 \times 10^{-18}$; `brightness_1.10` `49.44% -> 23.60%`, $p_{\text{Holm}} = 1.98 \times 10^{-5}$) dan menaikkan AUROC rata-rata dari `0.9078` ke `0.9609`, namun membayar dengan kenaikan FNR signifikan di `reference_1.00` (`3.07%`, McNemar defek $p_{\text{Holm}} = 0.00304$).
   - Ketika dipadukan dengan `M1`, **`B4` (`M1 + layer3 + K=5000 + 1-NN`)** secara deskriptif mencatat FPR rata-rata terendah (**`24.09%`**) dan AUROC rata-rata tertinggi di blok `M1` (**`0.9558`**), dengan FPR bersih **`1.12%`** (`[0.00, 3.37%]`), AUROC bersih **`0.9981`**, `brightness_1.10` FPR `14.61%` (signifikan lebih rendah dari `M1`, $p_{\text{Holm}} = 0.0198$), `contrast_1.15` FPR `7.87%`, serta FNR referensi `1.79%` (`14` FN vs `9` FN pada `M1`; tidak signifikan pasca-Holm). Namun demikian, **bahkan `B4` tetap kolaps pada saturasi berat** (`brightness_1.25` FPR `97.75%`, AUROC `0.7225`; `contrast_1.30` FPR `82.02%`), menguatkan kesimpulan bahwa *clipping* merupakan batas fisik sinyal masukan. Selain itu, karena tidak ada aturan pemilihan "ablation terbaik" yang dikunci sebelum melihat test set terekspos, status `B4` bersifat deskriptif-eksploratori.
2. **Efek Ukuran *Coreset* $K$:**
   - Memperkecil kapasitas bank ke `K = 1000` (`A3`/`B5`) mengorbankan sensitivitas cacat secara berat: FNR rata-rata melonjak ke **`6.52%`** (`A3`) dan **`2.89%`** (`B5`), dengan `reference_1.00` FNR masing-masing `10.12%` dan `3.71%` (signifikan McNemar defek pasca-Holm di 7 dan 6 kondisi).
   - Memperbesar kapasitas ke `K = 10000` (`A4`/`B6`) memaksimalkan AUROC bersih (`0.9983` / `0.9989`) dan menjaga FNR sangat rendah (`0.58%` / `0.65%`), tetapi tidak menurunkan FPR pergeseran melebihi `K = 5000` (`B6` `29.21%` vs `M1` `28.09%` / `B4` `24.09%`).
3. **Hasil Negatif Penting — *Density Reweighting* `b = 9` Tidak Mengatasi Pergeseran Fotometrik:**
   - Setelah $\tau$ dikalibrasi ulang pada validasi normal, penambahan pembobotan densitas lokal `b = 9` (Roth et al., 2022, Persamaan 7) **tidak memberikan perbaikan** pada ketahanan fotometrik dibandingkan 1-NN $L_2$ murni: `A5` mencatat FPR rata-rata `47.07%` / AUROC `0.9047` (vs `M0` `46.19%` / `0.9078`), sedangkan `B2` mencatat FPR `29.21%` / AUROC `0.9432` (vs `M1` `28.09%` / `0.9473`), dengan **0 kontras McNemar normal yang signifikan setelah Holm**. Hasil negatif ini bernilai ilmiah tinggi karena membuktikan secara empiris bahwa kerapuhan fotometrik PatchCore bukan disebabkan oleh penyederhanaan rumus skor dari $b=9$ ke 1-NN $L_2$, melainkan bersumber dari pergeseran representasi fitur dan kalibrasi batas keputusan.

---

## 4.6 Profil Biaya Komputasi: Latensi dan VRAM (`EXP004` Blok 3 — Tahap-2 PatchCore RoI Terisolasi)

> **Label Isolasi Wajib:** Hasil pada bagian ini merupakan **profil biaya komputasi tahap-2 (PatchCore RoI) terisolasi** menggunakan 10 citra uji nyata tetap pada RTX 3050 Laptop 6GB (`96/96` sel berstatus `ok`, *run 2* bersih pasca-patch pelepasan memori *reference cycle*). Angka ini **BUKAN** akurasi deteksi multi-objek YOLO; tidak ada detektor objek yang diinstal maupun diukur.

**Tabel 4.5 Profil Latensi Median (ms), p95, *Throughput*, dan Puncak VRAM (`EXP004` Blok 3, `K = 5.000` & `N = 10` Batched)**

| Konfigurasi (`K`, Mode, `N`) | Mitigasi | Median Total (ms) | p95 (ms) | Throughput (RoI/s) | Preproc CPU (ms) | Backbone GPU (ms) | `cdist` GPU (ms) | Peak VRAM Alloc / Reserved (MiB) |
| :--- | :--- | ---: | ---: | ---: | ---: | ---: | ---: | :--- |
| `K=5000`, Seq `N=1` | `M0` | 38.64 | 53.76 | 25.88 | 14.46 | — | — | 374.27 / 424.0 |
| `K=5000`, Seq `N=1` | `M1` | 47.60 | 57.90 | 21.01 | 24.31 | — | — | 374.27 / 424.0 |
| `K=5000`, Seq `N=10` | `M0` | 396.76 | 430.50 | 25.20 | 149.47 | 169.35 | 65.14 | — |
| `K=5000`, **Batched `N=10`** | **`M0`** | **325.84** | **350.78** | **30.69** | 151.00 | 102.61 | 67.86 | 581.63 / 682.0 |
| `K=5000`, **Batched `N=10`** | **`M1`** | **435.00** | **485.16** | **22.99** | 261.94 | 100.65 | 67.93 | 581.63 / 682.0 |
| `K=5000`, Batched `N=10` | `M2` | 516.53 | 604.24 | 19.36 | 330.81 | 110.72 | 73.78 | 581.63 / 682.0 |
| `K=5000`, Batched `N=10` | `M3` | 467.69 | 534.16 | 21.38 | 281.85 | 107.53 | 71.11 | 581.63 / 682.0 |
| `K=1000`, Batched `N=10` | `M0` / `M1` | 268.98 / 375.59 | 293.55 / 405.76 | 37.18 / 26.62 | 153.26 / 254.36 | 94.83 / 100.47 | 16.70 / 17.67 | 476.58 / 672.0 |
| `K=10000`, Batched `N=10` | `M0` / `M1` | 399.10 / 502.07 | 428.57 / 528.75 | 25.06 / 19.92 | 161.96 / 262.58 | 105.93 / 103.27 | 131.34 / 130.36 | **716.74 / 932.0** |

Tiga karakteristik biaya komputasi yang terukur pada RTX 3050 Laptop 6GB adalah:
1. **Efisiensi *Batching* vs *Sequential*:** Pemrosesan *batched* mulai menguntungkan pada $N \ge 2$; pada $N=10$, `K=5000`, *batching* mempercepat `M0` sebesar **`1.22x`** (`396.76 ms -> 325.84 ms`, `30.69 RoI/s`) dan `M1` sebesar **`1.17x`** (`507.22 ms -> 435.00 ms`, `22.99 RoI/s`), terutama karena penghematan waktu *backbone* GPU (`169.35 -> 102.61 ms` pada `M0`).
2. **Dominasi *Overhead* Pra-Pemrosesan CPU:** Penambahan mitigasi `M1` meningkatkan latensi total sekitar `+23%` pada `N=1` sequential (`38.64 -> 47.60 ms`) dan `+33.5%` pada `N=10` batched (`325.84 -> 435.00 ms`), hampir seluruhnya berasal dari pra-pemrosesan CPU (NumPy/PIL: `151.00 -> 261.94 ms`), sedangkan waktu *backbone* dan `cdist` GPU tetap hampir identik. Peningkatan `K` dari `1.000` ke `10.000` menaikkan waktu `cdist` hampir linier (`16.70 -> 67.86 -> 131.34 ms` pada `M0` `N=10` batched).
3. **Konsumsi VRAM Rendah:** Puncak VRAM tervalidasi pada seluruh 96 konfigurasi benchmark (*run 2*) hanya mencapai **`716.74 MiB` *allocated* / `932.0 MiB` *reserved*** pada `K=10.000` (puncak *smoke test* saat memuat model beserta seluruh citra uji tercatat `1.207,1 / 2.026,0 MiB`), jauh di bawah kapasitas 6.144 MiB RTX 3050 Laptop 6GB tanpa satu pun kegagalan OOM.

---

## 4.7 Analisis Sensitivitas Kalibrasi $\tau$ dan *Repeated-Capture* (`S0 / S3a / S3b`)

### 4.7.1 Sensitivitas Kebijakan Ambang $\tau$ (`p90`–`p99` & 2.000 *Bootstrap* Validasi)
Tabel 4.6 menyajikan hasil sensitivitas kebijakan $\tau$ beserta nilai rata-rata FPR hasil 2.000 *bootstrap* validasi yang telah diselaraskan dengan koreksi Audit QA (`AUDIT_EXP004_2026-12-18.md` §2.1).

**Tabel 4.6 Sensitivitas Kebijakan $\tau$ (`p90`–`p99`) dan Rata-Rata FPR pada $\tau$ *Bootstrap* Validasi (`p95`, 2.000 Resampel)**

| Varian | FPR Rata-Rata 15 Kond (`p90` / `p95` / `p97.5` / `p99`) (%) | FNR Rata-Rata 15 Kond (`p95` / `p99`) (%) | CI 95% $\tau_{\text{p95}}$ (Val Bootstrap) | Rata-Rata FPR pada $\tau_{\text{p95}}$ Bootstrap — **`reference_1.00`** | Rata-Rata FPR pada $\tau_{\text{p95}}$ Bootstrap — **Lintas 15 Kondisi** |
| :--- | :--- | :--- | :--- | ---: | ---: |
| `M0` | 45.69 / 38.13 / 34.46 / 24.64 | 0.46 / 2.18 | `[2.32936, 2.48583]` | `0.1174` (11.74%) | `0.3936` (39.36%) |
| **`M1`** | **29.66 / 24.42 / 23.90 / 22.02** | **0.96 / 2.65** | `[2.38864, 2.49034]` | **`0.0328` (3.28%)** | **`0.2534` (25.34%)** |
| `M2` | 52.96 / 45.69 / 44.34 / 41.72 | 0.50 / 0.73 | `[2.35159, 2.43889]` | `0.0702` (7.02%) | `0.4690` (46.90%) |
| `M3` | 37.98 / 31.24 / 26.67 / 23.60 | 1.57 / **10.22** | `[2.55926, 2.77243]` | `0.0752` (7.52%) | `0.3124` (31.24%) |

Keunggulan peringkat `M1` bertahan di seluruh empat kebijakan $\tau$ (`p90`–`p99`) maupun di bawah variasi *bootstrap* $\tau$ validasi (rata-rata FPR lintas 15 kondisi `M1` `25.34%` vs `M0` `39.36%`). Menaikkan $\tau$ ke `p99` memang menurunkan FPR `M3` (`23.60%`) dan `M0` (`24.64%`), tetapi menyebabkan lonjakan FNR yang tidak aman pada `M3` (`10.22%`, menurunkan BA dari `0.8360` ke `0.8309`).

### 4.7.2 Sensitivitas Eksklusi Kandidat *Repeated-Capture* (`S0 / S3a / S3b`)
Pola peringkat FPR (`M1` terbaik, disusul `M3`, `M0`, dan `M2` terburuk) serta peringkat AUROC (`M1` tertinggi) tetap stabil pada seluruh skenario eksklusi kandidat duplikat dekat lintas `train`–`test`:
- **`S0_full` (89N / 781D):** FPR rata-rata 15 kondisi `M1` **`24.42%`** vs `M0` `38.13%` (`M3` `31.24%`, `M2` `45.69%`); AUROC `M1` **`0.9390`** vs `M0` `0.9055`.
- **`S3a_strong_exclusion_image` (74N / 781D — eksklusi 15 normal terhubung latih):** FPR rata-rata `M1` **`23.69%`** vs `M0` `38.56%`; AUROC `M1` **`0.9434`** vs `M0` `0.9102`; pada `reference_1.00`, FPR `M1` **`1.35%`** (`[0.00, 4.05%]`) vs `M0` `13.51%` (`[6.76, 21.62%]`).
- **`S3b_broad_exclusion_image` (25N / 746D — eksklusi 99 citra uji):** FPR rata-rata `M1` **`26.67%`** vs `M0` `41.87%`; AUROC `M1` **`0.9355`** vs `M0` `0.9003`; pada `reference_1.00`, FPR `M1` `4.00%` (`[0.00, 12.00%]`) vs `M0` `16.00%` (`[4.00, 32.00%]`). Karena `S3b` hanya menyisakan **25 citra normal** (1 citra = $4{,}0\text{ pp}$ FPR), interval kepercayaannya lebar sehingga angka `S3b` diperlakukan murni sebagai indikasi konsistensi arah, bukan estimasi berpresisi tinggi.

---

## 4.8 Sintesis Pembahasan, Integritas Audit, dan Keterbatasan Penelitian

Secara terpadu, rangkaian bukti `EXP001`–`EXP004` menjawab keempat rumusan masalah dengan satu narasi ilmiah yang koheren:
1. **Mengapa PatchCore beku rapuh terhadap variasi fotometrik (`RQ1`):** Bukan karena model kehilangan kemampuan membedakan cacat di kondisi peredupan non-saturasi, melainkan karena pergeseran aktivasi fitur (`Phase 1`) dan relokasi *patch* maksimum (`Phase 2`) mendorong skor citra normal melampaui ambang batas $\tau$ yang dibekukan. Sebaliknya, pada pencerahan berlebih dan kontras ekstrem, ketimpangan kecerahan bawaan dataset (`EXP002`) mempercepat *highlight clipping* pada citra normal hingga meruntuhkan pemeringkatan AUROC.
2. **Mengapa `M1 + layer3` efektif di rentang moderat tetapi kolaps di saturasi tinggi (`RQ2` & `RQ3`):** `M1` membatalkan pergeseran skala/geseran afin intensitas global tanpa mengubah struktur tekstur mikro (berbeda dari CLAHE `M3`) dan tanpa bergantung pada ambang *foreground* statis (berbeda dari `M2`), sementara `layer3` menyediakan representasi semantik berbidang reseptif lebih luas yang lebih tahan terhadap variasi kontras lokal daripada `layer2`. Namun, saat *clipping* menghilangkan sinyal input secara permanen (`brightness >= 1.25`, `contrast 1.30`), baik pra-pemrosesan pasca-akuisisi (`M1`) maupun fitur lebih dalam (`layer3`) tidak mampu memulihkan informasi yang sudah hilang. Sementara itu, hasil negatif *density reweighting* `b=9` menegaskan bahwa perbaikan formula skoring *nearest-neighbor* semata tidak mengatasi akar persoalan pergeseran representasi fotometrik.
3. **Keandalan Audit dan Keterbatasan Wajib (`RQ4`):** Audit independen QA terhadap `EXP004` memberikan putusan **`PASS WITH NOTES`** (`875/875` berkas input tidak berubah, `100/100` berkas luaran cocok SHA-256, `0` `NaN`/`Inf` pada tabel metrik utama, dan rekomputasi independen skor/statistik cocok hingga batas presisi ekspor). Lima catatan minor dokumentasi pada laporan teknis `EXP004` (termasuk perbaikan pelabelan tabel *bootstrap* `§7.2` dan jumlah kondisi defek `12` di `§3.6`) telah sepenuhnya dikoreksi pada Bab IV ini.

Meskipun demikian, penelitian ini tetap memiliki **enam keterbatasan utama** yang membatasi generalisasi kesimpulan:
1. **Status *Previously Exposed Test Set*:** Seluruh pengujian `EXP003`–`EXP004` (termasuk pemilihan `Mbest = M1` dan observasi `B4`) menggunakan 870 citra `test.csv` yang sama, sehingga bersifat **diagnostik-eksploratori**, bukan validasi konfirmatori *untouched*.
2. **Perturbasi Digital vs Pencahayaan Fisik Nyata:** Operator digital tidak mereplikasi spektrum lampu fisik, arah bayangan tiga dimensi, pantulan spekular optik nyata, maupun *auto-exposure* kamera pabrik (berbeda dari skenario akuisisi fisik pada Heckler-Kram et al., 2025).
3. **Ketiadaan ID Komponen Fisik dan Masker Lokalisasi:** Independensi komponen fisik sejati belum dapat dibuktikan (sehingga dipakai uji sensitivitas *heuristic* `S3a`/`S3b` dengan keterbatasan $n=25$ normal pada `S3b`), dan akurasi lokalisasi cacat tingkat piksel belum dapat diukur.
4. **Cakupan Blok 2 (`9/15` Kondisi):** Enam kondisi lain (`brightness_0.75`, `0.90`, `1.40`, `gamma_0.85`, `1.15`, `contrast_0.70`) belum diukur pada *ablation* Blok 2.
5. **Ketidaklengkapan Skor Validasi Unrounded Asli `EXP001`:** Rekonstruksi eksak 80 skor validasi mentah `EXP001` berstatus `BLOCKED` pada Reanalisis Final 12 Desember 2026 (walaupun verifikasi ulang `val_scores_float64.npz` pada `EXP004` cocok persis dengan `tau` beku `EXP001`).
6. **Cakupan Komputasi Tahap-2 Terisolasi:** Blok 3 tidak mengukur detektor multi-objek (seperti YOLO) maupun latensi *end-to-end* pada adegan multi-komponen, dan dilakukan pada GPU laptop bersama non-RTOS sehingga angka latensi bersifat indikatif perangkat.
