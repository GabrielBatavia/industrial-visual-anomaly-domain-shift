# PROTOKOL EXP006 v1: STUDI MEKANISTIK BERKAPASITAS SETARA, KALIBRASI NON-ORACLE, PROVENANCE ZONA INVARIAN-ROTASI, DAN SIMETRI ADAPTASI `B4+AD1` vs `AD3`

> **STATUS DOKUMEN:** **`FINAL LOCKED PROTOCOL DRAFT v1 (PRE-EXECUTION — MENUNGGU OTORISASI EKSPLISIT PENELITI UNTUK EKSEKUSI GPU)`**  
> **Tanggal Penyusunan & Penguncian Draf Final:** 20 Desember 2026 (WITA / +08:00)  
> **Penyusun:** `researcherP` (menyatukan satu suara `RENCANA_DESAIN_EXP006_2026-12-19.md` v1.1 dan `PEMETAAN_TEKNIS_LAB_EXP006_2026-12-19.md` v2; konsultasi matematis-statistik `ResearcherE`; lolos syarat `REVIEW_RANCANGAN_EXP006_2026-12-19.md` dan `AUDIT_RANCANGAN_EXP006_2026-12-19.md`)  
> **Lingkup Riset Aktif:** Deteksi Anomali Visual Produk Cor (`casting_512x512`, *Simplified/Modified PatchCore*)  
> **Mode & Isolasi:** **ADITIF / STRICTLY READ-ONLY** terhadap seluruh berkas lama di `F:\SkripsiIndo`. Protokol ini **tidak** mengubah `experiments/001_*`–`006_*`, `scripts/exp004/`, `scripts/exp005/`, `outputs/audit002/`, `data/splits/`, `src/`, `Lab/research_continuation/`, `research_reanalysis/`, `RESEARCH_SCOPE.md`, `RESEARCH_STATUS.md`, `RESEARCH_SCOPE_REGISTRY.json`, maupun riwayat Git.  
> **Sumber Kanonik Penyatuan (SHA-256 Terverifikasi):**
> - `RENCANA_DESAIN_EXP006_2026-12-19.md` (`v1.1`): `5C9206DFA7BDD32E45446588B794B3C25387D147383C2283C150662CD42B2438`
> - `PEMETAAN_TEKNIS_LAB_EXP006_2026-12-19.md` (`v2`): `276B49BE80E97BE92626FE6B6DFA760A2B5FF16E4DD6F84E1C7399AEDD862440`

---

## 1. Metadata, Identitas Ilmiah, & Kontrak Sinkronisasi Tunggal

### 1.1 Pertanyaan Ilmiah Inti & Posisi Kontribusi
`EXP006` mengangkat penelitian dari evaluasi bertingkat (`M0 -> M1 -> AD3`) menjadi **kajian mekanistik-statistik berkapasitas setara (*capacity-matched mechanistic study*) dan batas kelayakan kebijakan ambang tunggal Neyman–Pearson**:

1. **Mekanisme Adaptasi vs *Monotone Shrinkage* (Blok 2):** Pada kapasitas *memory bank* dan 20 citra sumber yang identik ($K_{\text{total}} = 7.048$), kapan *anchor* domain target benar-benar menyerap pergeseran iluminasi pada citra normal secara selektif, dan kapan penambahan *anchor* ikut menggerus skor anomali citra cacat?
2. **Mediasi Pencocokan Lintas-Zona (Blok 3):** Pada bank global tanpa batasan posisi, sejauh mana pencocokan lintas-zona geometris invarian-rotasi memediasi penurunan skor normal dan skor cacat pasca-adaptasi dibandingkan distribusi *placebo* label zona bervektor tetap?
3. **Simetri Representasi Ramping `B4` vs `AD3` (Blok 4):** Apakah arsitektur lebih ramping `B4 + AD1` (`M1 + layer3`, 1.024-d) mempertahankan keunggulan secara simetris dibandingkan `AD3` (`M1 + layer2 + layer3`, 1.536-d) pada Skema A-Terkontrol (`330+20`) dan Skema B (`350+20`) lintas seluruh 5 kondisi target termasuk `brightness_1.10`?
4. **Kelayakan Kalibrasi Non-Oracle & Kebijakan Ambang Tunggal (Blok 1 & Opsi 1A v2):** Apakah ambang non-*oracle* yang dikalibrasi murni dari `val_calib_holdout` ($n = 60$) dengan *split conformal*—serta kebijakan ambang tunggal lintas-kondisi $\mathcal{C}_6$/$\mathcal{C}_4$—layak secara operasional ketika diuji pada aliran kondisi campuran?

### 1.2 Tabel Metadata Terkunci `EXP006`

| Parameter Tata Kelola | Nilai Terkunci `EXP006_PROTOCOL_v1` |
| :--- | :--- |
| **ID Eksperimen** | `EXP006_MECHANISTIC_CALIBRATION_B4_ADAPTATION_v1` |
| **Status Saat Ini** | `LOCKED DRAFT v1` — Menunggu otorisasi eksplisit peneliti bertanggal + lulus `smoke_test_exp006.py` sebelum eksekusi GPU |
| **Direktori Output Target (saat disahkan)** | `F:\SkripsiIndo\casting_product_anomaly_detection\experiments\007_exp006_mechanistic_b4_v1\` |
| **Direktori Skrip Aditif (saat disahkan)** | `F:\SkripsiIndo\casting_product_anomaly_detection\scripts\exp006\` |
| **Label Evaluasi Wajib** | **"Simulasi Adaptasi Terkontrol — Evaluasi Diagnostik-Eksploratori Mekanistik pada *Previously Exposed Test Set* ($n = 870$)"** |
| **Klasifikasi Metode** | *Simplified/Modified PatchCore* (`wide_resnet50_2` 100% beku *ImageNet-1K*, input $256\times 256$ tanpa *center crop*, grid $32\times 32 = 1.024$ patch/citra, `layer2+layer3` 1.536-d dan `B4 layer3` 1.024-d *upsampled* bilinear `align_corners=False` ke $32\times 32$ lalu `patch_pool`, 1-NN $L_2$ murni tanpa *density reweighting* $b=9$, *minimax greedy coreset* JL 128-d `seed=42`) |
| **Determinisme Device PyTorch (Wajib)** | Seluruh proyeksi acak JL 128-d (`torch.randn` & `torch.randint`) pada `minimax_greedy_coreset_with_indices` wajib dibangkitkan secara eksplisit di **`cpu`** dengan `torch.Generator(device="cpu").manual_seed(42)` lalu dipindahkan ke GPU, agar identik *bitwise* lintas perangkat/driver CUDA |
| **Hash Checkpoint Historis Terverifikasi** | `blok2_B4_Mbest_layer3_K5000.pt` (basis `train_350`): **`5ae4cc648a3f91bfff03f6bc9076e4f507cb00d73c69a178e7941b97612d28a4`** (koreksi dari salah tulis lama `a4c964ea...`; **hanya** untuk Skema B yang 0 irisan dengan `val_adapt_pool=20`, bukan untuk kontrol kausal Skema A `330+20`) |
| **Dataset & Split Resmi (Imutabel)** | Kaggle `casting_512x512` (`train=350`, `validation=80` [`val_adapt_pool=20` + `val_calib_holdout=60`], `test=870` [`89` normal + `781` defek]); lisensi **`CC BY-NC-ND 4.0`** |
| **Estimasi Komputasi Realistis** | Opsi 1A `v2` (CPU *read-only*): **selesai** (`< 15 menit` CPU, `0` GPU); `EXP006` penuh Blok 1–4: **`±2,3–4,2 jam` GPU** RTX 3050 Laptop 6 GB (puncak VRAM `< 2,5 GB`, batas keras `< 4096 MiB`) + `10–25 menit` CPU |

### 1.3 Kontrak Sinkronisasi Tunggal (`researcherP` $\leftrightarrow$ `researcherLab`)

| Komponen | Spesifikasi Final Terkunci (Satu Suara) | Larangan Eksplisit |
| :--- | :--- | :--- |
| **Opsi 1A (`v2`, CPU Read-Only)** | Rumus interval eksak $(L_c, U_c]$ bebas *ties* pada `float64`, $\alpha \in \{0{,}05, 0{,}10\}$, $\beta \in \{0{,}02, 0{,}05\}$, *gap* $g = \max_c L_c - \min_c U_c$, *binding conditions*, himpunan $\mathcal{C}_6$ & $\mathcal{C}_4$, baseline `B4` (`exp004_test_scores.npz`), serta bootstrap klaster komponen graf `S3b` (`R=2.000`, `seed=42`). | Dilarang mengacu artefak `v1` sebagai acuan final atau menggabungkan skor lintas bank ke satu irisan. |
| **Blok 1 (Kalibrasi Non-Oracle $n=60$)** | **Satu estimator primer tunggal:** kuantil *split conformal* $k = \lceil (n+1)(1-\alpha) \rceil$ ($k=58$ untuk 5%, $k=55$ untuk 10%), $\tau_{\text{conf}} = \text{nextafter}(S_{(k)}, +\infty)$ (`float64`). Kuantil linear, *inverse-group weighted*, dan 1-per-grup murni sekunder. | Dilarang mendaftarkan 3 estimator sejajar, memakai istilah `"empirical ROC"` pada 60 normal (0 defek), atau memilih model dari sensitivitas sekunder. |
| **Blok 2 (Kontrol $K$-Setara)** | Dua skema paralel yang terpisah: **Skema A-Terkontrol (`330+20`)** dengan bangun ulang `M0_330`, `M1_330`, `B4_330` beserta hitung ulang $(\mu_{\text{train},330}, \sigma_{\text{train},330})$ murni dari `train_base_330`, **dan** **Skema B (`350+20 val_adapt_pool`)**. Tiga lengan `append` ($K=7.048$): `target`, `clean`, `opposite`, ditambah lengan diagnostik sekunder `cross_clip` khusus cabang `M1`. | Dilarang mengganti `append` dengan *joint coreset* pada kontrol utama, menghapus lengan `opposite`, atau memakai statistik `M1` 350 citra di skema `330+20`. |
| **Blok 3 (Zona & Permutasi)** | Masker bodi `reference_1.00` (Otsu terbalik + morfologi elips `5×5` + *hole-fill* + LCC + proyeksi $32\times 32$ `>= 0.50`) + 4 zona radial invarian-rotasi (`inner/mid/outer/background`, `r1=0.5817`, `r2=0.8413/0.8414`) + permutasi label `zone_id` anchor bervektor tetap (`B=1.000`, `seed=42`, `S_same-zone` vs `S_global`) + proporsi lintas-zona & matriks transisi $4\times 4$ pada `p0`/`pa`. | Dilarang memakai pusat statis `(15,5; 15,5)`, subset ad-hoc 150 citra, atau mengganti uji `S_same-zone` dengan inferensi rotasi `np.rot90`. |
| **Blok 4 (Simetri `B4+AD1` & `AD3`)** | Simetri penuh **Skema A-Terkontrol (`330+20`)** dan **Skema B (`350+20`)** untuk `B4+AD1` (1.024-d) dan `AD3` (1.536-d) pada seluruh 5 kondisi target termasuk `brightness_1.10` + `reference_1.00`, serta evaluasi $\mathcal{C}_6$ pada bank utama `n=20, s42` Skema B. | Dilarang menghilangkan `AD3` Skema B atau `AD3 b1.10`, dan dilarang mencampur bank berbasis `350` ke klaim kontrol kausal `330+20`. |

---

## 2. Fondasi Opsi 1A (`v2`, *Zero-Compute Read-Only* — Selesai & Terverifikasi)

Tahap Opsi 1A `v2` telah dieksekusi sepenuhnya secara *read-only* di CPU dari skor tersimpan `EXP004`/`EXP005` tanpa menyentuh `F:\SkripsiIndo` secara tulis. Artefak kanonik tersimpan di `C:\Users\GabrielBatavia\OpenBot\Shared\EXP006_PREP\`:
- `opsi1A_np_and_group_analysis_v2.py`
- `opsi1A_np_intervals_v2.csv` (`360` baris ringkasan irisan)
- `opsi1A_np_bounds_by_condition_v2.csv` (`812` baris batas per kondisi)
- `opsi1A_group_aware_s3_v2.csv` (`1.071` baris = `357` kombinasi $\times$ `3` skenario)
- `opsi1A_v2_summary.json` & `README_CANONICAL_v2.md` *(artefak `v1` dipertahankan hanya sebagai riwayat, bukan acuan final)*.

### 2.1 Formulasi Eksak Irisan Ambang Neyman–Pearson (Bebas Ambiguitas *Ties*)
Untuk satu bank tetap dan kondisi $c \in \mathcal{C}$, urutkan skor normal $N_{(1)} \le \dots \le N_{(n_0)}$ dan skor defek $D_{(1)} \le \dots \le D_{(n_1)}$ (`float64`, prediksi anomali **`S >= tau`**, $n_0 = 89$, $n_1 = 781$). Untuk batas praregistrasi $\alpha \in \{0{,}05, 0{,}10\}$ dan $\beta \in \{0{,}02, 0{,}05\}$, definisikan $m = \lfloor \alpha n_0 \rfloor \in \{4, 8\}$ dan $r = \lfloor \beta n_1 \rfloor \in \{15, 39\}$:
- $\widehat{\text{FPR}}_c(\tau) \le \alpha \iff \tau > L_c = N_{(n_0 - m)}$ ($L_c = -\infty$ bila $m = n_0$).
- $\widehat{\text{FNR}}_c(\tau) \le \beta \iff \tau \le U_c = D_{(r+1)}$ ($U_c = +\infty$ bila $r = n_1$).
- **Interval layak eksak per kondisi:** $(L_c, U_c]$ (*ties* `float64` dibiarkan utuh); **irisan lintas $\mathcal{C}$:** $I_{\mathcal{C}} = (\max_{c \in \mathcal{C}} L_c,\ \min_{c \in \mathcal{C}} U_c]$.
- **Kriteria kelayakan & *Infeasibility Gap*:** Layak iff $\max_c L_c < \min_c U_c$ (pada `float64`: `np.nextafter(max_L, np.inf) <= min_U`). Definisikan $g = \max_c L_c - \min_c U_c$; **$g \ge 0$ (termasuk $g = 0$) berarti irisan kosong / tidak layak**. Wajib melaporkan kondisi pengikat $(c_L^*, c_U^*) = (\arg\max_c L_c, \arg\min_c U_c)$.

**Cakupan kondisi aktual NPZ (dilaporkan apa adanya tanpa pencampuran lintas bank):**
- **$\mathcal{C}_6$ (Utama):** `{reference_1.00, brightness_0.60, brightness_1.10, brightness_1.25, brightness_1.40, contrast_1.30}` — tersedia penuh untuk `M0` & `M1` (`exp005_test_scores.npz`).
- **$\mathcal{C}_4$ (Sensitivitas *"tanpa dua gain brightness tertinggi"* — bukan "bebas clipping" karena `c1.30` masih memotong intensitas):** `{reference_1.00, brightness_0.60, brightness_1.10, contrast_1.30}` — tersedia penuh untuk `M0`, `M1`, dan `B4_Mbest_layer3_K5000` (`exp004_test_scores.npz`).
- **`B4_Mbest_layer3_K5000` (`EXP004`):** memiliki 9 kondisi tersimpan; **`brightness_1.40` tidak tersedia di `EXP004`**, sehingga $\mathcal{C}_6$ tidak dihitung; dilaporkan $\mathcal{C}_4$ dan `partial_available` (9 kondisi).
- **84 bank adaptasi `EXP005`:** 82 bank memiliki 2 kondisi (`{reference_1.00, c*}`) dan 2 bank *spillover* (`AD1_A brightness_0.60 n20 s42`, `AD1_A brightness_1.25 n20 s42`) memiliki 3 kondisi (`{reference_1.00, c*, c_spill}`).

### 2.2 Ringkasan Hasil Terverifikasi Opsi 1A `v2` (Envelope Diagnostik *Oracle* pada Test Terekspos)

**1. Baseline `M0`, `M1`, `B4` — seluruh irisan tidak layak ($g > 0$):**

| Bank | Keluarga | $\alpha$ | $g(\beta=2\%)$ | $g(\beta=5\%)$ | Layak? | Pengikat $c_L^*$ ($\beta=5\%$) | Pengikat $c_U^*$ ($\beta=5\%$) |
| :--- | :---: | :---: | ---: | ---: | :---: | :--- | :--- |
| `M0` | $\mathcal{C}_6$ | 5% | +2,0954 | +2,0165 | Tidak | `brightness_1.40` | `reference_1.00` |
| `M0` | $\mathcal{C}_6$ | 10% | +1,8334 | +1,7545 | Tidak | `brightness_1.40` | `reference_1.00` |
| `M0` | $\mathcal{C}_4$ | 5% | +1,1838 | +1,1049 | Tidak | `brightness_1.10` | `reference_1.00` |
| `M0` | $\mathcal{C}_4$ | 10% | +0,6252 | +0,5463 | Tidak | `brightness_1.10` | `reference_1.00` |
| `M1` | $\mathcal{C}_6$ | 5% | +1,4888 | +1,4018 | Tidak | `brightness_1.40` | `reference_1.00; brightness_0.60` |
| `M1` | $\mathcal{C}_6$ | 10% | +1,1622 | +1,0752 | Tidak | `brightness_1.40` | `reference_1.00; brightness_0.60` |
| `M1` | $\mathcal{C}_4$ | 5% | +0,5568 | +0,4699 | Tidak | `contrast_1.30` | `reference_1.00; brightness_0.60` |
| `M1` | $\mathcal{C}_4$ | 10% | +0,4812 | +0,3942 | Tidak | `contrast_1.30` | `reference_1.00; brightness_0.60` |
| `B4` (`EXP004`) | $\mathcal{C}_4$ | 5% | +0,3951 | +0,3275 | Tidak | `contrast_1.30` | `reference_1.00; brightness_0.60` |
| `B4` (`EXP004`) | $\mathcal{C}_4$ | 10% | +0,3385 | +0,2710 | Tidak | `contrast_1.30` | `reference_1.00; brightness_0.60` |
| `B4` (`EXP004`) | 9 kondisi | 5% | +1,0208 | +0,9372 | Tidak | `brightness_1.25` | `reference_1.00; brightness_0.60; contrast_0.85` |
| `B4` (`EXP004`) | 9 kondisi | 10% | +0,7860 | +0,7025 | Tidak | `brightness_1.25` | `reference_1.00; brightness_0.60; contrast_0.85` |

**2. Bank adaptasi `EXP005` (84 bank, irisan parsial):**
- $\alpha=5\%, \beta=2\%$: `3/84` layak (`0/18` pada `n=20 s42`, hanya 3 bank `n=10`).
- $\alpha=5\%, \beta=5\%$: `15/84` layak — tepat **`3/18`** bank `n=20 s42` (bukan 4 seperti ringkasan `v1`, karena bank *spillover* `AD1_A b0.60 n20 s42` menjadi tidak layak dengan $g = +1{,}7766$ saat kondisi ketiganya `brightness_1.25` ikut diiriskan):
  - `AD2_A brightness_0.60`: $\tau_{\min} = 2{,}493236$, $g = -0{,}0705$, Target FPR/FNR/BA = `4,49% / 1,41% / 97,05%`, Ref = `1,12% / 2,43% / 98,22%`.
  - `AD1_B brightness_0.60`: $\tau_{\min} = 2{,}450347$, $g = -0{,}0297$, Target = `4,49% / 3,59% / 95,96%`, Ref = `2,25% / 2,43% / 97,66%`.
  - `AD3_A contrast_1.30`: $\tau_{\min} = 2{,}505143$, $g = -0{,}0373$, Target = `4,49% / 2,82% / 96,34%`, Ref = `0,00% / 4,35% / 97,82%` *(tidak layak pada $\beta=2\%$ dengan $g = +0{,}0711$, menunjukkan sensitivitas tinggi terhadap toleransi FNR)*.
- $\alpha=10\%, \beta=2\%$: `13/84` layak (`2/18` pada `n=20 s42`: `AD2_A b0.60`, `AD1_B b0.60`).
- $\alpha=10\%, \beta=5\%$: `18/84` layak (`4/18` pada `n=20 s42`: `AD2_A b0.60`, `AD1_B b0.60`, `AD1_B b1.10`, `AD3_A c1.30`).

> **Batas Interpretasi Opsi 1A `v2`:** Seluruh ambang di atas diturunkan dari skor `test.csv` tersimpan, sehingga merupakan **envelope diagnostik *oracle*** pada test terekspos, bukan estimator siap-*deploy*. Transfer ambang non-*oracle* diuji secara formal di `EXP006` Blok 1.

### 2.3 Bootstrap Sadar-Grup `S3b` (`25` Normal Uji) & Koreksi Presisi Naskah `v1.2+`
- **Bootstrap klaster komponen graf (`group_membership.csv`):** Eksklusi `S3b_broad_exclusion_image` mengeluarkan `99` citra uji terkait `train` pada graf `broad` (`64` normal + `35` defek), menyisakan **`25` normal / `746` defek** dalam **`630` klaster graf `broad`** (`24` klaster normal dengan 1 klaster berisi 2 citra; `606` klaster defek). Resampling klaster dengan pengembalian (`R = 2.000`, `seed = 42`), estimand rasio berbobot citra. Karena pada `25` normal batas `5%`/`10%` hanya mengizinkan `1`/`2` FP, seluruh interval ekor `S3b` wajib diberi label **indikatif-deskriptif**.
  - Contoh angka terverifikasi `S3b` (`AD3_A c1.30 n20 s42`): pada `T1`, FPR `24,0%` (`6/25`, CI95 klaster `8,7%–40,0%`), FNR `1,47%` (`11/746`, CI95 `0,68%–2,38%`), BA `87,26%` (`79,09%–94,97%`); pada `T2`, FPR `36,0%` (`9/25`, CI95 `16,0%–55,2%`), FNR `0,67%` (`5/746`, CI95 `0,14%–1,32%`), BA `81,66%` (`72,05%–91,57%`).
- **Koreksi fakta & 3 koreksi presisi naskah `v1.2+` yang dikunci:**
  1. Pisahkan tegas Skema B (`AD1`) vs Skema A (`AD3`) pada `EXP005`.
  2. Pada `AD3_A c1.30` (`n=20, s42`), bedakan **`3,46%`** (batas empiris ketat `4/89 = 4,49%`) vs **`2,82%`** (persentil linear `p95`, selalu tulis bersama FPR aktual `5/89 = 5,62%`), dan catat keduanya sebagai titik ROC diagnostik pada test terekspos.
  3. Nyatakan kerugian cacat mikro/*pinhole* `B4` sebagai **hipotesis mekanistik spasial** hingga tersedia anotasi masker cacat.
  4. Koreksi angka Opsi 1A: pada `AD2_A b0.60 n20 s42` ($\alpha=10\%$), FNR target `v1` yang benar adalah **`0,90%` (`7/781`)** (bukan `1,00%`), sedangkan pada formulasi eksak `v2` ($\tau_{\min} = \text{nextafter}(\max_c L_c, +\infty)$) FNR target menjadi **`0,77%` (`6/781`)** dan FNR referensi **`1,28%` (`10/781`)**; pada `AD2_A c1.30 n20 s42` ($\alpha=5\%$), BA target `v1` adalah **`92,05%`** (bukan `92,06%`); serta SHA-256 `blok2_B4_Mbest_layer3_K5000.pt` adalah **`5ae4cc648a3f91bfff03f6bc9076e4f507cb00d73c69a178e7941b97612d28a4`**.

---

## 3. Kebijakan Anti-Leakage Keras, Pembagian Data, & Struktur Ketergantungan Graf

1. **Imutabilitas Split Resmi:** `data/splits/train.csv` (`350` normal), `validation.csv` (`80` normal = `val_adapt_pool` `20` + `val_calib_holdout` `60`), dan `test.csv` (`870` = `89` normal + `781` defek) **dilarang diubah**.
2. **Isolasi Absolut `test.csv`:** Tidak satu pun dari 870 citra `test.csv` boleh disentuh untuk segmentasi masker penentu `r1/r2`, penghitungan $(\mu_{\text{train}}, \sigma_{\text{train}})$, pemilihan sampel adaptasi, pembangunan *memory bank*, penentuan margin $(\delta_A, \delta_G)$, maupun kalibrasi ambang non-*oracle* $\tau_{\text{conf}}$.
3. **Isolasi Statistik Skema A-Terkontrol (`330+20`):** Pemecahan `train.csv` menjadi `train_base_330` (`330`) dan `train_adapt_20` (`20`, `seed_subset=42`) mewajibkan pembangunan ulang *base bank* (`M0_330`, `M1_330`, `B4_330`) **dan penghitungan ulang $(\mu_{\text{train},330}, \sigma_{\text{train},330})$ murni dari `train_base_330`**, sehingga 20 citra adaptasi masuk *hanya* lewat operasi `append`. Checkpoint historis berbasis 350 citra (`M0_350`/`M1_350`/`B4_350`) **dilarang** masuk klaim kontrol kausal `330+20`.
4. **Struktur Ketergantungan Graf Aktual `val_calib_holdout` ($n = 60$, Wajib Dilaporkan pada Setiap Tabel Kalibrasi):**

| Graf | Grup Unik di `val_calib_holdout` ($n=60$) | Terhubung ke `train` | Terhubung ke `val_adapt_pool` | Terhubung ke `test` | Catatan Tambahan |
| :--- | :---: | :---: | :---: | :--- | :--- |
| **`strong`** | `59` | `11/60` | `1/60` | `3/60` ke normal | Dependensi lemah-terbatas |
| **`broad`** | **`49`** | **`51/60`** | **`15/60`** | **`33/60` ke normal; `10/60` ke defek** | `12` grup `broad` tumpang tindih dengan `train_adapt_20 s42` |

---

## 4. Spesifikasi Eksperimen Inti `EXP006` (Blok 1–4)

Pipeline prapemrosesan citra dipertahankan identik dengan `EXP001`/`EXP003`/`EXP004`/`EXP005`:
`citra asli uint8 -> float32/255 -> apply_illumination_shift (EXP003) -> [M1 pada jalur M1/AD3/B4] -> np.round(clip(x,0,1)*255).astype(uint8) -> PIL.Image RGB -> transforms.Resize((256,256), BILINEAR) -> ToTensor -> Normalize(ImageNet mean/std) -> PatchCore (wide_resnet50_2 beku, grid 32x32, 1-NN L2)`.

---

### 4.1 Blok 1 — Kalibrasi Non-Oracle Primer ($n = 60$ `val_calib_holdout`) & Implikasi Pelanggaran *Exchangeability* Grup

1. **Estimator Primer Tunggal Terkunci (Praregistrasi):**
   - Untuk setiap pasangan `(bank, kondisi c*)`, skor seluruh `60` citra `val_calib_holdout` setelah transformasi `apply_illumination_shift(..., c*)`.
   - Kunci **Kuantil *Split Conformal* Sampel Terbatas** sebagai **SATU-SATUNYA estimator primer**:
     $$k = \lceil (n + 1)(1 - \alpha) \rceil, \qquad q = S_{(k)}, \qquad \tau_{\text{conf}}(\alpha) = \begin{cases} \text{nextafter}(q, +\infty) & \text{jika } k \le n \\ +\infty & \text{jika } k > n \end{cases}$$
     pada `float64` tanpa pembulatan sebelum perbandingan `S >= tau` ($k = 58$ untuk $\alpha = 0{,}05$, $k = 55$ untuk $\alpha = 0{,}10$; seri tepat pada $q$ diterima sebagai normal). Ekuivalen dengan $p = (1 + \#\{S_{\text{cal}} \ge S\})/(n + 1)$, tolak jika $p \le \alpha$.
   - **Kebijakan Ambang Tunggal Lintas-Kondisi Non-Oracle (*Joint Policy* $\tau_{\text{joint}}$):** Untuk satu bank tetap dan himpunan kondisi $\mathcal{C} \in \{\mathcal{C}_6, \mathcal{C}_4\}$, hitung $M_i = \max_{c \in \mathcal{C}} S_{i,c}$ untuk tiap citra kalibrasi $i = 1, \dots, 60$ (sehingga unit kalibrasi tetap **60 citra**, bukan $60 \times |\mathcal{C}|$), lalu terapkan rumus kuantil *split conformal* yang sama pada $\{M_i\}$. Laporkan FPR/FNR per kondisi dan kondisi terburuk pada $\tau_{\text{joint}}$ terkunci. Kegagalan satu $\tau_{\text{joint}}$ non-*oracle* berbeda dari bukti ketidakberadaan ambang layak.

2. **Implikasi Eksplisit Pelanggaran *Exchangeability* Tingkat Grup pada Graf `broad` (`49` Grup Unik):**
   - Karena `33/60` citra kalibrasi terhubung pada graf `broad` dengan normal `test` dan `51/60` terhubung ke `train` (hanya `49` grup unik internal), **asumsi *exchangeability* antar-sampel kalibrasi dan uji tidak terpenuhi penuh pada tingkat grup**.
   - Batas marginal *split conformal* `3/61` (`4,92%`) dan `6/61` (`9,84%`) **wajib dibingkai strictly sebagai batas *exchangeable* tingkat citra pada model tetap**—**bukan** jaminan berkeyakinan tinggi atas FPR populasi pasca-penguncian satu set kalibrasi.
   - **Sensitivitas sekunder (dilarang untuk memilih model pasca-uji):** (a) kuantil linear `np.percentile(..., method="linear")`, (b) kuantil berbobot invers ukuran grup ($w_i = 1/|g(i)|$), dan (c) deduplikasi 1-per-grup dengan wakil deterministik menurut urutan SHA-256 `image_id` sebelum penskoran ($n = G = 59$ `strong`, $n = G = 49$ `broad`).
   - **Pemisahan deduplikasi vs pemutusan lintas-peran:** Deduplikasi internal (`49` grup) **tidak** memutus tautan ke `train`/`test`. Sebaliknya, mengeluarkan seluruh tautan `broad` ke `train` menyisakan **$\le 9$ citra kalibrasi**, sehingga $\tau_{\text{conf}}(0{,}05) = +\infty$ (wajib dilaporkan apa adanya).
   - **Diagnostik $n_{\text{eff}}$ & Bootstrap:** Hitung $n_{\text{eff}} = (\sum w)^2 / \big[(1-\rho)\sum w^2 + \rho \sum_g (\sum_{i \in g} w_i)^2\big]$ untuk $\rho \in \{0{,}1, 0{,}3, 0{,}5\}$ hanya sebagai sensitivitas varians (jangan dimasukkan ke rumus peringkat konformal). Pisahkan bootstrap ketidakpastian uji pada $\tau$ terkunci dari bootstrap kalibrasi; bila replikasi gabungan lintas-peran dibuat, gunakan multiplisitas komponen graf yang sama di kedua peran.

3. **Artefak & Skrip Blok 1:**
   - Skrip: `scripts/exp006/run_exp006_calibration.py`.
   - Keluaran: `scores/val_shifted_scores_float64.npz` berisi `val_shift_scores__{bank_id}` (`60` `float64`, urutan `val_calib_holdout_image_ids_60`), `tau_conf_p5__{bank_id}`, `tau_conf_p10__{bank_id}`, `tau_conf_joint_p5__{bank_id}`, `tau_conf_joint_p10__{bank_id}`, serta metadata kondisi/seed.

---

### 4.2 Blok 2 — Kontrol Kapasitas Bank $K$-Setara (`330+20` & `350+20`) dengan Margin Eksak Terkalibrasi Dimensi

1. **Konstruksi Dua Skema Paralel Berkapasitas Identik ($K_{\text{total}} = 7.048$):**

| Unsur | Skema A-Terkontrol (`330+20`) | Skema B (`350+20`) |
| :--- | :--- | :--- |
| **Sumber Base Bank** | `train_base_330` (`330` citra `train.csv`, pelengkap `train_adapt_20 s42`) | Seluruh `train_350` (`350` citra `train.csv`) |
| **Sumber 20 Citra Adaptasi** | `train_adapt_20` (`20` citra `train.csv`, disjoint dari base) | `val_adapt_pool` (`20` citra validasi, disjoint dari `train_350` & holdout) |
| **Ukuran Bank** | $K_{\text{base}} = 5.000$ + $K_{\text{add}} = 2.048 \Rightarrow K_{\text{total}} = 7.048$ | $K_{\text{base}} = 5.000$ + $K_{\text{add}} = 2.048 \Rightarrow K_{\text{total}} = 7.048$ |
| **Statistik `M1` / `B4`** | $(\mu_{\text{train},330}, \sigma_{\text{train},330})$ **dihitung ulang murni dari `train_base_330`** | $(\mu_{\text{train},350}, \sigma_{\text{train},350})$ dari `train_350` |
| **Estimasi Efek** | Di dalam Skema A-Terkontrol saja | Di dalam Skema B saja |

2. **Tiga Lengan `append` Setara per Kondisi Target $c^*$ + Lengan Diagnostik `cross_clip`:**
   - Menggunakan 20 ID sumber identik, selector *minimax greedy coreset* JL 128-d (`cpu` `seed=42`), dan $K_{\text{add}} = 2.048$:
     1. **`arm = target`**: 20 citra sumber dikenai shift target $c^*$.
     2. **`arm = clean`**: 20 citra sumber identik pada `reference_1.00`.
     3. **`arm = opposite`**: 20 citra sumber identik pada shift lawan terkunci: `b0.60 -> b1.25`; `b1.10, b1.25, b1.40, c1.30 -> b0.60` (`reference_1.00` dipakai untuk retensi, bukan target `opposite`).
   - **Audit kapasitas efektif:** Catat jumlah vektor unik dan jumlah duplikat eksak/dekat terhadap *base bank* per lengan. Sub-kontrol diagnostik opsional: pilih 2.048 ID patch `(image_id, row, col)` sekali pada kondisi bersih lalu pertahankan ID patch identik untuk ketiga lengan.
   - **Catatan eksplisit perilaku `opposite = b0.60` pada cabang `M1` (`AD3`, `B4+AD1`):** Pada cabang tanpa pra-pemrosesan (`M0`/`AD1`), `brightness_0.60` adalah shift redup berlawanan sejati terhadap `b1.25`/`b1.40`/`c1.30`. Pada cabang bermitigasi `M1`, `brightness_0.60` hampir bebas *highlight clipping* sehingga pemetaan linear $x' = 0{,}60 x$ nyaris dibatalkan secara aljabar oleh *global z-score alignment* `M1` sebelum masuk `wide_resnet50_2`. Akibatnya, **`opposite = b0.60` pada cabang `M1` berperilaku mendekati `clean` (`reference_1.00`)**—protokol melarang mengklaimnya sebagai shift ekstrem tidak terserap. Oleh karena itu, selain mempertahankan `opposite = b0.60` sebagai pembanding lintas-skema setara, tambahkan **lengan diagnostik sekunder `cross_clip` khusus cabang `M1`** (`c1.30 <-> b1.40`, `b1.25 -> c1.30`, `b1.10 -> b1.40`) guna menguji apakah *anchor* dari rezim *clipping*/kontras berbeda saling menggantikan atau justru memperburuk FNR.

3. **Dekomposisi Metrik Diferensial:**
   Untuk citra $i$ pada kondisi yang sama, $d_0(p)$ dan $d_a(p)$ adalah jarak 1-NN patch $p$ ke *base bank* dan *bank append* lengan $a$; $p_0 = \arg\max_p d_0(p)$ dan $p_a = \arg\max_p d_a(p)$ dengan *tie-break* indeks tetap:
   $$R_i^a = \max_p d_0(p) - \max_p d_a(p) \ge 0, \quad R_{\text{old}, i}^a = d_0(p_0) - d_a(p_0), \quad R_{\text{new}, i}^a = d_0(p_a) - d_a(p_a),$$
   $$R_i^a = R_{\text{old}, i}^a - \big[d_a(p_a) - d_a(p_0)\big] = R_{\text{new}, i}^a + \big[d_0(p_0) - d_0(p_a)\big],$$
   $$D_i^j = R_i^{\text{target}} - R_i^j, \qquad A_j = \overline{D^j}_{\text{norm}}, \qquad G_j = A_j - \overline{D^j}_{\text{def}} \qquad \big(j \in \{\text{clean}, \text{opposite}\}\big).$$
   Wajib melaporkan ringkasan terpisah per kelas (normal vs defek) serta perbandingan `target` vs kontrol pada lokasi patch tetap $p_0$.

4. **Aturan & Nilai Numerik Eksak Margin Falsifikasi (Terkalibrasi Dimensi, Bebas `test.csv`):**
   Karena `B4` berdimensi `1.024` sedangkan `M0`/`M1` berdimensi `1.536` ($\sqrt{1024/1536} = 0{,}8165$), margin dikunci menggunakan aturan bebas-`test` yang identik untuk semua arsitektur:
   $$\delta_A(\text{arch}, \text{skema}) = \delta_G(\text{arch}, \text{skema}) = 0{,}50 \times \text{IQR}\!\left(S_{\text{val\_calib\_holdout, 60}}\text{ pada base\_bank di }\texttt{reference\_1.00}\right), \qquad \varepsilon = 0{,}0200\ (+2{,}00\text{ pp FNR}).$$

   **Nilai Numerik Eksak Terkunci Skema B (`base_350`, terverifikasi langsung dari `EXP004/scores/val_scores_float64.npz`, $n = 60$, `0` akses `test.csv`):**

   | Arsitektur | Dimensi Fitur | `mean_val60` | `SD_val60` | `IQR_val60` | Rasio `IQR` vs `M1` | **$\delta_A$ Terkunci (`0,50×IQR`)** | **$\delta_G$ Terkunci (`0,50×IQR`)** | **$\varepsilon$ Terkunci (FNR)** |
   | :--- | :---: | ---: | ---: | ---: | :---: | ---: | ---: | ---: |
   | **`M0` (`layer2+layer3`)** | `1.536` | `2.259121` | `0.060729` | `0.074261` | `0.7627` | **`0.0371`** | **`0.0371`** | **`0.0200`** (`+2,00 pp`) |
   | **`M1` / `AD3` (`layer2+layer3`)** | `1.536` | `2.291644` | `0.075280` | `0.097361` | `1.0000` | **`0.0487`** | **`0.0487`** | **`0.0200`** (`+2,00 pp`) |
   | **`B4` (`M1 + layer3`)** | `1.024` | `1.731615` | `0.083149` | `0.082931` | **`0.8518`** | **`0.0415`** | **`0.0415`** | **`0.0200`** (`+2,00 pp`) |

   - **Penguncian Skema A-Terkontrol (`base_330`):** Setelah `smoke_test_exp006.py` lulus penuh (§5.2) dan `M0_330`/`M1_330`/`B4_330` selesai dibangun, rumus `0,50 × IQR(val_calib_holdout_60 pada base_330 di reference_1.00)` dihitung dan dibekukan ke `manifests/LOCKED_MARGINS_EXP006.json` **sebelum menyentuh `test.csv`**.

5. **Kriteria Falsifikasi 3-Status & Gerbang Operasional Terpisah:**
   - **DIDUKUNG:** Batas bawah CI 95% satu-sisi (bootstrap klaster komponen graf) memenuhi $A_j^{\text{LCB}} > \delta_A$ **dan** $G_j^{\text{LCB}} > \delta_G$ terhadap **kedua kontrol** ($j \in \{\text{clean}, \text{opposite}\}$), serta lulus koreksi **Holm–Bonferroni** atas keluarga endpoint $\times$ pembanding $\times$ kondisi $\times$ arsitektur/skema yang diklaim primer.
   - **Gerbang operasional terpisah:** Pada $\tau_{\text{conf}}$ terkunci, kedua lengan memenuhi cap FPR empiris dan batas atas selisih $\text{FNR}_{\text{target}} - \text{FNR}_j < 0{,}0200$. Laporkan FPR/FNR aktual meskipun cap meleset, tanpa menggeser $\tau$; `FNR@FPR<=5%/10%` tetap murni diagnostik *oracle*.
   - **GUGUR:** Batas atas menyingkirkan manfaat minimum pada salah satu kontrol, atau batas bawah menegaskan kerugian FNR $> 0{,}0200$.
   - **INKONKLUSIF:** Di luar kriteria DIDUKUNG dan GUGUR. Sekadar $R \ge 0$ hanyalah konsekuensi matematis *append*, dan $p$ tidak signifikan tidak membuktikan ketakterbedaan. Uji McNemar eksak per citra dapat dilaporkan sebagai sensitivitas sekunder.

6. **Artefak & Skrip Blok 2:**
   - Skrip: `scripts/exp006/run_exp006_capacity_control.py`, `scripts/exp006/exp006_core.py` (`build_matched_capacity_bank`, `generate_capacity_control_specs`).
   - Keluaran: `manifests/CAPACITY_CONTROL_MANIFEST.json`, `manifests/LOCKED_MARGINS_EXP006.json`, `tables/exp006_capacity_arms.csv`, `tables/exp006_capacity_decomposition.csv`.

---

### 4.3 Blok 3 — Definisi Zona Invarian-Rotasi (Masker Bodi `reference_1.00`) & Uji Permutasi Label Zona Bervektor Tetap

Menggantikan skema cincin pusat-tetap `(15,5; 15,5)` dan uji rotasi `np.rot90` subset ad-hoc 150 citra. Tidak ada inferensi ulang citra yang diputar pada protokol primer.

1. **Segmentasi Masker Bodi (Parameter Eksak Terkunci, Hanya `reference_1.00`, `0` Akses `validation`/`test`):**
   - Citra bersih `reference_1.00` $\to$ grayscale `PIL.Image.convert("L")` $\to$ `Resize((256, 256), BILINEAR)` (`uint8`, identik pipeline PatchCore).
   - **Otsu terbalik:** `cv2.threshold(g, 0, 255, cv2.THRESH_BINARY_INV + cv2.THRESH_OTSU)` — adaptif per citra terhadap variasi kecerahan latar meja tepi (`border 8 px median = 198,0/255`, rentang `144–237`), memisahkan bodi logam impeller yang lebih gelap dari meja terang dengan `0` kebocoran sudut.
   - **Morfologi & *hole-fill*:** `MORPH_CLOSE` diikuti `MORPH_OPEN` dengan elemen struktur elips **`(5, 5)`** (`cv2.MORPH_ELLIPSE`), lalu pengisian lubang internal (`cv2.floodFill` dari `(0, 0)` pada masker ber-*padding* `1 px` nilai `0`) agar lubang poros tengah menyatu ke cakram bodi demi stabilitas $(m, R)$.
   - **Komponen utama & proyeksi grid $32\times 32$:** Ambil komponen terhubung 8-konektivitas terbesar (*largest connected component* / LCC), proyeksikan melalui rerata blok `8×8` (*area averaging*), lalu terapkan *cutoff* okupansi terkunci **`>= 0.50`** untuk menghasilkan masker biner $M \in \{0, 1\}^{32 \times 32}$.

2. **Aturan QC Masker Terkunci:**
   - Suatu citra lolos QC masker iff: (i) `area_frac = |M|/1024 ∈ [0.10, 0.80]`, (ii) `n_components_before_lcc >= 1`, dan (iii) **`corner_occupancy == 0`** ($M[0,0]=M[0,31]=M[31,0]=M[31,31]=\text{False}$).
   - Verifikasi awal pada data latih: **`330/330`** (`train_base_330`) dan **`350/350`** (`train_350`) lolos QC, `corners = 0`, `area_frac ∈ [0.1426, 0.6562]`, dengan pergeseran pusat massa bodi median **`1,47`** dan maksimum **`5,02` sel grid** (`~40 px`) dari `(15,5; 15,5)`.
   - Citra `validation`/`test` yang gagal QC tetap dipertahankan dalam evaluasi global, dieksklusi *hanya* dari analisis zona berpasangan, dan jumlahnya wajib dilaporkan eksplisit.

3. **Koordinat Radial Invarian-Rotasi:**
   - Untuk setiap masker valid $M$, hitung pusat massa $m = \frac{1}{|M|}\sum_{p \in M} p$, radius ekuivalen $R = \sqrt{|M|/\pi}$ (satuan sel grid), dan jarak radial ternormalisasi $r(p) = \|p - m\|_2 / R$.

4. **Empat Label Zona & Batas Tertil Terkunci:**
   - Di dalam $M$, dua batas radial $(r_1, r_2)$ adalah tertil distribusi $r(p)$ berbobot sama per citra ($w = 1/|M_i|$) pada `train_base` dan dibekukan sebagai konstanta protokol:
     - **Skema A (`train_base_330`):** **`r1 = 0.5817`**, **`r2 = 0.8413`**.
     - **Skema B (`train_350`):** **`r1 = 0.5817`**, **`r2 = 0.8414`**.
   - Aturan pelabelan 4 zona per patch $p$:
     - `inner`: $p \in M$ dan $r(p) \le r_1$;
     - `mid`: $p \in M$ dan $r_1 < r(p) \le r_2$;
     - `outer`: $p \in M$ dan $r(p) > r_2$ (termasuk patch *foreground* dengan $r > 1$);
     - `background`: $p \notin M$ (walaupun $r(p)$ kecil).

5. **Provenance Anchor (`sidecar .npz`):**
   - Setiap *anchor* pada bank yang dibangun di `EXP006` wajib menyimpan `(source_image_id, patch_row, patch_col, zone_id, role ∈ {base, append})` pada berkas *sidecar* `.npz`. Indeks `(patch_row, patch_col)` dipetakan langsung dari indeks linear grid $32\times 32$; *anchor* historis lama yang *provenance*-nya tidak tersedia diberi label `legacy_unknown` dan tidak dikarang.

6. **Mode Penskoran 1-NN pada Bank & Vektor Fitur yang 100% Identik:**
   - **`S_global`**: 1-NN $L_2$ ke seluruh *anchor* pada bank.
   - **`S_same-zone` (asli)**: 1-NN $L_2$ dibatasi ke *anchor* dengan `zone_id` yang sama dengan zona patch query.
   - **`S_same-zone` (placebo permutasi)**: label `zone_id` *anchor* diacak di dalam setiap strata `(source_image_id × role ∈ {base, append})`, menjaga vektor fitur, bank, query, kondisi, dan jumlah kandidat per zona persis sama. Satu undian permutasi dipakai seragam untuk seluruh query dan kondisi dari bank tersebut, dengan **`B = 1.000` permutasi** dan **`seed = 42`**. Aturan *empty-zone fallback* dikunci identik di semua versi: jatuh balik ke `S_global`.

7. **Statistik Uji Primer Permutasi Zona:**
   - Untuk tiap citra $i$ yang lolos QC masker:
     $$E_i = S_{\text{same-zone}, i} - S_{\text{global}, i}, \qquad T = \overline{E}_{\text{def}} - \overline{E}_{\text{norm}}, \qquad p_{\text{MC}} = \frac{1 + \#\{T_{\text{perm}} \ge T_{\text{obs}}\}}{B + 1}.$$
   - Bandingkan $T_{\text{obs}}$ label asli terhadap distribusi *placebo* kandidat setara, serta bandingkan $T$ antar-lengan (`target` vs `clean`/`opposite`) bila interaksi domain target menjadi klaim.

8. **Pelaporan Deskriptif Tambahan Wajib (Mengatasi *Subset Monotonicity* $1/4$ Kandidat):**
   - Laporkan langsung pada `S_global`: **proporsi `zone(query) != zone(NN_anchor)`** dan **matriks transisi zona $4\times 4$ `(zona query -> zona anchor NN)` pada patch `p0` (argmax base) serta `pa` (argmax pasca-append)** secara terpisah untuk citra normal dan defek.

9. **Batas Klaim & Artefak Blok 3:**
   - Invariansi radial berlaku untuk geometri kontinu hingga efek diskretisasi/resampling, bukan jaminan otomatis invariansi fitur CNN/orientasi sudut. Karena autokorelasi spasial, patch tidak otomatis *exchangeable*, sehingga uji dibaca sebagai **kontrol intervensi komputasional pada bank tetap**. Masker bersih pasangan adalah informasi tambahan diagnostik (bukan skenario *target-only*). Tanpa masker piksel cacat, $T$ dan posisi `p0`/`pa` adalah bukti **tingkat citra/patch**, bukan lokalisasi piksel cacat.
   - Skrip: `scripts/exp006/run_exp006_anchor_rotation.py`, `scripts/exp006/build_exp006_manifests.py`.

---

### 4.4 Blok 4 — Simetri Penuh `B4 + AD1` dan `AD3` pada Skema A & B + Keluarga Hipotesis Holm Primer

| Sumbu Eksperimen | Cakupan Terkunci di `EXP006` Blok 4 |
| :--- | :--- |
| **Arsitektur Representasi** | **`AD3`** (`M1 + layer2+layer3`, 1.536-d) dan **`B4 + AD1`** (`M1 + layer3`, 1.024-d, `F.interpolate(f3, size=(32,32), mode="bilinear", align_corners=False)` lalu `patch_pool`), ditambah baseline beku `M1` & `B4` |
| **Skema Data (100% Simetris & Bebas Bocor)** | • **Skema A-Terkontrol (`330+20`):** `M1_330` & `B4_330` (statistik `M1` murni dari `train_base_330`) + `train_adapt_20` (`n ∈ {5, 10, 20}` `seed=42`, plus `seed ∈ {100, 2026}` pada `n=20`).<br>• **Skema B (`350+20 val_adapt_pool`):** `M1_350` & `B4_350` (`blok2_B4_Mbest_layer3_K5000.pt`, SHA-256 `5ae4cc64...`) + `val_adapt_pool` (`n ∈ {5, 10, 20}`, `seed=42`), kalibrasi `val_calib_holdout` (`60`).<br>• **Jembatan historis (opsional terpisah):** `B4_350 + AD1` pada Skema A hanya boleh muncul sebagai tabel jembatan deskriptif berlabel **`"re-retained anchors from base 350"`**, tidak dicampur ke klaim kontrol kausal `330+20`. |
| **Kondisi Target & $\mathcal{C}_6$** | Seluruh **5 kondisi target** (`brightness_0.60`, **`brightness_1.10`**, `brightness_1.25`, `brightness_1.40`, `contrast_1.30`) + kontrol **`reference_1.00`**. Untuk bank utama `n=20, seed=42` Skema B (`AD3` & `B4+AD1`), lakukan penskoran lintas seluruh **6 kondisi $\mathcal{C}_6$** pada `val_calib_holdout` dan `test.csv` guna menguji kelayakan irisan Neyman–Pearson dan kebijakan $\tau_{\text{joint}}$ penuh. |
| **5 Mode $\tau$ (Wajib Terpisah Tegas)** | (1) `T_conf_target` (primer non-*oracle* $n=60$), (2) `T_conf_joint` ($\max_{c \in \mathcal{C}} S_{i,c}$), (3) `T1_tau_frozen`, (4) `T2_tau_recal` (domain bersih, kontinuitas `EXP005`), (5) `ROC_diag` (`FNR@FPR<=5%/10%` ketat, label diagnostik *oracle*). |
| **Guardrail & Sensitivitas Grup** | `flag_over_permissive_fnr` (`FNR > 5%` atau $\Delta\text{FNR} > +2{,}00\text{ pp}$ signifikan Holm); pantau khusus FNR spasial `B4` (upsample $16\times 16 \to 32\times 32$); laporkan `S0_full`, `S3a_strong_exclusion_image`, dan `S3b_broad_exclusion_image` (bootstrap klaster komponen graf). |
| **Keluarga Hipotesis Primer Holm–Bonferroni (Terkunci)** | **Primer:** `n = 20, seed = 42`, kontras berpasangan `B4 + AD1` vs `AD3` (serta masing-masing vs baseline `B4`/`M1`) pada **5 kondisi target** pada rezim primer `T_conf_target` ($\alpha = 0{,}05$), **terpisah per skema** (Skema B dan Skema A-Terkontrol).<br>**Sensitivitas Sekunder:** seluruh `n ∈ {5, 10}`, `seed ∈ {100, 2026}`, $\alpha = 0{,}10$, lengan `cross_clip`, dan `S3a`/`S3b`. |
| **Skrip Utama** | `scripts/exp006/run_exp006_b4_ad1.py` (menangani `B4+AD1` & `AD3` secara simetris) |

---

## 5. Spesifikasi Implementasi, Gerbang `smoke_test_exp006.py`, & Estimasi Komputasi

### 5.1 Struktur Direktori Target & Paket Skrip Aditif (Saat Disahkan)
- **Direktori skrip baru:** `F:\SkripsiIndo\casting_product_anomaly_detection\scripts\exp006\` (mengimpor helper `EXP004`/`EXP005` secara *read-only*):
  - `exp006_core.py` (ekstraktor, `minimax_greedy_coreset_with_indices` JL `cpu` `seed=42`, `build_matched_capacity_bank`, `generate_capacity_control_specs`, segmentasi masker & zona)
  - `build_exp006_manifests.py` (split `base330`/`adapt20`, audit tumpang tindih & graf, *provenance* masker)
  - `smoke_test_exp006.py` (gerbang pra-eksekusi wajib §5.2)
  - `run_exp006_calibration.py` (Blok 1)
  - `run_exp006_capacity_control.py` (Blok 2)
  - `run_exp006_anchor_rotation.py` (Blok 3)
  - `run_exp006_b4_ad1.py` (Blok 4 — `B4+AD1` & `AD3` simetris Skema A & B)
  - `analyze_exp006_results.py` (bootstrap klaster graf, Holm–Bonferroni, tabel & figur abstrak bebas citra turunan)
- **Direktori eksperimen baru:** `F:\SkripsiIndo\casting_product_anomaly_detection\experiments\007_exp006_mechanistic_b4_v1\` dengan subdirektori `protocol/`, `configs/` (`config_exp006.yaml`), `manifests/`, `checkpoints/`, `scores/`, `tables/`, `figures/`, `logs/`.

### 5.2 Spesifikasi Gerbang Wajib `smoke_test_exp006.py` (Sebelum `LOCKED_MARGINS_EXP006.json` & Sebelum `test.csv`)

Eksekusi penuh `EXP006` **DILARANG** dimulai sebelum `smoke_test_exp006.py` lulus **100% seluruh asersi berikut secara berurutan** (*hard fail* pada setiap pelanggaran):

1. **Asersi Anti-Leakage Keras:** Irisan `image_id`, `sha256`, dan `decoded_pixel_hash` antara seluruh himpunan non-uji (`train_base_330`, `train_adapt_20`, `val_adapt_pool`, `val_calib_holdout`) dan `test.csv` bernilai **tepat `0`**; irisan antara `train_base_330` dan `train_adapt_20` bernilai **tepat `0`**.
2. **Asersi Integritas Input & Checkpoint:** Verifikasi SHA-256 `blok2_B4_Mbest_layer3_K5000.pt == 5ae4cc648a3f91bfff03f6bc9076e4f507cb00d73c69a178e7941b97612d28a4`, dan penulisan `manifests/INPUT_HASHES_BEFORE.json` atas seluruh input *read-only* (`data/splits/*`, checkpoint baseline `EXP001`/`EXP004`, `group_membership.csv`).
3. **Asersi Determinisme Device PyTorch (JL 128-d `cpu`):** Dua kali pemanggilan beruntun `minimax_greedy_coreset_with_indices` menggunakan `torch.Generator(device="cpu").manual_seed(42)` lalu transfer ke GPU harus menghasilkan indeks dan matriks anchor **identik *bitwise***.
4. **Asersi Ulang QC Masker Bodi & Tertil Radial `r1/r2` (Wajib Sebelum Mengunci `LOCKED_MARGINS_EXP006.json`):**
   - Jalankan pipeline segmentasi masker terkunci (§4.3) pada `reference_1.00` untuk `train_base_330` dan `train_350`, lalu tegaskan secara terprogram:
     - **`train_base_330`:** tepat **`330/330`** lolos QC (`corner_occupancy == 0` untuk seluruh 330 citra, `area_frac ∈ [0.10, 0.80]`), dan tertil radial berbobot seragam per citra cocok dalam toleransi `<= 1e-4` terhadap konstanta terkunci: **`r1 = 0.5817`**, **`r2 = 0.8413`**.
     - **`train_350`:** tepat **`350/350`** lolos QC (`corner_occupancy == 0` untuk seluruh 350 citra, `area_frac ∈ [0.10, 0.80]`), dan tertil radial berbobot seragam per citra cocok dalam toleransi `<= 1e-4` terhadap konstanta terkunci: **`r1 = 0.5817`**, **`r2 = 0.8414`**.
   - Setiap kegagalan QC masker (`< 330/330` atau `< 350/350`) atau deviasi `|r1 - r1_locked| > 1e-4` / `|r2 - r2_locked| > 1e-4` **wajib membatalkan proses sebelum penulisan `manifests/LOCKED_MARGINS_EXP006.json`** dan sebelum eksekusi GPU penuh.
5. **Asersi Stabilitas VRAM & Gerbang Waktu:** Uji 2 siklus ekstraksi/penskoran kecil dengan `vram_cycle_drift == 0`, puncak VRAM `< 4096 MiB`, dan proyeksi durasi total selaras anggaran `2,3–4,2 jam` GPU.
6. **Urutan Penguncian `manifests/LOCKED_MARGINS_EXP006.json`:** Hanya setelah butir 1–5 lulus 100%, bangun `M0_330`/`M1_330`/`B4_330` dari `train_base_330`, skor `val_calib_holdout` (60) pada `reference_1.00`, hitung $\delta_A = \delta_G = 0{,}50 \times \text{IQR}_{\text{val60}}$, lalu tulis dan bekukan `manifests/LOCKED_MARGINS_EXP006.json` (memuat nilai Skema B terkunci `0.0371` / `0.0487` / `0.0415`, nilai Skema A `base_330` hasil hitung, $\varepsilon = 0{,}0200$, serta hasil asersi QC masker `330/330` & `350/350` dan `r1/r2`) **sebelum fungsi apa pun membaca `test.csv`**.

### 5.3 Estimasi GPU dan VRAM Terkonsolidasi (RTX 3050 Laptop 6 GB)

| Komponen | Estimasi Waktu | Estimasi VRAM | Catatan Teknis |
| :--- | ---: | ---: | :--- |
| Blok 1: skor 60 holdout target-shifted, 5 kondisi + $\mathcal{C}_6$ | `5–10 menit` GPU | `< 1,5 GB` | Semua bank relevan, tanpa training |
| Blok 2: kontrol `330+20` + `350+20`, build `base330` M0/M1/B4, 3 lengan + `cross_clip` | `35–60 menit` GPU | `< 2,5 GB` | Rebuild statistik `M1_330`/`B4_330` |
| Blok 3: masker + zona + `S_global`/`S_same-zone` + permutasi (`B=1.000`) | `25–50 menit` GPU + `5–10 menit` CPU | `< 2,5 GB` | Tanpa `np.rot90` |
| Blok 4a: `AD3` Skema B, 5 target termasuk `b1.10`, `n=5/10/20` `s42` | `15–30 menit` GPU | `< 2,5 GB` | 15 bank + evaluasi |
| Blok 4b: `AD3` Skema A-Terkontrol `330+20` termasuk `b1.10` | `25–45 menit` GPU | `< 2,5 GB` | `s42` `n=5/10/20` + `s100/2026` `n=20` |
| Blok 4c: `B4+AD1` Skema A & B, 5 target termasuk `b1.10` | `35–65 menit` GPU | `< 2,5 GB` | `layer3` 1.024-d |
| Analisis statistik, bootstrap klaster, Holm, tabel, figur abstrak | `5–15 menit` CPU | — | Tanpa GPU |
| **Total Realistis** | **`±2,3–4,2 jam` GPU + `10–25 menit` CPU** | **Puncak `< 2,5 GB` (`< 4096 MiB`)** | Wajib lulus `smoke_test_exp006.py` terlebih dulu |

---

## 6. Tata Kelola Wajib, Imutabilitas, Kepatuhan `CC BY-NC-ND 4.0`, & Batas Klaim

1. **Gerbang Otorisasi Sebelum Run GPU:** `EXP006` **dilarang** dijalankan pada GPU sebelum (a) peneliti menerbitkan otorisasi eksplisit bertanggal, (b) `EXP006_PROTOCOL_v1.md` disalin ke `experiments/007_exp006_mechanistic_b4_v1/protocol/EXP006_PROTOCOL_v1.md` bersama `configs/config_exp006.yaml` yang 100% selaras, dan (c) `smoke_test_exp006.py` lulus penuh.
2. **Audit Imutabilitas & Pembaruan Registri Ber-*Backup*:**
   - Wajib menerbitkan `manifests/INPUT_HASHES_BEFORE.json`, `manifests/INPUT_IMMUTABILITY_AUDIT.json`, dan `manifests/SHA256_MANIFEST.json`.
   - Dilarang memodifikasi `experiments/001_*`–`006_*`, `scripts/exp004/`, `scripts/exp005/`, `data/splits/`, `src/`, `Lab/research_continuation/`, `research_reanalysis/`, maupun riwayat Git.
   - Setelah `EXP006` disetujui dan selesai dieksekusi, pembaruan `RESEARCH_STATUS.md`, `RESEARCH_SCOPE_REGISTRY.json`, dan daftar artefak aktif `RESEARCH_SCOPE.md` **wajib disertai *backup* isi awal**; artefak MVTec lokal tetap berstatus `HISTORICAL`.
3. **Kepatuhan Lisensi `CC BY-NC-ND 4.0`:**
   - Eksekusi lokal patuh riset akademik non-komersial.
   - **Dilarang keras** mendistribusikan, mengunggah, atau melampirkan ke naskah publik citra `casting_512x512` mentah, citra tergeser iluminasi, *crop* patch, maupun citra ber-*overlay* *heatmap*/panah korespondensi.
   - Seluruh visualisasi laporan dan publikasi dibatasi pada **koordinat grid `(row, col)`, matriks transisi zona $4\times 4$, tabel agregat metrik, dan diagram skematik abstrak**.
4. **Disiplin Anti-*Overclaim*:**
   - Wajib mencantumkan label **"Evaluasi Diagnostik-Eksploratori Mekanistik pada *Previously Exposed Test Set* ($n = 870$)"**.
   - Dilarang mengklaim validasi konfirmatori *untouched*, jaminan FPR populasi *high-probability*, lokalisasi piksel cacat (tanpa masker cacat), batas informasi universal semua detektor, validasi pencahayaan optik pabrik nyata, atau akurasi deteksi multi-objek YOLO.
