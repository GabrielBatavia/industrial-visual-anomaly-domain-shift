# PROTOKOL EXP005 v1: ADAPTASI MEMORY BANK DENGAN SAMPEL NORMAL TERBATAS (*LIMITED-NORMAL-SAMPLE MEMORY BANK ADAPTATION*)

> **STATUS DOKUMEN:** **`LOCKED — AUTHORIZED (2026-12-18 14:12 +08:00)`**  
> **Tanggal Penguncian:** 18 Desember 2026, 14:12 +08:00 (sebelum eksekusi `test.csv`)  
> **Otorisasi:** Otorisasi eksplisit peneliti (pengguna) pada 2026-12-18 14:12 +08:00 melalui Aslab; pelaksana: `researcherLab`; disusun bersama Aslab & `researcherP`.  
> **Lingkup Riset Aktif:** Deteksi Anomali Visual Produk Cor (`casting_512x512`, *Simplified/Modified PatchCore*)  
> **Sifat Dokumen:** Protokol aditif terkunci dan terisolasi. Eksperimen ini **tidak** mengubah artefak `EXP001`–`EXP004`, `scripts/exp004/`, `outputs/audit002/`, `data/splits/`, `src/`, `Lab/research_continuation/`, `research_reanalysis/`, `RESEARCH_SCOPE.md`, `RESEARCH_STATUS.md`, maupun `RESEARCH_SCOPE_REGISTRY.json`.

---

## 1. Metadata & Penguncian Rancangan

| Field | Nilai Terkunci |
| :--- | :--- |
| **ID Eksperimen** | `EXP005_MEMORY_BANK_ADAPTATION_v1` |
| **Status Saat Ini** | **`LOCKED — AUTHORIZED (2026-12-18 14:12 +08:00)`** |
| **Otorisasi Aktivasi** | Otorisasi eksplisit peneliti (pengguna) melalui Aslab pada 2026-12-18 14:12 +08:00 |
| **Direktori Output** | `F:\SkripsiIndo\casting_product_anomaly_detection\experiments\006_exp005_memory_bank_adaptation_v1\` |
| **Direktori Skrip Aditif** | `F:\SkripsiIndo\casting_product_anomaly_detection\scripts\exp005\` |
| **Label Evaluasi Wajib** | **"Simulasi Adaptasi Terkontrol — Evaluasi Diagnostik-Eksploratori pada *Previously Exposed Test Set* ($n = 870$)"** |
| **Klasifikasi Metode** | *Simplified/Modified PatchCore* (`wide_resnet50_2` beku *ImageNet-1K*, `layer2+layer3` 1536-d, input $256\times 256$ tanpa *center crop*, grid $32\times 32 = 1.024$ patch/citra, 1-NN $L_2$ murni tanpa *density reweighting* $b=9$) |
| **Dataset & Lisensi** | `casting_512x512` (Kaggle Casting Product, 1.300 citra, lisensi **CC BY-NC-ND 4.0** — dilarang mendistribusikan ulang citra turunan) |

---

## 2. Latar Belakang Ilmiah & Kesenjangan dari `EXP001`–`EXP004`

Berdasarkan bukti teraudit dari `EXP001`–`EXP003`, *Final Research Reanalysis* (12 Desember 2026), dan `EXP004` (18 Desember 2026, status audit independen **`PASS WITH NOTES`**):

1. **Kerapuhan Baseline Beku (`EXP003` & Reanalisis Final):** Pada model *Simplified PatchCore* beku (`M0`, $K = 5.000$, $\tau_{\text{p95}} = 2.3677060485$), pergeseran iluminasi digital memicu lonjakan *False Positive Rate* (FPR) secara asimetris melalui dua rezim:
   - *Rezim Pergeseran Kalibrasi Non-Saturasi (Outcome A):* Contohnya `brightness_0.60` menaikkan FPR sebesar $+32.58\text{ pp}$ (CI 95% $[22.47, 42.70]\text{ pp}$; dari $11.24\%$ menjadi $43.82\%$) meski AUROC tetap tinggi ($0.9962$).
   - *Rezim Saturasi Highlight & Amplifikasi Kontras Ekstrem:* Pada `brightness_1.25` (FPR $100.00\%$, AUROC $0.4932$), `brightness_1.40` (FPR $100.00\%$, AUROC $0.4254$), dan `contrast_1.30` (FPR $100.00\%$, AUROC $0.8680$), pemotongan piksel (*clipping*) ke batas `1.0` meruntuhkan separabilitas skor normal dan defektif.
2. **Keberhasilan Parsial & Batas Mitigasi Pra-Pemrosesan (`EXP004`):**
   - `M1` (*global z-score alignment*) menurunkan FPR rata-rata 15 kondisi dari $38.13\%$ (`M0`) menjadi $24.42\%$ dan menaikkan AUROC rata-rata dari $0.9055$ menjadi $0.9390$ (FPR `reference_1.00` turun dari $11.24\%$ ke $2.25\%$, FNR $0.77\% \to 1.15\%$; penurunan FPR signifikan pasca-Holm pada `brightness_0.60`, `brightness_0.75`, `brightness_1.10`, dan `contrast_1.15`).
   - Ablation Blok 2 (9 kondisi) menunjukkan `layer3` tunggal lebih tahan pergeseran (`B4: M1 + layer3 + K=5000` mencatat FPR rata-rata $24.09\%$ dan AUROC $0.9558$ secara deskriptif).
   - **Kesenjangan yang Tersisa:** Seluruh mitigasi pra-pemrosesan (`M1`–`M3`) tetap **gagal** memulihkan kondisi saturasi/kontras ekstrem: pada `M1`, `brightness_1.25` masih ber-FPR $97.75\%$ (AUROC $0.6905$), `brightness_1.40` ber-FPR $100.00\%$ (AUROC $0.5728$), dan `contrast_1.30` ber-FPR $93.26\%$ (AUROC $0.9292$).
3. **Pertanyaan Penelitian `EXP005` (Stage 2–3):**
   - **RQ-E5.1 (Efektivitas Adaptasi Sampel Terbatas):** Sejauh mana adaptasi *memory bank* PatchCore beku menggunakan sedikit citra normal ($n \in \{5, 10, 20\}$) dari kondisi pencahayaan target — **tanpa melatih ulang bobot CNN (`wide_resnet50_2` tetap beku 100%)** — dapat menurunkan FPR pada kondisi target, baik pada rezim non-saturasi (`brightness_0.60`, `brightness_1.10`) maupun rezim saturasi/kontras tinggi (`brightness_1.25`, `brightness_1.40`, `contrast_1.30`)?
   - **RQ-E5.2 (Retensi Referensi & Risiko *Over-Permissive Bank*):** Apakah adaptasi *memory bank* dengan $n \in \{5, 10, 20\}$ citra normal tergeser memicu (a) degradasi performa pada kondisi bersih `reference_1.00` (*forgetting*), dan/atau (b) lonjakan **FNR** (produk cacat lolos deteksi) karena *memory bank* menjadi terlalu permisif, khususnya pada kondisi saturasi tinggi ketika fitur cacat ikut terhapus oleh *clipping*?
   - **RQ-E5.3 (Efisiensi Operasional):** Berapa biaya tambahan ukuran *memory bank*, waktu adaptasi (*wall-clock*), latensi inferensi (`N=1` dan `N=10` batched), serta puncak VRAM pada RTX 3050 Laptop 6GB untuk strategi penambahan anchor (*append*) dibandingkan kompresi ulang anggaran tetap ($K = 5.000$)?

---

## 3. Kebijakan Anti-Leakage Keras & Pembagian Data

Split resmi `data/splits/` (`train.csv`: 350 normal; `validation.csv`: 80 normal; `test.csv`: 870 = 89 normal + 781 defek) **TIDAK BOLEH DIUBAH** dan dipertahankan identik dengan `EXP001`–`EXP004`.

### 3.1 Aturan Anti-Leakage Absolut
1. **Isolasi Total `test.csv`:** Ke-89 citra normal dan 781 citra defek di `data/splits/test.csv` **DILARANG KERAS** disentuh dalam bentuk apa pun untuk mengambil sampel adaptasi $n \in \{5, 10, 20\}$, membangun/mengompresi *memory bank*, maupun mengkalibrasi ambang batas $\tau$.
2. **Verifikasi Otomatis Sebelum Eksekusi:** Skrip `smoke_test_exp005.py` wajib menegaskan secara terprogram bahwa irisan `image_id`, `sha256`, dan `decoded_pixel_hash` antara himpunan sampel adaptasi dan `test.csv` bernilai **tepat 0**.

### 3.2 Sumber Sampel Adaptasi $n \in \{5, 10, 20\}$ (Dua Skema Terkunci)

| Skema | Sumber Sampel Adaptasi ($n \in \{5, 10, 20\}$) | Sumber Kalibrasi $\tau$ | Peran dalam `EXP005` | Alasan Metodologis |
| :--- | :--- | :--- | :--- | :--- |
| **Skema A (Primer)** | Subset nested $S_5 \subset S_{10} \subset S_{20}$ diambil acak deterministik dari **`train.csv` (350 citra normal)** lalu diberi transformasi iluminasi target `apply_illumination_shift(...)`. Diulang pada **$R = 3$ seed pengacakan** (`seed_subset` $\in \{42, 100, 2026\}$) untuk mengukur sensitivitas pilihan sampel. | Seluruh **80 citra normal `validation.csv`** tetap 100% terpisah dan utuh (setara langsung dengan $\tau$ di `EXP001`–`EXP004`). | **Evaluasi Utama** | Menjaga perbandingan $\tau$ identik 1:1 dengan `EXP001`–`EXP004` ($n_{\text{val}} = 80$) tanpa kontaminasi validasi. |
| **Skema B (Sensitivitas *Unseen-Normal*)** | Pemecahan **saling lepas (*disjoint*)** atas `validation.csv` (80 normal) sebelum menyentuh `test.csv`: **`val_adapt_pool`** (20 citra normal, nested $S_5 \subset S_{10} \subset S_{20}$, `seed=42`) yang **belum pernah masuk** ke *base memory bank* 350 citra latih. | **`val_calib_holdout`** (60 citra normal sisanya dari `validation.csv`, 0 tumpang tindih dengan `val_adapt_pool`). | **Uji Sensitivitas Terkontrol** | Menjawab potensi kritik penguji bahwa citra `train.csv` versi bersih sudah pernah menyumbang patch pada *base bank* `EXP001`. |

> **Catatan *Repeated-Capture*:** Untuk setiap subset adaptasi yang terpilih (Skema A maupun B), `manifests/ADAPTATION_SUBSETS_MANIFEST.json` wajib mencatat berapa banyak citra yang tergabung dalam grup kandidat *repeated-capture* lintas `train`–`test` dari `research_reanalysis/casting_final_reanalysis_2026-12-12_v1/artifacts/group_membership.csv`, dan evaluasi akhir tetap wajib menyertakan uji sensitivitas `S0_full`, `S3a_strong_exclusion_image`, dan `S3b_broad_exclusion_image`.

---

## 4. Desain Eksperimen: Strategi Adaptasi, Kondisi Target, & Kebijakan $\tau$

### 4.1 Pipeline Citra (Identik dengan `EXP001`/`EXP003`/`EXP004`)
Seluruh ekstraksi fitur adaptasi, validasi, dan pengujian mempertahankan jalur prapemrosesan identik guna mencegah artefak interpolasi:

`citra asli uint8 -> float32/255 -> apply_illumination_shift (EXP003) -> [opsional mitigasi M1 pada jalur AD3] -> np.round(clip(x,0,1)*255).astype(uint8) -> PIL.Image RGB -> transforms.Resize((256,256), BILINEAR) -> ToTensor -> Normalize(ImageNet mean/std) -> PatchCore (wide_resnet50_2 beku, layer2+layer3, 1536-d, 1-NN L2)`

### 4.2 Strategi Adaptasi *Memory Bank* (Backbone CNN 100% Beku)
Basis awal adalah checkpoint beku `EXP001` (`M0_baseline_frozen`, $K_{\text{base}} = 5.000$ anchor 1536-d, SHA-256 bank `aeeb755bbfa1df5c5ef187525588a9a41e85eee836735f35e4430a95c881cc31`), dimuat secara **read-only**.

Untuk setiap kondisi pencahayaan target $c^*$ dan jumlah citra normal adaptasi $n \in \{5, 10, 20\}$ (menghasilkan $n \times 1.024 = \{5.120, 10.240, 20.480\}$ patch mentah 1536-d dari citra normal tergeser):

1. **Strategi `AD1_append_coreset` (*Additive Coreset Expansion*):**
   - Patch mentah dari $n$ citra normal tergeser disubsampling dengan algoritma *Minimax Greedy Coreset* + proyeksi acak Johnson-Lindenstrauss 128-d (`seed=42`, identik dengan `src/models/patchcore.py`) sebesar **rasio tetap $10\%$** ($K_{\text{add}} = \text{round}(0.10 \times n \times 1.024)$):
     - $n = 5 \Rightarrow K_{\text{add}} = 512$ anchor baru $\to K_{\text{total}} = 5.512$
     - $n = 10 \Rightarrow K_{\text{add}} = 1.024$ anchor baru $\to K_{\text{total}} = 6.024$
     - $n = 20 \Rightarrow K_{\text{add}} = 2.048$ anchor baru $\to K_{\text{total}} = 7.048$
   - Anchor baru digabungkan (*concatenate*) langsung ke 5.000 anchor dasar `M0` tanpa menghapus anchor referensi mana pun.
2. **Strategi `AD2_fixed_budget_K5000` (*Fixed-Budget Coreset Re-compression*):**
   - Gabungkan 5.000 anchor dasar `M0` dengan $K_{\text{add}} \in \{512, 1.024, 2.048\}$ anchor baru dari `AD1`, lalu kompresi ulang himpunan gabungan ($5.512$ / $6.024$ / $7.048$ vektor) kembali ke kapasitas tetap **$K_{\text{total}} = 5.000$** menggunakan *Minimax Greedy Coreset* (JL 128-d, `seed=42`).
3. **Jalur Komplementer Terbatas (`AD3_M1_plus_append`, Prioritas P1 — aktif bila estimasi smoke test $\le 3{,}5$ jam):**
   - Menerapkan `AD1_append_coreset` ($n \in \{5, 10, 20\}$, `seed_subset=42`) di atas bank **`M1_global_zscore_align`** dari `EXP004` (`checkpoints/blok1_M1_global_zscore_align.pt`, read-only) khusus pada **3 kondisi saturasi/kontras tinggi** tempat `M1` gagal (`brightness_1.25`, `brightness_1.40`, `contrast_1.30`).

### 4.3 Kondisi Iluminasi Target & Matriks Evaluasi Ganda (Wajib)
Dipilih **5 kondisi target kunci** plus kontrol wajib `reference_1.00`:

| Kondisi Target ($c^*$) | Rezim Kegagalan (`EXP003`–`EXP004`) | FPR `M0` / `M1` | AUROC `M0` / `M1` | Alasan Pemilihan di `EXP005` |
| :--- | :--- | ---: | ---: | :--- |
| `brightness_0.60` | Peredupan non-saturasi (*Outcome A*) | 43.82% / 2.25% | 0.9962 / 0.9976 | Uji apakah adaptasi bank memori dapat menandingi `M1` tanpa pra-pemrosesan citra. |
| `brightness_1.10` | Transisi saturasi *highlight* ringan | 49.44% / 29.21% | 0.8736 / 0.9445 | Uji perbaikan FPR di rezim tempat `M1` masih menyisakan FPR ~29%. |
| `brightness_1.25` | Saturasi *highlight* berat | 100.00% / 97.75% | 0.4932 / 0.6905 | Uji utama kegagalan `M1` sekaligus **uji tekanan risiko kenaikan FNR**. |
| `brightness_1.40` | Saturasi *highlight* ekstrem | 100.00% / 100.00% | 0.4254 / 0.5728 | Uji batas fisika *clipping*: mendeteksi apakah bank menjadi *over-permissive*. |
| `contrast_1.30` | Amplifikasi kontras ekstrem | 100.00% / 93.26% | 0.8680 / 0.9292 | Uji kondisi kontras tinggi dengan AUROC masih tinggi namun FPR jenuh. |

**Aturan Evaluasi Ganda Wajib:**
Setiap model hasil adaptasi `Bank(strategi, c*, n, seed)` **WAJIB dievaluasi secara serentak pada DUA kondisi uji (`test.csv`, $n = 870$)**:
1. **Evaluasi Kondisi Target (`eval = c*`)**
2. **Evaluasi Retensi Referensi (`eval = reference_1.00`)**
3. **Uji *Cross-Shift Spillover* Terbatas (Diagnostik):** Khusus `AD1` ($n=20$, `seed=42`) yang diadaptasi ke `brightness_1.25`, juga dievaluasi pada `brightness_0.60` (dan sebaliknya).

### 4.4 Kebijakan Ambang Batas ($\tau$) yang Terpisah & Transparan
Setiap konfigurasi adaptasi dilaporkan pada **dua rezim $\tau$ yang terpisah**:
- **Mode `T1_tau_frozen`:** `2.3677060484886168` untuk basis `M0`, atau `2.4465638756752015` untuk basis `M1`.
- **Mode `T2_tau_recal`:** Dihitung ulang pada persentil ke-95 (`numpy.percentile(..., method="linear")`, presisi `float64`) atas skor 80 citra validasi normal bersih (`validation.csv`, atau 60 citra `val_calib_holdout` pada Skema B) menggunakan bank yang sudah diadaptasi.

---

## 5. Metrik Wajib, *Guardrail* Risiko FNR, & Rencana Statistik

- **Metrik Primer:** `FPR`, `FNR`, `AUROC`, `Balanced Accuracy`, selisih berpasangan vs `M0` dan `M1` ($\Delta\text{FPR}$, $\Delta\text{FNR}$, $\Delta\text{AUROC}$, $\Delta\text{BA}$).
- **Metrik Sekunder & Mekanistik:** `AP`, `Accuracy`, `Precision`, `Recall`, `Specificity`, `F1`, `TN/FP/FN/TP`, `mean`, `median`, `IQR` normal & defek, *separation margin*, serta **New-Anchor Hit Rate** (max-patch & mean-patch hit rate ke anchor adaptasi baru).
- **Guardrail FNR Terkunci (`flag_over_permissive_fnr`):** Bernilai `True` jika `FNR > 0.05` (5.0%) pada target atau `reference_1.00`, ATAU `Delta_FNR > +0.02` (+2.0 pp) yang signifikan McNemar eksak defek (`p_holm < 0.05`) dibanding `M0`.
- **Statistik Wajib:** 2.000 image-stratified paired bootstrap (`seed=42`, CI 95%), Exact two-sided McNemar & Wilcoxon signed-rank (`zero_method='wilcox'`), Holm-Bonferroni per `contrast_family x tau_mode x test x class` pada keluarga: `adapted_vs_M0_on_target`, `adapted_vs_M1_on_target`, `adapted_vs_M0_on_reference`, `sample_size_scaling`; sensitivitas `tau` (`p90/p95/p97.5/p99` + 2.000 bootstrap validasi); sensitivitas `S0/S3a/S3b`; variabilitas seed ($R=3$).

---

## 6. Blok B: Benchmark Latensi & VRAM

- Subjek: `K in {5000, 5512, 6024, 7048}` (basis `M0` + `AD1`/`AD2`, plus `AD3` `K=7048` bila aktif), `N in {1, 10}`, mode `sequential_batch1` vs `batched`, 10 citra uji nyata tetap EXP004 (`default_rng(42)`), `20 warmup + 50 measured`, `torch.cuda.synchronize()`, `torch.cuda.Event`, pembersihan hook (`h.remove()`) + `gc.collect()` + `torch.cuda.empty_cache()` + `torch.cuda.ipc_collect()` antar konfigurasi.
- Label wajib: **"Benchmark komputasi tahap-2 (PatchCore RoI) terisolasi; BUKAN akurasi deteksi multi-objek YOLO"**.

---

## 7. Larangan Keras & Batasan Klaim

1. **Imutabilitas Historis:** Dilarang mengubah, menimpa, memindahkan, atau menghapus berkas apa pun di `experiments/001_*`–`005_*`, `scripts/exp004/`, `outputs/audit002/`, `data/splits/`, `src/`, `Lab/research_continuation/`, `research_reanalysis/`, `RESEARCH_SCOPE.md`, `RESEARCH_STATUS.md`, `RESEARCH_SCOPE_REGISTRY.json`, maupun riwayat Git.
2. **Dilarang memakai `test.csv` untuk sampling adaptasi atau kalibrasi $\tau$.**
3. **Dilarang membuka *freeze* CNN `wide_resnet50_2`.**
4. **Dilarang menyembunyikan kenaikan FNR, degradasi `reference_1.00`, atau mencampur `T1_tau_frozen` dengan `T2_tau_recal`.**
5. **Dilarang menulis file besar ke drive `C:\` atau mendistribusikan citra turunan `casting_512x512` (CC BY-NC-ND 4.0).**
