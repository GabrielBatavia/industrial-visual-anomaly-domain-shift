# DRAF NASKAH SKRIPSI S1 (VERSI 1 — BERBASIS BUKTI TERAUDIT `EXP001`–`EXP004`)

> **STATUS NASKAH:** `DRAF PENULISAN AWAL v1 — MENUNGGU REVIEW & PENGESAHAN DOSEN PEMBIMBING (PAK ROSA)`  
> **Tanggal Penyusunan:** 18 Desember 2026  
> **Peringatan Tata Kelola (`F:\SkripsiIndo\AGENTS.md`):**  
> 1. **Judul Skripsi dan Rumusan Masalah Formal belum disahkan secara resmi** oleh pembimbing/program studi; redaksi di bawah ini adalah **judul kerja (*working title*)** berbasis `THESIS_RESEARCH_ALIGNMENT_ID.md` dan bukti teraudit `EXP001`–`EXP004`.  
> 2. Seluruh hasil pengujian `test.csv` ($n = 870$) berstatus **"Evaluasi Diagnostik-Eksploratori pada *Previously Exposed Test Set*"**, bukan validasi konfirmatori *untouched* dan bukan jaminan performa produksi.  
> 3. Usulan eksperimen lanjutan `EXP005` (*Limited-Normal-Sample Memory Bank Adaptation*, 5/10/20 citra normal) **belum dieksekusi** dan disimpan terpisah di `docs/proposals/exp005_memory_bank_adaptation_v1/`, serta dirujuk pada Bab V sebagai saran penelitian lanjutan.

---

## Halaman Sampul (Placeholder Administratif)

- **Judul Kerja (*Working Title — Belum Disahkan Pembimbing*):**  
  *Analisis Ketahanan Fotometrik, Mitigasi Pra-Pemrosesan, dan Studi Ablation Simplified PatchCore pada Deteksi Anomali Visual Produk Cor*  
  *(Alternatif ringkas sesuai `THESIS_RESEARCH_ALIGNMENT_ID.md`: Analisis Ketahanan Deteksi Anomali Visual Berbasis Representasi Fitur terhadap Variasi Fotometrik Citra)*
- **Nama Penulis:** `[DIISI PENELITI]`
- **NIM:** `[DIISI PENELITI]`
- **Program Studi / Fakultas / Universitas:** `[DIISI PENELITI]`
- **Dosen Pembimbing:** Pak Rosa `[NAMA LENGKAP & GELAR DIISI PENELITI]`
- **Tahun:** 2026

---

## Abstrak (Bahasa Indonesia)

Inspeksi visual otomatis pada komponen cor logam (*submersible pump impeller*) menghadapi tantangan ketimpangan kelas ekstrem dan kemunculan jenis cacat baru, sehingga pendekatan deteksi anomali berbasis sampel normal murni (*normal-only*) seperti PatchCore menjadi alternatif penting. Namun, kinerja pemeringkatan (*Area Under ROC Curve*, AUROC) yang tinggi pada kondisi pencitraan statis tidak otomatis menjamin keandalan keputusan operasional pada ambang batas tetap ($\tau$) saat citra mengalami variasi pencahayaan. Penelitian ini melakukan karakterisasi empiris berpasangan, evaluasi mitigasi pra-pemrosesan fotometrik, studi *ablation* arsitektur, serta pemrofilan biaya komputasi terhadap satu pipeline ***Simplified PatchCore*** (`wide_resnet50_2` beku, `layer2+layer3`, kapasitas bank memori $K = 5.000$, skor 1-NN $L_2$ murni) pada koleksi tidak teraugmentasi **`casting_512x512`** (1.300 citra: latih 350 normal, validasi 80 normal untuk kalibrasi $\tau$ persentil ke-95, uji 870 = 89 normal dan 781 defek; seluruh hasil uji berlabel evaluasi diagnostik-eksploratori pada *previously exposed test set*).

Pada kondisi bersih asli (`reference_1.00`, `EXP001`–`AUDIT002`), baseline beku (`M0`, $\tau = 2.3677$) mencapai AUROC `0.99734`, FNR `0.77%`, dan FPR `11.24%` (`Balanced Accuracy` `0.9400`) dengan reproduktibilitas *memory bank* identik secara *bitwise*. Investigasi bias (`EXP002`) mengungkap bahwa citra normal bawaan dataset lebih terang signifikan dari defektif ($+10{,}40$ tingkat keabuan, $d = 1.186$). Di bawah 15 kondisi perturbasi fotometrik digital (`EXP003` & Reanalisis Final 12 Desember 2026), kegagalan operasional muncul sebagai ledakan FPR asimetris melalui dua rezim: peredupan non-saturasi (`brightness_0.60`: $\Delta\text{FPR} = +32.58\text{ pp}$, CI 95% `[22.47, 42.70]` pp; AUROC `0.99623`) tanpa memerlukan *hard clipping*, serta saturasi *highlight clipping* dan amplifikasi kontras (`brightness_1.25/1.40`, `contrast_1.30`: FPR `100.00%`, AUROC turun hingga `0.4254`). Pada `EXP004` (diaudit independen berstatus `PASS WITH NOTES`), penyelarasan *global z-score* (`M1`) menurunkan FPR rata-rata 15 kondisi dari `38.13%` (`M0`) menjadi `24.42%` (AUROC `0.9055 -> 0.9390`; `reference_1.00` FPR `11.24% -> 2.25%`, FNR `1.15%`) tanpa kenaikan FNR signifikan pasca-Holm ($p_{\text{Holm}} \ge 0.547$), sedangkan `M2` (*foreground-masked*) gagal di kondisi gelap (153 *fallback* di `brightness_0.60`, FPR rata-rata `45.69%`) dan `M3` (CLAHE) merusak tekstur anomali (AUROC rata-rata turun ke `0.8700`, FNR `1.57%`). Namun, `M1` tetap kolaps pada saturasi tinggi (`brightness_1.25/1.40` FPR `97.75%`/`100.00%`, `contrast_1.30` `93.26%`), yang menunjukkan batas fisik hilangnya sinyal masukan akibat *clipping*. Studi *ablation* pada 9 kondisi terkunci menunjukkan fitur `layer3` tunggal paling tahan pergeseran (`B4: M1+layer3+K5000` secara deskriptif mencapai FPR rata-rata `24.09%` dan AUROC `0.9558`), sementara pembobotan densitas lokal `b=9` tidak memberikan perbaikan signifikan pasca-kalibrasi ulang $\tau$ (`0` kontras normal signifikan pasca-Holm). Profil biaya komputasi tahap-2 PatchCore RoI terisolasi pada RTX 3050 Laptop 6GB (bukan akurasi multi-objek YOLO) menunjukkan latensi median `N=10` *batched* `K=5.000` sebesar `325.84 ms` (`M0`, speedup `1.22x`) dan `435.00 ms` (`M1`) dengan puncak VRAM `716.74 MiB` *allocated* (`932.0 MiB` *reserved*). Peringkat keunggulan `M1` stabil di seluruh kebijakan $\tau$ (`p90`–`p99`, 2.000 *bootstrap* validasi) dan skenario eksklusi *repeated-capture* (`S0`, `S3a`, dan `S3b` indikatif dengan 25 normal).

**Kata Kunci:** deteksi anomali visual, produk cor, *Simplified PatchCore*, variasi fotometrik, *highlight clipping*, mitigasi pra-pemrosesan, studi *ablation*.

---

## *Abstract* (English)

Automated optical inspection of cast metal components (submersible pump impellers) faces extreme class imbalance and unseen defect types, motivating normal-only unsupervised anomaly detection methods such as PatchCore. However, high threshold-free ranking performance (AUROC) under static imaging conditions does not guarantee stable operational decisions at a frozen source-calibrated threshold ($\tau$) under photometric shifts. This thesis presents a reproducible, audited empirical characterization, preprocessing mitigation evaluation, architectural ablation, and computational cost profiling of a ***Simplified PatchCore*** pipeline (frozen ImageNet-1K `wide_resnet50_2`, `layer2+layer3`, fixed memory bank capacity $K = 5{,}000$, pure 1-NN $L_2$ scoring) on the unaugmented **`casting_512x512`** collection (1,300 images: 350 normal train, 80 normal validation for 95th-percentile $\tau$ calibration, and 870 test images comprising 89 normal and 781 defective samples; all test-set evaluations are explicitly labeled as diagnostic-exploratory on a previously exposed test set).

Under clean reference conditions (`reference_1.00`, `EXP001`–`AUDIT002`), the frozen baseline (`M0`, $\tau = 2.3677$) achieved `0.99734` AUROC, `0.77%` FNR, and `11.24%` FPR (`0.9400` Balanced Accuracy) with bitwise-reproducible memory bank construction. Observational bias analysis (`EXP002`) revealed that normal images are significantly brighter than defective images ($+10.40$ gray levels, Cohen's $d = 1.186$). Across 15 digital photometric perturbations (`EXP003` and Final Reanalysis), operational failures manifested as asymmetric FPR inflation via two regimes: non-saturating darkening (`brightness_0.60`: $\Delta\text{FPR} = +32.58\text{ pp}$, 95% CI `[22.47, 42.70]` pp; AUROC `0.99623`) without hard clipping, and highlight clipping/contrast amplification (`brightness_1.25/1.40`, `contrast_1.30`: `100.00%` FPR, AUROC collapsing to `0.4254`). In `EXP004` (independently audited as `PASS WITH NOTES`), global z-score alignment (`M1`) reduced 15-condition mean FPR from `38.13%` (`M0`) to `24.42%` (mean AUROC `0.9055 -> 0.9390`; reference FPR `11.24% -> 2.25%`, FNR `1.15%`) without Holm-significant FNR increases ($p_{\text{Holm}} \ge 0.547$), whereas foreground-masked alignment (`M2`) failed under darkening (153 fallbacks at `brightness_0.60`, mean FPR `45.69%`) and controlled CLAHE (`M3`) degraded surface defect cues (mean AUROC `0.8700`, FNR `1.57%`). Nevertheless, `M1` still collapsed under high saturation (`brightness_1.25/1.40` FPR `97.75%`/`100.00%`, `contrast_1.30` `93.26%`), demonstrating a physical information-loss boundary caused by clipping. A 9-condition locked ablation showed that `layer3` alone offered the strongest shift resilience (`B4: M1+layer3+K5000` descriptively reached `24.09%` mean FPR and `0.9558` mean AUROC), while local density reweighting (`b=9`) yielded no Holm-significant FPR improvement after $\tau$ recalibration. Isolated stage-2 PatchCore RoI latency/VRAM profiling on an RTX 3050 Laptop 6GB (distinct from multi-object YOLO accuracy) measured `N=10` batched `K=5,000` medians of `325.84 ms` (`M0`, `1.22x` speedup) and `435.00 ms` (`M1`), with peak VRAM `716.74 MiB` allocated (`932.0 MiB` reserved). `M1`'s ranking remained stable across $\tau$ policies (`p90`–`p99`, 2,000 validation bootstraps) and repeated-capture exclusion scenarios (`S0`, `S3a`, and indicative `S3b` with 25 normal images).

**Keywords:** visual anomaly detection, casting products, Simplified PatchCore, photometric shift, highlight clipping, preprocessing mitigation, ablation study.

---

## Struktur Berkas Draf Naskah (Daftar Isi Modular)

| Berkas | Isi Utama |
| :--- | :--- |
| [`00_INDEX_DAN_HALAMAN_DEPAN.md`](00_INDEX_DAN_HALAMAN_DEPAN.md) | Sampul draf, Abstrak (ID/EN), Daftar Isi, Daftar Tabel/Gambar, & Matriks Ketertelusuran Klaim |
| [`BAB_1_PENDAHULUAN.md`](BAB_1_PENDAHULUAN.md) | Latar Belakang, Rumusan Masalah (`RQ1`–`RQ4`), Batasan Lingkup, Tujuan, Kontribusi, Sistematika |
| [`BAB_2_TINJAUAN_PUSTAKA_DAN_LANDASAN_TEORI.md`](BAB_2_TINJAUAN_PUSTAKA_DAN_LANDASAN_TEORI.md) | Tinjauan Penelitian Terdahulu (Tabel 2.1), Cacat Cor, *Normal-Only Learning*, *Simplified PatchCore*, Pergeseran Fotometrik & Mitigasi, Metrik & Statistik Berpasangan |
| [`BAB_3_METODOLOGI_PENELITIAN.md`](BAB_3_METODOLOGI_PENELITIAN.md) | Alur Penelitian Berversi (Gambar 3.1), Dataset & Split (Tabel 3.1), Implementasi & Audit, Desain `EXP002`–`EXP003` & Phase 1/2, Desain `EXP004` Blok 1–3 (Tabel 3.2), Protokol Statistik & Lingkungan |
| [`BAB_4_HASIL_DAN_PEMBAHASAN.md`](BAB_4_HASIL_DAN_PEMBAHASAN.md) | Baseline `EXP001`/`AUDIT002`, Bias `EXP002`, Uji Stres `EXP003` & Mekanisme Phase 1/2 (Tabel 4.1), Mitigasi Blok 1 (Tabel 4.2–4.3), Ablation Blok 2 (Tabel 4.4), Latensi/VRAM Blok 3 (Tabel 4.5), Sensitivitas $\tau$ & *Repeated-Capture* (Tabel 4.6), Sintesis & Keterbatasan |
| [`BAB_5_KESIMPULAN_DAN_SARAN.md`](BAB_5_KESIMPULAN_DAN_SARAN.md) | Kesimpulan Proporsional (`RQ1`–`RQ4`) dan Saran/Penelitian Lanjutan (termasuk rancangan `EXP005`) |
| [`DAFTAR_PUSTAKA.md`](DAFTAR_PUSTAKA.md) | 12 Referensi Primer Terverifikasi (gaya APA 7th, 0 sitasi yatim, 0 halusinasi referensi) |

---

## Matriks Kepatuhan Audit & Ketertelusuran Bukti Utama

| Poin Audit / Disiplin Klaim | Sumber Bukti Teraudit | Status Kepatuhan di Draf v1 |
| :--- | :--- | :--- |
| Label *Previously Exposed Test Set* pada seluruh hasil `EXP003`–`EXP004` | `RESEARCH_DECISION_LOG_02.md`, `AUDIT_EXP004_2026-12-18.md` §3B.1 | **TERPENUHI** (Bab I, III, IV, V, Abstrak) |
| Isolasi label Blok 3 (tahap-2 PatchCore RoI; BUKAN akurasi multi-objek YOLO) | `EXP004_PROTOCOL_v1.md` §6, `AUDIT_EXP004_2026-12-18.md` §3B.2 | **TERPENUHI** (Bab I, III, IV §4.6, V, Abstrak) |
| Koreksi angka §7.2 *bootstrap* $\tau$ (`0.3936/0.2534/0.4690/0.3124` untuk 15 kondisi vs `0.1174/0.0328/0.0702/0.0752` untuk `reference_1.00`) | `AUDIT_EXP004_2026-12-18.md` §2.1 & §3B.3 | **TERPENUHI** (Bab IV Tabel 4.6 & §4.7.1, Bab V) |
| Koreksi jumlah kondisi penambahan error defek `M1` vs `M0` (`12` kondisi, 0 signifikan pasca-Holm) | `AUDIT_EXP004_2026-12-18.md` §2.2 | **TERPENUHI** (Bab IV §4.4.1) |
| Pernyataan jujur cakupan `9/15` kondisi Blok 2 dan `S3b` (`25` normal indikatif) | `AUDIT_EXP004_2026-12-18.md` §3B.4 | **TERPENUHI** (Bab I §1.3, III §3.5.2, IV §4.5 & §4.7.2, V) |
| Pemisahan *Simplified PatchCore*, `casting_512x512` (CC BY-NC-ND 4.0), & isolasi MVTec lokal historis | `AGENTS.md`, `RESEARCH_SCOPE.md`, `AUDIT_EXP004_2026-12-18.md` §3B.5 | **TERPENUHI** (Bab I–V) |
| Judul & RQ ditandai belum disahkan pembimbing; `EXP005` di Bab V (*Future Work*) | `AGENTS.md`, `docs/proposals/exp005_memory_bank_adaptation_v1/` | **TERPENUHI** (Halaman Depan, Bab I, Bab V §5.2) |
