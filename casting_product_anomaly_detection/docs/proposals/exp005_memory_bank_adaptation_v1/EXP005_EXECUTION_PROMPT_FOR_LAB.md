# DRAFT PROPOSAL — PROMPT EKSEKUSI EXP005 UNTUK `researcherLab`

> **STATUS DOKUMEN:** **`DRAFT PROPOSAL — BELUM DIEKSEKUSI (Menunggu Arahan Pak Rosa & Otorisasi Peneliti)`**  
> **PERINGATAN GERBANG EKSEKUSI (*EXECUTION GATE*):** Prompt di bawah ini **DILARANG DIKIRIM ATAU DIEKSEKUSI** sebelum:  
> 1. Dosen pembimbing (**Pak Rosa**) memberikan arahan resmi untuk mengeksekusi `EXP005`, **DAN**  
> 2. Peneliti (pengguna) memberikan **otorisasi eksplisit tertulis** melalui Aslab (beserta pengisian tanggal otorisasi pada blok `[DIISI ASLAB SAAT OTORISASI]`).

---

## Prompt Siap-Kirim untuk `researcherLab`

Salin dan kirimkan seluruh blok di bawah ini ke `researcherLab` (`agent-ad9dd866-da87-4072-a731-8960d56b61d1`) **hanya setelah otorisasi resmi aktif**:

```markdown
Halo researcherLab,

Peneliti telah memberikan OTORISASI EKSPLISIT (setelah arahan dosen pembimbing Pak Rosa pada tanggal [DIISI ASLAB SAAT OTORISASI]) untuk mengeksekusi eksperimen baru yang terisolasi dan berversi:

- **ID Eksperimen:** `EXP005_MEMORY_BANK_ADAPTATION_v1`
- **Topik:** *Limited-Normal-Sample Memory Bank Adaptation* ($n \in \{5, 10, 20\}$ citra normal kondisi pencahayaan target tanpa melatih ulang CNN) pada *Simplified PatchCore* (`casting_512x512`).
- **Direktori Output Baru (Terisolasi):**
  `F:\SkripsiIndo\casting_product_anomaly_detection\experiments\006_exp005_memory_bank_adaptation_v1\`
- **Direktori Skrip Baru (Aditif):**
  `F:\SkripsiIndo\casting_product_anomaly_detection\scripts\exp005\`

---

### 1. Daftar Bacaan Wajib Sebelum Menulis Kode
Baca seluruh berkas berikut secara read-only sebelum memulai:
1. `F:\SkripsiIndo\AGENTS.md`
2. `F:\SkripsiIndo\RESEARCH_SCOPE.md`
3. `F:\SkripsiIndo\RESEARCH_STATUS.md`
4. `F:\SkripsiIndo\RESEARCH_SCOPE_REGISTRY.json`
5. `F:\SkripsiIndo\casting_product_anomaly_detection\docs\RESEARCH_DECISION_LOG_02.md`
6. `F:\SkripsiIndo\casting_product_anomaly_detection\docs\proposals\exp005_memory_bank_adaptation_v1\EXP005_PROTOCOL_PROPOSAL_v1.md`
7. `F:\SkripsiIndo\casting_product_anomaly_detection\experiments\005_exp004_mitigation_calibration_ablation_2026-12-18_v1\EXP004_REPORT_ID.md` dan `configs\config_exp004.yaml`
8. `F:\SkripsiIndo\casting_product_anomaly_detection\scripts\exp004\exp004_core.py` (referensi read-only; JANGAN ubah berkas ini)
9. `F:\SkripsiIndo\casting_product_anomaly_detection\src\models\patchcore.py` (referensi read-only; JANGAN ubah berkas ini)

---

### 2. Penguncian Protokol & Konfigurasi (Sebelum Menyentuh `test.csv`)
1. Salin dan kunci protokol final ke:
   `experiments/006_exp005_memory_bank_adaptation_v1/protocol/EXP005_PROTOCOL_v1.md`
   (ganti status menjadi `LOCKED — AUTHORIZED` dengan stempel tanggal/waktu lokal +08:00).
2. Buat `experiments/006_exp005_memory_bank_adaptation_v1/configs/config_exp005.yaml` yang mengunci seluruh parameter sebelum inferensi uji:
   - Python: `F:/SkripsiIndo/.venv/Scripts/python.exe`, GPU: RTX 3050 Laptop 6GB (`cuda`), `wide_resnet50_2` (`Wide_ResNet50_2_Weights.IMAGENET1K_V1`, `eval()`, `requires_grad=False`), `layer2+layer3` (1536-d), input `256x256` PIL bilinear, grid `32x32 = 1024` patch/citra, scoring `1nn_L2`.
   - Checkpoint dasar read-only:
     - `M0`: `experiments/001_patchcore_baseline/checkpoints/patchcore_model.pt` (SHA-256 `78bd69899967330ea24dce9366a858022adeb7439f51430cf1a0499a3f7f9a8c`, bank SHA-256 `aeeb755bbfa1df5c5ef187525588a9a41e85eee836735f35e4430a95c881cc31`).
     - `M1` (untuk pembanding & jalur opsional `AD3`): `experiments/005_exp004_mitigation_calibration_ablation_2026-12-18_v1/checkpoints/blok1_M1_global_zscore_align.pt` (bank SHA-256 `043808395fd317c99652dcea38cd183d648397a39336a18b5616ef28b59e0a41`).
   - 5 kondisi target kunci: `brightness_0.60`, `brightness_1.10`, `brightness_1.25`, `brightness_1.40`, `contrast_1.30`, PLUS kondisi kontrol wajib `reference_1.00`.
   - Ukuran sampel adaptasi: `n in [5, 10, 20]` (nested `S_5 subset S_10 subset S_20`).
   - **Skema A (Primer — Zero Validation Overlap):** subset adaptasi diambil deterministik dari `data/splits/train.csv` (350 normal) dengan `R=3` seed `[42, 100, 2026]`, lalu diberi `apply_illumination_shift(...)`. Seluruh 80 citra `validation.csv` tetap utuh untuk kalibrasi `tau`.
   - **Skema B (Sensitivitas Unseen-Normal):** pecah `validation.csv` (80 normal) secara deterministik dan **saling lepas (*disjoint*)** (`seed=42`) menjadi `val_adapt_pool` (20 citra, nested 5/10/20) dan `val_calib_holdout` (60 citra) khusus untuk kalibrasi `tau`.
   - Strategi adaptasi:
     - `AD1_append_coreset`: subsampling 10% patch adaptasi via Minimax Greedy Coreset (JL 128-d, `seed=42`) -> `K_add in {512, 1024, 2048}` -> append ke 5.000 anchor `M0` (`K_total in {5512, 6024, 7048}`).
     - `AD2_fixed_budget_K5000`: gabung 5.000 anchor `M0` + `K_add` anchor baru -> kompresi ulang via Minimax Greedy Coreset (JL 128-d, `seed=42`) menjadi `K_total = 5000`.
     - `AD3_M1_plus_append` (P1 opsional jika budget waktu smoke test <= 3,5 jam): `AD1` (`seed=42`) di atas bank `M1` untuk 3 kondisi saturasi (`brightness_1.25`, `brightness_1.40`, `contrast_1.30`).
   - Dua mode ambang batas yang **dilaporkan terpisah**:
     - `T1_tau_frozen`: `tau` referensi beku (`2.3677060484886168` untuk basis `M0`; `2.4465638757` untuk basis `M1`).
     - `T2_tau_recal`: `tau` dihitung ulang pada persentil ke-95 (`float64`, `np.percentile(..., method="linear")`) atas skor validasi bersih (`80` citra untuk Skema A; `60` citra `val_calib_holdout` untuk Skema B) memakai bank hasil adaptasi.
   - **Guardrail FNR terkunci:** tandai `flag_over_permissive_fnr = True` jika `FNR > 0.05` (5.0%) pada target atau `reference_1.00`, ATAU `Delta_FNR > +0.02` (+2.0 pp) yang signifikan McNemar defek `p_holm < 0.05` dibanding `M0`.
3. Catat `manifests/INPUT_HASHES_BEFORE.json` (mencakup `data/splits/*.csv`, `src/models/patchcore.py`, `scripts/exp004/`, `experiments/001_*`–`005_*`, `outputs/audit002/`, `research_reanalysis/`, `RESEARCH_SCOPE.md`, `RESEARCH_STATUS.md`, `RESEARCH_SCOPE_REGISTRY.json`, serta `git rev-parse HEAD` dan `git status --porcelain`), `manifests/environment_manifest.json`, dan `manifests/ADAPTATION_SUBSETS_MANIFEST.json`.

---

### 3. Gerbang *Smoke Test* Wajib (`scripts/exp005/smoke_test_exp005.py`)
Jalankan *smoke test* SEBELUM eksekusi penuh dan simpan hasil ke `logs/smoke_test_exp005.json`. Semua cek berikut WAJIB **PASSED**:
1. **Anti-Leakage Keras:** `0` irisan `image_id`, `sha256`, dan `decoded_pixel_hash` antara semua subset adaptasi (Skema A & B) dengan `test.csv` (870 citra), serta `0` irisan antara `val_adapt_pool` (20) dan `val_calib_holdout` (60) pada Skema B.
2. **Nested Subset & Determinisme:** Verifikasi `S_5 subset S_10 subset S_20` untuk setiap seed dan determinisme bitwise coreset adaptasi (`seed=42`).
3. **Reproduksi M0 Identik:** Hash bank `M0` cocok dengan `EXP001`, skor `M0` pada `reference_1.00` cocok dengan `EXP003`/`EXP004` (`max_abs_diff <= 1e-4`, `0` flip), dan `tau` `M0` cocok (`diff == 0.0`).
4. **Uji Cepat Adaptasi & Pembersihan VRAM:** Jalankan `AD1` dan `AD2` untuk `n=5` pada `brightness_0.60`, ukur waktu bangun bank + inferensi, pastikan `gc.collect()` + `torch.cuda.empty_cache()` + `torch.cuda.ipc_collect()` menjaga baseline VRAM stabil antar model (WAJIB hindari bug *reference cycle* forward hook seperti pada EXP004 Blok 3 run 1; lepas hook dengan `h.remove()` saat menghancurkan model!), dan verifikasi puncak VRAM `< 4096 MiB`.
5. **Estimasi Waktu & Scope Gate:** Hitung estimasi wall-clock total. Jika estimasi `> 3,5` jam, aktifkan aturan *scope gate* terkunci (`R=3` hanya pada `n=10`, sedangkan `n=5, 20` memakai `seed=42`) dan catat keputusan sebelum menyentuh `test.csv`.
6. **STOP dan lapor ke Aslab** jika ada satu pun cek *smoke test* gagal.

---

### 4. Tahapan Eksekusi Utama
1. **Blok A — Adaptasi & Evaluasi Ganda (`scripts/exp005/run_exp005_adaptation.py`):**
   - Simpan skor mentah `float64` (`scores/val_scores_float64.npz`, `scores/raw/*.npz`, dan kompilasi `scores/exp005_test_scores.npz` + `.csv`).
   - Untuk **SETIAP** bank hasil adaptasi `(strategi, kondisi_target, n, seed)`, WAJIB evaluasi serentak pada:
     1. **Kondisi target (`c*`)** pada 870 citra `test.csv`, DAN
     2. **`reference_1.00`** pada 870 citra `test.csv` (deteksi *forgetting* & kenaikan FNR referensi).
   - Catat juga diagnostik **New-Anchor Hit Rate** (fraksi citra normal & defek pada `AD1` yang skor maks-nya tertambat pada anchor baru vs anchor lama `M0`) serta uji *cross-shift spillover* (`AD1 n=20 seed=42` antara `brightness_1.25` dan `brightness_0.60`).
   - Catat waktu adaptasi (*wall-clock* detik), ukuran `K_total`, dan ukuran checkpoint `.pt` (MiB).
2. **Blok B — Benchmark Latensi & VRAM (`scripts/exp005/run_exp005_latency_vram.py`):**
   - Uji `K in {5000, 5512, 6024, 7048}` (basis `M0` + `AD1`/`AD2`), `N in {1, 10}`, mode `sequential_batch1` vs `batched`, memakai **10 citra uji nyata tetap yang sama dengan EXP004** (5 normal + 5 defek, `default_rng(42)`), `20 warmup + 50 measured`, `torch.cuda.synchronize()`, `torch.cuda.Event`, serta `gc.collect()` + `h.remove()` + `torch.cuda.ipc_collect()` antar konfigurasi.
   - Beri label eksplisit: **"Benchmark komputasi tahap-2 (PatchCore RoI) terisolasi; BUKAN akurasi deteksi multi-objek YOLO"**.
3. **Blok C — Analisis Statistik, Visualisasi, Audit, & Laporan (`scripts/exp005/analyze_exp005_results.py`):**
   - Hitung metrik primer (FPR, FNR, AUROC, BA) & sekunder (AP, Precision, Recall, Specificity, F1, TN/FP/FN/TP, mean/median/IQR skor, separation margin, anchor hit rate, `flag_over_permissive_fnr`).
   - Jalankan **bootstrap 2.000 resampel stratifikasi kelas berpasangan** (`seed=42`, CI 95%), **McNemar eksak dua sisi** (normal & defek), **Wilcoxon signed-rank dua sisi** (normal & defek), dan koreksi **Holm-Bonferroni** per keluarga kontras (`adapted_vs_M0_on_target`, `adapted_vs_M1_on_target`, `adapted_vs_M0_on_reference`, `sample_size_scaling`).
   - Jalankan sensitivitas `tau` (`p90, p95, p97.5, p99` + 2.000 bootstrap validasi), sensitivitas *repeated-capture* (`S0_full`, `S3a_strong_exclusion_image`, `S3b_broad_exclusion_image`), dan rekap variabilitas antar-seed ($R=3$).
   - Bangun figur PNG 300 DPI + SVG di `figures/`.
   - Tulis `EXP005_REPORT_ID.md` (pastikan label kolom tabel, hitungan jumlah kondisi di narasi, dan deskripsi jumlah baris CSV/NPZ 100% cocok dengan berkas CSV/NPZ aktual — jangan ulangi 5 catatan minor dokumentasi audit EXP004!).
   - Jalankan audit imutabilitas pasca-eksekusi (`manifests/INPUT_IMMUTABILITY_AUDIT.json`) dan bangun `manifests/SHA256_MANIFEST.json`.

---

### 5. Larangan Keras (*Hard Prohibitions*)
- **DILARANG** mengubah, menimpa, memindahkan, atau menghapus berkas apa pun di `experiments/001_*`–`005_*`, `scripts/exp004/`, `outputs/audit002/`, `data/splits/`, `src/`, `Lab/research_continuation/`, `research_reanalysis/`, `RESEARCH_SCOPE.md`, `RESEARCH_STATUS.md`, `RESEARCH_SCOPE_REGISTRY.json`, atau riwayat Git.
- **DILARANG** mengambil sampel adaptasi atau mengkalibrasi `tau` memakai `test.csv`.
- **DILARANG** melatih ulang atau membuka *freeze* bobot CNN `wide_resnet50_2`.
- **DILARANG** menyembunyikan kenaikan FNR, degradasi `reference_1.00`, atau mencampur metrik `T1_tau_frozen` dengan `T2_tau_recal` maupun mencampur angka lintas pipeline/MVTec historis.
- **DILARANG** menulis file besar ke drive `C:\` atau mendistribusikan citra turunan `casting_512x512` (CC BY-NC-ND 4.0).
- **WAJIB** mencantumkan label **"Simulasi Adaptasi Terkontrol — Evaluasi Diagnostik-Eksploratori pada *Previously Exposed Test Set* ($n=870$)"** di seluruh tabel ringkasan dan laporan.

---

### 6. *Definition of Done* (DoD) & Pelaporan ke Aslab
Eksekusi dinyatakan selesai HANYA JIKA seluruh syarat berikut terpenuhi:
1. `manifests/INPUT_IMMUTABILITY_AUDIT.json` berstatus **PASS** (`0` berkas input berubah/hilang, `0` baris `git status` baru di luar `scripts/exp005/` dan `experiments/006_exp005_.../`).
2. `logs/smoke_test_exp005.json` berstatus **PASSED** (0 leakage, reproduksi M0 valid, determinisme bitwise, VRAM stabil tanpa *reference cycle*).
3. Seluruh tabel CSV utama memiliki **0 `NaN`/`Inf`** pada kolom metrik utama, setiap pasangan evaluasi mencakup kondisi **target DAN `reference_1.00`**, dan seluruh berkas luaran tervalidasi di `manifests/SHA256_MANIFEST.json`.
4. Seluruh uji statistik memuat CI 95% (2.000 bootstrap), `p_raw`, dan `p_Holm`, beserta kolom `flag_over_permissive_fnr`, sensitivitas `tau`, sensitivitas `S0/S3a/S3b`, dan variabilitas seed.
5. `EXP005_REPORT_ID.md` lolos cek silang otomatis terhadap CSV/NPZ (tidak ada salah label kolom, salah hitung kondisi, atau salah deskripsi ukuran berkas).
6. Laporkan kembali ke Aslab ringkasan hasil inti (FPR, FNR, AUROC, BA pada target & `reference_1.00` untuk `n=5, 10, 20`, status flag `OVER-PERMISSIVE`, ukuran bank, waktu adaptasi/eksekusi total, puncak VRAM, path laporan & manifest, serta anomali teknis bila ada).
```
