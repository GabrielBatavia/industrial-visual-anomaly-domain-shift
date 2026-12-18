# DRAFT PROPOSAL — PROTOKOL EXP005 v1: ADAPTASI MEMORY BANK DENGAN SAMPEL NORMAL TERBATAS (*LIMITED-NORMAL-SAMPLE MEMORY BANK ADAPTATION*)

> **STATUS DOKUMEN:** **`DRAFT PROPOSAL — BELUM DIEKSEKUSI (Menunggu Arahan Pak Rosa & Otorisasi Peneliti)`**  
> **Tanggal Penyusunan:** 18 Desember 2026  
> **Lingkup Riset Aktif:** Deteksi Anomali Visual Produk Cor (`casting_512x512`, *Simplified/Modified PatchCore*)  
> **Sifat Dokumen:** Usulan protokol aditif (*pre-registered draft*). Dokumen ini **bukan** persetujuan eksekusi, **tidak** mengotorisasi pelatihan/inferensi baru, dan **tidak** mengubah artefak `EXP001`–`EXP004`, `research_reanalysis`, `RESEARCH_SCOPE.md`, maupun `RESEARCH_STATUS.md`.

---

## 1. Metadata & Penguncian Rancangan

| Field | Nilai Usulan |
| :--- | :--- |
| **ID Eksperimen Usulan** | `EXP005_MEMORY_BANK_ADAPTATION_v1` *(tanggal eksekusi ditambahkan saat otorisasi resmi)* |
| **Status Saat Ini** | `DRAFT PROPOSAL — BELUM DIEKSEKUSI` |
| **Prasyarat Aktivasi** | (1) Arahan/keputusan dosen pembimbing (Pak Rosa) dan (2) Otorisasi eksplisit peneliti (pengguna) melalui Aslab |
| **Direktori Output (jika disetujui)** | `F:\SkripsiIndo\casting_product_anomaly_detection\experiments\006_exp005_memory_bank_adaptation_v1\` |
| **Direktori Skrip Aditif (jika disetujui)** | `F:\SkripsiIndo\casting_product_anomaly_detection\scripts\exp005\` |
| **Label Evaluasi Wajib** | **"Simulasi Adaptasi Terkontrol (*Controlled Synthetic Photometric Shift*) — Evaluasi Diagnostik-Eksploratori pada *Previously Exposed Test Set* ($n = 870$)"** |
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
3. **Pertanyaan Penelitian Usulan `EXP005` (Stage 2–3):**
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
Agar tidak ada celah metodologis mengenai pemakaian `validation.csv` untuk $\tau$ sekaligus adaptasi, protokol mengunci dua skema eksplisit:

| Skema | Sumber Sampel Adaptasi ($n \in \{5, 10, 20\}$) | Sumber Kalibrasi $\tau$ | Peran dalam `EXP005` | Alasan Metodologis |
| :--- | :--- | :--- | :--- | :--- |
| **Skema A (Primer)** | Subset nested $S_5 \subset S_{10} \subset S_{20}$ diambil acak deterministik dari **`train.csv` (350 citra normal)** lalu diberi transformasi iluminasi target `apply_illumination_shift(...)`. Diulang pada **$R = 3$ seed pengacakan** (`seed_subset` $\in \{42, 100, 2026\}$) untuk mengukur sensitivitas pilihan sampel. | Seluruh **80 citra normal `validation.csv`** tetap 100% terpisah dan utuh (setara langsung dengan $\tau$ di `EXP001`–`EXP004`). | **Evaluasi Utama** | Menjaga perbandingan $\tau$ identik 1:1 dengan `EXP001`–`EXP004` ($n_{\text{val}} = 80$) tanpa kontaminasi validasi. |
| **Skema B (Sensitivitas *Unseen-Normal*)** | Pemecahan **saling lepas (*disjoint*)** atas `validation.csv` (80 normal) sebelum menyentuh `test.csv`: **`val_adapt_pool`** (20 citra normal, nested $S_5 \subset S_{10} \subset S_{20}$, `seed=42`) yang **belum pernah masuk** ke *base memory bank* 350 citra latih. | **`val_calib_holdout`** (60 citra normal sisanya dari `validation.csv`, 0 tumpang tindih dengan `val_adapt_pool`). | **Uji Sensitivitas Terkontrol** | Menjawab potensi kritik penguji bahwa citra `train.csv` versi bersih sudah pernah menyumbang patch pada *base bank* `EXP001`. |

> **Catatan *Repeated-Capture*:** Untuk setiap subset adaptasi yang terpilih (Skema A maupun B), log manifest wajib mencatat berapa banyak citra yang tergabung dalam grup kandidat *repeated-capture* lintas `train`–`test` dari `research_reanalysis/casting_final_reanalysis_2026-12-12_v1/artifacts/group_membership.csv`, dan evaluasi akhir tetap wajib menyertakan uji sensitivitas `S0_full`, `S3a_strong_exclusion_image`, dan `S3b_broad_exclusion_image`.

---

## 4. Desain Eksperimen: Strategi Adaptasi, Kondisi Target, & Kebijakan $\tau$

### 4.1 Pipeline Citra (Identik dengan `EXP001`/`EXP003`/`EXP004`)
Seluruh ekstraksi fitur adaptasi, validasi, dan pengujian mempertahankan jalur prapemrosesan identik guna mencegah artefak interpolasi:

`citra asli uint8 -> float32/255 -> apply_illumination_shift (EXP003) -> [opsional mitigasi M1 pada jalur komplementer] -> np.round(clip(x,0,1)*255).astype(uint8) -> PIL.Image RGB -> transforms.Resize((256,256), BILINEAR) -> ToTensor -> Normalize(ImageNet mean/std) -> PatchCore (wide_resnet50_2 beku, layer2+layer3, 1536-d, 1-NN L2)`

### 4.2 Dua Strategi Adaptasi *Memory Bank* (Backbone CNN 100% Beku)
Basis awal adalah checkpoint beku `EXP001` (`M0_baseline_frozen`, $K_{\text{base}} = 5.000$ anchor 1536-d, SHA-256 bank `aeeb755bbfa1df5c5ef187525588a9a41e85eee836735f35e4430a95c881cc31`), dimuat secara **read-only**.

Untuk setiap kondisi pencahayaan target $c^*$ dan jumlah citra normal adaptasi $n \in \{5, 10, 20\}$ (menghasilkan $n \times 1.024 = \{5.120, 10.240, 20.480\}$ patch mentah 1536-d dari citra normal tergeser):

1. **Strategi `AD1_append_coreset` (*Additive Coreset Expansion*):**
   - Patch mentah dari $n$ citra normal tergeser disubsampling dengan algoritma *Minimax Greedy Coreset* + proyeksi acak Johnson-Lindenstrauss 128-d (`seed=42`, identik dengan `src/models/patchcore.py`) sebesar **rasio tetap $10\%$** ($K_{\text{add}} = \text{round}(0.10 \times n \times 1.024)$):
     - $n = 5 \Rightarrow K_{\text{add}} = 512$ anchor baru $\to K_{\text{total}} = 5.512$
     - $n = 10 \Rightarrow K_{\text{add}} = 1.024$ anchor baru $\to K_{\text{total}} = 6.024$
     - $n = 20 \Rightarrow K_{\text{add}} = 2.048$ anchor baru $\to K_{\text{total}} = 7.048$
   - Anchor baru digabungkan (*concatenate*) langsung ke 5.000 anchor dasar `M0` tanpa menghapus anchor referensi mana pun.
   - **Hipotesis Mekanistik:** Meminimalkan risiko *forgetting* pada `reference_1.00`, namun memperbesar kapasitas bank dan dapat memperluas daerah penerimaan normal sehingga berpotensi menaikkan FNR jika anchor baru terlalu dekat dengan fitur cacat.

2. **Strategi `AD2_fixed_budget_K5000` (*Fixed-Budget Coreset Re-compression*):**
   - Gabungkan 5.000 anchor dasar `M0` dengan $K_{\text{add}} \in \{512, 1.024, 2.048\}$ anchor baru dari `AD1`, lalu kompresi ulang himpunan gabungan ($5.512$ / $6.024$ / $7.048$ vektor) kembali ke kapasitas tetap **$K_{\text{total}} = 5.000$** menggunakan *Minimax Greedy Coreset* (JL 128-d, `seed=42`).
   - **Hipotesis Mekanistik:** Menjaga biaya VRAM dan waktu pencarian `cdist` identik dengan baseline $K = 5.000$, sekaligus menjadi uji terkontrol atas risiko **degradasi referensi (*forgetting*)** karena sebagian anchor dasar harus digantikan oleh anchor kondisi target.

3. **Jalur Komplementer Terbatas (`AD3_M1_plus_append`, Opsional Prioritas P1):**
   - Menerapkan `AD1_append_coreset` ($n \in \{5, 10, 20\}$, `seed_subset=42` saja) di atas bank **`M1_global_zscore_align`** dari `EXP004` (`checkpoints/blok1_M1_global_zscore_align.pt`, read-only) khusus pada **3 kondisi saturasi/kontras tinggi** tempat `M1` gagal (`brightness_1.25`, `brightness_1.40`, `contrast_1.30`).
   - Tujuannya menguji apakah kombinasi pra-pemrosesan `M1` + adaptasi bank memori menghasilkan sinergi atau justru memperparah FNR di rezim *highlight clipping*.

### 4.3 Kondisi Iluminasi Target & Matriks Evaluasi Ganda (Wajib)
Dipilih **5 kondisi target kunci** yang mewakili seluruh spektrum rezim kegagalan teraudit dari `EXP003` dan `EXP004`:

| Kondisi Target ($c^*$) | Rezim Kegagalan (`EXP003`–`EXP004`) | FPR `M0` / `M1` | AUROC `M0` / `M1` | Alasan Pemilihan di `EXP005` |
| :--- | :--- | ---: | ---: | :--- |
| `brightness_0.60` | Peredupan non-saturasi (*Outcome A*) | 43.82% / 2.25% | 0.9962 / 0.9976 | Uji apakah adaptasi bank memori dapat menandingi `M1` tanpa pra-pemrosesan citra. |
| `brightness_1.10` | Transisi saturasi *highlight* ringan | 49.44% / 29.21% | 0.8736 / 0.9445 | Uji perbaikan FPR di rezim tempat `M1` masih menyisakan FPR ~29%. |
| `brightness_1.25` | Saturasi *highlight* berat | 100.00% / 97.75% | 0.4932 / 0.6905 | Uji utama kegagalan `M1` sekaligus **uji tekanan risiko kenaikan FNR**. |
| `brightness_1.40` | Saturasi *highlight* ekstrem | 100.00% / 100.00% | 0.4254 / 0.5728 | Uji batas fisika *clipping*: mendeteksi apakah bank menjadi *over-permissive*. |
| `contrast_1.30` | Amplifikasi kontras ekstrem | 100.00% / 93.26% | 0.8680 / 0.9292 | Uji kondisi kontras tinggi dengan AUROC masih tinggi namun FPR jenuh. |

**Aturan Evaluasi Ganda Wajib (Sesuai Catatan Kritis Dospem):**
Setiap model hasil adaptasi `Bank(strategi, c*, n, seed)` **WAJIB dievaluasi secara serentak pada DUA kondisi uji (`test.csv`, $n = 870$)**:
1. **Evaluasi Kondisi Target (`eval = c*`):** Mengukur keberhasilan pemulihan FPR, perubahan AUROC/BA, dan **potensi lonjakan FNR** pada kondisi pencahayaan target.
2. **Evaluasi Retensi Referensi (`eval = reference_1.00`):** Mengukur secara langsung ada atau tidaknya **degradasi referensi (*forgetting*)** pada FPR, FNR, AUROC, dan BA terhadap citra kondisi bersih asli (`M0` referensi: FPR $11.24\%$, FNR $0.77\%$, AUROC $0.9973$).
3. **Uji *Cross-Shift Spillover* Terbatas (Diagnostik):** Khusus `AD1` ($n=20$, `seed=42`) yang diadaptasi ke `brightness_1.25`, juga dievaluasi pada `brightness_0.60` (dan sebaliknya) untuk memeriksa apakah adaptasi satu kondisi menimbulkan efek samping pada kondisi iluminasi berlawanan.

### 4.4 Kebijakan Ambang Batas ($\tau$) yang Terpisah & Transparan
Tidak ada satu pun nilai $\tau$ yang boleh dihitung dari `test.csv`. Setiap konfigurasi adaptasi dilaporkan pada **dua rezim $\tau$ yang terpisah** (dilarang mencampur keduanya dalam satu klaim):
- **Mode T1 — $\tau$ Beku Referensi ($\tau_{\text{frozen}} = 2.3677060485$ untuk basis `M0`, atau $2.4465638757$ untuk basis `M1`):** Mengukur efek murni penambahan/kompresi anchor bank memori tanpa mengubah batas keputusan operasional.
- **Mode T2 — $\tau$ Kalibrasi Ulang Validasi ($\tau_{\text{recal}}$):** Dihitung ulang pada persentil ke-95 (`numpy.percentile(..., method="linear")`, presisi `float64`) atas skor 80 citra validasi normal bersih (`validation.csv`, atau 60 citra `val_calib_holdout` pada Skema B) menggunakan bank yang sudah diadaptasi. Dilengkapi analisis sensitivitas persentil `p90`, `p95`, `p97.5`, `p99` + 2.000 bootstrap validasi.

---

## 5. Metrik Wajib, *Guardrail* Risiko FNR, & Rencana Statistik

### 5.1 Metrik Primer & Sekunder
- **Metrik Primer (dilaporkan pada `target` DAN `reference_1.00`):**
  - `FPR` (laju alarm palsu pada 89 citra normal),
  - **`FNR`** (laju cacat terlewat pada 781 citra defek — **dipantau ketat setara dengan FPR**),
  - `AUROC`,
  - `Balanced Accuracy (BA)`,
  - Selisih berpasangan terhadap `M0_baseline_frozen` dan `M1_global_zscore_align` ($\Delta\text{FPR}$, $\Delta\text{FNR}$, $\Delta\text{AUROC}$, $\Delta\text{BA}$).
- **Metrik Sekunder & Diagnostik Mekanistik:**
  - `AP`, `Accuracy`, `Precision`, `Recall`, `Specificity`, `F1`, matriks `TN/FP/FN/TP`,
  - `mean`, `median`, dan `IQR` skor anomali untuk kelas normal dan defek secara terpisah, serta *separation margin* ($\text{median}_{\text{defek}} - \text{median}_{\text{normal}}$),
  - **Rasio Serapan Anchor Baru (*New-Anchor Hit Rate*):** Persentase citra normal dan persentase citra defek yang skor maksimumnya (atau rata-rata 1-NN patch-nya) tertambat pada **anchor adaptasi baru** dibandingkan anchor lama `M0` (khusus `AD1`). Metrik ini membuktikan secara mekanistik apakah penurunan FPR disertai "penyerapan" fitur cacat oleh anchor saturasi.
- **Metrik Efisiensi & Komputasi:**
  - Ukuran bank memori ($K_{\text{total}}$ anchor dan ukuran berkas `.pt` dalam MiB),
  - Waktu adaptasi bank (*wall-clock* detik untuk ekstraksi fitur + coreset $n = 5, 10, 20$),
  - Latensi inferensi tahap-2 PatchCore (median, mean, std, p95 ms; throughput RoI/s) untuk `N=1` sequential dan `N=10` batched (`20 warmup + 50 measured`, `torch.cuda.synchronize()`, `torch.cuda.Event`, 10 citra uji nyata tetap `seed=42` sama seperti Blok 3 `EXP004`),
  - Puncak VRAM (`max_memory_allocated` dan `max_memory_reserved` MiB) dengan pembersihan wajib `gc.collect()` + `torch.cuda.ipc_collect()` antar konfigurasi (mencegah ulangnya artefak *reference cycle* hook pada Blok 3 run 1 `EXP004`).

### 5.2 Kriteria *Guardrail* Risiko FNR (*Pre-Registered Red-Flag Rule*)
Pada inspeksi kualitas produk cor industri, menurunkan FPR dengan mengorbankan sensitivitas deteksi cacat (menaikkan FNR) tidak dapat diterima secara operasional. Oleh karena itu, protokol mengunci **aturan tanda bahaya sebelum melihat hasil**:
- Setiap sel `(strategi, kondisi_target, n, mode_tau)` yang menghasilkan **`FNR > 5.0%`** pada kondisi target atau `reference_1.00`, **ATAU** kenaikan **`Delta_FNR > +2.0 pp`** yang signifikan secara statistik (McNemar eksak defek $p_{\text{Holm}} < 0.05$) terhadap `M0` pada kondisi yang sama, wajib otomatis diberi label **`FLAG_OVER_PERMISSIVE_FNR`** dalam tabel CSV dan laporan, dan **dilarang** diklaim sebagai mitigasi berhasil meskipun FPR-nya turun drastis.

### 5.3 Rencana Uji Statistik (Konsisten dengan `EXP004`)
1. **Bootstrap Berpasangan Terstratifikasi Kelas:** **2.000 resampel** (`seed=42`, CI 95%), menyampel ulang 89 citra normal dan 781 citra defek dengan pengembalian; indeks resampel yang identik dipakai pada semua vektor skor yang dibandingkan.
2. **Uji Hipotesis Berpasangan:**
   - **McNemar eksak dua sisi** pada pasangan diskordan keputusan biner (terpisah untuk kelas normal/FPR dan kelas defek/FNR),
   - **Wilcoxon signed-rank dua sisi** (`scipy`, default `zero_method='wilcox'`) pada selisih skor kontinu berpasangan (terpisah untuk normal dan defek).
3. **Koreksi Multiplisitas Holm-Bonferroni:** Diterapkan *step-down* per keluarga kontras $\times$ jenis uji $\times$ kelas:
   - Keluarga 1: `adapted_vs_M0_on_target` (semua konfigurasi adaptasi vs `M0` pada kondisi target $c^*$),
   - Keluarga 2: `adapted_vs_M1_on_target` (semua konfigurasi adaptasi vs `M1` dari `EXP004` pada kondisi target $c^*$),
   - Keluarga 3: `adapted_vs_M0_on_reference` (uji *forgetting* pada `reference_1.00`),
   - Keluarga 4: `sample_size_scaling` ($n=10$ vs $n=5$, $n=20$ vs $n=10$, $n=20$ vs $n=5$ pada strategi & kondisi yang sama).
4. **Sensitivitas Tambahan:**
   - Kebijakan $\tau$: `p90`, `p95`, `p97.5`, `p99` + 2.000 bootstrap validasi,
   - *Repeated-capture*: `S0_full` (89N/781D), `S3a_strong_exclusion_image` (74N/781D), `S3b_broad_exclusion_image` (25N/746D — dicatat bersifat indikatif karena $n_{\text{normal}} = 25$),
   - Variabilitas subset ($R = 3$ seed untuk `AD1` Skema A): laporkan mean, min, dan max antar-seed untuk FPR, FNR, AUROC, BA.

---

## 6. Estimasi Sumber Daya & Kelayakan pada RTX 3050 Laptop 6GB

Berdasarkan profil waktu terukur dari `EXP004` (`EXP004_REPORT_ID.md` §11: 1 kondisi uji 870 citra $\approx 34$–$55$ detik; bank build 350 citra $\approx 21$–$49$ detik; puncak VRAM smoke $1.207,1$ / $2.026,0\text{ MiB}$):

| Tahap `EXP005` | Jumlah Evaluasi / Unit Kerja | Estimasi Waktu | Estimasi Puncak VRAM |
| :--- | :--- | ---: | ---: |
| Smoke test + cek anti-leakage + cek hash input | 1 run | ~1–2 menit | ~1.250 MiB |
| Pembangunan bank adaptasi ($n=5,10,20$) | ~80 bank kecil (2–5 detik/bank) | ~5–8 menit | ~900 MiB |
| Blok A1 — `AD1` Skema A ($5\text{ kond} \times 3\ n \times 3\text{ seed} \times 2\text{ eval}$) | 90 evaluasi uji (870 citra) | ~60–80 menit | ~1.300 MiB |
| Blok A2 — `AD2` Skema A (`seed=42`, $5 \times 3 \times 2$) | 30 evaluasi uji | ~20–25 menit | ~1.200 MiB |
| Blok A3 — Sensitivitas Skema B disjoint (`AD1`, `seed=42`, $5 \times 3 \times 2$) | 30 evaluasi uji | ~20–25 menit | ~1.300 MiB |
| Blok A4 — Opsional `AD3` (`M1+AD1`, 3 kond saturasi $\times 3\ n \times 2$) | 18 evaluasi uji | ~12–15 menit | ~1.300 MiB |
| Blok B — Benchmark waktu adaptasi, latensi (`N=1,10`), & VRAM | $K \in \{5000, 5512, 6024, 7048\}$ | ~10–15 menit | ~850 MiB |
| Blok C — Analisis statistik, grafik 300 DPI + SVG, audit imutabilitas, manifest | 1 run penuh | ~3–5 menit | CPU |
| **Total Estimasi Realistis** | — | **~2,2–2,9 jam** *(atau ~1,5 jam jika Skema A memakai $R=1$ + $R=3$ hanya pada $n=10$)* | **< 2.500 MiB (aman di bawah 6.144 MiB)** |

> **Aturan Penskalaan Waktu Terkunci (*Smoke-Test Scope Gate*):** Jika *smoke test* memperkirakan total waktu eksekusi $> 3{,}5$ jam (mis. karena beban GPU bersama), maka pengulangan $R=3$ seed difokuskan pada $n=10$ (titik tengah) sementara $n=5$ dan $n=20$ menggunakan `seed=42`, dan keputusan pengurangan cakupan ini **wajib dicatat di `logs/smoke_test_exp005.json` sebelum menyentuh `test.csv`**.

---

## 7. Daftar Artefak Wajib (Jika Disetujui & Dieksekusi)

Seluruh luaran ditempatkan terisolasi di `experiments/006_exp005_memory_bank_adaptation_v1/`:
1. `protocol/EXP005_PROTOCOL_v1.md` dan `configs/config_exp005.yaml` (terkunci sebelum evaluasi `test.csv`),
2. `manifests/environment_manifest.json`, `manifests/INPUT_HASHES_BEFORE.json`, `manifests/INPUT_IMMUTABILITY_AUDIT.json`, `manifests/ADAPTATION_SUBSETS_MANIFEST.json` (daftar eksplisit `image_id` adaptasi + bukti 0 irisan dengan `test.csv`), dan `manifests/SHA256_MANIFEST.json`,
3. `logs/smoke_test_exp005.json` dan `logs/stage_timings.json`,
4. `checkpoints/*.pt` (bank adaptasi terpilih beserta hash SHA-256 tensor), `scores/val_scores_float64.npz`, `scores/exp005_test_scores.csv` dan `.npz`,
5. `tables/`:
   - `exp005_adaptation_summary.csv` (metrik primer & sekunder lengkap pada `target` & `reference_1.00`, termasuk kolom `flag_over_permissive_fnr` dan `evaluation_label`),
   - `exp005_paired_tests_holm.csv` (McNemar eksak + Wilcoxon + `p_raw` + `p_Holm`),
   - `exp005_anchor_hit_rate_diagnostics.csv` (analisis serapan anchor baru vs lama untuk normal & defek),
   - `exp005_tau_sensitivity.csv` (`p90/p95/p97.5/p99` + 2.000 bootstrap validasi),
   - `exp005_repeated_capture_sensitivity.csv` (`S0/S3a/S3b`),
   - `exp005_subset_seed_variability.csv` (variabilitas antar-seed $R=3$),
   - `exp005_latency_vram_benchmark.csv` dan `exp005_latency_raw_iterations.csv`,
6. `figures/` (PNG 300 DPI + SVG): kurva scaling FPR & FNR terhadap $n \in \{0, 5, 10, 20\}$ pada target vs `reference_1.00`, diagram trade-off FPR–FNR di kondisi saturasi tinggi, perbandingan `AD1` vs `AD2`, dan profil latensi/VRAM,
7. `EXP005_REPORT_ID.md` (laporan lengkap bahasa Indonesia yang menyertakan seluruh angka dengan presisi sumber, CI 95%, anomali teknis, serta batasan klaim).

---

## 8. Larangan Keras & Batasan Klaim

1. **Imutabilitas Historis:** Dilarang mengubah, menimpa, memindahkan, atau menghapus berkas apa pun di `experiments/001_*`–`005_*`, `scripts/exp004/`, `outputs/audit002/`, `data/splits/`, `src/`, `Lab/research_continuation/`, `research_reanalysis/`, `RESEARCH_SCOPE.md`, `RESEARCH_STATUS.md`, `RESEARCH_SCOPE_REGISTRY.json`, maupun riwayat Git.
2. **Dilarang Melatih Ulang CNN:** Bobot `wide_resnet50_2` wajib tetap beku (`eval()`, `requires_grad=False`).
3. **Dilarang Mencampur Klaim Simulasi dengan Kondisi Pabrik Nyata:** Hasil `EXP005` hanya valid sebagai **simulasi adaptasi terkontrol pada transformasi fotometrik digital** dan **evaluasi diagnostik-eksploratori pada *previously exposed test set***. Tidak boleh diklaim sebagai kalibrasi lini produksi nyata, jaminan performa lapangan, maupun validasi konfirmatori *untouched*.
4. **Kejujuran atas Trade-off FNR:** Jika adaptasi menurunkan FPR namun menaikkan FNR melampaui guardrail (terutama di `brightness_1.25`/`1.40`), temuan tersebut wajib dilaporkan secara eksplisit sebagai **bukti batas fundamental adaptasi *memory bank* di rezim saturasi *clipping***, bukan disembunyikan.
5. **Kepatuhan Lisensi & Penyimpanan:** Dilarang menyimpan berkas besar di drive `C:\` dan dilarang mendistribusikan ulang citra turunan `casting_512x512` (CC BY-NC-ND 4.0).
