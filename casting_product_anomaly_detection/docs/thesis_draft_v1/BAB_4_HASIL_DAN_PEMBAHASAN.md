# BAB IV
# HASIL DAN PEMBAHASAN

> **Status Dokumen:** Draf Naskah Skripsi v1.2 (19 Desember 2026; Berbasis Bukti Teraudit 3 Tahap `EXP001`–`EXP005`, Audit Independen `AUDIT_EXP004_2026-12-18.md`, `AUDIT_EXP005_2026-12-18.md`, `AUDIT_THESIS_DRAFT_V1_1_2026-12-18.md`, serta Re-analisis *Read-Only* `REANALYSIS_EXP005_FNR_AT_FPR_2026-12-19.md`).  
> **Label Evaluasi Wajib:** Seluruh hasil pengujian pada 870 citra `test.csv` pada `EXP003`–`EXP004` berstatus **"Evaluasi Diagnostik-Eksploratori pada *Previously Exposed Test Set*"**, seluruh hasil `EXP005` berstatus **"Simulasi Adaptasi Terkontrol — Evaluasi Diagnostik-Eksploratori pada *Previously Exposed Test Set* ($n = 870$)"**, dan analisis titik operasi `FNR@FPR<=5%`/`10%` (§4.8.3) berstatus **"Rekomputasi *Read-Only* Skor Tersimpan (bukan reproduksi inferensi baru)"** — bukan validasi konfirmatori *untouched* dan bukan jaminan performa lini produksi nyata. Angka desimal pada tabel merujuk langsung pada CSV/NPZ sumber teraudit.

---

## 4.1 Hasil Baseline, Reproduktibilitas, dan Audit Integritas (`EXP001` & `AUDIT002`)

Model baseline *Simplified PatchCore* (`M0_baseline_frozen`: `wide_resnet50_2` beku, `layer2+layer3` 1.536 dimensi, $K = 5.000$ *anchor* atau rasio efektif $1{,}395\%$ dari 358.400 *patch* latih, skor 1-NN $L_2$ murni) menghasilkan ambang batas kalibrasi validasi persentil ke-95 (dari 80 citra normal `validation.csv`) sebesar **$\tau_{\text{M0}} = 2.3677060485$**.

Pada kondisi bersih asli (`reference_1.00`, 870 citra uji: 89 normal dan 781 defek), baseline `M0` mencapai kinerja pemeringkatan yang sangat tinggi, namun sudah menunjukkan laju alarm palsu operasional di atas target nominal $5\%$:
- **AUROC:** `0.99734` (CI 95% `[0.9949, 0.9991]`), **Average Precision (AP):** `0.99970`.
- **FPR:** **`11.24%`** (`10/89` normal ditolak keliru; CI 95% `[5.62%, 18.01%]`). Laju alarm palsu yang melampaui dua kali target nominal kalibrasi `p95` (`5%`) ini bersumber dari **varians ekor distribusi sampel terbatas** antara himpunan validasi ($n_{\text{val}} = 80$) dan normal uji ($n_{\text{test,norm}} = 89$): verifikasi langsung pada skor tersimpan menunjukkan **`val_p95 = 2.3677 < test_norm_p95 = 2.4046`**, sehingga ambang kalibrasi jatuh tepat di bawah `test_norm_p90` (`2.3713`). Ketidakpastian estimasi kuantil ekor pada ukuran validasi terbatas ini juga tercermin pada *bootstrap* $\tau$ Tabel 4.6 (`FPR` rata-rata `11.74%`).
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
- Pada analisis korelasi terhadap skor PatchCore (`correlation_results.csv`), korelasi gabungan negatif ($r = -0.1242$) merupakan artefak pembauran antar-kelas. Ketika dianalisis secara terpisah di dalam masing-masing kelas, **kontras (`std_intensity`) berkorelasi positif kuat dengan skor PatchCore** baik pada kelas normal ($r = +0.4256$, $n=89$) maupun kelas defektif ($r = +0.4139$, $n=781$); demikian pula **kecerahan *foreground* (`fg_mean_intensity`)** menunjukkan korelasi positif kuat secara terpisah pada kelas normal ($r = +0.4121$, $n=89$) maupun kelas defektif ($r = +0.3932$, $n=781$).

Temuan `EXP002` memberi implikasi penting bagi interpretasi `EXP003`–`EXP005`: karena citra normal bawaan dataset lebih dekat ke batas atas rentang intensitas 8-bit (`255`), transformasi pencerahan multiplikatif ($\alpha > 1$) akan menjenuhkan piksel kelas normal jauh lebih cepat daripada kelas defektif.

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

## 4.4 Hasil Mitigasi Pra-Pemrosesan *Zero-Shot* (`EXP004` Blok 1 — 15 Kondisi)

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
- **Perbaikan Agregat & Kondisi Bersih:** FPR rata-rata 15 kondisi turun sebesar `13.71 pp` dari **`38.13%`** (`M0`) menjadi **`24.42%`** (`M1`), AUROC rata-rata naik dari **`0.9055`** ke **`0.9390`**, dan *Balanced Accuracy* rata-rata meningkat dari **`0.8071`** ke **`0.8731`**. Pada kondisi bersih `reference_1.00`, FPR turun dari **`11.24%`** (`[5.62, 18.01%]`) menjadi **`2.25%`** (`[0.00, 5.62%]`, $\Delta\text{FPR} = -8.99\text{ pp}$ CI `[-16.85, -2.25]` pp; McNemar normal $p_{\text{raw}} = 0.0386$, $p_{\text{Holm}} = 1.0$) dengan kenaikan FNR kecil dari `0.77%` (`6` FN) menjadi `1.15%` (`9` FN) dan AUROC tetap terjaga (`0.9976`). Sebagai catatan kritis kalibrasi sampel terbatas, penurunan FPR bersih `M1` turut terbantu oleh posisi ekor distribusi validasi `M1` (**`val_p95 = 2.4466 > test_norm_p95 = 2.4090`**), berlawanan dengan `M0` (`2.3677 < 2.4046`).
- **Signifikansi Uji Berpasangan (McNemar + Holm):** `M1` menurunkan jumlah error normal pada 14 dari 15 kondisi (1 kondisi imbang di `brightness_1.40`), dan perbaikan tersebut **signifikan pasca-Holm** pada empat kondisi utama:
  - `brightness_0.60`: FPR `43.82% -> 2.25%` ($\Delta = -41.57\text{ pp}$ CI `[-52.81, -30.34]`, $p_{\text{Holm}} = 5.82 \times 10^{-9}$),
  - `brightness_0.75`: FPR `19.10% -> 2.25%` ($\Delta = -16.85\text{ pp}$ CI `[-25.84, -7.87]`, $p_{\text{Holm}} = 0.0255$),
  - `brightness_1.10`: FPR `49.44% -> 29.21%` ($\Delta = -20.22\text{ pp}$ CI `[-28.09, -12.36]`, $p_{\text{Holm}} = 2.75 \times 10^{-4}$),
  - `contrast_1.15`: FPR `80.90% -> 16.85%` ($\Delta = -64.04\text{ pp}$ CI `[-74.16, -53.93]`, $p_{\text{Holm}} = 8.95 \times 10^{-15}$).
- **Keamanan terhadap FNR:** Berdasarkan verifikasi audit terhadap `exp004_blok1_paired_tests_holm.csv`, `M1` sedikit menambah error defek pada **12 kondisi** (dan 3 kondisi sama: `brightness_1.25`, `brightness_1.40`, `contrast_1.30`), namun **tidak ada satu pun yang signifikan pasca-Holm** ($p_{\text{Holm}} \ge 0.547$, terkecil `0.546875` pada `brightness_0.60`), dengan FNR rata-rata tetap di bawah $1\%$ (`0.96%`).

### 4.4.2 Batas Kegagalan Fisik di Saturasi Tinggi (`brightness >= 1.25`, `contrast 1.30`)
Keunggulan `M1` secara tegas bersifat **parsial pada rentang fotometrik moderat non-saturasi**. Pada tiga kondisi saturasi/kontras ekstrem, `M1` tetap mengalami kolaps operasional:
- `brightness_1.25`: FPR **`97.75%`** (AUROC `0.6905`, meski naik $+0.1973$ dari `M0`),
- `brightness_1.40`: FPR **`100.00%`** (AUROC `0.5728`, meski naik $+0.1475$ dari `M0`),
- `contrast_1.30`: FPR **`93.26%`** (AUROC `0.9292`).

Hal ini memperlihatkan **batas kegagalan fisik akibat *clipping***: begitu paparan berlebih atau penguatan kontras memotong intensitas piksel ke batas jenuh `[0, 1]`, sinyal masukan permukaan logam hilang secara permanen (*irreversible information loss*). Penyelarasan statistik global (`M1`) hanya memulihkan pergeseran afin non-jenuh, tetapi tidak mampu merekonstruksi gradien tekstur yang telah rata di nilai saturasi `1.0`.

### 4.4.3 Bukti Komparatif Kegagalan Desain `M2` dan `M3`
1. **Kerapuhan Ambang Tetap pada `M2` (*Foreground-Masked Alignment*):** Karena masker *foreground* memakai ambang Otsu tetap dari data latih bersih (`116/255`), peredupan `brightness_0.60` menyusutkan area *foreground* di bawah $5\%$ pada **153 dari 870 citra (17.59%)**. *Guard fallback* justru mendorong distribusi fitur menjauhi *memory bank* `M2` (fraksi *clip-low* rata-rata `0.3868`), meruntuhkan `brightness_0.60` menjadi **FPR `100.00%` dan AUROC `0.6139`** (serta `brightness_0.75` FPR `100.00%`), sehingga FPR rata-rata 15 kondisi memburuk menjadi **`45.69%`** (lebih buruk dari `M0` `38.13%`).
2. **Distorsi Tekstur Mikro oleh `M3` (CLAHE Terkontrol):** Meskipun menurunkan FPR rata-rata ke `31.24%`, pemerataan histogram lokal CLAHE mengubah tekstur permukaan logam dan memperkuat *noise* lokal yang dibaca PatchCore sebagai anomali. Akibatnya, `M3` menghasilkan **AUROC rata-rata terendah (`0.8700`, minimum `0.2786` di `brightness_1.40`)** dan **FNR rata-rata tertinggi (`1.57%`; `2.05%` pada `reference_1.00`)**.

---

## 4.5 Hasil *Ablation* Komponen PatchCore (`EXP004` Blok 2 — 9 Kondisi Terkunci)

> **Catatan Cakupan Wajib:** Sesuai gerbang *smoke test* ($>240$ detik/varian), Blok 2 mengevaluasi **9 dari 15 kondisi iluminasi** (`reference_1.00`, `brightness_0.60`, `1.10`, `1.25`, `gamma_0.70`, `1.40`, `contrast_0.85`, `1.15`, `1.30`). Rata-rata `M0` (`46.19%`) dan `M1` (`28.09%`) pada Tabel 4.4 dihitung pada 9 kondisi tersebut dan tidak boleh dicampur dengan rata-rata 15 kondisi Tabel 4.2.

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

Tiga temuan arsitektural kunci muncul dari Tabel 4.4:
1. **Keunggulan Ketahanan `layer3`, *Trade-Off* Spasial, dan Sinergi Deskriptif `M1 + layer3` (`B4`):** Fitur `layer3` tunggal jauh lebih tahan pergeseran daripada `layer2` maupun `layer2+layer3`. Di bawah `M0`, `A2` (`layer3`) menurunkan FPR rata-rata 9 kondisi dari `46.19%` ke `24.59%` (`contrast_1.15`: `80.90% -> 7.87%`, $p_{\text{Holm}} = 4.88 \times 10^{-18}$; `brightness_1.10`: `49.44% -> 23.60%`, $p_{\text{Holm}} = 1.98 \times 10^{-5}$) dan menaikkan AUROC dari `0.9078` ke `0.9609`, namun menaikkan FNR signifikan pada `reference_1.00` (`3.07%`, $p_{\text{Holm}} = 0.00304$). Ketika dipadukan dengan `M1`, **`B4` (`M1 + layer3 + K=5000 + 1-NN`, 1.024-d)** secara deskriptif mencatat FPR rata-rata terendah (**`24.09%`**, referensi **`1.12%`**) dan AUROC tertinggi di blok `M1` (**`0.9558`**, referensi **`0.9981`**), dengan `brightness_1.10` FPR `14.61%` ($p_{\text{Holm}} = 0.0198$ vs `M1`), `contrast_1.15` `7.87%`, dan `contrast_1.30` `82.02%`. Meskipun demikian, **`B4` tidak unggul tanpa biaya**: penginterpolasian peta fitur `layer3` berukuran $16 \times 16$ ke $32 \times 32$ sedikit mengurangi ketajaman detail spasial untuk cacat mikro (*pinhole*), sehingga FNR `B4` sedikit lebih tinggi daripada `M1` pada `reference_1.00` (`1.79%` vs `1.15%`), `brightness_1.10` (`2.18%` vs `1.02%`), dan `gamma_0.70` (`2.56%` vs `1.92%`, meski ketiganya tidak signifikan pasca-Holm). Selain itu, **bahkan `B4` tetap kolaps pada saturasi berat** (`brightness_1.25` FPR `97.75%`, AUROC `0.7225`; `contrast_1.30` `82.02%`), menguatkan batas fisik *clipping*. Perlu dicatat pula bahwa pada Tahap 2b–3 (`EXP005`, §4.8), protokol mengunci basis 1.536-d (`M1`) untuk menjaga kesetaraan dimensi dengan `AD1`/`AD2`, sehingga potensi kombinasi `B4 + AD1` belum diuji dan tetap menjadi celah terbuka.
2. **Efek Ukuran *Coreset* $K$:** Memperkecil bank ke `K = 1000` (`A3`/`B5`) menaikkan FNR rata-rata secara tajam (`6.52%` / `2.89%`; `reference_1.00` `10.12%` / `3.71%`), sementara `K = 10000` (`A4`/`B6`) sedikit menaikkan AUROC bersih (`0.9983` / `0.9989`) tanpa memperbaiki FPR pergeseran melebihi `K = 5000`.
3. **Hasil Negatif Penting — *Density Reweighting* `b = 9`:** Pasca-kalibrasi ulang $\tau$ validasi, pembobotan densitas `b = 9` **tidak memperbaiki** ketahanan fotometrik (`A5` `47.07%` vs `M0` `46.19%`; `B2` `29.21%` vs `M1` `28.09%`; **0 kontras McNemar normal signifikan pasca-Holm**), membuktikan bahwa kerapuhan fotometrik bukan sekadar akibat penyederhanaan rumus skor dari $b=9$ ke 1-NN $L_2$.

---

## 4.6 Profil Biaya Komputasi: Latensi dan VRAM (`EXP004` Blok 3 — Tahap-2 PatchCore RoI Terisolasi)

> **Label Isolasi Wajib:** Hasil pada bagian ini merupakan **profil biaya komputasi tahap-2 (PatchCore RoI) terisolasi** pada RTX 3050 Laptop 6GB (`96/96` sel berstatus `ok`, *run 2* bersih). Angka ini **BUKAN** akurasi deteksi multi-objek YOLO dan dilaporkan terpisah dari sesi pengukuran `EXP005` Blok B (§4.8.5).

**Tabel 4.5 Profil Latensi Median (ms), p95, *Throughput*, dan Puncak VRAM (`EXP004` Blok 3, `K = 1.000/5.000/10.000`)**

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

Pada RTX 3050 Laptop 6GB, *batching* `N=10` (`K=5000`) mempercepat `M0` sebesar **`1.22x`** (`396.76 -> 325.84 ms`, `30.69 RoI/s`) dan `M1` sebesar **`1.17x`** (`507.22 -> 435.00 ms`, `22.99 RoI/s`). *Overhead* `M1` (`+33.5%` pada `N=10` *batched*) hampir seluruhnya berasal dari pra-pemrosesan CPU (`151.00 -> 261.94 ms`), sedangkan puncak VRAM hanya **`716.74 MiB` *allocated* / `932.0 MiB` *reserved*** pada `K=10.000` (jauh di bawah kapasitas 6.144 MiB tanpa OOM).

---

## 4.7 Analisis Sensitivitas Kalibrasi $\tau$ dan *Repeated-Capture* pada `EXP004` (`S0 / S3a / S3b`)

### 4.7.1 Sensitivitas Kebijakan Ambang $\tau$ (`p90`–`p99` & 2.000 *Bootstrap* Validasi)
Tabel 4.6 menyajikan hasil sensitivitas kebijakan $\tau$ beserta nilai rata-rata FPR hasil 2.000 *bootstrap* validasi yang telah diselaraskan dengan koreksi Audit QA (`AUDIT_EXP004_2026-12-18.md` §2.1).

**Tabel 4.6 Sensitivitas Kebijakan $\tau$ (`p90`–`p99`) dan Rata-Rata FPR pada $\tau$ *Bootstrap* Validasi (`p95`, 2.000 Resampel)**

| Varian | FPR Rata-Rata 15 Kond (`p90` / `p95` / `p97.5` / `p99`) (%) | FNR Rata-Rata 15 Kond (`p95` / `p99`) (%) | CI 95% $\tau_{\text{p95}}$ (Val Bootstrap) | Rata-Rata FPR pada $\tau_{\text{p95}}$ Bootstrap — **`reference_1.00`** | Rata-Rata FPR pada $\tau_{\text{p95}}$ Bootstrap — **Lintas 15 Kondisi** |
| :--- | :--- | :--- | :--- | ---: | ---: |
| `M0` | 45.69 / 38.13 / 34.46 / 24.64 | 0.46 / 2.18 | `[2.32936, 2.48583]` | `0.1174` (11.74%) | `0.3936` (39.36%) |
| **`M1`** | **29.66 / 24.42 / 23.90 / 22.02** | **0.96 / 2.65** | `[2.38864, 2.49034]` | **`0.0328` (3.28%)** | **`0.2534` (25.34%)** |
| `M2` | 52.96 / 45.69 / 44.34 / 41.72 | 0.50 / 0.73 | `[2.35159, 2.43889]` | `0.0702` (7.02%) | `0.4690` (46.90%) |
| `M3` | 37.98 / 31.24 / 26.67 / 23.60 | 1.57 / **10.22** | `[2.55926, 2.77243]` | `0.0752` (7.52%) | `0.3124` (31.24%) |

Keunggulan peringkat `M1` bertahan di seluruh empat kebijakan $\tau$ (`p90`–`p99`) maupun di bawah *bootstrap* validasi (lintas 15 kondisi `M1` `25.34%` vs `M0` `39.36%`; `reference_1.00` `3.28%` vs `11.74%`). Sebaliknya, `p99` memicu lonjakan FNR tidak aman pada `M3` (`10.22%`).

### 4.7.2 Sensitivitas Eksklusi Kandidat *Repeated-Capture* (`S0 / S3a / S3b`)
Pola peringkat FPR (`M1` terbaik, disusul `M3`, `M0`, dan `M2`) dan AUROC (`M1` tertinggi) tetap stabil di seluruh skenario eksklusi:
- **`S0_full` (89N / 781D):** FPR 15 kondisi `M1` **`24.42%`** vs `M0` `38.13%`; AUROC `M1` **`0.9390`** vs `M0` `0.9055`.
- **`S3a_strong_exclusion_image` (74N / 781D):** FPR `M1` **`23.69%`** vs `M0` `38.56%`; AUROC `M1` **`0.9434`** vs `M0` `0.9102`; pada `reference_1.00`, FPR `M1` **`1.35%`** vs `M0` `13.51%`.
- **`S3b_broad_exclusion_image` (25N / 746D — indikatif):** FPR `M1` **`26.67%`** vs `M0` `41.87%`; AUROC `M1` **`0.9355`** vs `M0` `0.9003`; pada `reference_1.00`, FPR `M1` `4.00%` (`[0.00, 12.00%]`) vs `M0` `16.00%` (`[4.00, 32.00%]`). Karena `S3b` hanya menyisakan **25 citra normal** (1 citra = $4{,}0\text{ pp}$), estimasinya bersifat indikatif.

---

## 4.8 Hasil Adaptasi *Memory Bank* dengan Sampel Normal Terbatas (`EXP005` — Tahap 2b–3)

> **Label Evaluasi Wajib:** **Simulasi Adaptasi Terkontrol — Evaluasi Diagnostik-Eksploratori pada *Previously Exposed Test Set* ($n = 870$)**. Seluruh angka pada bagian ini merujuk langsung pada CSV teraudit (`006_exp005_memory_bank_adaptation_v1/tables/`) dan menerapkan sepenuhnya empat koreksi audit QA (`AUDIT_EXP005_2026-12-18.md`, verdict **`PASS WITH NOTES`**). Rezim **`T1_tau_frozen`** dan **`T2_tau_recal`**, serta **Skema A** dan **Skema B**, dipisahkan secara eksplisit.

Sebelum eksekusi penuh `EXP005`, *smoke test* lulus **`16/16 PASSED`** (106,25 detik): hash bank `M0` (`aeeb755b...`) dan `M1` (`04380839...`) serta $\tau$ keduanya cocok eksak (`diff = 0.0`), reproduksi `M0` menghasilkan `0` flip, determinisme *coreset* `AD1`/`AD2` identik secara *bitwise*, audit *anti-leakage* memverifikasi **`0` irisan `image_id`/`sha256`/`decoded_pixel_hash`** terhadap `test.csv` maupun antara `val_adapt_pool` (20) dan `val_calib_holdout` (60), dan pelepasan hook menjaga *drift* VRAM sebesar `0.0 MiB`.

### 4.8.1 Kinerja Adaptasi pada Kondisi Target: Pemulihan AUROC vs Batas FPR (`AD1`, `AD2`, `AD3`)

Tabel 4.7 menyajikan kinerja pada kondisi target ($c^*$) untuk `AD1`, `AD2`, dan `AD3` pada Skema A (`seed = 42`, rezim **`T2_tau_recal`**) dibandingkan baseline `M0` dan `M1` (`T1_tau_frozen`).

**Tabel 4.7 Kinerja Adaptasi pada Kondisi Target (`EXP005` Blok A, Skema A `seed = 42`, Rezim `T2_tau_recal` vs Baseline `M0`/`M1`)**

| Kondisi Target | Baseline `M0` (FPR / AUROC) | Baseline `M1` (FPR / AUROC) | Strategi `EXP005` | $n=5$ (FPR% / AUROC) | $n=10$ (FPR% / AUROC) | $n=20$ (FPR% / FNR% / AUROC / BA%) |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| `brightness_0.60` | 43.82% / 0.9962 | **2.25% / 0.9976** | `AD1` ($K \le 7048$) | 19.10 / 0.9943 | 15.73 / 0.9959 | 19.10 / 0.90 / 0.9922 / 90.00 |
| `brightness_0.60` | — | — | `AD2` ($K=5000$) | 32.58 / 0.9968 | 25.84 / 0.9967 | 29.21 / 0.38 / 0.9954 / 85.20 |
| `brightness_1.10` | 49.44% / 0.8736 | **29.21% / 0.9445** | `AD1` ($K \le 7048$) | 42.70 / 0.9670 | 46.07 / 0.9707 | 39.33 / 0.51 / 0.9796 / 80.08 |
| `brightness_1.10` | — | — | `AD2` ($K=5000$) | 37.08 / 0.9683 | 40.45 / 0.9700 | **25.84** / 1.02 / **0.9812** / 86.57 |
| `brightness_1.25` | 100.00% / 0.4932 | 97.75% / 0.6905 | `AD1` ($K \le 7048$) | 98.88 / 0.8716 | 95.51 / 0.8991 | 80.90 / 0.00 / 0.9403 / 59.55 |
| `brightness_1.25` | — | — | `AD2` ($K=5000$) | 97.75 / 0.8667 | 98.88 / 0.8974 | 83.15 / 0.00 / 0.9416 / 58.43 |
| `brightness_1.25` | — | — | **`AD3` (`M1+AD1`)** | 73.03 / 0.9100 | 65.17 / 0.9189 | **49.44** / 1.02 / **0.9542** / 74.77 |
| `brightness_1.40` | 100.00% / 0.4254 | 100.00% / 0.5728 | `AD1` ($K \le 7048$) | 100.00 / 0.8316 | 93.26 / 0.9028 | 80.90 / 0.00 / 0.9250 / 59.55 |
| `brightness_1.40` | — | — | `AD2` ($K=5000$) | 100.00 / 0.8284 | 95.51 / 0.8984 | 83.15 / 0.00 / 0.9233 / 58.43 |
| `brightness_1.40` | — | — | **`AD3` (`M1+AD1`)** | 88.76 / 0.7925 | 80.90 / 0.8561 | **52.81** / 0.26 / **0.8901** / 73.47 |
| `contrast_1.30` | 100.00% / 0.8680 | 93.26% / 0.9292 | `AD1` ($K \le 7048$) | 96.63 / 0.9489 | 87.64 / 0.9732 | 66.29 / 0.26 / 0.9764 / 66.73 |
| `contrast_1.30` | — | — | `AD2` ($K=5000$) | 94.38 / 0.9173 | 83.15 / 0.9742 | 58.43 / 0.51 / 0.9786 / 70.53 |
| `contrast_1.30` | — | — | **`AD3` (`M1+AD1`)** | 52.81 / 0.9723 | 31.46 / 0.9866 | **22.47** / 0.77 / **0.9895** / **88.38** |

Tiga pola empiris utama terlihat jelas dari Tabel 4.7:
1. **Rezim Non-Saturasi (`brightness_0.60`, `brightness_1.10`):** `AD1` menurunkan FPR `brightness_0.60` dari `43.82%` (`M0`) menjadi `19.10%` (`T2`, atau `13.48%` pada `T1_tau_frozen`, FNR `1.41%`) pada $n=20$, serta menaikkan AUROC `brightness_1.10` dari `0.8736` menjadi `0.9796` (`AD1`) dan `0.9812` (`AD2`, FPR `T2` `25.84%`; `AD1` `T1` `29.21%`). Namun khusus untuk peredupan murni `brightness_0.60`, pra-pemrosesan *zero-shot* `M1` tetap jauh lebih unggul (`FPR 2.25%`, `AUROC 0.9976`).
2. **Pemulihan Dramatis Separabilitas Peringkat (AUROC) di Rezim Saturasi:** Tanpa melatih ulang bobot CNN, penambahan 2.048 *anchor* normal tergeser ($n=20$) di atas `M0` (`AD1`) memulihkan **AUROC** secara besar pada kondisi tempat `M0` dan `M1` gagal: `brightness_1.25` naik dari `0.4932` (`M0`) $\to$ **`0.9403`** ($\Delta = +0.4471$), `brightness_1.40` dari `0.4254` $\to$ **`0.9250`** ($\Delta = +0.4996$), dan `contrast_1.30` dari `0.8680` $\to$ **`0.9764`** ($\Delta = +0.1085$). Meskipun demikian, pada ambang $\tau_{\text{p95}}$, `AD1`/`AD2` berbasis `M0` masih menyisakan FPR tinggi (`58.43%–83.15%` pada `T2`), menunjukkan bahwa *anchor* baru berhasil memisahkan distribusi normal vs defek tetapi margin jaraknya masih melampaui $\tau$ validasi bersih.
3. **Sinergi Tertinggi pada `AD3` (`M1 + AD1`), Catatan Diskontinuitas `B4` $\to$ `AD3`, dan Batas Residual Saturasi Ekstrem:** Menggabungkan pra-pemrosesan `M1` (1.536-d) dengan ekspansi bank `AD1` ($n=20$) menghasilkan lompatan operasional terbesar pada **`contrast_1.30`**: FPR anjlok dari `100.00%` (`M0`) dan `93.26%` (`M1`) menjadi **`22.47%`** (`T2_tau_recal`, $\tau = 2.3863$, BA **`88.38%`**, FNR `0.77%`, AUROC **`0.9895`**) atau **`13.48%`** pada **`T1_tau_frozen`** ($\tau = 2.4466$, BA **`92.49%`**, FNR `1.54%`). Sebaliknya, pada saturasi ekstrem **`brightness_1.25`** dan **`brightness_1.40`**, walaupun `AD3` ($n=20$) memangkas FPR pada `T2` lebih dari separuh menjadi **`49.44%`** / **`52.81%`** (atau **`43.82%`** / **`48.31%`** pada `T1`), tingkat alarm palsu tersebut tidak hanya masih terlalu tinggi untuk operasi mandiri, melainkan juga menyamarkan efek ***calibration-domain mismatch*** yang dibedah secara tuntas melalui analisis `FNR@FPR<=5%/10%` pada §4.8.3. Selain itu, sebagaimana dijelaskan pada §3.6.2, `AD3` mengunci basis 1.536-d `M1` agar setara dimensi dengan `AD1`/`AD2` dan hanya mencakup tiga rezim kegagalan total `M1` (`FPR > 90%`, tidak mencakup `brightness_1.10`); kombinasi `B4 + AD1` (`M1 + layer3`) belum dieksperimenkan dan dicatat sebagai celah terbuka.

### 4.8.2 Pemisahan `T1_tau_frozen` vs `T2_tau_recal`, Retensi `reference_1.00`, Guardrail FNR, & *Spillover*

Tabel 4.8 membandingkan rata-rata kinerja lintas target dan kontrol wajib `reference_1.00` antara rezim `T1_tau_frozen` dan `T2_tau_recal` pada $n = 20$ (`seed = 42`), sekaligus menampilkan konsistensi Skema B (*unseen-normal*).

**Tabel 4.8 Perbandingan `T1_tau_frozen` vs `T2_tau_recal` pada Target dan `reference_1.00` ($n = 20$, `seed = 42`)**

| Skema | Strategi | Peran Eval | FPR `T1` (%) | FPR `T2` (%) | FNR `T1` (%) | FNR `T2` (%) | AUROC | BA `T1` (%) | BA `T2` (%) |
| :--- | :--- | :--- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Skema A | `AD1_append_coreset` | `target` (5 kond.) | 51.69 | 57.30 | 0.51 | 0.33 | 0.9627 | 73.90 | 71.18 |
| Skema A | `AD1_append_coreset` | `reference_1.00` (5 kond.) | 7.87 | 13.48 | 0.85 | 0.64 | 0.9974 | 95.64 | 92.94 |
| Skema A | `AD2_fixed_budget_K5000` | `target` (5 kond.) | 70.79 | 55.96 | 0.26 | 0.38 | 0.9640 | 64.48 | 71.83 |
| Skema A | `AD2_fixed_budget_K5000` | `reference_1.00` (5 kond.) | **20.67** | **6.07** | 0.49 | 1.20 | 0.9970 | 89.42 | 96.36 |
| Skema A | `AD3_M1_plus_append` | `target` (3 kond.) | 35.21 | 41.57 | 1.07 | 0.68 | 0.9446 | 81.86 | 78.87 |
| Skema A | `AD3_M1_plus_append` | `reference_1.00` (3 kond.) | 0.75 | 3.37 | 1.92 | 1.11 | 0.9974 | 98.67 | 97.76 |
| Skema B | `AD1_append_coreset` | `target` (5 kond.) | 52.58 | 59.78 | 0.54 | 0.28 | 0.9585 | 73.44 | 69.97 |
| Skema B | `AD1_append_coreset` | `reference_1.00` (5 kond.) | 9.66 | 14.38 | 0.92 | 0.69 | 0.9971 | 94.71 | 92.46 |

Empat temuan kritis muncul dari evaluasi ganda dan pemisahan rezim $\tau$:
1. **Mekanisme Berlawanan `T1` vs `T2` pada `AD1`/`AD3` vs `AD2`:** Pada `AD1`/`AD3` (*append*), penambahan 2.048 *anchor* baru sedikit mengecilkan jarak sebagian citra validasi bersih ke bank gabungan sehingga $\tau_{\text{recal}}$ turun tipis (mis. `AD1 b0.60 n=20`: `2.3677 -> 2.3300`), membuat `T2` sedikit lebih ketat (FPR lebih tinggi beberapa poin namun FNR lebih rendah daripada `T1`). Sebaliknya pada `AD2` (*fixed budget* $K=5.000$), kompresi ulang menggantikan `384–933` *anchor* lama `M0` pada $n=20$ (`n_base_retained = 4067..4616`), sehingga jarak validasi bersih meningkat ($\tau_{\text{recal}}$ naik ke `2.3714–2.4592`). Akibatnya, mempertahankan $\tau$ beku (`T1_tau_frozen`) pada `AD2` memicu **lonjakan FPR `reference_1.00` hingga `20.67%`** (rata-rata $n=20$), sedangkan kalibrasi ulang `T2_tau_recal` menurunkannya kembali ke **`6.07%`**. Oleh karena itu, keunggulan `AD2` tidak boleh diklaim di bawah `T1_tau_frozen` tanpa mengungkap degradasi `reference_1.00`.
2. **Guardrail FNR Bersyarat & *Calibration-Domain Mismatch* pada `T2_tau_recal` (Terselaraskan dengan Koreksi QA #1 dan Re-analisis 19 Desember 2026):** Di bawah aturan protokol awal (`T1`/`T2`), **`0 / 340` baris adaptasi** (`0 / 352` total baris ringkasan) memicu bendera `flag_over_permissive_fnr = True`. Merujuk langsung pada `exp005_adaptation_summary.csv` sesuai Koreksi QA #1 (`AUDIT_EXP005_2026-12-18.md` §4 Minor-1), **FNR maksimum di seluruh 352 baris** adalah **`2.43%`** (`0.024328`) pada `AD3_A_contrast_1.30_n20_s42` (`reference_1.00`, **`T1_tau_frozen`**, dengan FNR target `T1` `1.54%`; diikuti `1.92%` pada `AD3_A_brightness_1.25_n20_s42` dan `1.79%` pada `AD3_A_contrast_1.30_n5_s42`, keduanya `reference_1.00` `T1`). Sementara itu, nilai **`1.66%`** (`0.016645`) merupakan FNR maksimum khusus pada rezim **`T2_tau_recal`** (berbagi posisi tertinggi antara `AD3_A_contrast_1.30_n10_s42` dan `AD2_A_brightness_1.25_n20_s42` pada `reference_1.00`). **Namun, temuan *guardrail* ini wajib dikualifikasi secara tegas:** karena `T2_tau_recal` dikalibrasi murni pada citra bersih `validation.csv` (`reference_1.00`), terjadi ***calibration-domain mismatch*** terhadap distribusi skor domain target. Pada `AD1` dan `AD3`, $\tau_{\text{recal}}$ yang turun justru mendarat di sekitar atau di bawah **median** skor normal domain target (misalnya `AD1_A` `brightness_1.25`: $\tau_{\text{recal}} = 2.3496$ vs `norm_med = 2.5449`; `AD3_A` `brightness_1.25`: `2.4085` vs `2.4052`; `AD3_A` `brightness_1.40`: `2.4180` vs `2.4389`). Akibatnya, **keamanan *guardrail* `FNR <= 1.66%` (`0/340`) hanya bertahan secara bersyarat selama FPR domain target masih sangat tinggi (`49.44%–80.90%`)**, dan **tidak** mencerminkan FNR pada titik operasi realistis pabrik (`FPR <= 5%` atau `<= 10%`), sebagaimana dibuktikan pada §4.8.3.
3. **Retensi `reference_1.00` Terjaga pada `T2` (Terselaraskan dengan Koreksi QA #3):** Di seluruh strategi, `AUROC` pada `reference_1.00` bertahan tinggi di rentang **`0.9954–0.9981`** (vs `M0` `0.9973`), dan uji McNemar pada `T2_tau_recal` menunjukkan **`0 / 84`** kontras normal maupun defek berbeda signifikan terhadap `M0` (`min p_holm = 1.0`). Sesuai Koreksi QA #3 (`AUDIT_EXP005_2026-12-18.md` §4 Minor-3), kisaran FPR `reference_1.00` pada `T2_tau_recal` adalah **`6.74%–14.61%`** khusus untuk `AD1` Skema A `seed=42` (15 baris) dan **`6.74%–16.85%`** apabila mencakup seluruh **60 baris `AD1 T2`** (termasuk `seed=100, 2026` dan Skema B, tertinggi `16.85%` pada `AD1_B_contrast_1.30_n5_s42`); **`2.25%–15.73%`** pada `AD2 T2` (15 baris); serta **`2.25%–6.74%`** pada `AD3 T2` (9 baris).
4. **Kekhususan Pergeseran (*Cross-Shift Spillover* Negatif):** Uji silang `AD1` ($n=20$, `seed=42`) membuktikan bahwa adaptasi *memory bank* bersifat spesifik terhadap arah pergeseran: bank yang diadaptasi ke `brightness_0.60` gagal total saat diuji pada `brightness_1.25` (**FPR `100.00%`**, AUROC `0.4953` baik pada `T1` maupun `T2`), dan bank yang diadaptasi ke `brightness_1.25` tidak membantu `brightness_0.60` (**FPR `52.81%`** pada `T2_tau_recal` dan `40.45%` pada `T1_tau_frozen`, vs `M0` `43.82%`, AUROC `0.9965`).

### 4.8.3 Re-analisis *Read-Only* Titik Operasi `FNR@FPR<=5%` dan `FNR@FPR<=10%`: Bukti Utama Batas Fisik *Highlight Clipping*

> **Label Wajib:** **Rekomputasi *Read-Only* Skor Tersimpan (bukan reproduksi inferensi baru)** atas `scores/exp005_test_scores.npz` (`float64`, `REANALYSIS_EXP005_FNR_AT_FPR_2026-12-19.md`; `288/288` berkas `SHA256_MANIFEST.json` `EXP005` terverifikasi utuh; label populasi tetap **Simulasi Adaptasi Terkontrol — Evaluasi Diagnostik-Eksploratori pada *Previously Exposed Test Set*, $n = 870$**).

Untuk memisahkan secara tegas efek ***calibration-domain mismatch*** (ambang `T2_tau_recal` yang dikalibrasi di domain bersih) dari hilangnya daya pisah sejati akibat *highlight clipping*, dilakukan rekomputasi kurva titik operasi pada domain target untuk dua konvensi:
1. **Aturan empiris diskret ketat (`FPR_target <= batas`):** memilih skor normal target teramati terendah yang menjamin `FPR <= 5%` (`4/89 = 4.49%`) dan `FPR <= 10%` (`8/89 = 8.99%`) pada 89 citra normal uji domain target.
2. **Pembanding persentil linear (`p95`/`p90`):** $\tau = \text{np.percentile}(\text{normal\_target}, \{95, 90\}, \text{method='linear'})$ (FPR aktual diskret ~`5.62%`/`10.11%`).

Tabel 4.9 menyajikan hasil rekomputasi pada $n = 20$ (`seed = 42`) beserta pembanding `M0` dan `M1` lintas seluruh lima kondisi target `EXP005`.

**Tabel 4.9 Re-analisis *Read-Only* Titik Operasi `FNR@FPR<=5%` dan `FNR@FPR<=10%` pada Domain Target (`n = 20`, `seed = 42`, Skema A & B vs Baseline `M0`/`M1`)**

| Strategi / Model | Kondisi Target | AUROC | `norm_med` | `tau` (`T2`) | FPR @ `T2` (%) | **FNR @ `FPR<=5%` Empiris (`4.49%`)** | **FNR @ `p95` Linear (~`5.62%`)** | **FNR @ `FPR<=10%` Empiris (`8.99%`)** | **FNR @ `p90` Linear (~`10.11%`)** | BA @ `FPR<=5%` (%) |
| :--- | :--- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| `M0_baseline_frozen` | `brightness_0.60` | 0.9962 | — | 2.3677 | 43.82 | 2.43% | — | 0.77% | — | 96.54 |
| `M1_global_zscore` | `brightness_0.60` | 0.9976 | — | 2.4466 | 2.25 | **0.90%** | — | **0.64%** | — | **97.30** |
| `AD1_A` ($n=20$) | `brightness_0.60` | 0.9922 | — | 2.3300 | 19.10 | 4.10% | — | 2.30% | — | 95.70 |
| `AD2_A` ($n=20$) | `brightness_0.60` | 0.9954 | — | 2.3714 | 29.21 | 1.41% | — | 0.90% | — | 97.05 |
| `M0_baseline_frozen` | `brightness_1.10` | 0.8736 | — | 2.3677 | 49.44 | 92.19% | — | 52.50% | — | 51.66 |
| `M1_global_zscore` | `brightness_1.10` | 0.9445 | — | 2.4466 | 29.21 | 49.68% | — | 12.80% | — | 72.91 |
| `AD1_A` / `AD1_B` ($n=20$) | `brightness_1.10` | 0.9796 / 0.9883 | — | — | 39.33 / 33.71 | 12.93% / 11.01% | — | 7.94% / 2.94% | — | 91.29 / 92.25 |
| `AD2_A` ($n=20$) | `brightness_1.10` | 0.9812 | — | — | 25.84 | 11.65% | — | 6.40% | — | 91.93 |
| `M0_baseline_frozen` | `brightness_1.25` | 0.4932 | — | 2.3677 | 100.00 | 98.08% | — | 92.57% | — | 48.71 |
| `M1_global_zscore` | `brightness_1.25` | 0.6905 | — | 2.4466 | 97.75 | 91.81% | — | 75.54% | — | 51.85 |
| `AD1_A` ($n=20$) | `brightness_1.25` | 0.9403 | 2.5449 | 2.3496 | 80.90 | **28.43%** | **27.14%** | **22.92%** | **21.90%** | 83.54 |
| `AD1_B` ($n=20$) | `brightness_1.25` | 0.9259 | — | — | 84.27 | 27.02% | — | 22.41% | — | 84.24 |
| `AD2_A` ($n=20$) | `brightness_1.25` | 0.9416 | — | — | 83.15 | 28.17% | — | 24.20% | — | 83.67 |
| **`AD3_A` (`M1+AD1`)** | **`brightness_1.25`** | **0.9542** | **2.4052** | **2.4085** | **49.44** | **24.20%** | **23.82%** | **19.85%** | **19.08%** | **85.65** |
| `M0_baseline_frozen` | `brightness_1.40` | 0.4254 | — | 2.3677 | 100.00 | 99.74% | — | 97.70% | — | 47.88 |
| `M1_global_zscore` | `brightness_1.40` | 0.5728 | — | 2.4466 | 100.00 | 96.16% | — | 85.92% | — | 49.67 |
| `AD1_A` ($n=20$) | `brightness_1.40` | 0.9250 | 2.5622 | 2.3346 | 80.90 | **32.27%** | **28.55%** | **26.12%** | **25.35%** | 81.62 |
| `AD1_B` ($n=20$) | `brightness_1.40` | 0.8958 | — | — | 85.39 | 41.87% | — | 34.70% | — | 76.82 |
| `AD2_A` ($n=20$) | `brightness_1.40` | 0.9233 | — | — | 83.15 | 30.73% | — | 27.40% | — | 82.39 |
| **`AD3_A` (`M1+AD1`)** | **`brightness_1.40`** | **0.8901** | **2.4389** | **2.4180** | **52.81** | **40.97%** | **38.16%** | **35.21%** | **34.19%** | **77.27** |
| `M0_baseline_frozen` | `contrast_1.30` | 0.8680 | — | 2.3677 | 100.00 | 83.35% | — | 33.80% | — | 56.08 |
| `M1_global_zscore` | `contrast_1.30` | 0.9292 | — | 2.4466 | 93.26 | 34.83% | — | 23.69% | — | 80.34 |
| `AD1_A` ($n=20$) | `contrast_1.30` | 0.9764 | 2.3870 | 2.3346 | 66.29 | 14.21% | 11.91% | 6.91% | 6.66% | 90.65 |
| `AD1_B` ($n=20$) | `contrast_1.30` | 0.9894 | — | — | 70.79 | 6.40% | — | 2.05% | — | 94.55 |
| `AD2_A` ($n=20$) | `contrast_1.30` | 0.9786 | 2.4641 | 2.4429 | 58.43 | 11.40% | 10.12% | 4.87% | 4.23% | 92.05 |
| **`AD3_A` (`M1+AD1`)** | **`contrast_1.30`** | **0.9895** | **2.2834** | **2.3863** | **22.47** | **3.46%** | **2.82%** | **2.69%** | **1.92%** | **96.02** |

*Catatan Tabel 4.9:* Seluruh nilai `FPR ref@tau` saat ambang digeser ke $\tau_{\text{target}}$ bernilai `0.00%` pada `brightness_1.10/1.25/1.40` dan `contrast_1.30` (dan `0.00%–4.49%` pada `brightness_0.60`), menandakan bahwa penggeseran $\tau$ ke domain target mengeliminasi alarm palsu referensi namun membebankan biaya pada FNR target. Selisih kecil antara konvensi empiris diskret ketat (`4.49%`/`8.99%`) dan persentil linear `p95`/`p90` (~`5.62%`/`10.11%`) bersifat metodologis; seluruh nilai persentil linear cocok dalam pembulatan 2–4 desimal terhadap cek silang independen.

Re-analisis Tabel 4.9 menghasilkan **tiga simpulan ilmiah yang jauh lebih tajam daripada pembacaan `T2_tau_recal` semata**:
1. **Bukti Operasional Utama Batas Fisik *Highlight Clipping* (*Many-to-One*):** Sebelumnya, sisa FPR `49.44%–52.81%` pada `AD3` (`T2`) tercampur dengan artefak *calibration-domain mismatch* ($\tau_{\text{recal}}$ bersih mendarat tepat pada median normal target). Ketika ambang digeser ke titik operasi layak industri **`FPR <= 5%`**, **`AD1`, `AD2`, dan `AD3` pada `brightness_1.25` dan `brightness_1.40` seluruhnya melanggar batas keamanan FNR `5%` secara masif**: `AD3` melonjak ke **`24.20%`** (empiris ketat `4.49%`; **`23.82%`** linear `p95`) pada `brightness_1.25` dan **`40.97%`** (empiris ketat; **`38.16%`** linear `p95`) pada `brightness_1.40` — bahkan pada `FPR <= 10%` masih berada di **`19.85%–35.21%`** (`19.08%–34.19%` linear `p90`). Ledakan `FNR@FPR<=5%` sebesar `24%–41%` inilah **bukti operasional paling tegas bahwa pemotongan saturasi *many-to-one* menghapus sinyal tekstur cacat secara ireversibel**, sehingga adaptasi *memory bank* saja tetap tidak layak secara operasional pada rezim saturasi berat.
2. **Satu-Satunya Konfigurasi Ekstrem yang Layak Simultan (`AD3` pada `contrast_1.30`):** Pada `contrast_1.30`, **`AD3` ($n=20$)** menekan `FNR@FPR<=5%` dari `83.35%` (`M0`) dan `34.83%` (`M1`) menjadi **`3.46%`** (empiris ketat `4.49%`, BA **`96.02%`**, $\tau_{\text{target}} = 2.5332$) atau **`2.82%`** (linear `p95`, $\tau = 2.5019$), serta **`2.69%`** (`1.92%` linear `p90`) pada `FPR <= 10%`. Hasil ini mengonfirmasi bahwa `AD3` pada `contrast_1.30` benar-benar mencapai pemisahan operasional layak di bawah ambang keamanan `5%` apabila ambang diselaraskan ke domain target.
3. **Efek Penskalaan $n$, Konsistensi Skema B, dan Variabilitas Seed ($R = 3$):** Rata-rata `FNR@FPR<=5%` empiris ketat lintas kondisi target turun konsisten seiring penambahan $n$ (`AD1_A` `s42`: `25.79%` [$n=5$] $\to$ `20.92%` [$n=10$] $\to$ `18.39%` [$n=20$]; `AD2_A`: `37.00% -> 19.92% -> 16.67%`; `AD3_A` 3 kondisi: `40.80% -> 30.13% -> 22.88%`, dibandingkan `M0` `75.16%` dan `M1` `54.67%`). Pada $n=20$, Skema B (*unseen-normal*) konsisten dengan Skema A (rata-rata `FNR@FPR<=5%` `18.10%` vs `18.39%`; `FPR<=10%` `12.93%` vs `13.24%`), dan variabilitas antar-seed `AD1_A` ($R=3$: `s42 / s100 / s2026`) menyempit tajam dari `25.79% / 18.57% / 45.74%` ($n=5$) menjadi **`18.39% / 15.11% / 17.95%`** ($n=20$).

### 4.8.4 Uji Statistik Holm–Bonferroni, Mekanisme *Anchor Hit*, Konsistensi Skema B, & Sensitivitas

1. **Uji Berpasangan Holm–Bonferroni (`exp005_paired_tests_holm.csv`, 3.048 baris — Terselaraskan dengan Koreksi QA #2):**
   - **Terhadap `M0` pada Kondisi Target (`adapted_vs_M0_on_target`):** Uji McNemar normal signifikan pada **`43 / 84`** kontras (`T1_tau_frozen`, `min p_holm = 1.11e-21`) dan **`37 / 84`** kontras (`T2_tau_recal`, `min p_holm = 2.85e-19`), antara lain `AD3_A_contrast_1.30_n20_s42` (`69` diskordan menguntungkan `AD3` vs `0` merugikan, `p_holm = 2.85e-19`), `AD3_A_brightness_1.25_n20_s42` (`45` vs `0`, `p_holm = 4.66e-12`), dan `AD3_A_brightness_1.40_n20_s42` (`42` vs `0`, `p_holm = 3.68e-11`). Pada skor kontinu normal (*Wilcoxon signed-rank*), **`84 / 84`** kontras turun signifikan dibanding `M0` (`p_holm <= 1.89e-4`).
   - **Terhadap `M1` pada Kondisi Target (`adapted_vs_M1_on_target` — Koreksi QA #2):** Uji McNemar normal signifikan pada **`38 / 84`** kontras (`T2_tau_recal`) dan **`29 / 84`** (`T1_tau_frozen`). Sesuai `exp005_paired_tests_holm.csv` (`AUDIT_EXP005_2026-12-18.md` §4 Minor-2), kontras `AD3` ($n=20$, `T2`) terhadap `M1` yang tepat adalah: `AD3_A_contrast_1.30_n20_s42` (`64` menguntungkan `AD3` vs `1` merugikan, `p_holm = 3.01e-16`), `AD3_A_brightness_1.25_n20_s42` (`44` vs `1`, `p_holm = 2.12e-10`), dan `AD3_A_brightness_1.40_n20_s42` (`42` vs `0`, `p_holm = 3.73e-11`).
   - **Keamanan Error Defek & Kontras Referensi `vs M1` (McNemar — Terselaraskan dengan Audit `v1.1` Minor-2):** Pada `T2_tau_recal`, **`0 / 84`** kontras signifikan di `adapted_vs_M0_on_target` (`min p_holm = 0.656`), `adapted_vs_M0_on_reference` (`min p_holm = 1.0`), maupun `adapted_vs_M1_on_target` (`min p_holm = 0.656`). Pada `T1_tau_frozen`, satu konfigurasi (`AD3_A_contrast_1.30_n20_s42`) signifikan McNemar defek terhadap `M0` (`+1.54 pp` target, `12 vs 0`, `p_holm = 0.041`; `+1.66 pp` referensi, `13 vs 0`, `p_holm = 0.0205`) **sekaligus identik signifikan terhadap `M1` pada `adapted_vs_M1_on_target` (`12 vs 0`, `p_holm = 0.041`, karena baik `M0` maupun `M1` ber-FN `0` pada `contrast_1.30`)**, yang ketiganya tetap berada di bawah batas *guardrail* protokol awal (`FNR = 1.54%` dan `2.43%` vs `5.0%` dan $\Delta\text{FNR} \le +2.0\text{ pp}$). Selain itu, pada keluarga `adapted_vs_M1_on_reference` rezim `T1_tau_frozen`, terdapat **`6 / 84`** kontras normal signifikan yang seluruhnya berasal dari `AD2` (`p_holm <= 0.041`, yaitu `AD2` pada `brightness_1.25` $n=10/20$, `brightness_1.40` $n=5/10/20$, dan `contrast_1.30` $n=10$), mempertegas kerapuhan `AD2` terhadap kondisi referensi bila ambang dibekukan (`T1`).
2. **Diagnostik Mekanistik *New-Anchor Hit Rate*:** Pada `AD1` ($n=20$, Skema A `seed=42`), *patch* maksimum citra **normal** jauh lebih sering tertambat ke *anchor* adaptasi baru dibandingkan citra **defek** di rezim terang/kontras tinggi (`brightness_1.10`: `42.70%` vs `18.95%`; `brightness_1.25`: `67.42%` vs `34.44%`; `brightness_1.40`: `60.67%` vs `48.14%`; `contrast_1.30`: `53.93%` vs `23.30%`), menjelaskan mengapa AUROC pulih tajam tanpa memicu lonjakan FNR. Pada `brightness_0.60`, hit rate tercatat `43.82%` normal vs `57.87%` defek (namun AUROC tetap `0.9922`). Pada `AD2` ($K=5.000$), jumlah *anchor* baru yang bertahan pasca-kompresi ulang meningkat seiring ekstremitas pergeseran ($n=20$: `384` di `b0.60`, `546` di `b1.10`, `759` di `b1.25`, `933` di `b1.40`, dan `911` di `c1.30`).
3. **Konsistensi Skema B (*Unseen-Normal*) & Variabilitas Seed ($R = 3$, Terselaraskan dengan Koreksi QA #4):**
   - Pada Skema B (`val_adapt_pool` 20 *unseen* vs `val_calib_holdout` 60), `AD1_B` ($n=20$, `T2_tau_recal`) mencapai AUROC **`0.9932`** (`b0.60`, FPR `24.72%`), **`0.9883`** (`b1.10`, `33.71%`), **`0.9259`** (`b1.25`, `84.27%`), **`0.8958`** (`b1.40`, `85.39%`), dan **`0.9894`** (`c1.30`, `70.79%`) — membuktikan pemulihan **bukan** artefak pemakaian ulang citra `train.csv` bersih.
   - Variabilitas antar-seed (`42, 100, 2026`, `AD1` Skema A `T2_tau_recal`) menyempit seiring pertambahan $n$: pada `brightness_0.60`, simpangan baku FPR turun dari `8.10 pp` ($n=5$) $\to$ `6.87 pp` ($n=10$) $\to$ `4.05 pp` ($n=20$, rentang `13.48%–21.35%`); pada `contrast_1.30` $n=20$, `std = 4.49 pp` (`61.80%–70.79%`). Sesuai Koreksi QA #4 (`AUDIT_EXP005_2026-12-18.md` §4 Minor-4) dan verifikasi lintas seed `REANALYSIS_EXP005_FNR_AT_FPR_2026-12-19.md` §2a, FNR maksimum di seluruh 45 bank Skema A `AD1` pada `T2_tau_recal` khusus kondisi **`target`** adalah **`0.896%`** (`7/781` FN, `0.008962868118`) pada `AD1_A_brightness_0.60_n20`, yang **bernilai identik (seri/*3-seed tie*) pada ketiga seed (`s42`, `s100`, dan `s2026`, tidak eksklusif `s100` maupun `s2026`)**, dan mencapai **`1.02%`** (`0.010243`, `AD1_A_contrast_1.30_n5_s42`) bila menyertakan `reference_1.00`.
4. **Sensitivitas $\tau$ (`p90`–`p99`) & *Repeated-Capture* (`S0/S3a/S3b`):**
   - Menaikkan kuantil validasi ke `p99` menurunkan FPR tetapi dapat melanggar *guardrail* FNR pada kondisi non-saturasi (`AD1 b0.60 n=20 p99`, $\tau = 2.5020$: FPR `1.12%`, tetapi FNR melonjak ke **`7.55%`** $> 5\%$). Sebaliknya pada `AD3 contrast_1.30 n=20`, `p99` ($\tau = 2.4376$) menekan FPR hingga **`14.61%`** dengan FNR tetap aman **`1.41%`** (BA `91.99%`).
   - Pada uji eksklusi kandidat *repeated-capture* (`S3b_broad_exclusion_image`, menyisakan **25 citra normal** & 746 defek — indikatif), *arah* perbaikan `AD3_A_contrast_1.30_n20_s42` tetap bertahan terhadap `M0` (`FPR 100.00% = 25/25`, AUROC turun dari `0.8680` ke **`0.7922`**) dan `M1` (`FPR 96.00%`, AUROC `0.8781`), namun **besaran FPR melonjak signifikan**: pada `AD3` `contrast_1.30`, FPR `T2_tau_recal` naik dari `22.47%` (`S0_full`) $\to$ `25.68%` (`S3a`, 74N) $\to$ **`36.00%` (`9/25`)** pada `S3b` (`FNR 0.67%`, AUROC **`0.9760`** vs `0.9895` `S0`), sedangkan `T1_tau_frozen` naik dari `13.48%` $\to$ **`24.00%` (`6/25`, `FNR 1.47%`)**. Pola serupa terlihat pada `M0 reference_1.00` yang naik dari `11.24%` (`S0`) menjadi **`16.00%` (`4/25`)** pada `S3b` (sementara `AD3 reference_1.00` bertahan di `0.00%` pada `T1`/`T2`, `AUROC 0.9974`). Lonjakan FPR pada `S3b` ini mengindikasikan secara jujur bahwa sebagian performa mutlak pada `S0_full` ikut ditopang oleh komponen berulang (*repeated capture*) lintas split.

### 4.8.5 Profil Biaya Adaptasi, Latensi, dan VRAM (`EXP005` Blok B — Tahap-2 PatchCore RoI Terisolasi)

> **Label Isolasi Wajib:** **Benchmark komputasi tahap-2 (PatchCore RoI) terisolasi; BUKAN akurasi deteksi multi-objek YOLO.** Diukur pada RTX 3050 Laptop 6GB memakai tepat 10 citra uji tetap `EXP004` (`20 warmup + 50 measured iterations`, 24 sel `ok`). Angka sesi `EXP005` Blok B tidak dicampur dengan sesi `EXP004` Blok 3.

Waktu pembangunan satu bank adaptasi sangat cepat dan praktis secara lokal: **`0.25–1.80 detik`** (`AD1`), **`1.44–3.03 detik`** (`AD2`), dan **`0.37–1.91 detik`** (`AD3`), menghasilkan berkas checkpoint `.pt` berukuran **`29.30–41.31 MiB`**. Profil latensi inferensi dan penggunaan VRAM pasca-adaptasi disajikan pada Tabel 4.10.

**Tabel 4.10 Profil Latensi Median (ms), p95, *Throughput*, dan VRAM Tahap-2 RoI Pasca-Adaptasi (`EXP005` Blok B, RTX 3050 6GB)**

| `config_id` | $K$ | $N_{\text{RoI}}$ | Mode | Median (ms) | p95 (ms) | `cdist` (ms) | Throughput (RoI/s) | Base Alloc (MiB) | Peak Alloc / Res (MiB) |
| :--- | ---: | ---: | :--- | ---: | ---: | ---: | ---: | ---: | :--- |
| `M0_K5000` | 5.000 | 1 | `sequential_batch1` | 47.37 | 53.98 | 6.74 | 21.11 | 295.06 | 375.93 / 420.0 |
| `M0_K5000` | 5.000 | 10 | `batched` | **367.12** | 394.19 | 76.32 | 27.24 | 306.18 | 580.20 / 684.0 |
| `AD1_n5_K5512` | 5.512 | 1 | `batched` | 52.29 | 69.47 | 8.01 | 19.12 | 308.48 | 381.11 / 422.0 |
| `AD1_n5_K5512` | 5.512 | 10 | `batched` | 379.22 | 418.67 | 84.77 | 26.37 | 308.48 | 594.44 / 708.0 |
| `AD1_n10_K6024` | 6.024 | 1 | `batched` | 50.81 | 58.37 | 9.40 | 19.68 | 312.18 | 390.47 / 426.0 |
| `AD1_n10_K6024` | 6.024 | 10 | `batched` | 387.09 | 415.31 | 92.08 | 25.83 | 312.18 | 609.15 / 758.0 |
| `AD1_n20_K7048` | 7.048 | 1 | `batched` | 55.03 | 67.76 | 10.53 | 18.17 | 318.18 | 406.47 / 438.0 |
| `AD1_n20_K7048` | 7.048 | 10 | `batched` | **406.08** | 456.79 | 109.05 | 24.63 | 318.18 | **638.09 / 828.0** |
| `AD2_n20_K5000` | 5.000 | 1 | `batched` | 49.51 | 64.92 | 7.41 | 20.20 | 306.18 | 374.27 / 424.0 |
| `AD2_n20_K5000` | 5.000 | 10 | `batched` | 375.42 | 397.87 | 78.34 | 26.64 | 306.18 | 581.14 / 704.0 |
| `AD3_n20_K7048` | 7.048 | 1 | `batched` | 68.45 | 85.99 | 9.42 | 14.61 | 318.18 | 406.47 / 438.0 |
| `AD3_n20_K7048` | 7.048 | 10 | `batched` | **523.99** | 570.72 | 106.12 | 19.08 | 318.18 | **638.09 / 828.0** |

Ekspansi *memory bank* dari $K=5.000$ (`M0`) ke $K=7.048$ (`AD1_n20_K7048`) pada `N=10` *batched* dalam satu sesi yang sama hanya menambah latensi median sebesar **`+38.96 ms`** (`367.12 -> 406.08 ms`, atau `+10.6%`), sejalan dengan pertumbuhan linier deterministik tahap `cdist` GPU (`76.32 -> 109.05 ms`, atau `+32.73 ms`), sementara puncak VRAM tetap rendah pada **`638.09 MiB` *allocated* / `828.0 MiB` *reserved*** (`baseline_vram_allocated_mib` stabil `306.18–318.18 MiB` tanpa *drift*). Namun, interpretasi angka latensi ini memerlukan **dua kualifikasi teknis penting**:
1. **Dominasi Pra-Pemrosesan CPU pada `AD3`:** Pada `AD3_n20_K7048` (`N=10` *batched*, total `523.99 ms`), sebesar **`56.5%`** (`56.54%`, yakni `296.27 ms` dari `523.99 ms`) berasal dari **pra-pemrosesan CPU NumPy/PIL** yang belum dioptimasi (`preprocess_median_ms` naik dari `~172–173 ms` pada `M0`/`AD1` menjadi `296.27 ms`), sedangkan komputasi GPU (`backbone` `114.22 ms` + `cdist` `106.12 ms`) hanya `220.34 ms`. Dengan demikian, *bottleneck* utama `AD3` saat ini berada pada pra-pemrosesan CPU, bukan pada ekstraksi fitur atau pencarian bank GPU.
2. **Variabilitas/*Jitter* Antar-Sesi pada Laptop Non-RTOS:** Perbandingan konfigurasi identik `M0_K5000` `N=10` *batched* antara sesi `EXP004` Blok 3 (`325.84 ms`) dan sesi `EXP005` Blok B (`367.12 ms`) menunjukkan ***jitter* antar-sesi sebesar `+41.28 ms` (`+12.7%`)** — lebih besar daripada biaya ekspansi bank $K=5.000 \to 7.048$ (`+38.96 ms`). Oleh karena itu, angka `+38.96 ms` harus dibaca secara ketat sebagai perbandingan *within-session* yang terverifikasi oleh komponen GPU `cdist` (`+32.73 ms`), bukan klaim ketepatan absolut lintas-sesi pada perangkat non-RTOS. Pada mode `sequential_batch1` ($N=10$), seluruh 6 konfigurasi mencatat median `508.05–694.05 ms`.

---

## 4.9 Sintesis Pembahasan, Integritas Audit (`EXP004` & `EXP005`), dan Keterbatasan Penelitian

Secara terpadu, rangkaian tiga tahap teraudit (`EXP001`–`EXP005`) menjawab kelima rumusan masalah dalam satu narasi ilmiah yang koheren:
1. **Tahap 1 — Mekanisme Kerapuhan Baseline (`RQ1`):** Pada peredupan non-saturasi (`brightness_0.60`), kegagalan bukan akibat hilangnya daya pisah cacat melainkan akibat *feature drift* (`Phase 1`) dan relokasi *patch* maksimum (`Phase 2`) yang mendorong skor normal melampaui $\tau$ beku tanpa memerlukan *hard clipping*. Sebaliknya, pada pencerahan berlebih dan kontras ekstrem, ketimpangan kecerahan bawaan dataset (`EXP002`) mempercepat *highlight clipping* pada citra normal hingga meruntuhkan AUROC.
2. **Tahap 2a — Peran dan Batas Mitigasi *Zero-Shot* serta *Ablation* (`RQ2`, `RQ3`, `RQ4`):** `M1` membatalkan pergeseran afin global tanpa merusak tekstur mikro (berbeda dari `M3`) maupun bergantung pada ambang *foreground* statis (berbeda dari `M2`), sementara `layer3` memberi ketahanan lebih tinggi terhadap variasi kontras daripada `layer2`. Namun saat *clipping* menghilangkan sinyal masukan secara permanen (`brightness >= 1.25`, `contrast 1.30`), baik `M1` maupun `layer3` tetap kolaps. Hasil negatif `b=9` menegaskan bahwa perbaikan rumus skoring jarak saja tidak menyelesaikan pergeseran representasi fotometrik.
3. **Tahap 2b–3 — Nilai Tambah, *Calibration-Domain Mismatch*, dan Batas Fisik Adaptasi *Memory Bank* Beku (`RQ5`):** Menambahkan hanya $n = 20$ citra normal kondisi target ke *memory bank* tanpa melatih ulang CNN (`EXP005`) memulihkan AUROC secara substansial di rezim saturasi/kontras tinggi (`0.4932 -> 0.9403`, `0.4254 -> 0.9250`, `0.8680 -> 0.9764`) dan, bila digabungkan dengan `M1` (`AD3`), menurunkan FPR `contrast_1.30` ke `22.47%` (`T2`) / `13.48%` (`T1`) sekaligus mempertahankan kelayakan operasi target pada re-analisis *read-only* (**`FNR@FPR<=5% = 3.46%`** empiris ketat / **`2.82%`** linear `p95`, BA `96.02%`) dengan tambahan biaya dalam-sesi yang kecil (`+38.96 ms`, `638.09/828.0 MiB`). Namun, re-analisis `EXP005` juga menyingkap tiga batas kritis: (a) *guardrail* `FNR <= 1.66%` (`0/340`) pada `T2_tau_recal` bersifat bersyarat akibat *calibration-domain mismatch* ($\tau$ bersih mendarat di sekitar median normal target); (b) pada titik operasi realistis `FPR <= 5%`, `AD3` pada `brightness_1.25/1.40` mengalami ledakan FNR **`24.20%`/`40.97%`** empiris ketat (**`23.82%`/`38.16%`** linear `p95`), yang menjadi bukti operasional utama batas fisik *highlight clipping* (*many-to-one*); dan (c) adaptasi bersifat spesifik-pergeseran (*non-transferable* lintas arah gelap vs terang).
4. **Integritas Audit Independen QA & Re-analisis *Read-Only*:** Baik `EXP004` (`875/875` input imutabel, `100/100` luaran cocok SHA-256) maupun `EXP005` (`984/984` input imutabel, `288/288` luaran cocok SHA-256, `0` irisan *anti-leakage*, `0` NaN/Inf, galat rekomputasi $\le 4{,}98 \times 10^{-10}$) lulus audit independen QA dengan putusan **`PASS WITH NOTES`**, dan rekomputasi *read-only* `REANALYSIS_EXP005_FNR_AT_FPR_2026-12-19.md` memverifikasi kembali `288/288` manifest SHA-256 tetap utuh. Seluruh catatan minor dokumentasi pada laporan teknis `EXP004`, keempat catatan minor `EXP005`, dan keempat catatan minor audit draf `v1.1` telah dikoreksi langsung menggunakan CSV/NPZ sumber dalam bab ini.

Meskipun demikian, penelitian ini tetap memiliki **sembilan keterbatasan utama** yang membatasi generalisasi kesimpulan:
1. **Status *Previously Exposed Test Set*:** Seluruh pengujian `EXP003`–`EXP005` menggunakan 870 citra `test.csv` yang sama, sehingga bersifat **diagnostik-eksploratori** (dan simulasi adaptasi terkontrol pada `EXP005`), bukan validasi konfirmatori *untouched*; pemilihan `M1`, 5 kondisi target, dan `AD3` tetap mengandung risiko *design/hypothesis overfitting* terhadap 89 citra normal yang sama meski *zero-pixel-leakage* lolos mutlak.
2. **Perturbasi Digital vs Pencahayaan Fisik Nyata:** Operator digital tidak mereplikasi spektrum lampu fisik, bayangan 3D, pantulan spekular optik nyata, maupun *auto-exposure* kamera pabrik (berbeda dari akuisisi fisik pada Heckler-Kram et al., 2025).
3. **Ketiadaan ID Komponen Fisik, Masker Lokalisasi, dan Batasan Lisensi:** Independensi komponen fisik sejati belum dapat dibuktikan — pada `S3b` (`25` normal bebas kandidat *repeated-capture*), FPR `AD3 contrast_1.30` melonjak ke `36.00%` (`T2`) / `24.00%` (`T1`) dan `M0 reference_1.00` ke `16.00%`, menunjukkan sebagian performa `S0` ikut ditopang *repeated capture* — akurasi lokalisasi cacat tingkat piksel belum dapat diukur, dan lisensi **CC BY-NC-ND 4.0** melarang redistribusi citra turunan.
4. **Cakupan Blok 2 `EXP004` (`9/15` Kondisi) & Diskontinuitas `B4` $\to$ `AD3`:** Enam kondisi lain belum diukur pada *ablation* Blok 2, dan kombinasi pemenang deskriptif Blok 2 **`B4 + AD1` (`M1 + layer3 + append`, 1.024-d)** serta uji `AD3` pada `brightness_1.10` belum dieksperimenkan karena `EXP005` mengunci basis 1.536-d (`M1`).
5. ***Calibration-Domain Mismatch*, Batas Fisik *Clipping*, & Kekhususan Pergeseran (`EXP005`):** Kalibrasi `T2_tau_recal` pada domain bersih menyebabkan ketidakcocokan ambang di domain target, adaptasi *single-shift* tidak mentransfer lintas-arah (*negative spillover*), dan pada `FPR <= 5%` kondisi saturasi berat (`brightness_1.25/1.40`) tetap memicu `FNR = 24%–41%` akibat *highlight clipping* (*many-to-one*).
6. **Varians Kalibrasi Ekor Sampel Terbatas (`validation.csv` $n=80$):** Bahkan pada kondisi bersih `reference_1.00`, `M0` menghasilkan FPR `11.24%` (>2× target `p95` `5%`) karena `val_p95 = 2.3677 < test_norm_p95 = 2.4046`, dan rekonstruksi eksak 80 skor validasi *unrounded* asli `EXP001` berstatus `BLOCKED` pada Reanalisis Final 12 Desember 2026 (walaupun `val_scores_float64.npz` `EXP004`/`EXP005` cocok eksak dengan $\tau_{\text{M0}}$).
7. **Studi Diagnostik *Intra-Pipeline* Tanpa Pembanding Lintas-Paradigma:** Penelitian hanya membandingkan varian *Simplified PatchCore* secara internal dan tidak menjalankan uji tanding langsung terhadap PaDiM, *Reverse Distillation*, HIT-MiLF, atau FAM, sehingga tidak ada klaim keunggulan atas paradigma non-PatchCore.
8. **Dominasi CPU & *Jitter* Antar-Sesi pada Benchmark Tahap-2 Terisolasi:** Baik `EXP004` Blok 3 maupun `EXP005` Blok B tidak mengukur detektor multi-objek (seperti YOLO), `56.5%` latensi `AD3_n20_K7048` (`296.27/523.99 ms`) bersumber dari pra-pemrosesan CPU NumPy/PIL, dan *jitter* antar-sesi laptop non-RTOS pada `M0_K5000` (`+41.28 ms`) melebihi tambahan biaya dalam-sesi ekspansi bank (`+38.96 ms`).
9. **Ketiadaan Evaluasi Ambang *Regime-Aware* Berbasis Domain Target:** Karena $n \in \{5, 10, 20\}$ terlalu kecil untuk kalibrasi kuantil `p95` target yang stabil, pengembangan strategi kalibrasi ambang adaptif tetap menjadi pekerjaan lanjutan.
