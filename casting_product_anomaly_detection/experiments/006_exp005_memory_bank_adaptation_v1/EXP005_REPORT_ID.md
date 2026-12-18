# LAPORAN EKSPERIMEN EXP005: ADAPTASI MEMORY BANK DENGAN SAMPEL NORMAL TERBATAS (*LIMITED-NORMAL-SAMPLE MEMORY BANK ADAPTATION*)

> **Status Dokumen:** Laporan Teknis Final `EXP005_MEMORY_BANK_ADAPTATION_v1`  
> **Label Evaluasi Wajib:** **Simulasi Adaptasi Terkontrol — Evaluasi Diagnostik-Eksploratori pada *Previously Exposed Test Set* ($n = 870$)**  
> **Otorisasi Eksperimen:** Otorisasi eksplisit peneliti (2026-12-18 14:12 +08:00) melalui Aslab; protokol terkunci di [`protocol/EXP005_PROTOCOL_v1.md`](protocol/EXP005_PROTOCOL_v1.md) (`SHA-256: 7d62b2985ef500adcea98715a7e1c9881581e0f3005f26b893bf1d4e4f0b49dc`).  
> **Lingkup & Metode:** Dataset aktif `casting_512x512` (Kaggle Casting Product, CC BY-NC-ND 4.0); metode *Simplified/Modified PatchCore* (`wide_resnet50_2` ImageNet-1K **100% beku**, `layer2+layer3` 1536-d, input $256\times 256$ PIL bilinear tanpa *center crop*, grid $32\times 32 = 1.024$ patch/citra, jarak 1-NN $L_2$ murni).  
> **Keterbatasan Uji:** Seluruh angka pada `test.csv` ($n = 870$: 89 normal, 781 defek) merupakan evaluasi diagnostik-ekploratori pada himpunan uji historis dan simulasi transformasi iluminasi digital, **bukan** konfirmasi lapangan atau himpunan *untouched* baru.

---

## 1. Ringkasan Eksekutif & Jawaban atas Pertanyaan Penelitian

1. **RQ-E5.1 (Efektivitas Adaptasi Sampel Terbatas $n \in \{5, 10, 20\}$ tanpa Pelatihan Ulang CNN):**
   - **Rezim non-saturasi (`brightness_0.60`, `brightness_1.10`):** Penambahan anchor target (`AD1_append_coreset`, Skema A `seed=42`) menurunkan FPR secara signifikan pasca-Holm dibanding baseline beku `M0`: pada `brightness_0.60` dari `43.82%` menjadi `19.10%` ($n=5$), `15.73%` ($n=10$), dan `19.10%` ($n=20$, `T2_tau_recal`; atau `13.48%` pada `T1_tau_frozen`), sedangkan pada `brightness_1.10` dari `49.44%` menjadi `29.21%` ($n=20$, `T1_tau_frozen`; AUROC naik dari `0.8736` menjadi `0.9796`). Namun untuk `brightness_0.60`, `M1` *global z-score alignment* dari `EXP004` tetap jauh lebih unggul (`FPR 2.25%`, `AUROC 0.9976`).
   - **Rezim saturasi & kontras ekstrem (`brightness_1.25`, `brightness_1.40`, `contrast_1.30`) tempat `M1` gagal:**
     - Adaptasi bank murni di atas `M0` (`AD1` / `AD2`, $n=20$) memulihkan daya pisah peringkat (*ranking*) secara dramatis: **AUROC** naik dari `0.4932` (`M0`) $\to$ **`0.9403`** (`AD1`, $n=20$) pada `brightness_1.25`, dari `0.4254` $\to$ **`0.9250`** pada `brightness_1.40`, dan dari `0.8680` $\to$ **`0.9764`** pada `contrast_1.30`. Namun pada ambang batas $\tau_{p95}$ (`T1` maupun `T2`), `AD1`/`AD2` berbasis `M0` tetap menyisakan FPR tinggi (`66.29%–83.15%` pada `T2` dan `57.30%–98.88%` pada `T1` di $n=20$).
     - **Kombinasi `AD3_M1_plus_append` (`M1` + `AD1`, $n=20$)** memberikan perbaikan terbesar di rezim kegagalan `M1`: pada `contrast_1.30`, FPR anjlok dari `100.00%` (`M0`) dan `93.26%` (`M1`) menjadi **`22.47%` (`T2_tau_recal`, BA `88.38%`, FNR `0.77%`, AUROC `0.9895`)** atau **`13.48%` (`T1_tau_frozen`, BA `92.49%`, FNR `1.54%`)**. Pada `brightness_1.25` dan `brightness_1.40` ($n=20$), FPR turun ke `49.44%` / `52.81%` (`T2`) dan `43.82%` / `48.31%` (`T1`), yang masih terlalu tinggi untuk kelayakan operasi tanpa mitigasi saturasi atau kalibrasi lebih lanjut.
2. **RQ-E5.2 (Retensi `reference_1.00`, *Spillover*, dan Guardrail *Over-Permissive FNR*):**
   - **Guardrail FNR:** **`0 / 340` baris evaluasi adaptasi** (`0 / 352` total baris ringkasan) memicu bendera `flag_over_permissive_fnr = True`. Nilai FNR maksimum di seluruh kondisi target maupun `reference_1.00` hanya `1.66%` (`AD3_A_contrast_1.30_n10_s42` pada `reference_1.00` `T2`, `1.54%` pada target $n=20$ `T1`), jauh di bawah ambang guardrail `5.0%`.
   - **Retensi `reference_1.00`:** `AD1` dan `AD2` menjaga `AUROC` pada `reference_1.00` tetap `0.9954–0.9981` (vs `M0` `0.9973`), dengan FPR `reference_1.00` di kisaran `6.74%–14.61%` (`AD1 T2`) dan `2.25%–15.73%` (`AD2 T2`), serta `2.25%–6.74%` (`AD3 T2`).
   - **Kekhususan Pergeseran (*Shift Specificity*):** Uji *cross-shift spillover* (`AD1 n=20`) menunjukkan adaptasi ke `brightness_0.60` tidak membantu `brightness_1.25` (`FPR 100.00%`, `AUROC 0.4953`), dan adaptasi ke `brightness_1.25` tidak membantu `brightness_0.60` (`FPR 52.81%` vs `M0` `43.82%` pada `T2_tau_recal`).
3. **RQ-E5.3 (Efisiensi Biaya Memori, Adaptasi, & Latensi Blok B):**
   - Pembangunan satu bank adaptasi hanya memakan **`0.25–1.80 detik`** (`AD1`), **`1.44–3.03 detik`** (`AD2`), dan **`0.37–1.91 detik`** (`AD3`), dengan ukuran checkpoint `.pt` `29.30–41.31 MiB`.
   - Pada benchmark tahap-2 terisolasi (RTX 3050 6GB Laptop, $N=10$ RoI batched), pertumbuhan kapasitas bank $K=5.000 \to 7.048$ (`AD1 n=20`) menaikkan latensi median hanya `+38.96 ms` (`367.12 ms -> 406.08 ms`, atau `+10.6%`), sementara puncak VRAM tetap `638.09 MiB` allocated / `828.0 MiB` reserved (`<< 4096 MiB`) dengan `0.0 MiB` drift antar konfigurasi.

---

## 2. Tata Kelola, Keabsahan *Smoke Test*, & Integritas Input

- **Cakupan Eksekusi & *Scope Gate*:** `smoke_test_exp005.py` lulus **16/16 cek (`PASSED`)** pada `2026-12-18T06:21:50Z` (106.25 s) dengan estimasi total 0.604 jam (`< 3.5` jam), sehingga skenario **cakupan penuh (`full_all_r3_and_ad3`)** diaktifkan (84 bank adaptasi: 45 bank `AD1` Skema A [$5 \times 3 \times 3$ seed], 15 bank `AD2` Skema A, 15 bank `AD1` Skema B, dan 9 bank `AD3` Skema A).
- **Verifikasi Anti-Leakage Keras:** `0` irisan `image_id`, `0` irisan `sha256`, dan `0` irisan `decoded_pixel_hash` antara seluruh subset adaptasi (Skema A maupun Skema B) dengan `test.csv` ($n=870$), serta `0` irisan antara `val_adapt_pool` ($n=20$) dan `val_calib_holdout` ($n=60$) pada Skema B. Subset nested $S_5 \subset S_{10} \subset S_{20}$ terverifikasi tepat pada seluruh seed.
- **Reproduksi Baseline & Determinisme:** Bank `M0` cocok hash SHA-256 `aeeb755b...` (`EXP001`), skor `M0` pada `reference_1.00` cocok dengan `EXP004` (`max_abs_diff = 0.0`, `0` flip) dan `EXP003` (`4.99e-7`, `0` flip), `tau` `M0` (`2.3677060484886168`) dan `M1` (`2.4465638756752015`) cocok eksak (`diff = 0.0`), dan pelepasan *forward hook* (`h.remove()`) menghasilkan `0.0 MiB` VRAM drift selama 3 siklus model (`8.125 MiB` konstan).
- **Audit Imutabilitas Input (`manifests/INPUT_IMMUTABILITY_AUDIT.json`):** Status **`PASS`** — `984 / 984` berkas historis/terlindungi memiliki `n_changed_after = 0`, `missing_files = []`, `exp001_checkpoint_unchanged = True`, `splits_unchanged = True`, `git_head_unchanged = True` (`71896c148cdd2eeb89362f88c1eeb0fc31d6d315`), dan `git_status_new_lines_outside_exp005 = []`.

---

## 3. Ringkasan Hasil Utama Blok A (`exp005_adaptation_summary.csv`)

> **Label wajib:** *Simulasi Adaptasi Terkontrol — Evaluasi Diagnostik-Eksploratori pada Previously Exposed Test Set (n=870)*. Kebijakan ambang batas **`T1_tau_frozen`** dan **`T2_tau_recal`** dilaporkan terpisah di bawah ini.

### 3.1 Baseline Referensi (`M0` & `M1`, `T1_tau_frozen`)

| `bank_id` | Kondisi Uji | $\tau$ | FPR (95% CI) | FNR (95% CI) | AUROC (95% CI) | BA (95% CI) |
| :--- | :--- | ---: | ---: | ---: | ---: | ---: |
| `M0_baseline_frozen` | `reference_1.00` | 2.367706 | 0.1124 `[0.0562, 0.1801]` | 0.0077 `[0.0026, 0.0141]` | 0.9973 `[0.9949, 0.9991]` | 0.9400 `[0.9039, 0.9706]` |
| `M0_baseline_frozen` | `brightness_0.60` | 2.367706 | 0.4382 `[0.3371, 0.5393]` | 0.0026 `[0.0000, 0.0064]` | 0.9962 `[0.9931, 0.9987]` | 0.7796 `[0.7284, 0.8308]` |
| `M0_baseline_frozen` | `brightness_1.10` | 2.367706 | 0.4944 `[0.3933, 0.5955]` | 0.0064 `[0.0013, 0.0128]` | 0.8736 `[0.8145, 0.9214]` | 0.7496 `[0.6978, 0.8002]` |
| `M0_baseline_frozen` | `brightness_1.25` | 2.367706 | 1.0000 `[1.0000, 1.0000]` | 0.0000 `[0.0000, 0.0000]` | 0.4932 `[0.4285, 0.5570]` | 0.5000 `[0.5000, 0.5000]` |
| `M0_baseline_frozen` | `brightness_1.40` | 2.367706 | 1.0000 `[1.0000, 1.0000]` | 0.0000 `[0.0000, 0.0000]` | 0.4254 `[0.3544, 0.4933]` | 0.5000 `[0.5000, 0.5000]` |
| `M0_baseline_frozen` | `contrast_1.30` | 2.367706 | 1.0000 `[1.0000, 1.0000]` | 0.0000 `[0.0000, 0.0000]` | 0.8680 `[0.8161, 0.9106]` | 0.5000 `[0.5000, 0.5000]` |
| `M1_global_zscore_align` | `reference_1.00` | 2.446564 | 0.0225 `[0.0000, 0.0562]` | 0.0115 `[0.0051, 0.0192]` | 0.9976 `[0.9953, 0.9993]` | 0.9830 `[0.9655, 0.9955]` |
| `M1_global_zscore_align` | `brightness_0.60` | 2.446564 | 0.0225 `[0.0000, 0.0562]` | 0.0115 `[0.0051, 0.0192]` | 0.9976 `[0.9953, 0.9993]` | 0.9830 `[0.9655, 0.9955]` |
| `M1_global_zscore_align` | `brightness_1.10` | 2.446564 | 0.2921 `[0.2022, 0.3820]` | 0.0102 `[0.0038, 0.0179]` | 0.9445 `[0.9087, 0.9740]` | 0.8488 `[0.8013, 0.8938]` |
| `M1_global_zscore_align` | `brightness_1.25` | 2.446564 | 0.9775 `[0.9438, 1.0000]` | 0.0000 `[0.0000, 0.0000]` | 0.6905 `[0.6335, 0.7449]` | 0.5112 `[0.5000, 0.5281]` |
| `M1_global_zscore_align` | `brightness_1.40` | 2.446564 | 1.0000 `[1.0000, 1.0000]` | 0.0000 `[0.0000, 0.0000]` | 0.5728 `[0.5098, 0.6323]` | 0.5000 `[0.5000, 0.5000]` |
| `M1_global_zscore_align` | `contrast_1.30` | 2.446564 | 0.9326 `[0.8764, 0.9775]` | 0.0000 `[0.0000, 0.0000]` | 0.9292 `[0.8942, 0.9580]` | 0.5337 `[0.5112, 0.5618]` |

### 3.2 Performa pada Kondisi Target (`eval_role = target`, Skema A `seed = 42`, Rezim `T2_tau_recal`)

| Strategi | Kondisi Target | $n$ | $K_{\text{total}}$ | $\tau_{\text{recal}}$ | FPR Target | FNR Target | AUROC | BA Target | $\Delta\text{FPR}$ vs `M0` | $\Delta\text{AUROC}$ vs `M0` | Flag FNR |
| :--- | :--- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | :---: |
| `AD1_append_coreset` | `brightness_0.60` | 5 | 5512 | 2.367706 | 0.1910 | 0.0051 | 0.9943 | 0.9019 | -0.2472 | -0.0019 | `False` |
| `AD1_append_coreset` | `brightness_0.60` | 10 | 6024 | 2.364908 | 0.1573 | 0.0051 | 0.9959 | 0.9188 | -0.2809 | -0.0003 | `False` |
| `AD1_append_coreset` | `brightness_0.60` | 20 | 7048 | 2.329951 | 0.1910 | 0.0090 | 0.9922 | 0.9000 | -0.2472 | -0.0041 | `False` |
| `AD1_append_coreset` | `brightness_1.10` | 5 | 5512 | 2.367706 | 0.4270 | 0.0064 | 0.9670 | 0.7833 | -0.0674 | +0.0934 | `False` |
| `AD1_append_coreset` | `brightness_1.10` | 10 | 6024 | 2.331605 | 0.4607 | 0.0051 | 0.9707 | 0.7671 | -0.0337 | +0.0971 | `False` |
| `AD1_append_coreset` | `brightness_1.10` | 20 | 7048 | 2.316015 | 0.3933 | 0.0051 | 0.9796 | 0.8008 | -0.1011 | +0.1060 | `False` |
| `AD1_append_coreset` | `brightness_1.25` | 5 | 5512 | 2.367706 | 0.9888 | 0.0000 | 0.8716 | 0.5056 | -0.0112 | +0.3784 | `False` |
| `AD1_append_coreset` | `brightness_1.25` | 10 | 6024 | 2.367706 | 0.9551 | 0.0000 | 0.8991 | 0.5225 | -0.0449 | +0.4059 | `False` |
| `AD1_append_coreset` | `brightness_1.25` | 20 | 7048 | 2.349580 | 0.8090 | 0.0000 | 0.9403 | 0.5955 | -0.1910 | +0.4471 | `False` |
| `AD1_append_coreset` | `brightness_1.40` | 5 | 5512 | 2.367706 | 1.0000 | 0.0000 | 0.8316 | 0.5000 | 0.0000 | +0.4063 | `False` |
| `AD1_append_coreset` | `brightness_1.40` | 10 | 6024 | 2.367706 | 0.9326 | 0.0000 | 0.9028 | 0.5337 | -0.0674 | +0.4774 | `False` |
| `AD1_append_coreset` | `brightness_1.40` | 20 | 7048 | 2.334618 | 0.8090 | 0.0000 | 0.9250 | 0.5955 | -0.1910 | +0.4996 | `False` |
| `AD1_append_coreset` | `contrast_1.30` | 5 | 5512 | 2.367706 | 0.9663 | 0.0013 | 0.9489 | 0.5162 | -0.0337 | +0.0809 | `False` |
| `AD1_append_coreset` | `contrast_1.30` | 10 | 6024 | 2.349580 | 0.8764 | 0.0000 | 0.9732 | 0.5618 | -0.1236 | +0.1052 | `False` |
| `AD1_append_coreset` | `contrast_1.30` | 20 | 7048 | 2.334618 | 0.6629 | 0.0026 | 0.9764 | 0.6673 | -0.3371 | +0.1085 | `False` |
| `AD2_fixed_budget_K5000` | `brightness_0.60` | 5 | 5000 | 2.372654 | 0.3258 | 0.0026 | 0.9968 | 0.8358 | -0.1124 | +0.0006 | `False` |
| `AD2_fixed_budget_K5000` | `brightness_0.60` | 10 | 5000 | 2.388569 | 0.2584 | 0.0038 | 0.9967 | 0.8689 | -0.1798 | +0.0005 | `False` |
| `AD2_fixed_budget_K5000` | `brightness_0.60` | 20 | 5000 | 2.371412 | 0.2921 | 0.0038 | 0.9954 | 0.8520 | -0.1461 | -0.0008 | `False` |
| `AD2_fixed_budget_K5000` | `brightness_1.10` | 5 | 5000 | 2.410882 | 0.3708 | 0.0064 | 0.9683 | 0.8114 | -0.1236 | +0.0947 | `False` |
| `AD2_fixed_budget_K5000` | `brightness_1.10` | 10 | 5000 | 2.375787 | 0.4045 | 0.0051 | 0.9700 | 0.7952 | -0.0899 | +0.0964 | `False` |
| `AD2_fixed_budget_K5000` | `brightness_1.10` | 20 | 5000 | 2.414298 | 0.2584 | 0.0102 | 0.9812 | 0.8657 | -0.2360 | +0.1076 | `False` |
| `AD2_fixed_budget_K5000` | `brightness_1.25` | 5 | 5000 | 2.375574 | 0.9775 | 0.0000 | 0.8667 | 0.5112 | -0.0225 | +0.3735 | `False` |
| `AD2_fixed_budget_K5000` | `brightness_1.25` | 10 | 5000 | 2.412615 | 0.9888 | 0.0000 | 0.8974 | 0.5056 | -0.0112 | +0.4041 | `False` |
| `AD2_fixed_budget_K5000` | `brightness_1.25` | 20 | 5000 | 2.454232 | 0.8315 | 0.0000 | 0.9416 | 0.5843 | -0.1685 | +0.4484 | `False` |
| `AD2_fixed_budget_K5000` | `brightness_1.40` | 5 | 5000 | 2.414771 | 1.0000 | 0.0000 | 0.8284 | 0.5000 | 0.0000 | +0.4031 | `False` |
| `AD2_fixed_budget_K5000` | `brightness_1.40` | 10 | 5000 | 2.409812 | 0.9551 | 0.0000 | 0.8984 | 0.5225 | -0.0449 | +0.4731 | `False` |
| `AD2_fixed_budget_K5000` | `brightness_1.40` | 20 | 5000 | 2.459168 | 0.8315 | 0.0000 | 0.9233 | 0.5843 | -0.1685 | +0.4979 | `False` |
| `AD2_fixed_budget_K5000` | `contrast_1.30` | 5 | 5000 | 2.410818 | 0.9438 | 0.0026 | 0.9173 | 0.5268 | -0.0562 | +0.0493 | `False` |
| `AD2_fixed_budget_K5000` | `contrast_1.30` | 10 | 5000 | 2.443860 | 0.8315 | 0.0026 | 0.9742 | 0.5830 | -0.1685 | +0.1062 | `False` |
| `AD2_fixed_budget_K5000` | `contrast_1.30` | 20 | 5000 | 2.442913 | 0.5843 | 0.0051 | 0.9786 | 0.7053 | -0.4157 | +0.1106 | `False` |
| `AD3_M1_plus_append` | `brightness_1.25` | 5 | 5512 | 2.446564 | 0.7303 | 0.0013 | 0.9100 | 0.6342 | -0.2697 | +0.4168 | `False` |
| `AD3_M1_plus_append` | `brightness_1.25` | 10 | 6024 | 2.417993 | 0.6517 | 0.0026 | 0.9189 | 0.6729 | -0.3483 | +0.4257 | `False` |
| `AD3_M1_plus_append` | `brightness_1.25` | 20 | 7048 | 2.408507 | 0.4944 | 0.0102 | 0.9542 | 0.7477 | -0.5056 | +0.4610 | `False` |
| `AD3_M1_plus_append` | `brightness_1.40` | 5 | 5512 | 2.446564 | 0.8876 | 0.0000 | 0.7925 | 0.5562 | -0.1124 | +0.3672 | `False` |
| `AD3_M1_plus_append` | `brightness_1.40` | 10 | 6024 | 2.446564 | 0.8090 | 0.0000 | 0.8561 | 0.5955 | -0.1910 | +0.4308 | `False` |
| `AD3_M1_plus_append` | `brightness_1.40` | 20 | 7048 | 2.417993 | 0.5281 | 0.0026 | 0.8901 | 0.7347 | -0.4719 | +0.4647 | `False` |
| `AD3_M1_plus_append` | `contrast_1.30` | 5 | 5512 | 2.392873 | 0.5281 | 0.0051 | 0.9723 | 0.7334 | -0.4719 | +0.1043 | `False` |
| `AD3_M1_plus_append` | `contrast_1.30` | 10 | 6024 | 2.440452 | 0.3146 | 0.0077 | 0.9866 | 0.8389 | -0.6854 | +0.1186 | `False` |
| `AD3_M1_plus_append` | `contrast_1.30` | 20 | 7048 | 2.386270 | 0.2247 | 0.0077 | 0.9895 | 0.8838 | -0.7753 | +0.1215 | `False` |

### 3.3 Perbandingan Rezim `T1_tau_frozen` vs `T2_tau_recal` (Ringkasan Rata-Rata Lintas Target, `seed = 42`)

| Skema | Strategi | Peran Eval | $n$ | FPR (`T1`) | FPR (`T2`) | FNR (`T1`) | FNR (`T2`) | AUROC | BA (`T1`) | BA (`T2`) |
| :--- | :--- | :--- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Skema A | `AD1_append_coreset` | `target` (5 kond.) | 5 | 0.7146 | 0.7146 | 0.0026 | 0.0026 | 0.9227 | 0.6414 | 0.6414 |
| Skema A | `AD1_append_coreset` | `target` (5 kond.) | 10 | 0.6539 | 0.6764 | 0.0028 | 0.0020 | 0.9483 | 0.6716 | 0.6608 |
| Skema A | `AD1_append_coreset` | `target` (5 kond.) | 20 | 0.5169 | 0.5730 | 0.0051 | 0.0033 | 0.9627 | 0.7390 | 0.7118 |
| Skema A | `AD1_append_coreset` | `reference` (5 kond.) | 20 | 0.0787 | 0.1348 | 0.0085 | 0.0064 | 0.9974 | 0.9564 | 0.9294 |
| Skema A | `AD2_fixed_budget_K5000` | `target` (5 kond.) | 5 | 0.7528 | 0.7236 | 0.0018 | 0.0023 | 0.9155 | 0.6227 | 0.6370 |
| Skema A | `AD2_fixed_budget_K5000` | `target` (5 kond.) | 10 | 0.7528 | 0.6876 | 0.0015 | 0.0023 | 0.9473 | 0.6228 | 0.6550 |
| Skema A | `AD2_fixed_budget_K5000` | `target` (5 kond.) | 20 | 0.7079 | 0.5596 | 0.0026 | 0.0038 | 0.9640 | 0.6448 | 0.7183 |
| Skema A | `AD2_fixed_budget_K5000` | `reference` (5 kond.) | 20 | 0.2067 | 0.0607 | 0.0049 | 0.0120 | 0.9970 | 0.8942 | 0.9636 |
| Skema A | `AD3_M1_plus_append` | `target` (3 kond.) | 5 | 0.6629 | 0.7154 | 0.0026 | 0.0021 | 0.8916 | 0.6673 | 0.6413 |
| Skema A | `AD3_M1_plus_append` | `target` (3 kond.) | 10 | 0.5693 | 0.5918 | 0.0043 | 0.0034 | 0.9206 | 0.7132 | 0.7024 |
| Skema A | `AD3_M1_plus_append` | `target` (3 kond.) | 20 | 0.3521 | 0.4157 | 0.0107 | 0.0068 | 0.9446 | 0.8186 | 0.7887 |
| Skema A | `AD3_M1_plus_append` | `reference` (3 kond.) | 20 | 0.0075 | 0.0337 | 0.0192 | 0.0111 | 0.9974 | 0.9867 | 0.9776 |
| Skema B | `AD1_append_coreset` | `target` (5 kond.) | 20 | 0.5258 | 0.5978 | 0.0054 | 0.0028 | 0.9585 | 0.7344 | 0.6997 |
| Skema B | `AD1_append_coreset` | `reference` (5 kond.) | 20 | 0.0966 | 0.1438 | 0.0092 | 0.0069 | 0.9971 | 0.9471 | 0.9246 |

- **Penjelasan Mekanistik Perbedaan `T1` vs `T2`:**
  - Pada `AD1` & `AD3` (*append*): menambah 2.048 anchor baru membuat sebagian kecil citra validasi bersih lebih dekat ke bank gabungan sehingga $\tau_{\text{recal}}$ turun tipis (mis. `AD1 b0.60 n=20` $\tau: 2.3677 \to 2.3300$), memperketat batas keputusan dan menaikkan FPR beberapa poin dibanding `T1_tau_frozen`.
  - Sebaliknya pada `AD2` (*fixed budget* $K=5.000$): kompresi ulang membuang `384–933` anchor lama `M0` untuk memberi ruang anchor baru (`n_base_retained = 4067..4616` pada $n=20$), sehingga jarak citra validasi bersih ke bank terkompresi naik tipis ($\tau_{\text{recal}}$ naik ke `2.3714–2.4592`). Akibatnya, `T1_tau_frozen` pada `AD2` menaikkan FPR `reference_1.00` hingga `20.67%` ($n=20$), sedangkan `T2_tau_recal` mengkalibrasi ulang $\tau$ menjadi `2.3714–2.4592` dan menurunkan FPR `reference_1.00` ke `6.07%` (rata-rata $n=20$).

---

## 4. Uji Statistik Berpasangan & Koreksi Holm-Bonferroni (`exp005_paired_tests_holm.csv`)

Total `3.048` baris uji (`84` hipotesis per keluarga utama $\times$ `2` arah/kelas pada `adapted_vs_M0_on_target`, `adapted_vs_M1_on_target`, `adapted_vs_M0_on_reference`, `adapted_vs_M1_on_reference`, dan `sample_size_scaling`, ditambah `2` baris per arah/kelas pada `spillover_vs_M0` dan `spillover_vs_M1`):

- **Penurunan Error Normal vs `M0` pada Kondisi Target (McNemar eksak dua sisi, Holm $\alpha = 0.05$):**
  - Pada `T1_tau_frozen`: **`43 / 84`** kontras signifikan (`min p_holm = 1.11e-21`).
  - Pada `T2_tau_recal`: **`37 / 84`** kontras signifikan (`min p_holm = 2.85e-19`), termasuk seluruh strategi $n=20$ pada `brightness_0.60`, `brightness_1.25`, `brightness_1.40`, `contrast_1.30`, serta `AD3` pada $n \in \{5, 10, 20\}$ (kecuali `AD3 b1.40 n=5`).
  - Pada skor mentah normal (*Wilcoxon signed-rank*): **`84 / 84`** kontras target turun signifikan dibanding `M0` (`p_holm <= 1.89e-4`).
- **Perbandingan terhadap `M1` pada Kondisi Target:**
  - `38 / 84` kontras McNemar normal signifikan pada `T2_tau_recal` (`29 / 84` pada `T1`), dengan `AD3 contrast_1.30 n=20` (`69` diskordan menguntungkan `AD3` vs `0` merugikan, `p_holm = 2.85e-19`), `AD3 b1.25 n=20` (`p_holm = 4.66e-12`), dan `AD3 b1.40 n=20` (`p_holm = 3.68e-11`).
- **Perubahan Error Defek (McNemar Defek, Seluruh Keluarga):**
  - Pada `T2_tau_recal`: **`0 / 84`** signifikan di keluarga `adapted_vs_M0_on_target` (`min p_holm = 0.656`), **`0 / 84`** di `adapted_vs_M0_on_reference` (`min p_holm = 1.0`), dan **`0 / 84`** di `adapted_vs_M1_on_target` (`min p_holm = 0.656`).
  - Pada `T1_tau_frozen`: hanya `1` konfigurasi (`AD3_A_contrast_1.30_n20_s42`) yang signifikan McNemar defek vs `M0` (`+1.54 pp` pada target, `12 vs 0`, `p_holm = 0.041`; dan `+1.66 pp` pada `reference_1.00`, `13 vs 0`, `p_holm = 0.0205`), tetap di bawah ambang guardrail (`FNR = 1.54%` dan `2.43%` vs batas `5.0%` dan `Delta_FNR <= +2.0 pp`).
- **Retensi `reference_1.00` vs `M0` (`T2_tau_recal`):** `0 / 84` kontras McNemar normal maupun defek yang berbeda signifikan dari `M0` (`min p_holm = 1.0`), menegaskan tidak ada *forgetting* keputusan yang signifikan secara statistik ketika $\tau$ dikalibrasi ulang.

---

## 5. Diagnostik Mekanistik, *Spillover*, & Uji Sensitivitas

### 5.1 *New-Anchor Hit Rate* (`exp005_anchor_hit_rate_diagnostics.csv`)
- Pada kondisi target ($n=20$, `AD1` Skema A `seed=42`), citra **normal** jauh lebih sering tertambat (*max-patch NN*) ke anchor adaptasi baru dibandingkan citra **defek** di rezim terang/kontras tinggi:
  - `brightness_1.10`: `42.70%` normal vs `18.95%` defek
  - `brightness_1.25`: `67.42%` normal vs `34.44%` defek
  - `brightness_1.40`: `60.67%` normal vs `48.14%` defek
  - `contrast_1.30`: `53.93%` normal vs `23.30%` defek
  - `brightness_0.60`: `43.82%` normal vs `57.87%` defek (karena penekanan jarak pada latar gelap; tetap menjaga `AUROC 0.9922`).
- Pada `AD2` ($K=5.000$), jumlah anchor baru yang bertahan setelah kompresi ulang meningkat dengan tingkat ekstremitas shift ($n=20$): `384` (`b0.60`), `546` (`b1.10`), `759` (`b1.25`), `933` (`b1.40`), dan `911` (`c1.30`), berbanding `2.048` di `AD1`.

### 5.2 Sensitivitas *Unseen-Normal* (Skema B) & Variabilitas Seed ($R = 3$)
- **Skema B (`val_adapt_pool` 20 *unseen* vs `val_calib_holdout` 60):** Pola hasil sangat konsisten dengan Skema A — misalnya `AD1_B` ($n=20$, `T2_tau_recal`) mencapai `AUROC 0.9932` (`b0.60`), `0.9883` (`b1.10`), `0.9259` (`b1.25`), `0.8958` (`b1.40`), `0.9894` (`c1.30`), membuktikan perbaikan **bukan** artefak pemakaian ulang citra `train.csv` bersih.
- **Variabilitas Antar-Seed ($R = 3$: `42, 100, 2026`, `AD1` Skema A `T2_tau_recal`):** Simpangan baku antar-seed FPR mengecil saat $n$ bertambah atau tetap moderat: pada `b0.60` `std = 8.10 pp` ($n=5$) $\to$ `6.87 pp` ($n=10$) $\to$ `4.05 pp` ($n=20$; FPR `13.48%–21.35%`); pada `c1.30` $n=20$ `std = 4.49 pp` (`61.80%–70.79%`); `FNR max` di seluruh 45 bank Skema A `AD1` adalah `0.896%` (`T2`).

### 5.3 Sensitivitas $\tau$ (`exp005_tau_sensitivity.csv`) & *Repeated-Capture* (`exp005_repeated_capture_sensitivity.csv`)
- **Sensitivitas $\tau$ (`p90, p95, p97.5, p99` pada `AD1`/`AD3` $n=20$):** Menaikkan kuantil validasi ke `p99` menurunkan FPR tetapi mulai menekan sensitivitas pada non-saturasi (`AD1 b0.60 p99`: FPR `1.12%`, tetapi FNR melonjak menjadi `7.55%` > guardrail 5%). Sebaliknya pada `AD3 contrast_1.30 n=20`, `p99` ($\tau = 2.4376$) menekan FPR hingga `14.61%` dengan FNR `1.41%` (`BA 91.99%`).
- **Sensitivitas *Repeated-Capture* (`S0_full` vs `S3a` [eksklusi 15 uji] vs `S3b` [eksklusi 99 uji]):** Arah temuan tetap konsisten di ketiga skenario. Pada `AD3_A_contrast_1.30_n20_s42` (`T2`), FPR `22.47%` (`S0`) $\to$ `25.68%` (`S3a`) $\to$ `36.00%` (`S3b`, $n_{\text{normal}} = 25$), sementara FNR stabil (`0.77%`, `0.77%`, `0.67%`) dan AUROC tetap tinggi (`0.9895`, `0.9884`, `0.9760`).

---

## 6. Blok B: Benchmark Latensi & VRAM (`exp005_latency_vram_benchmark.csv`)

> **Label wajib:** **Benchmark komputasi tahap-2 (PatchCore RoI) terisolasi; BUKAN akurasi deteksi multi-objek YOLO.**  
> Perangkat keras: NVIDIA GeForce RTX 3050 6GB Laptop GPU, `20 warmup + 50 measured iterations`, 10 citra uji tetap EXP004 (`default_rng(42)`).

| `config_id` | $K$ | $N_{\text{RoI}}$ | Mode | Median (ms) | p95 (ms) | `cdist` (ms) | Throughput (RoI/s) | Base Alloc (MiB) | Peak Alloc / Res (MiB) |
| :--- | ---: | ---: | :--- | ---: | ---: | ---: | ---: | ---: | ---: |
| `M0_K5000` | 5000 | 1 | `sequential_batch1` | 47.37 | 53.98 | 6.74 | 21.11 | 295.06 | 375.93 / 420.0 |
| `M0_K5000` | 5000 | 10 | `batched` | 367.12 | 394.19 | 76.32 | 27.24 | 306.18 | 580.20 / 684.0 |
| `AD1_n5_K5512` | 5512 | 1 | `batched` | 52.29 | 69.47 | 8.01 | 19.12 | 308.48 | 381.11 / 422.0 |
| `AD1_n5_K5512` | 5512 | 10 | `batched` | 379.22 | 418.67 | 84.77 | 26.37 | 308.48 | 594.44 / 708.0 |
| `AD1_n10_K6024` | 6024 | 1 | `batched` | 50.81 | 58.38 | 9.40 | 19.68 | 312.18 | 390.47 / 426.0 |
| `AD1_n10_K6024` | 6024 | 10 | `batched` | 387.10 | 415.31 | 92.08 | 25.83 | 312.18 | 609.15 / 758.0 |
| `AD1_n20_K7048` | 7048 | 1 | `batched` | 55.03 | 67.76 | 10.53 | 18.17 | 318.18 | 406.47 / 438.0 |
| `AD1_n20_K7048` | 7048 | 10 | `batched` | 406.08 | 456.79 | 109.05 | 24.63 | 318.18 | 638.09 / 828.0 |
| `AD2_n20_K5000` | 5000 | 1 | `batched` | 49.51 | 64.92 | 7.41 | 20.20 | 306.18 | 374.27 / 424.0 |
| `AD2_n20_K5000` | 5000 | 10 | `batched` | 375.42 | 397.87 | 78.34 | 26.64 | 306.18 | 581.14 / 704.0 |
| `AD3_n20_K7048` | 7048 | 1 | `batched` | 68.45 | 85.99 | 9.42 | 14.61 | 318.18 | 406.47 / 438.0 |
| `AD3_n20_K7048` | 7048 | 10 | `batched` | 523.99 | 570.72 | 106.12 | 19.08 | 318.18 | 638.09 / 828.0 |

*Catatan teknis:* Mode `sequential_batch1` untuk $N=10$ (seluruh 6 konfigurasi) mencatat median `508.05–694.05 ms` (`AD3` paling lambat karena prapemrosesan `M1` z-score per-citra menaikkan `preprocess_median_ms` dari `~173 ms` menjadi `~296–311 ms`). Pembersihan hook (`h.remove()`) menjaga `baseline_vram_allocated_mib` stabil pada `306.18–318.18 MiB` (sesuai ukuran bank `K * 1536 * 4` byte) tanpa kebocoran antar-konfigurasi.

---

## 7. Daftar Berkas & Audit Reproduksibilitas

Seluruh artefak tersimpan terisolasi di `F:\SkripsiIndo\casting_product_anomaly_detection\experiments\006_exp005_memory_bank_adaptation_v1\`:

- **Skor mentah & terkompilasi:** `scores/val_scores_float64.npz` (178 kunci), `scores/raw/*.npz` (86 berkas = 2 referensi + 84 bank adaptasi), `scores/exp005_test_scores.npz` (514 kunci), dan `scores/exp005_test_scores.csv` (`158.340` baris $\times$ `21` kolom, `86` `bank_id` unik).
- **Tabel analisis (`0` NaN/Inf pada seluruh kolom numerik):**
  - `tables/exp005_adaptation_summary.csv` (`352` baris $\times$ `81` kolom)
  - `tables/exp005_paired_tests_holm.csv` (`3.048` baris $\times$ `22` kolom)
  - `tables/exp005_anchor_hit_rate_diagnostics.csv` (`170` baris $\times$ `25` kolom)
  - `tables/exp005_tau_sensitivity.csv` (`488` baris $\times$ `21` kolom)
  - `tables/exp005_repeated_capture_sensitivity.csv` (`696` baris $\times$ `44` kolom)
  - `tables/exp005_subset_seed_variability.csv` (`60` baris $\times$ `27` kolom)
  - `tables/exp005_latency_vram_benchmark.csv` (`24` baris $\times$ `43` kolom) & `tables/exp005_latency_raw_iterations.csv` (`1.200` baris)
- **Figur (PNG 300 DPI + SVG):** `fig1_exp005_fpr_fnr_scaling_target_vs_ref`, `fig2_exp005_fpr_fnr_tradeoff_saturation`, `fig3_exp005_ad1_vs_ad2_and_anchor_hits`, dan `fig4_exp005_latency_vram_profile`.
- **Waktu Eksekusi Total & Anomali Teknis:**
  - *Smoke test:* `106.25 s` (setelah kegagalan uji awal 148.27 s saat penyusunan skrip).
  - *Blok A:* Dua eksekusi awal terhenti di ~29 menit akibat batas waktu perintah sinkron sebelum penambahan *per-pass caching* (`--pass-range`) dan perbaikan *resume* `KeyError: 'ckpt_size_mib'` pada pembacaan `meta` dari checkpoint `.pt`; eksekusi lengkap ber-cache selesai dalam `905.1 s` (pass 1–5) + `804.8 s` (pass 6) + `375.1 s` (pass 7–10) dengan peak VRAM `1670.6 MiB` allocated / `2122.0 MiB` reserved.
  - *Blok B:* `473.58 s` (peak VRAM `638.09 / 828.0 MiB`).
  - *Blok C:* `215.8 s`.
- **Manifest Akhir:** `manifests/INPUT_IMMUTABILITY_AUDIT.json` (`PASS`, `0/984` berkas berubah) dan `manifests/SHA256_MANIFEST.json`.
