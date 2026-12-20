# BAB IV
# HASIL DAN PEMBAHASAN

> **Status Dokumen:** Draf Naskah Skripsi v2.1 (20 Desember 2026; Revisi Terpadu Pasca-Audit Putaran 2 Berbasis Bukti Teraudit 4 Tahap `EXP001`–`EXP006`, Audit Independen `AUDIT_EXP004_2026-12-18.md`, `AUDIT_EXP005_2026-12-18.md`, `AUDIT_THESIS_DRAFT_V1_1_2026-12-18.md`, Re-analisis *Read-Only* `REANALYSIS_EXP005_FNR_AT_FPR_2026-12-19.md`, Audit QA `AUDIT_HASIL_EXP006_2026-12-20.md` [`LOLOS`], Tinjauan Penguji `REVIEW_HASIL_EXP006_2026-12-20.md` [`DITERIMA` dengan 7 Batasan Klaim Wajib], serta Cetak Biru `SINTESIS_V2_1_RESEARCHERE_2026-12-20.md`).  
> **Label Evaluasi Wajib:** Seluruh hasil pengujian pada 870 citra `test.csv` pada `EXP003`–`EXP004` berstatus **"Evaluasi Diagnostik-Eksploratori pada *Previously Exposed Test Set*"**, seluruh hasil `EXP005` berstatus **"Simulasi Adaptasi Terkontrol - Evaluasi Diagnostik-Eksploratori pada *Previously Exposed Test Set* (n=870)"**, analisis titik operasi `FNR@FPR<=5%`/`10%` (§4.8.3) berstatus **"Rekomputasi *Read-Only* Skor Tersimpan (bukan reproduksi inferensi baru)"**, dan seluruh hasil `EXP006` (§4.9) berstatus **"Simulasi Adaptasi Terkontrol - Evaluasi Diagnostik-Eksploratori Mekanistik pada Previously Exposed Test Set (n=870)"** — bukan validasi konfirmatori *untouched* dan bukan jaminan performa lini produksi nyata. Angka desimal pada tabel merujuk langsung pada CSV/NPZ sumber teraudit.

---

## 4.1 Hasil Baseline, Reproduktibilitas, dan Audit Integritas (`EXP001` & `AUDIT002`)

Model baseline *Simplified PatchCore* (`M0_baseline_frozen`: `wide_resnet50_2` beku, `layer2+layer3` 1.536 dimensi, $K = 5.000$ *anchor* atau rasio efektif $1{,}395\%$ dari 358.400 *patch* latih, skor 1-NN $L_2$ murni) menghasilkan ambang batas kalibrasi validasi persentil ke-95 (dari 80 citra normal `validation.csv`) sebesar **$\tau_{\text{M0}} = 2.3677060485$**.

Pada kondisi bersih asli (`reference_1.00`, 870 citra uji: 89 normal dan 781 defek), baseline `M0` mencapai kinerja pemeringkatan yang sangat tinggi, namun sudah menunjukkan laju alarm palsu operasional di atas target nominal $5\%$:
- **AUROC:** `0.99734` (CI 95% `[0.9949, 0.9991]`), **Average Precision (AP):** `0.99970`.
- **FPR:** **`11.24%`** (`10/89` normal ditolak keliru; CI 95% `[5.62%, 18.01%]`). Pada skor tersimpan, teramati perbedaan ekor distribusi normal antara sampel validasi ($n_{\text{val}} = 80$) dan sampel normal uji ($n_{\text{test,norm}} = 89$), yakni **`val_p95 = 2.3677 < test_norm_p95 = 2.4046`**, sehingga ambang kalibrasi berada sedikit di bawah `test_norm_p90` (`2.3713`). Ketidakpastian estimasi kuantil pada sampel terbatas merupakan salah satu penjelasan yang layak atas selisih ekor tersebut dan turut tercermin pada *bootstrap* $\tau$ Tabel 4.6 (`FPR` rata-rata `11.74%`).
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

Temuan `EXP002` memberi konteks observasional bagi `EXP003`–`EXP005`; namun rerata kecerahan `EXP002` sendiri tidak menentukan massa ekor intensitas atas. Untuk asimetri *clipping*, bukti langsung berasal dari statistik piksel `EXP003` (`image_quality_statistics.csv`), misalnya pada `brightness_1.25`, fraksi piksel klip atas rata-rata mencapai **`23,42%`** pada kelas normal dibandingkan **`11,56%`** pada kelas defektif.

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
   - Pengukuran Phase 1 menunjukkan perpindahan representasi *patch* 1.536-d (*feature drift*) yang berasosiasi dengan perubahan kinerja pada semua kondisi (misalnya median pergeseran $L_2$ pada `brightness_0.60` normal `0.97615`, dan melonjak pada `brightness_1.40` normal `1.82527` dibandingkan defek `1.36819`).
   - Sebagai dekomposisi aljabar eksak skor citra ($\Delta S = A + B$), Phase 2 memperlihatkan bahwa pada `brightness_0.60` normal, lokasi *patch* maksimum berpindah pada `74.16%` citra dan **19 dari 29 FP baru membutuhkan kontribusi relokasi $B$** (median $A = +0.0308$, median $B = +0.0781$).
   - Kondisi `brightness_0.60` memiliki **`hard_clip_high = 0` dan `hard_clip_low = 0`**, namun tetap memicu 29 FP baru. Hal ini memberikan **falsifikasi terbatas** bahwa *hard clipping* bukan syarat perlu bagi seluruh inflasi FP. Sebaliknya, pada kondisi terang ekstrem (`brightness_1.40`), kontrol kurva halus (`ctrl_b140_smooth`) mengubah pemetaan nada sekaligus menghilangkan klip keras; kenaikan AUROC dari `0.42535` ke `0.84101` menunjukkan respons model terhadap paket transformasi tersebut, sementara FPR tetap `97.75%`.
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
- **Perubahan FNR dan Hasil Uji:** Berdasarkan verifikasi audit terhadap `exp004_blok1_paired_tests_holm.csv`, `M1` sedikit menambah error defek pada **12 kondisi** (dan 3 kondisi sama: `brightness_1.25`, `brightness_1.40`, `contrast_1.30`), dengan FNR rata-rata `0.96%` dan tidak ditemukan kenaikan FNR yang signifikan pasca-Holm ($p_{\text{Holm}} \ge 0.547$, terkecil `0.546875` pada `brightness_0.60`). Perlu ditegaskan bahwa ketiadaan kenaikan signifikan setelah koreksi Holm tidak menetapkan kesetaraan ataupun noninferioritas FNR.

### 4.4.2 Kegagalan `M1` pada Saturasi Digital Tinggi (`brightness >= 1.25`, `contrast 1.30`)
Keunggulan `M1` secara tegas bersifat **parsial pada rentang fotometrik moderat**. Pada tiga kondisi saturasi/kontras tinggi, `M1` tetap mengalami kolaps operasional:
- `brightness_1.25`: FPR **`97.75%`** (AUROC `0.6905`, meski naik $+0.1973$ dari `M0`),
- `brightness_1.40`: FPR **`100.00%`** (AUROC `0.5728`, meski naik $+0.1475$ dari `M0`),
- `contrast_1.30`: FPR **`93.26%`** (AUROC `0.9292`).

Setelah beberapa intensitas dipetakan ke satu nilai jenuh, intensitas sumber pada piksel tersebut tidak dapat direkonstruksi secara unik dari hasil transformasi. Penurunan AUROC atau kenaikan FNR pada kondisi yang diuji konsisten dengan hilangnya sebagian petunjuk visual. Besarnya kontribusi piksel cacat, keterlihatan cacat mikro, dan peran masing-masing lapisan tidak diukur secara langsung.

### 4.4.3 Bukti Komparatif Kegagalan Desain `M2` dan `M3`
1. **Kerapuhan Ambang Tetap pada `M2` (*Foreground-Masked Alignment*):** Karena masker *foreground* memakai ambang Otsu tetap dari data latih bersih (`116/255`), peredupan `brightness_0.60` menyusutkan area *foreground* di bawah $5\%$ sehingga memicu *guard fallback* pada **153 dari 870 citra (17.59%)** (dengan fraksi *clip-low* rata-rata `0.3868`). Akibatnya, metrik pada `brightness_0.60` jatuh ke **FPR `100.00%` dan AUROC `0.6139`** (serta `brightness_0.75` FPR `100.00%`), sehingga FPR rata-rata 15 kondisi memburuk menjadi **`45.69%`** (lebih buruk dari `M0` `38.13%`).
2. **Penurunan Metrik Pemeringkatan dan Sensitivitas pada `M3` (CLAHE Terkontrol):** Meskipun menurunkan FPR rata-rata ke `31.24%` ($\tau_{\text{p95}} = 2.6066$), `M3` mencatat **AUROC rata-rata terendah (`0.8700`, minimum `0.2786` pada `brightness_1.40`)** dan **FNR rata-rata tertinggi (`1.57%`; `2.05%` pada `reference_1.00`)** dibandingkan ketiga varian lain pada Tabel 4.2.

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

Tiga temuan arsitektural kunci muncul dari Tabel 4.4 (dengan tiga acuan peringkat yang harus dibedakan secara tegas: **`A2`** mencatat AUROC rata-rata tertinggi di seluruh varian *ablation* **`0.9609`**; **`B4`** mencatat AUROC rata-rata tertinggi di cabang `M1` **`0.9558`** sekaligus FPR rata-rata terendah di seluruh varian *ablation* **`24.09%`**; dan **`B6`** mencatat AUROC referensi tertinggi **`0.9989`**):
1. **Sensitivitas Pemilihan Lapisan Fitur (`layer3`) dan *Trade-Off* `B4`:** Sebagaimana disoroti dalam kajian sensitivitas ekstraktor fitur pra-latih (Heckler et al., 2023), pemilihan lapisan menengah memengaruhi ketahanan ruang fitur terhadap pergeseran. Di bawah `M0`, `A2` (`layer3`) menurunkan FPR rata-rata 9 kondisi dari `46.19%` ke `24.59%` (`contrast_1.15`: `80.90% -> 7.87%`, $p_{\text{Holm}} = 4.88 \times 10^{-18}$; `brightness_1.10`: `49.44% -> 23.60%`, $p_{\text{Holm}} = 1.98 \times 10^{-5}$) dan mencatat AUROC rata-rata tertinggi di seluruh *ablation* (**`0.9609`** vs `0.9078`), namun menaikkan FNR signifikan pada `reference_1.00` (`3.07%`, $p_{\text{Holm}} = 0.00304$). Ketika dipadukan dengan `M1`, **`B4` (`M1 + layer3 + K=5000 + 1-NN`, 1.024-d)** mencatat FPR rata-rata terendah di seluruh *ablation* (**`24.09%`**, referensi **`1.12%`**) dan AUROC rata-rata tertinggi di cabang `M1` (**`0.9558`**, referensi **`0.9981`**), dengan `brightness_1.10` FPR `14.61%` ($p_{\text{Holm}} = 0.0198$ vs `M1`), `contrast_1.15` `7.87%`, dan `contrast_1.30` `82.02%`. Meskipun demikian, **`B4` tidak unggul tanpa biaya**: FNR tingkat citra `B4` sedikit lebih tinggi daripada `M1` pada `reference_1.00` (`1.79%` vs `1.15%`), `brightness_1.10` (`2.18%` vs `1.02%`), dan `gamma_0.70` (`2.56%` vs `1.92%`, ketiganya tidak signifikan pasca-Holm); perbedaan resolusi peta fitur `layer3` ($16 \times 16$) dibandingkan `layer2` ($32 \times 32$) dipertahankan semata sebagai **hipotesis penjelas** (bukan bukti terukur atas hilangnya sinyal cacat *pinhole* karena ketiadaan masker piksel). Selain itu, **bahkan `B4` tetap kolaps pada saturasi berat** (`brightness_1.25` FPR `97.75%`, AUROC `0.7225`; `contrast_1.30` `82.02%`). Perlu dicatat bahwa pada `EXP005` (§4.8), protokol mengunci basis 1.536-d (`M1`) untuk menjaga kesetaraan dimensi dengan `AD1`/`AD2`, sedangkan evaluasi simetris kombinasi **`B4 + AD1`** (`1.024-d`) versus **`AD3`** (`1.536-d`) dilaksanakan secara penuh pada Tahap 4 (`EXP006` Blok 4, §4.9.4).
2. **Efek Ukuran *Coreset* $K$:** Memperkecil bank ke `K = 1000` (`A3`/`B5`) menaikkan FNR rata-rata secara tajam (`6.52%` / `2.89%`; `reference_1.00` `10.12%` / `3.71%`). Pada sembilan kondisi, peningkatan $K$ dari `5.000` ke `10.000` dengan kalibrasi ulang tiap varian menurunkan FPR rata-rata di cabang `M0` dari `46.19%` menjadi **`37.08%`** (`A4`; `-9.11 pp`), sementara di cabang `M1` meningkat dari `28.09%` menjadi **`29.21%`** (`B6`, sekaligus meraih AUROC referensi tertinggi `0.9989`). Kontras `A4` terhadap `M0` pada `brightness_0.60` sebesar **`-30.34 pp`** ($p_{\text{Holm}} = 9.39 \times 10^{-6}$) dan pada `contrast_1.15` sebesar **`-31.46 pp`** ($p_{\text{Holm}} = 2.02 \times 10^{-5}$), berdasarkan McNemar eksak dua sisi pada citra normal dan koreksi Holm pada keluarga *ablation* (`exp004_blok2_ablation_deltas_holm.csv` baris 116 dan 140). Pada `B6` terhadap `M1`, tidak ada kontras FPR yang signifikan setelah Holm (rerata sembilan kondisi pada `exp004_blok2_aggregate_by_variant.csv` bersifat deskriptif dan bukan *p-value* agregat).
3. **Hasil Negatif Varian Lokal Per-*Patch* `b = 9`:** Setelah kalibrasi ulang $\tau$, varian lokal per *patch* `b = 9` (`b9_density_reweight`, Pers. 2.3) mencatat rerata FPR **`47.07%`** (`A5`) dan **`29.21%`** (`B2`), dibandingkan `46.19%` (`M0`) dan `28.09%` (`M1`). Tidak ditemukan penurunan FPR signifikan pasca-Holm bagi varian lokal tersebut (`0` kontras normal signifikan). **Persamaan (7) asli Roth et al. (2022) (Pers. 2.2), yang memakai tetangga $\mathcal{N}_b(m^*)$ di sekitar *anchor* terpilih $m^*$, berada di luar uji ini** sehingga hasil negatif varian lokal ini tidak mengklaim gugurnya formulasi resmi PatchCore.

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

### 4.7.2 Sensitivitas Perubahan Komposisi Eksklusi Kandidat *Repeated-Capture* (`S0 / S3a / S3b`)
Sebagai analisis sensitivitas perubahan komposisi sampel uji, pola peringkat FPR (`M1` terbaik, disusul `M3`, `M0`, dan `M2`) dan AUROC (`M1` tertinggi) tetap stabil di seluruh skenario eksklusi:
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
1. **Peredupan Tanpa Klip (`brightness_0.60`) dan Pencerahan Transisi (`brightness_1.10`):** Pada peredupan tanpa klip `brightness_0.60`, `AD1` menurunkan FPR dari `43.82%` (`M0`) menjadi `19.10%` (`T2`, atau `13.48%` pada `T1_tau_frozen`, FNR `1.41%`) pada $n=20$, namun pra-pemrosesan *zero-shot* `M1` tetap jauh lebih unggul (`FPR 2.25%`, `AUROC 0.9976`). Sementara itu, pada **pencerahan transisi `brightness_1.10` (fraksi klip atas rata-rata `4,10%` pada citra normal)**, `AD1` menaikkan AUROC dari `0.8736` menjadi `0.9796` dan `AD2` ke `0.9812` (FPR `T2` `25.84%`; `AD1` `T1` `29.21%`).
2. **Pemulihan Dramatis Separabilitas Peringkat (AUROC) di Rezim Saturasi:** Tanpa melatih ulang bobot CNN, penambahan 2.048 *anchor* normal tergeser ($n=20$) di atas `M0` (`AD1`) memulihkan **AUROC** secara besar pada kondisi tempat `M0` dan `M1` gagal: `brightness_1.25` naik dari `0.4932` (`M0`) $\to$ **`0.9403`** ($\Delta = +0.4471$), `brightness_1.40` dari `0.4254` $\to$ **`0.9250`** ($\Delta = +0.4996$), dan `contrast_1.30` dari `0.8680` $\to$ **`0.9764`** ($\Delta = +0.1085$). Meskipun demikian, pada ambang $\tau_{\text{p95}}$, `AD1`/`AD2` berbasis `M0` masih menyisakan FPR tinggi (`58.43%–83.15%` pada `T2`), menunjukkan bahwa *anchor* baru berhasil memisahkan distribusi normal vs defek tetapi margin jaraknya masih melampaui $\tau$ validasi bersih.
3. **Sinergi Tertinggi pada `AD3` (`M1 + AD1`), Cakupan Skema `EXP005`, dan Batas Residual Saturasi Ekstrem:** Menggabungkan pra-pemrosesan `M1` (1.536-d) dengan ekspansi bank `AD1` ($n=20$, berjalan pada **Skema A**, sementara **Skema B pada `EXP005` khusus menguji `AD1`**) menghasilkan lompatan operasional terbesar pada **`contrast_1.30`**: FPR anjlok dari `100.00%` (`M0`) dan `93.26%` (`M1`) menjadi **`22.47%`** (`T2_tau_recal`, $\tau = 2.3863$, BA **`88.38%`**, FNR `0.77%`, AUROC **`0.9895`**) atau **`13.48%`** pada **`T1_tau_frozen`** ($\tau = 2.4466$, BA **`92.49%`**, FNR `1.54%`). Sebaliknya, pada saturasi ekstrem **`brightness_1.25`** dan **`brightness_1.40`**, walaupun `AD3` ($n=20$) memangkas FPR pada `T2` lebih dari separuh menjadi **`49.44%`** / **`52.81%`** (atau **`43.82%`** / **`48.31%`** pada `T1`), tingkat alarm palsu tersebut tidak hanya masih terlalu tinggi untuk operasi mandiri, melainkan juga menyamarkan efek ***calibration-domain mismatch*** yang dibedah secara tuntas melalui analisis `FNR@FPR<=5%/10%` pada §4.8.3. Sebagaimana dijelaskan pada §3.6.2, pengujian simetris Skema A & B untuk **`B4 + AD1`** (`1.024-d`) vs **`AD3`** (`1.536-d`) termasuk pada `brightness_1.10` selanjutnya ditutup secara tuntas pada `EXP006` Blok 4 (§4.9.4).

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
4. **Kekhususan Pergeseran (*Cross-Shift Spillover*):** Uji silang `AD1` ($n=20$, `seed=42`) menunjukkan bahwa manfaat adaptasi *memory bank* bergantung pada kondisi dan ambang: bank yang diadaptasi ke `brightness_0.60` gagal total saat diuji pada `brightness_1.25` (**FPR `100.00%`**, AUROC `0.4953` baik pada `T1` maupun `T2`), sedangkan pada transfer `brightness_1.25 -> brightness_0.60`, FPR `T1_tau_frozen` tercatat **`40.45%`** berbanding `M0` **`43.82%`**, sementara `T2_tau_recal` naik ke **`52.81%`** (AUROC `0.9965`).

### 4.8.3 Re-analisis *Read-Only* Titik Operasi `FNR@FPR<=5%` dan `FNR@FPR<=10%`: Sensitivitas Rendah pada FPR Kecil di Gain Digital Tinggi

> **Label Wajib:** **Rekomputasi *Read-Only* Skor Tersimpan (bukan reproduksi inferensi baru)** atas `scores/exp005_test_scores.npz` (`float64`, `REANALYSIS_EXP005_FNR_AT_FPR_2026-12-19.md`; `288/288` berkas `SHA256_MANIFEST.json` `EXP005` terverifikasi utuh; label populasi tetap **Simulasi Adaptasi Terkontrol - Evaluasi Diagnostik-Eksploratori pada *Previously Exposed Test Set*, $n = 870$**).

Untuk memisahkan secara tegas efek ***calibration-domain mismatch*** (ambang `T2_tau_recal` yang dikalibrasi di domain bersih) dari rendahnya daya pisah ekor pada gain digital tinggi, dilakukan rekomputasi kurva titik operasi *oracle* pada skor uji domain target untuk dua konvensi:
1. **Diagnostik *oracle* dengan kandidat ambang dibatasi pada skor normal teramati (`FPR_target <= batas`):** memilih skor normal target teramati terendah yang menjamin `FPR <= 5%` (`4/89 = 4.49%`) dan `FPR <= 10%` (`8/89 = 8.99%`) pada 89 citra normal uji domain target.
2. **Pembanding persentil linear (`p95`/`p90`):** $\tau = \text{np.percentile}(\text{normal\_target}, \{95, 90\}, \text{method='linear'})$, yang pada diskretisasi $n_0=89$ melampaui batas empiris 5%/10% (`5/89 = 5.62%` dan `9/89 = 10.11%`).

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
1. **Sensitivitas Rendah pada FPR Kecil di Gain Digital Tinggi (`brightness_1.25/1.40`):** Sebelumnya, sisa FPR `49.44%–52.81%` pada `AD3` (`T2`) tercampur dengan artefak *calibration-domain mismatch* ($\tau_{\text{recal}}$ bersih mendarat tepat pada median normal target). Ketika ambang digeser ke titik ROC diagnostik *oracle* **`FPR <= 5%`**, **`AD1`, `AD2`, dan `AD3` pada `brightness_1.25` dan `brightness_1.40` seluruhnya menunjukkan sensitivitas rendah (FNR melampaui batas `5%` secara masif)**: `AD3` melonjak ke **`24.20%`** (aturan diskret `4/89 = 4.49%`; **`23.82%`** persentil linear `p95` pada FPR aktual `5/89 = 5.62%`) pada `brightness_1.25` dan **`40.97%`** (diskret; **`38.16%`** linear `p95`) pada `brightness_1.40` — bahkan pada `FPR <= 10%` masih berada di **`19.85%–35.21%`** (`19.08%–34.19%` linear `p90`). Setelah beberapa intensitas dipetakan ke satu nilai jenuh, intensitas sumber pada piksel tersebut tidak dapat direkonstruksi secara unik dari hasil transformasi. Penurunan AUROC atau kenaikan FNR pada kondisi yang diuji konsisten dengan hilangnya sebagian petunjuk visual. Besarnya kontribusi piksel cacat, keterlihatan cacat mikro, dan peran masing-masing lapisan tidak diukur secara langsung.
2. **Pemisahan Tiga Aturan Diagnostik *Oracle* pada `AD3_A n=20` `contrast_1.30`:** Pada `contrast_1.30`, **`AD3_A` ($n=20$, Skema A)** mencatat FPR/FNR target: (a) **`4.49% / 3.46%`** pada aturan diskret lama (diagnostik *oracle* dengan kandidat ambang dibatasi pada skor normal teramati, BA `96.02%`, $\tau = 2.5332$), (b) **`5.62% / 2.82%`** pada pembanding persentil linear `p95` (yang melampaui *cap* empiris 5%, $\tau = 2.5019$), dan (c) **`4.49% / 2.82%`** (`22/781` FN) pada titik eksak Opsi 1A v2 ($\tau > L_c$ bebas *ties*, dengan FNR terburuk irisan $\mathcal{C}_2$ sebesar **`4.35%`** [`34/781`] di kondisi `reference_1.00`). Pada batas `FPR <= 10%`, tercatat FNR `2.69%` (`8/89 = 8.99%`) / `1.92%` (`9/89 = 10.11%` linear `p90`). Ketiga aturan di atas seluruhnya memakai skor uji (diagnostik *oracle*) dan bukan jaminan kelayakan operasional tanpa kalibrasi target independen (lihat §4.9).
3. **Efek Penskalaan $n$, Konsistensi Skema B, dan Variabilitas Seed ($R = 3$):** Rata-rata `FNR@FPR<=5%` empiris ketat lintas kondisi target turun konsisten seiring penambahan $n$ (`AD1_A` `s42`: `25.79%` [$n=5$] $\to$ `20.92%` [$n=10$] $\to$ `18.39%` [$n=20$]; `AD2_A`: `37.00% -> 19.92% -> 16.67%`; `AD3_A` 3 kondisi: `40.80% -> 30.13% -> 22.88%`, dibandingkan `M0` `75.16%` dan `M1` `54.67%`). Pada $n=20$, Skema B (*unseen-normal*) konsisten dengan Skema A (rata-rata `FNR@FPR<=5%` `18.10%` vs `18.39%`; `FPR<=10%` `12.93%` vs `13.24%`), dan variabilitas antar-seed `AD1_A` ($R=3$: `s42 / s100 / s2026`) menyempit tajam dari `25.79% / 18.57% / 45.74%` ($n=5$) menjadi **`18.39% / 15.11% / 17.95%`** ($n=20$).

### 4.8.4 Uji Statistik Holm–Bonferroni, Mekanisme *Anchor Hit*, Konsistensi Skema B, & Sensitivitas

1. **Uji Berpasangan Holm–Bonferroni (`exp005_paired_tests_holm.csv`, 3.048 baris — Terselaraskan dengan Koreksi QA #2):**
   - **Terhadap `M0` pada Kondisi Target (`adapted_vs_M0_on_target`):** Uji McNemar normal signifikan pada **`43 / 84`** kontras (`T1_tau_frozen`, `min p_holm = 1.11e-21`) dan **`37 / 84`** kontras (`T2_tau_recal`, `min p_holm = 2.85e-19`), antara lain `AD3_A_contrast_1.30_n20_s42` (`69` diskordan menguntungkan `AD3` vs `0` merugikan, `p_holm = 2.85e-19`), `AD3_A_brightness_1.25_n20_s42` (`45` vs `0`, `p_holm = 4.66e-12`), dan `AD3_A_brightness_1.40_n20_s42` (`42` vs `0`, `p_holm = 3.68e-11`). Pada skor kontinu normal (*Wilcoxon signed-rank*), **`84 / 84`** kontras turun signifikan dibanding `M0` (`p_holm <= 1.89e-4`).
   - **Terhadap `M1` pada Kondisi Target (`adapted_vs_M1_on_target` — Koreksi QA #2):** Uji McNemar normal signifikan pada **`38 / 84`** kontras (`T2_tau_recal`) dan **`29 / 84`** (`T1_tau_frozen`). Sesuai `exp005_paired_tests_holm.csv` (`AUDIT_EXP005_2026-12-18.md` §4 Minor-2), kontras `AD3` ($n=20$, `T2`) terhadap `M1` yang tepat adalah: `AD3_A_contrast_1.30_n20_s42` (`64` menguntungkan `AD3` vs `1` merugikan, `p_holm = 3.01e-16`), `AD3_A_brightness_1.25_n20_s42` (`44` vs `1`, `p_holm = 2.12e-10`), dan `AD3_A_brightness_1.40_n20_s42` (`42` vs `0`, `p_holm = 3.73e-11`).
   - **Keamanan Error Defek & Kontras Referensi `vs M1` (McNemar — Terselaraskan dengan Audit `v1.1` Minor-2):** Pada `T2_tau_recal`, **`0 / 84`** kontras signifikan di `adapted_vs_M0_on_target` (`min p_holm = 0.656`), `adapted_vs_M0_on_reference` (`min p_holm = 1.0`), maupun `adapted_vs_M1_on_target` (`min p_holm = 0.656`). Pada `T1_tau_frozen`, satu konfigurasi (`AD3_A_contrast_1.30_n20_s42`) signifikan McNemar defek terhadap `M0` (`+1.54 pp` target, `12 vs 0`, `p_holm = 0.041`; `+1.66 pp` referensi, `13 vs 0`, `p_holm = 0.0205`) **sekaligus identik signifikan terhadap `M1` pada `adapted_vs_M1_on_target` (`12 vs 0`, `p_holm = 0.041`, karena baik `M0` maupun `M1` ber-FN `0` pada `contrast_1.30`)**, yang ketiganya tetap berada di bawah batas *guardrail* protokol awal (`FNR = 1.54%` dan `2.43%` vs `5.0%` dan $\Delta\text{FNR} \le +2.0\text{ pp}$). Selain itu, pada keluarga `adapted_vs_M1_on_reference` rezim `T1_tau_frozen`, terdapat **`6 / 84`** kontras normal signifikan yang seluruhnya berasal dari `AD2` (`p_holm <= 0.041`, yaitu `AD2` pada `brightness_1.25` $n=10/20$, `brightness_1.40` $n=5/10/20$, dan `contrast_1.30` $n=10$), mempertegas kerapuhan `AD2` terhadap kondisi referensi bila ambang dibekukan (`T1`).
2. **Diagnostik Deskriptif *New-Anchor Hit Rate*:** Pada `AD1` ($n=20$, Skema A `seed=42`), *patch* maksimum citra **normal** lebih sering memilih tetangga terdekat dari *anchor* adaptasi baru dibandingkan citra **defek** di rezim terang/kontras tinggi (`brightness_1.10`: `42.70%` vs `18.95%`; `brightness_1.25`: `67.42%` vs `34.44%`; `brightness_1.40`: `60.67%` vs `48.14%`; `contrast_1.30`: `53.93%` vs `23.30%`), sedangkan pada `brightness_0.60` tercatat `43.82%` normal vs `57.87%` defek (AUROC `0.9922`). Metrik *anchor hit* ini menunjukkan dari mana tetangga terdekat dipilih pada skor yang diukur dan bukan mediator kausal yang teridentifikasi. Pada `AD2` ($K=5.000$), jumlah *anchor* baru yang bertahan pasca-kompresi ulang meningkat seiring ekstremitas pergeseran ($n=20$: `384` di `b0.60`, `546` di `b1.10`, `759` di `b1.25`, `933` di `b1.40`, dan `911` di `c1.30`).
3. **Konsistensi Skema B (Tanpa Memakai Kembali Citra Latih secara Eksak) & Variabilitas Seed ($R = 3$, Terselaraskan dengan Koreksi QA #4):**
   - Pada Skema B (`val_adapt_pool` 20 citra tanpa memakai kembali citra latih secara eksak vs `val_calib_holdout` 60; identitas komponen fisik belum diketahui), `AD1_B` ($n=20$, `T2_tau_recal`) mencapai AUROC **`0.9932`** (`b0.60`, FPR `24.72%`), **`0.9883`** (`b1.10`, `33.71%`), **`0.9259`** (`b1.25`, `84.27%`), **`0.8958`** (`b1.40`, `85.39%`), dan **`0.9894`** (`c1.30`, `70.79%`) — menunjukkan pemulihan AUROC tetap muncul tanpa pemakaian ulang eksak citra `train.csv`.
   - Variabilitas antar-seed (`42, 100, 2026`, `AD1` Skema A `T2_tau_recal`) menyempit seiring pertambahan $n$: pada `brightness_0.60`, simpangan baku FPR turun dari `8.10 pp` ($n=5$) $\to$ `6.87 pp` ($n=10$) $\to$ `4.05 pp` ($n=20$, rentang `13.48%–21.35%`); pada `contrast_1.30` $n=20$, `std = 4.49 pp` (`61.80%–70.79%`). Sesuai Koreksi QA #4 (`AUDIT_EXP005_2026-12-18.md` §4 Minor-4) dan verifikasi lintas seed `REANALYSIS_EXP005_FNR_AT_FPR_2026-12-19.md` §2a, FNR maksimum di seluruh 45 bank Skema A `AD1` pada `T2_tau_recal` khusus kondisi **`target`** adalah **`0.896%`** (`7/781` FN, `0.008962868118`) pada `AD1_A_brightness_0.60_n20`, yang **bernilai identik (seri/*3-seed tie*) pada ketiga seed (`s42`, `s100`, dan `s2026`, tidak eksklusif `s100` maupun `s2026`)**, dan mencapai **`1.02%`** (`0.010243`, `AD1_A_contrast_1.30_n5_s42`) bila menyertakan `reference_1.00`.
4. **Sensitivitas $\tau$ (`p90`–`p99`) & *Repeated-Capture* (`S0/S3a/S3b`):**
   - Menaikkan kuantil validasi ke `p99` menurunkan FPR tetapi dapat melanggar *guardrail* FNR pada kondisi non-saturasi (`AD1 b0.60 n=20 p99`, $\tau = 2.5020$: FPR `1.12%`, tetapi FNR melonjak ke **`7.55%`** $> 5\%$). Sebaliknya pada `AD3 contrast_1.30 n=20`, `p99` ($\tau = 2.4376$) menekan FPR hingga **`14.61%`** dengan FNR tetap aman **`1.41%`** (BA `91.99%`).
   - Pada uji eksklusi kandidat *repeated-capture* (`S3b_broad_exclusion_image`, menyisakan **25 citra normal** & 746 defek — indikatif), *arah* perbaikan `AD3_A_contrast_1.30_n20_s42` tetap bertahan terhadap `M0` (`FPR 100.00% = 25/25`, AUROC turun dari `0.8680` ke **`0.7922`**) dan `M1` (`FPR 96.00%`, AUROC `0.8781`), namun **besaran estimasi FPR berubah cukup besar pada skenario eksklusi kandidat**: pada `AD3` `contrast_1.30`, FPR `T2_tau_recal` naik dari `22.47%` (`S0_full`) $\to$ `25.68%` (`S3a`, 74N) $\to$ **`36.00%` (`9/25`)** pada `S3b` (`FNR 0.67%`, AUROC **`0.9760`** vs `0.9895` `S0`), sedangkan `T1_tau_frozen` naik dari `13.48%` $\to$ **`24.00%` (`6/25`, `FNR 1.47%`)**. Pola serupa terlihat pada `M0 reference_1.00` yang naik dari `11.24%` (`S0`) menjadi **`16.00%` (`4/25`)** pada `S3b` (sementara `AD3 reference_1.00` bertahan di `0.00%` pada `T1`/`T2`, `AUROC 0.9974`). Perubahan besaran pada `S3b` ini mencerminkan sensitivitas estimasi terhadap eksklusi kandidat bersama pergeseran komposisi sampel dan mengecilnya penyebut ($n_0 = 25$).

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

Kenaikan median **`M0 -> AD1`** ($K=5.000 \to 7.048$) dalam satu sesi per *batch* 10 RoI adalah **`+38.96 ms`** (`367.12 -> 406.08 ms`, atau `+10.6%`), dengan peningkatan tahap `cdist` GPU dari `76.32` menjadi `109.05 ms` (`+32.73 ms`; dua ukuran bank tersebut tidak menguji skala linear latensi). Berkas *checkpoint* berukuran `29.30–41.31 MiB` (berbeda dari jejak memori GPU), sedangkan puncak VRAM tercatat **`638.09 MiB` *allocated* / `828.0 MiB` *reserved*** (`baseline_vram_allocated_mib` stabil `306.18–318.18 MiB` tanpa *drift*). Dua kualifikasi teknis dilaporkan secara terpisah:
1. **Latensi `AD3` dan Porsi Pra-Pemrosesan CPU:** Secara terpisah, **`AD3_n20_K7048`** (`N=10` *batched*) mencatat median **`523.99 ms`**, di mana **`56.5%`** (`56.54%`, yakni `296.27 ms` dari `523.99 ms`) berasal dari pra-pemrosesan CPU NumPy/PIL (`preprocess_median_ms` naik dari `~172–173 ms` pada `M0`/`AD1` menjadi `296.27 ms`), sedangkan komputasi GPU (`backbone` `114.22 ms` + `cdist` `106.12 ms`) adalah `220.34 ms`.
2. **Selisih Dua Median Antar-Sesi pada Perangkat Non-RTOS:** Perbandingan konfigurasi identik `M0_K5000` `N=10` *batched* antara sesi `EXP004` Blok 3 (`325.84 ms`) dan sesi `EXP005` Blok B (`367.12 ms`) menunjukkan **selisih dua median antar-sesi sebesar `+41.28 ms` (`+12.7%`)** — angka ini merupakan perbandingan dua titik median sesi dan tidak mengestimasi distribusi *jitter* secara umum. Oleh karena itu, tambahan `+38.96 ms` harus dibaca secara ketat sebagai perbandingan dalam-sesi (*within-session*). Pada mode `sequential_batch1` ($N=10$), seluruh 6 konfigurasi mencatat median `508.05–694.05 ms`.

---

## 4.9 Hasil Studi Mekanistik Kapasitas-Setara, Kalibrasi Non-*Oracle*, Zona Radial, dan Simetri `B4+AD1` vs `AD3` (`EXP006` — Tahap 4)

> **Label Evaluasi Wajib (Batasan Klaim Penguji #1):** **"Simulasi Adaptasi Terkontrol - Evaluasi Diagnostik-Eksploratori Mekanistik pada Previously Exposed Test Set (n=870)"**. Seluruh hasil pada bagian ini bukan validasi konfirmatori *untouched*, bukan pencahayaan optik pabrik nyata, dan bukan lokalisasi cacat tingkat piksel.  
> **Status Audit Independen:** Eksekusi `007_exp006_mechanistic_b4_v1` telah lulus **`smoke_test_exp006.py` (`18/18`)**, penguncian `LOCKED_MARGINS_EXP006.json` pra-uji (`locked_before_test_scoring = true`, `test_csv_accessed_for_scores_or_metrics = false`), audit **Auditor QA (`LOLOS`)** (`895/895` luaran SHA-256 `0` *mismatch*, `1.285/1.285` input terlindungi imutabel saat audit, galat rekomputasi dari `.npz` $\le 4{,}971 \times 10^{-10}$, `4/4` pasang figur patuh `CC BY-NC-ND 4.0`), serta putusan **Penguji (`DITERIMA SEBAGAI BUKTI DIAGNOSTIK-EKSPLORATORI MEKANISTIK` dengan 7 batasan klaim wajib)**.

### 4.9.1 Blok 1 — Kalibrasi Non-*Oracle* *Split Conformal* ($n = 60$) & Batas *Exchangeability* Graf

Sesuai praregistrasi, satu-satunya estimator ambang primer yang digunakan untuk evaluasi keputusan non-*oracle* adalah kuantil *split conformal* sampel terbatas pada `val_calib_holdout` ($n = 60$ citra normal yang diberi transformasi kondisi target): $k = 58$ untuk $\alpha = 5\%$ ($\tau_{\text{conf}, p5} = \text{nextafter}(S_{(58)}, +\infty)$, batas marginal *exchangeable* tingkat citra $3/61 \approx 4{,}92\%$) dan $k = 55$ untuk $\alpha = 10\%$ ($\tau_{\text{conf}, p10} = \text{nextafter}(S_{(55)}, +\infty)$, batas marginal $6/61 \approx 9{,}84\%$), mencakup `192` baris bank–kondisi (`max_tau_err = 0.000e+00`). Seluruh estimator lain (`linear`, `inv_weighted`, `dedup_broad_n49`) dikunci sebagai sensitivitas diagnostik sekunder (`SECONDARY_DO_NOT_SELECT_MODEL`), dan $n_{\text{eff}}$ tidak dimasukkan ke dalam rumus peringkat konformal. Tabel 4.11 merangkum ketergantungan graf `val_calib_holdout` ($n = 60$).

**Tabel 4.11 Struktur Ketergantungan Graf `val_calib_holdout` ($n = 60$, `exp006_calibration_graph_dependence.csv`)**

| Graf | Grup Unik ($G$) | Terkait `train` | Terkait `val_adapt_pool` | Terkait `test` Normal | Terkait `test` Defek | Grup Tumpang Tindih `train_adapt_20_s42` | Sisa Kalibrasi Putus `train` | $n_{\text{eff}}$ Uniform ($\rho = 0{,}1 / 0{,}3 / 0{,}5$) | $n_{\text{eff}}$ Inv-Grup ($\rho = 0{,}1 / 0{,}3 / 0{,}5$) |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **`strong`** | `59` | `11/60` | `1/60` | `3/60` | `0/60` | `2` | `49` | `59,80 / 59,41 / 59,02` | `59,45 / 59,35 / 59,25` |
| **`broad`** | **`49`** | **`51/60`** | **`15/60`** | **`33/60`** | **`10/60`** | **`12`** | **`9`** | `57,69 / 53,57 / 50,00` | `54,14 / 52,90 / 51,73` |

- **Batas *Exchangeability* & Arah Risiko (Batasan Klaim Penguji #2 & Barber et al., 2023):** Naskah ini memisahkan tiga besaran berbeda: (a) batas marginal teoretis `3/61` (`4,92%`) dan `6/61` (`9,84%`) di bawah pertukaran skor tingkat citra pada model tetap, (b) FPR empiris pada `89` citra normal uji penuh, dan (c) parameter FPR populasi komponen baru yang belum teridentifikasi. Graf `broad` mencatat **`49` grup internal**, **`51/60`** citra kalibrasi terhubung ke `train`, dan **`33/60`** terhubung ke normal `test`. Jika kedekatan citra kalibrasi dengan bank menekan skor normal kalibrasi, ambang dapat terlalu rendah dan FPR uji meningkat. Graf kemiripan mengindikasikan risiko ini tanpa mengukur arah atau besaran bias aktual. Tautan lintas peran pada graf `broad` membatasi dukungan empiris bagi pertukaran skor. Deduplikasi internal, bobot invers ukuran grup, dan *bootstrap* berklaster di sini menilai sensitivitas diagnostik terhadap suatu proksi pengelompokan. Analisis ini tidak mengukur batas kesenjangan cakupan yang dibutuhkan untuk menerapkan hasil Barber et al. (2023). Setelah eksklusi tautan `broad` ke `train`, hanya tersisa **`9` citra normal kalibrasi**, sehingga untuk $\alpha = 5\%$ diperoleh $k = \lceil 10 \times 0{,}95 \rceil = 10 > 9 \Rightarrow \tau_{\text{conf}, p5} = +\infty$ di seluruh `192/192` baris.
- **Implikasi Operasional:** Pada evaluasi `test.csv`, melampaui `5%` pada satu himpunan uji tidak membantah teorema konformal marginal, tetapi menunjukkan bahwa aturan kalibrasi sampel terbatas ($n = 60$) di bawah struktur dependensi benchmark ini belum menghasilkan kendali FPR $\le 5\%$ yang stabil pada sebagian besar konfigurasi adaptasi (lihat §4.9.2 dan §4.9.4).

### 4.9.2 Blok 2 — Kontrol Kapasitas Bank $K$-Setara (`330+20` & `350+20`) & Kegagalan Gerbang Komparatif Non-*Oracle*

Pada kueri dan metrik tetap, operasi *append* membuat skor 1-NN maksimum tidak meningkat (*monotone shrinkage*) karena seluruh kandidat *base* lama tetap tersedia. Audit kapasitas efektif atas seluruh **`106` lengan *append*** (`exp006_capacity_effective_audit.csv`) memverifikasi bahwa setiap lengan memiliki $K_{\text{base}} = 5.000$, $K_{\text{add}} = 2.048$, $K_{\text{total}} = 7.048$, **`n_unique_add_exact = 2.048`**, dan **`n_exact_dup_vs_base = 0`** (serta `0` duplikat dekat $L_2 < 10^{-2}$). Kesetaraan jumlah vektor ini mengendalikan hitungan vektor bank, namun cakupan geometris dalam ruang fitur dapat berbeda: lengan dengan jumlah *anchor* sama belum menentukan kesamaan radius dan sebaran cakupan karena titik yang dipilih mengikuti geometri kandidat di ruang proyeksi (Gonzalez, 1985). Margin falsifikasi $\delta_A = \delta_G = 0{,}50 \times \text{IQR}_{\text{val60, ref}}$ dan $\varepsilon = 0{,}0200$ terkunci pra-uji (`LOCKED_MARGINS_EXP006.json`): Skema A (`base_330`) `M0 = 0,041806`, `M1 = 0,046156`, `B4 = 0,037685`; Skema B (`base_350`) `M0 = 0,037130`, `M1 = 0,048681`, `B4 = 0,041466`. Identitas dekomposisi skor rekomputasi cocok eksak (`max_R_identity_err = 0.000e+00`, `max_AG_err = 4.793e-10`).

**Tabel 4.12 Ringkasan Falsifikasi Kontrol Kapasitas $K$-Setara (`30` Konfigurasi $\times$ `2` Pembanding = `60` Kontras Primer) vs Gerbang Komparatif Non-*Oracle* (`exp006_capacity_falsification.csv`)**

| Skema | Arsitektur | Kondisi Target | $G_{\text{clean}}$ (`LCB95`) | $G_{\text{opp}}$ (`LCB95`) | $\delta_G$ | Status Mekanistik | `FPR_target` ($\tau_{\text{conf},5\%}$) | `FNR_target` ($\tau_{\text{conf},5\%}$) | `op_gate_pass` (`clean / opp`) |
| :---: | :---: | :--- | :---: | :---: | ---: | :---: | ---: | ---: | :---: |
| **A** | `M0` | `b0.60` | `+0,0457` (`+0,0316`) | `+0,0700` (`+0,0509`) | `0,0418` | `INKONKLUSIF` | `10,11%` | `2,82%` | `False / False` |
| **A** | `M0` | `b1.10` | `+0,1636` (`+0,1181`) | `+0,1725` (`+0,1272`) | `0,0418` | **`DIDUKUNG`** | `11,24%` | `6,79%` | `False / False` |
| **A** | `M0` | `b1.25` | `+0,5329` (`+0,4742`) | `+0,5250` (`+0,4660`) | `0,0418` | **`DIDUKUNG`** | `14,61%` | `19,46%` | `False / False` |
| **A** | `M0` | `b1.40` | `+0,5525` (`+0,4718`) | `+0,5459` (`+0,4649`) | `0,0418` | **`DIDUKUNG`** | `7,87%` | `30,47%` | `False / False` |
| **A** | `M0` | `c1.30` | `+0,3505` (`+0,3201`) | `+0,3337` (`+0,3008`) | `0,0418` | **`DIDUKUNG`** | `3,37%` | `10,76%` | `False / False` |
| **A** | `M1` | `b0.60` | `+0,0015` (`-0,0031`) | `+0,0187` (`+0,0094`) | `0,0462` | **`GUGUR`** | `3,37%` | `1,41%` | **`True / True`** |
| **A** | `M1` | `b1.10` | `+0,0887` (`+0,0536`) | `+0,0887` (`+0,0540`) | `0,0462` | `INKONKLUSIF` | `7,87%` | `2,69%` | `False / False` |
| **A** | `M1` | `b1.25` | `+0,4628` (`+0,3909`) | `+0,4581` (`+0,3861`) | `0,0462` | **`DIDUKUNG`** | `11,24%` | `20,23%` | `False / False` |
| **A** | `M1` | `b1.40` | `+0,5193` (`+0,4413`) | `+0,5205` (`+0,4428`) | `0,0462` | **`DIDUKUNG`** | `6,74%` | `37,90%` | `False / False` |
| **A** | `M1` | `c1.30` | `+0,3042` (`+0,2657`) | `+0,3063` (`+0,2682`) | `0,0462` | **`DIDUKUNG`** | `6,74%` | `2,56%` | `False / False` |
| **A** | `B4` | `b0.60` | `+0,0006` (`-0,0038`) | `+0,0170` (`+0,0087`) | `0,0377` | **`GUGUR`** | `1,12%` | `4,48%` | **`True / True`** |
| **A** | `B4` | `b1.10` | `+0,0380` (`+0,0191`) | `+0,0368` (`+0,0188`) | `0,0377` | `INKONKLUSIF` | `8,99%` | `4,35%` | `False / False` |
| **A** | `B4` | `b1.25` | `+0,3489` (`+0,2799`) | `+0,3465` (`+0,2775`) | `0,0377` | **`DIDUKUNG`** | `12,36%` | `16,13%` | `False / False` |
| **A** | `B4` | `b1.40` | `+0,5156` (`+0,4359`) | `+0,5159` (`+0,4361`) | `0,0377` | **`DIDUKUNG`** | `4,49%` | `45,45%` | `False / False` |
| **A** | `B4` | `c1.30` | `+0,1945` (`+0,1635`) | `+0,2093` (`+0,1779`) | `0,0377` | **`DIDUKUNG`** | `10,11%` | `2,82%` | `False / False` |
| **B** | `M0` | `b0.60` | `+0,0367` (`+0,0238`) | `+0,0667` (`+0,0489`) | `0,0371` | `INKONKLUSIF` | `6,74%` | `2,05%` | `False / False` |
| **B** | `M0` | `b1.10` | `+0,1979` (`+0,1354`) | `+0,2107` (`+0,1516`) | `0,0371` | **`DIDUKUNG`** | `6,74%` | `6,66%` | `False / False` |
| **B** | `M0` | `b1.25` | `+0,6536` (`+0,5658`) | `+0,6457` (`+0,5645`) | `0,0371` | **`DIDUKUNG`** | `16,85%` | `18,18%` | `False / False` |
| **B** | `M0` | `b1.40` | `+0,6464` (`+0,5581`) | `+0,6349` (`+0,5545`) | `0,0371` | **`DIDUKUNG`** | `5,62%` | `40,08%` | `False / False` |
| **B** | `M0` | `c1.30` | `+0,4036` (`+0,3556`) | `+0,3684` (`+0,3211`) | `0,0371` | **`DIDUKUNG`** | `5,62%` | `1,92%` | `False / False` |
| **B** | `M1` | `b0.60` | `+0,0000` (`+0,0000`) | `+0,0200` (`+0,0114`) | `0,0487` | **`GUGUR`** | `5,62%` | `1,15%` | `False / False` |
| **B** | `M1` | `b1.10` | `+0,1082` (`+0,0658`) | `+0,1082` (`+0,0658`) | `0,0487` | `INKONKLUSIF` | `12,36%` | `1,28%` | `False / False` |
| **B** | `M1` | `b1.25` | `+0,4398` (`+0,3615`) | `+0,4398` (`+0,3615`) | `0,0487` | **`DIDUKUNG`** | `14,61%` | `18,18%` | `False / False` |
| **B** | `M1` | `b1.40` | `+0,4889` (`+0,4091`) | `+0,4889` (`+0,4091`) | `0,0487` | **`DIDUKUNG`** | `2,25%` | `50,70%` | `False / False` |
| **B** | `M1` | `c1.30` | `+0,3345` (`+0,2945`) | `+0,3345` (`+0,2945`) | `0,0487` | **`DIDUKUNG`** | `11,24%` | `1,15%` | `False / False` |
| **B** | `B4` | `b0.60` | `+0,0000` (`+0,0000`) | `+0,0136` (`+0,0083`) | `0,0415` | **`GUGUR`** | `0,00%` | `4,48%` | **`True / True`** |
| **B** | `B4` | `b1.10` | `+0,0540` (`+0,0250`) | `+0,0540` (`+0,0250`) | `0,0415` | `INKONKLUSIF` | `1,12%` | `5,25%` | `False / False` |
| **B** | `B4` | `b1.25` | `+0,3339` (`+0,2618`) | `+0,3339` (`+0,2618`) | `0,0415` | **`DIDUKUNG`** | `10,11%` | `23,43%` | `False / False` |
| **B** | `B4` | `b1.40` | `+0,4674` (`+0,3998`) | `+0,4674` (`+0,3998`) | `0,0415` | **`DIDUKUNG`** | `4,49%` | `60,95%` | `False / False` |
| **B** | `B4` | `c1.30` | `+0,2348` (`+0,2028`) | `+0,2348` (`+0,2028`) | `0,0415` | **`DIDUKUNG`** | `2,25%` | `3,84%` | `False / False` |

Tiga simpulan kunci Blok 2 wajib dibaca berdampingan dengan ketepatan unit perbandingan:
1. **Bukti Mekanistik pada Tingkat Konfigurasi Primer (`20/30 DIDUKUNG`, `6/30 INKONKLUSIF`, `4/30 GUGUR`):** Dari `30` konfigurasi primer (`scheme × arch × target_condition`), `20` memenuhi kriteria selektivitas primer terhadap pembanding `clean` dan `opposite` terkoreksi Holm primer — mencakup seluruh **`18/18`** konfigurasi pada kondisi berat (`brightness_1.25`, `brightness_1.40`, `contrast_1.30`, $G_j \in [+0{,}1945, +0{,}6536]$, $G_j^{\text{LCB95}} > \delta_G$, $p_{\text{joint,Holm}} = 0{,}009995$) ditambah **`2/2` `M0` pada `brightness_1.10`** — sementara `6` berstatus `INKONKLUSIF` (`M0 b0.60`, `M1/B4 b1.10`) dan `4` berstatus **`GUGUR`** (`M1` dan `B4` pada `brightness_0.60`, $G_{\text{clean}} \in [0{,}0000, +0{,}0015]$ karena pembatalan mendekati kondisi ideal oleh `M1` pada peredupan tanpa klip). Hasil `20/30` ini menunjukkan **selektivitas penurunan skor yang lebih besar** pada lengan target dibandingkan kontrol berkapasitas setara ($K_{\text{total}} = 7.048$) di pipeline ini.

   Pada pasangan `M1`/`B4` dengan `opposite=b0.60`, normalisasi `M1` menyebabkan dua pembanding mendekati kondisi yang sama. QA mendapati bank pembanding tertentu di Skema B identik secara *bitwise* (`max_abs_diff = 0,0`, sehingga $G_{\text{clean}} = G_{\text{opp}}$). Oleh karena itu, **`cross_clip`** (`16` baris) menguji spesifisitas terhadap intervensi fotometrik lain yang tidak berulang. Pada **`12/12` baris kondisi berat** (`b1.25`, `b1.40`, `c1.30`), batas bawah $A$ dan $G$ melampaui margin terkunci ($G_{\text{cross\_clip}} \in [+0{,}1777, +0{,}5090]$); empat baris `b1.10` tidak memenuhi syarat itu. Analisis `cross_clip` ini **sekunder**, tidak masuk Holm primer (kolom `p_joint_AG_holm` kosong dan label status diwarisi dari konfigurasi primer), dan tidak menambah pembilang atau penyebut `20/30`.
2. **Pemisahan Tajam Unit `0/40` & `6/60` pada Gerbang Komparatif Non-*Oracle* (Batasan Klaim Penguji #3, P0-1, & Validasi Silang Penguji):** Dua kontrol primer (`clean` dan `opposite`) per konfigurasi menghasilkan `40` kontras primer untuk kelompok `20` konfigurasi `DIDUKUNG` (dari total `60` kontras primer). **`0/40` kontras primer `DIDUKUNG` lolos `operational_gate_pass`** pada $\tau_{\text{conf}, p5}$ **karena gerbang tersebut bersifat KOMPARATIF — mewajibkan `FPR <= 5%` pada kedua lengan (target DAN kontrol sekaligus)** bersama batas atas satu sisi selisih `FNR_target - FNR_ctrl < 2 pp` (syarat selisih FNR terpenuhi pada `40/40`, namun syarat `FPR <= 5%` di kedua lengan tidak terpenuhi pada satu pun dari 40 kontras). Perlu dibedakan secara tegas dari keputusan target tunggal: contoh paling informatif ialah **`B4+AD1` Skema B pada `contrast_1.30`** yang mencatat FPR/FNR target **`2,25% / 3,84%`**, namun gagal gerbang komparatif karena FPR tiap kontrol (`clean`/`opposite`) adalah **`10,11%`**. Hanya **`6/60` kontras primer** yang lolos gerbang komparatif, dan keenamnya berasal dari 3 konfigurasi `GUGUR` pada `brightness_0.60` (`M1` Skema A, `B4` Skema A & B). Sementara itu, pada **16 baris sekunder `cross_clip`** (di luar `60` kontras primer), terdapat **`3` baris** berstatus `operational_gate_pass = True` (`B B4 b1.10`, `B B4 c1.30`, dan `B M1 b1.40`), yang bersifat komparatif sehingga pada `B M1 b1.40` FNR target absolut tetap tinggi (`50,70%`) karena gerbang hanya membatasi *selisih* FNR target–kontrol `< 2 pp`.
3. **Catatan Penyajian Figur Dekomposisi Kapasitas (Gambar 4.1, Catatan QA #3):** Pada visualisasi dekomposisi kapasitas Blok 2 (**Gambar 4.1** — *Dekomposisi selektivitas kapasitas bank setara $K=7.048$ pada Skema A dan Skema B*; grafik metrik abstrak tanpa citra mentah/turunan sesuai lisensi CC BY-NC-ND 4.0), label teks `locked delta=0.0377` tercetak pada panel kanan atas (`Scheme A | B4`), sedangkan garis putus-putus horizontal pada keenam panel memplot enam margin $\delta$ terkunci masing-masing (`0,0418` `M0-A`, `0,0462` `M1-A`, `0,0377` `B4-A`, `0,0371` `M0-B`, `0,0487` `M1-B`, dan `0,0415` `B4-B`).

### 4.9.3 Blok 3 — Diagnostik Sekunder Struktur Zona Radial Invarian-Rotasi & Uji Permutasi Label Bervektor Tetap ($B = 1.000$)

Pemeriksaan kualitas masker bodi `reference_1.00` berpasangan mencatat `0` kegagalan QC di seluruh split (`train_base_330` `330/330` [$r_1 = 0{,}581716$, $r_2 = 0{,}841314$], `train_350` `350/350` [$r_1 = 0{,}581735$, $r_2 = 0{,}841361$], `validation_B` `80/80`, `test_A` `870/870`, `test_B` `870/870`). Pada uji permutasi label zona bervektor tetap (`B = 1.000`, `seed = 42`, `76` baris, `max_T_pMC_err = 0.000e+00`), tercatat **`69/76` baris** dengan **$p_{\text{MC}}$ per baris $\le 0{,}05$** (tanpa koreksi Holm lintas baris dan tanpa implikasi bahwa seluruh 69 baris bertanda negatif), termasuk seluruh **`20/20`** baris `main_adapt_schemeA` (`AD3_A` & `B4_AD1_A`, `n=20, s42` pada kondisi target & `reference_1.00`) yang mencapai $p_{\text{MC}} = 1/1.001 = 0{,}000999$. Di *suite* `capacity_arms_schemeA`, seluruh `10/10` lengan target juga bertanda negatif, sedangkan sebagian baris pembanding dan bank basis bertanda positif.

**Tabel 4.13 Uji Permutasi Label Zona Bervektor Tetap pada `main_adapt_schemeA` (`n = 20, s42`, Kondisi Target, `exp006_zone_permutation.csv`)**

| Bank (`main_adapt_schemeA`, `n=20, s42`) | Kondisi Evaluasi | $\overline{E}_{\text{norm}}$ | $\overline{E}_{\text{def}}$ | **`T_obs`** | `T_perm_mean` | `T_perm_q99` | **`p_MC`** |
| :--- | :--- | ---: | ---: | ---: | ---: | ---: | :---: |
| `AD3_A_brightness_0p60_n20_s42` | `brightness_0.60` | `+0,33493` | `+0,06843` | **`-0,26650`** | `-0,53137` | `-0,49004` | `0,000999` |
| `AD3_A_brightness_1p10_n20_s42` | `brightness_1.10` | `+0,30442` | `+0,06693` | **`-0,23749`** | `-0,50204` | `-0,45730` | `0,000999` |
| `AD3_A_brightness_1p25_n20_s42` | `brightness_1.25` | `+0,19837` | `+0,06417` | **`-0,13421`** | `-0,35723` | `-0,30999` | `0,000999` |
| `AD3_A_brightness_1p40_n20_s42` | `brightness_1.40` | `+0,19422` | `+0,06320` | **`-0,13102`** | `-0,33614` | `-0,29403` | `0,000999` |
| `AD3_A_contrast_1p30_n20_s42` | `contrast_1.30` | `+0,29328` | `+0,06430` | **`-0,22898`** | `-0,49325` | `-0,45257` | `0,000999` |
| `B4_AD1_A_brightness_0p60_n20_s42` | `brightness_0.60` | `+0,22299` | `+0,04615` | **`-0,17684`** | `-0,41251` | `-0,37766` | `0,000999` |
| `B4_AD1_A_brightness_1p10_n20_s42` | `brightness_1.10` | `+0,17925` | `+0,04720` | **`-0,13205`** | `-0,37658` | `-0,34050` | `0,000999` |
| `B4_AD1_A_brightness_1p25_n20_s42` | `brightness_1.25` | `+0,11237` | `+0,04533` | **`-0,06704`** | `-0,26482` | `-0,22394` | `0,000999` |
| `B4_AD1_A_brightness_1p40_n20_s42` | `brightness_1.40` | `+0,14186` | `+0,04831` | **`-0,09355`** | `-0,26297` | `-0,22994` | `0,000999` |
| `B4_AD1_A_contrast_1p30_n20_s42` | `contrast_1.30` | `+0,19282` | `+0,04604` | **`-0,14679`** | `-0,37164` | `-0,33898` | `0,000999` |

- **Interpretasi Presisi Arah `T_obs < 0` & Status Diagnostik Sekunder (Batasan Klaim Penguji #5):** Pembatasan *same-zone* mengubah selisih rerata skor defek–normal sebesar $T_{\mathrm{obs}} = \overline{E}_{\mathrm{def}} - \overline{E}_{\mathrm{norm}}$ (bukan perubahan AUROC). Pada `20/20` baris `main_adapt_schemeA`, $T_{\mathrm{obs}} < 0$ (`-0,27747` s.d. `-0,06704`): skor citra normal naik lebih besar ($\overline{E}_{\mathrm{norm}} \in [+0{,}1124, +0{,}3438]$ vs $\overline{E}_{\mathrm{def}} \in [+0{,}0453, +0{,}0684]$), sehingga margin rerata turun terhadap $S_{\mathrm{global}}$. Zona radial asli memberi penurunan margin yang lebih kecil daripada label zona acak pada uji bervektor tetap ($T_{\mathrm{obs}} > T_{\mathrm{perm},q99}$, $p_{\mathrm{MC}} = 1/1.001$ pada 20 baris tersebut; perhatikan bahwa 20 baris merupakan *suite* evaluasi bersama, bukan 20 replikasi independen). Blok 3 ini merupakan **diagnostik sekunder tentang pencocokan lintas-zona**: hasilnya **tidak menunjukkan perbaikan deteksi *same-zone* terhadap global**, masker referensi berpasangan tidak tersedia bagi sistem inferensi satu citra, sifat geometris radial tidak menetapkan invariansi CNN, registrasi pose, maupun lokalisasi cacat, dan perbedaan dua nilai $p_{\mathrm{MC}}$ antar-lengan tidak digunakan sebagai uji beda efek.

**Tabel 4.14 Pergeseran Proporsi Pencocokan Lintas-Zona Langsung pada `S_global` (`p0 -> pa`, Skema A, `exp006_zone_nn_transitions_summary.csv`)**

| Arsitektur (Skema A) | Kondisi Target | Lintas-Zona `pstar` Normal (`p0` $\to$ `pa`) | Lintas-Zona `pstar` Defek (`p0` $\to$ `pa`) | Lintas-Zona Semua Patch Normal (`p0` $\to$ `pa`) | Lintas-Zona Semua Patch Defek (`p0` $\to$ `pa`) |
| :--- | :--- | :---: | :---: | :---: | :---: |
| **`M1_330` $\to$ `AD3_A`** | `brightness_0.60` | `17,98%` $\to$ `13,48%` | `21,13%` $\to$ `21,77%` | `14,02%` $\to$ `13,16%` | `12,49%` $\to$ `11,70%` |
| **`M1_330` $\to$ `AD3_A`** | `brightness_1.10` | `6,74%` $\to$ `10,11%` | `20,87%` $\to$ `21,77%` | `14,10%` $\to$ `13,21%` | `12,49%` $\to$ `11,72%` |
| **`M1_330` $\to$ `AD3_A`** | `brightness_1.25` | `1,12%` $\to$ `8,99%` | `17,54%` $\to$ `20,36%` | `14,78%` $\to$ `13,47%` | `12,68%` $\to$ `11,88%` |
| **`M1_330` $\to$ `AD3_A`** | **`brightness_1.40`** | **`8,99%` $\to$ `15,73%`** | `13,96%` $\to$ `18,57%` | `15,49%` $\to$ `13,44%` | `13,68%` $\to$ `11,65%` |
| **`M1_330` $\to$ `AD3_A`** | **`contrast_1.30`** | **`48,31%` $\to$ `21,35%`** | `31,63%` $\to$ `20,74%` | `14,97%` $\to$ `14,08%` | `13,56%` $\to$ `12,48%` |
| **`B4_330` $\to$ `B4_AD1_A`** | `brightness_0.60` | `12,36%` $\to$ `13,48%` | `19,46%` $\to$ `19,46%` | `13,41%` $\to$ `12,77%` | `13,22%` $\to$ `12,60%` |
| **`B4_330` $\to$ `B4_AD1_A`** | `brightness_1.10` | `7,87%` $\to$ `10,11%` | `19,33%` $\to$ `19,97%` | `13,51%` $\to$ `12,91%` | `13,22%` $\to$ `12,66%` |
| **`B4_330` $\to$ `B4_AD1_A`** | `brightness_1.25` | `4,49%` $\to$ `8,99%` | `17,41%` $\to$ `17,54%` | `14,05%` $\to$ `13,05%` | `13,35%` $\to$ `12,52%` |
| **`B4_330` $\to$ `B4_AD1_A`** | **`brightness_1.40`** | `12,36%` $\to$ `8,99%` | `15,62%` $\to$ `18,82%` | `14,83%` $\to$ `13,19%` | `14,26%` $\to$ `12,12%` |
| **`B4_330` $\to$ `B4_AD1_A`** | **`contrast_1.30`** | **`42,70%` $\to$ `16,85%`** | `25,35%` $\to$ `20,61%` | `14,06%` $\to$ `14,01%` | `13,42%` $\to$ `13,48%` |

Tabel 4.14 memperlihatkan bahwa mekanisme pencocokan lintas-zona pada `S_global` bersifat **spesifik-kondisi**: ketidakcocokan zona pada *patch* argmax `pstar` normal turun lebih dari separuh pada `contrast_1.30` (`48,31% -> 21,35%` pada `AD3`; `42,70% -> 16,85%` pada `B4+AD1`), tetapi meningkat pada `brightness_1.40` `AD3` (`8,99% -> 15,73%`). Perlu dicatat bahwa perubahan proporsi dari `p0` ke `pa` tidak otomatis melacak perpindahan tetangga di *patch* yang sama karena posisi penentu skor (`argmax`) juga dapat berpindah. Selain itu, masker bodi dari citra referensi bersih pasangan merupakan informasi diagnostik tambahan; resolusi grid dan geometri radial tidak membuktikan invariansi fitur CNN maupun lokalisasi cacat tingkat piksel.

### 4.9.4 Blok 4 — Simetri `B4+AD1` vs `AD3`, Ketaklayakan NP $\mathcal{C}_6$/$\mathcal{C}_4$, & Sensitivitas (`s100/s2026`, `S3b`)

> **Kepatuhan Metodologis Lintas-Dimensi (Batasan Klaim Penguji #4 & Catatan QA #2):** Pada perbandingan `B4+AD1` (`1.024-d`) versus `AD3` (`1.536-d`), nilai `p_wilcoxon_raw` untuk perbandingan lintas dimensi **tidak dipakai** karena representasi dan skala skor mentah kedua ruang tidak sebanding. Seluruh inferensi lintas-dimensi bertumpu pada uji McNemar terkoreksi Holm–Bonferroni (`p_mcnemar_holm_scheme` dan `p_mcnemar_holm_pair_family`) atas keputusan biner pasca-kalibrasi $\tau_{\text{conf}, p5}$, bersama AUROC, BA, dan titik ROC diagnostik *oracle* (`ROC_diag_oracle_fpr5`).

**Tabel 4.15 Perbandingan Simetris `B4+AD1` (`1.024-d`) vs `AD3` (`1.536-d`) pada `T_conf_target_p5` (`n = 20, seed = 42`, Skema A & B, `exp006_b4_ad1_holm_primary.csv` & `exp006_b4_ad1_summary.csv`)**

| Skema | Kondisi Target | `B4+AD1` FPR / FNR / BA / AUROC | `AD3` FPR / FNR / BA / AUROC | $\Delta\text{FNR}$ (`B4-AD3`) | `p_mcnemar_holm_scheme` (FPR \| FNR) | `p_mcnemar_holm_pair_family` (FPR \| FNR) | `ROC_diag_oracle_fpr5` FNR (`AD3` vs `B4+AD1`) |
| :---: | :--- | :---: | :---: | ---: | :---: | :---: | :---: |
| **B** | `brightness_0.60` | `0,00% / 4,48% / 97,76% / 0,9982` | `5,62% / 1,15% / 96,61% / 0,9977` | `+3,33 pp` | `0,6875` \| **`1,30e-6`** | `0,1875` \| **`6,48e-7`** | `1,28%` vs `0,90%` |
| **B** | `brightness_1.10` | `1,12% / 5,25% / 96,81% / 0,9953` | `12,36% / 1,28% / 93,18% / 0,9959` | `+3,97 pp` | **`0,0293`** \| **`2,57e-7`** | **`9,77e-3`** \| **`1,47e-7`** | `2,05%` vs `1,92%` |
| **B** | `brightness_1.25` | `10,11% / 23,43% / 83,23% / 0,9497` | `14,61% / 18,18% / 83,61% / 0,9389` | `+5,25 pp` | `1,0000` \| **`7,63e-6`** | `0,5781` \| **`3,05e-6`** | `25,86%` vs `28,04%` |
| **B** | `brightness_1.40` | `4,49% / 60,95% / 67,28% / 0,8551` | `2,25% / 50,70% / 73,52% / 0,8775` | `+10,24 pp` | `1,0000` \| **`7,77e-14`** | `0,5781` \| **`4,32e-14`** | **`45,97%` vs `59,54%`** |
| **B** | `contrast_1.30` | `2,25% / 3,84% / 96,96% / 0,9936` | `11,24% / 1,15% / 93,81% / 0,9960` | `+2,69 pp` | `0,1094` \| **`2,29e-5`** | **`0,0313`** \| **`5,72e-6`** | `1,54%` vs `2,05%` |
| **A** | `brightness_0.60` | `1,12% / 4,48% / 97,20% / 0,9979` | `3,37% / 1,41% / 97,61% / 0,9979` | `+3,07 pp` | `1,0000` \| **`7,15e-7`** | `1,0000` \| **`4,77e-7`** | `0,90%` vs `1,02%` |
| **A** | `brightness_1.10` | `8,99% / 4,35% / 93,33% / 0,9793` | `7,87% / 2,69% / 94,72% / 0,9905` | `+1,66 pp` | `1,0000` \| **`0,0425`** | `1,0000` \| **`0,0212`** | `3,84%` vs `6,02%` |
| **A** | `brightness_1.25` | `12,36% / 16,13% / 85,75% / 0,9475` | `11,24% / 20,23% / 84,27% / 0,9505` | `-4,10 pp` | `1,0000` \| **`5,07e-4`** | `1,0000` \| **`3,04e-4`** | `25,61%` vs `29,32%` |
| **A** | `brightness_1.40` | `4,49% / 45,45% / 75,03% / 0,8768` | `6,74% / 37,90% / 77,68% / 0,8991` | `+7,55 pp` | `1,0000` \| **`1,71e-11`** | `1,0000` \| **`1,22e-11`** | **`39,05%` vs `45,33%`** |
| **A** | `contrast_1.30` | `10,11% / 2,82% / 93,54% / 0,9668` | `6,74% / 2,56% / 95,35% / 0,9858` | `+0,26 pp` | `1,0000` \| `1,0000` | `1,0000` \| `0,7744` | `2,69%` vs `14,21%` |

Empat temuan utama Blok 4 mematahkan narasi penyederhanaan yang terlalu optimistis:
1. **`B4+AD1` Tidak Mendominasi `AD3` (Batasan Klaim Penguji #6 & Heckler et al., 2023):** Kebergantungan pada ruang fitur memberi dasar untuk membaca perbedaan antarkonfigurasi (Heckler et al., 2023). Di sini `B4+AD1` memakai deskriptor lebih ringkas (`1.024` dimensi dibandingkan `1.536` dimensi pada `AD3`, sementara latensi *end-to-end* belum dibandingkan khusus untuk kedua konfigurasi `EXP006`) dan menunjukkan FNR lebih tinggi daripada `AD3` pada kelima kondisi Skema B dengan ambang masing-masing (`+2,69` s.d. `+10,24 pp`, $p_{\mathrm{mcnemar\_holm\_scheme}} \le 2{,}29 \times 10^{-5}$), sedangkan FPR lebih rendah secara signifikan hanya di `brightness_1.10` ($p_{\mathrm{mcnemar\_holm\_scheme}} = 0{,}0293$). Perbandingan tersebut melibatkan pilihan *layer*, *coreset*, dan kalibrasi ambang. Pada `brightness_1.40` Skema B, perbandingan berurutan **`AD3` vs `B4+AD1`** mencatat AUROC **`0,8775 vs 0,8551`** dan FNR diagnostik *oracle* pada batas FPR 5% **`45,97% vs 59,54%`** (pada Skema A: AUROC `0,8991 vs 0,8768` dan FNR *oracle* `39,05% vs 45,33%`). Di Skema A `b1.25`, arah FNR berbalik (`16,13%` `B4+AD1` vs `20,23%` `AD3`, dengan FPR `12,36%` vs `11,24%`). Meski retensi peringkat `reference_1.00` terjaga (`AUROC 0,9970–0,9986` pada seluruh `20/20` bank `n=20, s42`), `B4_AD1_A_brightness_1p40_n20_s42` memicu `flag_over_permissive_fnr = True` pada `reference_1.00` (`FPR = 0,00%`, `FNR = 6,02%`). Dibanding baseline beku `M1`/`B4` pada $\tau_{\text{conf}, p5}$, adaptasi tetap memangkas FNR secara besar di `b1.10`, `b1.25`, `b1.40`, dan `c1.30` (mis. `AD3_B b1.25`: `84,76% -> 18,18%`, $p_{\mathrm{mcnemar\_holm\_scheme}} = 1{,}14 \times 10^{-153}$).
2. **Ketaklayakan Ambang Tunggal Neyman–Pearson $\mathcal{C}_6$ (`0/56` *Oracle* & `0/14` Non-*Oracle*) dan Sensitivitas $\mathcal{C}_4$ (Tong et al., 2018):**
   - Syarat serentak per kondisi didefinisikan secara ketat sebagai $\max_c \widehat{\mathrm{FPR}}_c(\tau) \le \alpha$ dan $\max_c \widehat{\mathrm{FNR}}_c(\tau) \le \beta$ pada enam kondisi $\mathcal{C}_6 = \{\mathrm{ref}, b0.60, b1.10, b1.25, b1.40, c1.30\}$ (penelitian menilai kendala per kondisi terburuk dan tidak menguji rata-rata berbobot prevalensi antarkondisi). Untuk tiap bank, irisan ambang dihitung dari skor dan label uji tersimpan dengan empat pasangan batas tetap (Tong et al., 2018). Dengan aturan $S \ge \tau$, interval $(\max_c L_c, \min_c U_c]$ menangani skor seri (*ties*), sehingga $g = \max_c L_c - \min_c U_c \ge 0$ berarti irisan kosong (dan satu titik layak eksak pada `float64` bila $g < 0$ adalah `nextafter(max_L, +inf)` selama $\le \min_c U_c$). Pada $\mathcal{C}_6$, irisan empiris *oracle* **kosong pada seluruh `0/56` kombinasi layak** (`14` bank $\times$ `4` pasangan batas). Pada batas `5%/5%`, *gap* $g$ berkisar **`+0,5267`** (`AD3_B_b1.40`) hingga **`+1,4323`** (`AD3_B_b0.60`; skala *gap* dalam unit skor sehingga jaraknya tidak langsung sebanding antarrepresentasi): **`brightness_1.40` mengikat batas bawah ($L_c$) pada `14/14` bank**, sedangkan **`reference_1.00` mengikat batas atas ($U_c$) pada `13/14` bank** (`brightness_1.10` pada `1/14`). Kebijakan non-*oracle* **`T_conf_joint_C6_p5`** juga gagal pada **`0/14` bank** (`worst_fnr = 50,96%–93,73%`). Hasil kelayakan ini bersifat empiris pada koleksi yang diuji; korelasi maupun keterwakilan sampel menentukan apakah temuan itu dapat dibawa ke populasi lain.
   - Himpunan terbatas $\mathcal{C}_4 = \{\mathrm{ref}, b0.60, b1.10, c1.30\}$ meniadakan dua gain *brightness* tertinggi (`b1.25`, `b1.40`) dan masih memuat `c1.30` yang mengalami klip. Irisan *oracle* $\mathcal{C}_4$ layak pada **`5/56` kombinasi** dari **2 bank `contrast_1.30` Skema B** (`AD3_B`: $g = -0{,}0304$, `worst_fpr = 4,49%`, `worst_fnr = 3,71%`; `B4_AD1_B`: $g = -0{,}0378$, `worst_fpr = 4,49%`, `worst_fnr = 3,46%` pada `5%/5%`). Di dalam $\mathcal{C}_4$ sendiri, pada ambang validasi **`T_conf_joint_C4_p5`** yang diambil dari empat `eval_condition` dalam `exp006_b4_ad1_summary.csv`, **`AD3_B` meleset pada batas FPR (terburuk `8,99%`, FNR terburuk `2,18%`)** dan **`B4_AD1_B` meleset pada batas FNR (terburuk `7,30%`, FPR terburuk `1,12%`)**. Sebagai catatan pembacaan tabel sumber, berkas `exp006_b4_ad1_joint_c6_summary.csv` mengagregasi **enam** kondisi untuk baris berlabel `T_conf_joint_C4_p5`, sehingga angka FPR `97,75%` (`AD3_B`) dan `91,01%` (`B4_AD1_B`) dari agregat tersebut hanya cocok dibaca sebagai hasil penerapan ambang $\mathcal{C}_4$ ke seluruh $\mathcal{C}_6$.
3. **Skala Sampel $n$ & Catatan Wajib *Overlap* `s100`/`s2026` di Skema A (Batasan Klaim Penguji #7):** Peningkatan $n = 5 \to 20$ (`s42`) konsisten menurunkan FNR dan menaikkan AUROC pada distorsi berat (mis. `AD3_A b1.40`: FNR `65,81% -> 47,12% -> 37,90%`, AUROC `0,7887 -> 0,8633 -> 0,8991`). *Catatan kaki wajib:* berdasarkan `smoke_test_exp006.json`, pada Skema A Blok 4 **hanya `seed = 42`** yang 100% *disjoint* (`0/20`) terhadap `train_base_330`; sedangkan `train_adapt_20` pada **`s100` bertumpang tindih `18/20`** dan pada **`s2026` bertumpang tindih `16/20`** dengan `train_base_330` (komplemen `s42` pada `train_350`). Oleh karena itu, seluruh klaim kontrol kausal Skema A bertumpu secara ketat pada `seed = 42`, sementara variabilitas 3-seed (`AD3` SD FNR `0,15–8,39 pp`; `B4+AD1` SD FNR `0,41–10,56 pp`) diperlakukan sebagai sensitivitas non-*disjoint*.
4. **Sensitivitas Klaster `S3b` (`25` Normal / `746` Defek, `630` Klaster Graf `broad`, Indikatif):** Arah keunggulan FNR `AD3` atas `B4+AD1` di Skema B tetap konsisten (`1,07%–50,80%` vs `3,89%–60,72%`), tetapi karena hanya tersisa `25` normal (`24` klaster normal), CI 95% klaster FPR sangat lebar dan bersifat indikatif-deskriptif (mis. Skema B `c1.30`: `AD3` `20,0%` [`5,9%–37,0%`], `B4+AD1` `8,0%` [`0,0%–20,0%`]; `b1.25`: `AD3` `24,0%` [`5,9%–44,0%`], `B4+AD1` `24,0%` [`5,5%–43,3%`]).

---

## 4.10 Sintesis Pembahasan Empat Tahap, Integritas Audit (`EXP004`–`EXP006`), dan Keterbatasan Penelitian

Secara terpadu, busur pembuktian empat tahap yang telah dikunci (`EXP001`–`EXP006`) menjawab seluruh `RQ1`–`RQ6` dalam satu narasi mekanistik yang utuh dan terbatas secara ketat pada data *casting*, skor, bank, transformasi, serta batas keputusan yang diuji:
1. **Tahap 1 — Mekanisme Kerapuhan Baseline (`RQ1`):** Pada peredupan tanpa klip (`brightness_0.60`), kegagalan keputusan muncul bersama *feature drift* (`Phase 1`) dan relokasi *patch* maksimum (`Phase 2`) yang mendorong skor normal melampaui $\tau$ beku tanpa memerlukan *hard clipping*. Sebaliknya, pada pencerahan berlebih dan kontras tinggi, fraksi piksel klip atas yang lebih besar pada normal (`23,42%` vs `11,56%` di `b1.25`) beriringan dengan penurunan AUROC hingga `0.4254`.
2. **Tahap 2a — Peran dan Batas Mitigasi *Zero-Shot* serta *Ablation* (`RQ2`, `RQ3`, `RQ4`):** `M1` memberi pembatalan mendekati kondisi ideal bagi pergeseran afin global tanpa *fallback* ambang statis (`M2`) maupun penurunan AUROC/FNR (`M3`), sementara pada 9 kondisi *ablation* tercatat `A2` AUROC rata-rata tertinggi seluruh varian (`0.9609`), `B4` FPR rata-rata terendah (`24.09%`) dan AUROC rata-rata tertinggi di cabang `M1` (`0.9558`), serta `B6` AUROC referensi tertinggi (`0.9989`). Peningkatan `K=10.000` menurunkan FPR rata-rata di cabang `M0` (`A4`, signifikan Holm pada `b0.60` dan `c1.15`) namun sedikit menaikkannya di `M1` (`B6`). Saat saturasi digital tinggi memetakan beberapa intensitas ke satu nilai jenuh (`brightness >= 1.25`, `contrast 1.30`), baik `M1` maupun `B4` tetap kolaps. Varian lokal per *patch* `b=9` tidak memperbaiki FPR pasca-kalibrasi ulang (Pers. 7 asli Roth et al. di sekitar $m^*$ berada di luar uji ini).
3. **Tahap 2b–3 — Adaptasi *Memory Bank* Beku, *Calibration-Domain Mismatch*, & Sensitivitas Gain Tinggi (`RQ5`):** Penambahan $n = 20$ citra normal target tanpa melatih ulang CNN (`EXP005`) memulihkan AUROC secara substansial (`0.4932 -> 0.9403`, `0.4254 -> 0.9250`, `0.8680 -> 0.9764`) dan menekan FPR `contrast_1.30` pada `AD3` (`22.47%` `T2` / `13.48%` `T1`; pada titik diagnostik *oracle* `FPR <= 5%`, `AD3_A` mencatat `4.49%/3.46%` aturan diskret, `5.62%/2.82%` linear `p95`, dan `4.49%/2.82%` batas eksak Opsi 1A v2), namun re-analisis menyingkap *calibration-domain mismatch* pada `T2` serta sensitivitas rendah pada FPR kecil di `b1.25`/`b1.40` (`FNR 24%–41%` *oracle*).
4. **Tahap 4 — Selektivitas Kapasitas-Setara, Gerbang Komparatif Non-*Oracle*, Diagnostik Zona Radial, Simetri `B4+AD1` vs `AD3`, & Ketaklayakan Satu Ambang (`RQ6`):** (a) Pada $K_{\text{total}} = 7.048$ identik (`2.048` vektor unik, `0` duplikat), **`20/30` konfigurasi primer** (`18/18` kondisi berat dan `2/2` `M0 b1.10`) berstatus `DIDUKUNG` terhadap pembanding primer `clean`/`opposite` terkoreksi Holm (dengan `cross_clip` dilaporkan terpisah sebagai pembanding sekunder `12/12` batas bawah kondisi berat melampaui margin tanpa masuk hitungan `20/30`), **namun `0/40` kontras primer `DIDUKUNG` lolos gerbang komparatif non-*oracle*** (`6/60` primer lolos seluruhnya `GUGUR` `b0.60`), dengan batas marginal konformal `3/61` terbatas pada asumsi *image-level exchangeability* (`33/60` graf `broad`); (b) diagnostik sekunder Blok 3 ($B=1.000$) menunjukkan $T_{\mathrm{obs}} < 0$ pada `20/20` baris `main_adapt_schemeA` ($T_{\mathrm{obs}} > T_{\mathrm{perm},q99}$, $p_{\mathrm{MC}} = 1/1.001$) tanpa menetapkan perbaikan deteksi oleh `S_same-zone`; (c) `B4+AD1` (`1.024-d`) tidak mendominasi `AD3` (`1.536-d`), melainkan membentuk *trade-off* dimensi deskriptor dan sensitivitas tingkat citra (FNR naik signifikan Holm `5/5` kondisi Skema B); dan (d) pada $\mathcal{C}_6$, irisan empiris *oracle* layak pada **`0/56` kombinasi** (`b1.40` mengikat batas bawah `14/14`, referensi batas atas `13/14`) dan **`0/14` bank lolos `T_conf_joint_C6_p5`** — terpisah dari hasil sensitivitas $\mathcal{C}_4$ (`5/56` *oracle*, sementara kedua bank `c1.30` Skema B tetap meleset pada `T_conf_joint_C4_p5` di dalam $\mathcal{C}_4$).
5. **Integritas Audit Independen QA & Penguncian Fase Eksperimen:** Seluruh rangkaian `EXP004` (`PASS WITH NOTES`, `100/100`), `EXP005` (`PASS WITH NOTES`, `288/288`), Re-analisis `FNR@FPR<=5%/10%`, dan `EXP006` (Auditor QA **`LOLOS`**, `895/895` luaran, `1.285/1.285` input imutabel saat audit; Penguji **`DITERIMA`** dengan 7 batasan klaim wajib) telah diaudit tuntas. Atas rekomendasi Dospem dan otorisasi peneliti, **fase eksperimen `EXP001`–`EXP006` dikunci** karena sisa celah bersifat intrinsik terhadap dataset `casting_512x512`.

Meskipun demikian, penelitian ini tetap memiliki **tujuh keterbatasan intrinsik utama** yang membatasi generalisasi kesimpulan:
1. **Status *Previously Exposed Test Set* ($n = 870$):** Seluruh pengujian `EXP003`–`EXP006` menggunakan 870 citra `test.csv` yang sama sehingga bersifat **diagnostik-eksploratori mekanistik**, bukan validasi konfirmatori pada *untouched holdout* baru.
2. **Operator Digital vs Akuisisi Fisik Nyata:** Hasil *casting* ini berlaku pada operator digital yang diuji. Protokol penelitian tidak mengubah pencahayaan, optik, atau pengaturan kamera ketika objek direkam. MVTec AD 2 memberi contoh bentuk pengujian dengan kondisi akuisisi berbeda (Heckler-Kram et al., 2026).
3. **Ketiadaan *Part ID* Fisik, Keterhubungan Graf `broad`, Masker Lokalisasi, dan Lisensi:** Ketiadaan identitas komponen fisik membuat `33/60` citra kalibrasi terhubung ke normal `test` dan `51/60` ke `train` pada graf `broad` (membatasi konformal `3/61` pada *image-level exchangeability* dan menyisakan hanya `25` normal pada `S3b`); ketiadaan masker cacat tingkat piksel membatasi Blok 3 (yang memakai masker referensi berpasangan) dan *heatmap* pada bukti tingkat citra/*patch*; dan lisensi **CC BY-NC-ND 4.0** melarang redistribusi citra turunan.
4. **Saturasi Digital Tinggi & Ketaklayakan Satu Ambang Lintas Enam Kondisi:** Setelah beberapa intensitas dipetakan ke satu nilai jenuh, intensitas sumber pada piksel tersebut tidak dapat direkonstruksi secara unik dari hasil transformasi; adaptasi *memory bank* 20 sampel tetap menunjukkan sensitivitas rendah pada FPR kecil di `brightness_1.25/1.40`, bergantung pada kecocokan kondisi target, dan tidak memiliki satu ambang tunggal yang memenuhi batas kesalahan secara serentak pada $\mathcal{C}_6$.
5. **Keterbatasan Disjoint `s100`/`s2026` di Skema A Blok 4 `EXP006` & Cakupan `9/15` Blok 2 `EXP004`:** Di Skema A Blok 4 `EXP006`, hanya `seed=42` (`0/20`) yang *disjoint* dari `train_base_330` (`s100` `18/20`, `s2026` `16/20` tumpang tindih), dan *ablation* `EXP004` Blok 2 mencakup `9/15` kondisi terkunci.
6. **Studi Diagnostik-Mekanistik *Intra-Pipeline* Tanpa Pembanding Lintas-Paradigma:** Penelitian hanya membandingkan varian *Simplified PatchCore* secara internal dan tidak menjalankan uji tanding langsung terhadap PaDiM, *Reverse Distillation*, PNI, HIT-MiLF, FAM, maupun ReConPatch.
7. **Dominasi CPU & Selisih Median Antar-Sesi pada Benchmark Tahap-2 Terisolasi:** Baik `EXP004` Blok 3 maupun `EXP005` Blok B tidak memasang/mengukur detektor multi-objek (YOLO), `56.5%` latensi `AD3_n20_K7048` (`523.99 ms`) bersumber dari pra-pemrosesan CPU NumPy/PIL, dan selisih dua median antar-sesi `M0_K5000` (`+41.28 ms`) melebihi kenaikan median dalam-sesi `M0->AD1` (`+38.96 ms`).
