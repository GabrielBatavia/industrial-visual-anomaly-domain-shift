# RESEARCH DECISION LOG — FASE EKSPERIMEN LANJUTAN, PENULISAN, & AUDIT SIDANG (DECISION LOG 03)
**Proyek:** Deteksi Anomali Visual Produk Cor (*Industrial Casting Anomaly Detection*)  
**Lingkup Aktif:** Kaggle Casting Product (`casting_512x512`), *Simplified/Modified PatchCore* (`F:\SkripsiIndo\casting_product_anomaly_detection\`)  
**Periode Tercakup:** 18–19 Desember 2026 (melanjutkan [RESEARCH_DECISION_LOG_02.md](file:///F:/SkripsiIndo/casting_product_anomaly_detection/docs/RESEARCH_DECISION_LOG_02.md))  

---

## Keputusan Lanjutan 8 (18 Des 2026): Eksekusi `EXP004` (Mitigasi Pra-Pemrosesan & Ablation `b=9`) serta Audit QA
- **Keputusan:** Menjalankan `EXP004` untuk menguji mitigasi *zero-shot* berbasis pra-pemrosesan fotometrik (`M1` CLAHE/normalisasi) dan *ablation* `density reweighting` ($b=9$, `B4` `layer3`), lalu menguncinya dengan audit independen **Auditor QA**.
- **Alasan:** `EXP002`–`EXP003` membuktikan kerapuhan *Simplified PatchCore* terhadap pergeseran pencahayaan. `EXP004` menunjukkan `M1` efektif pada `brightness_0.60` dan `brightness_1.10`, serta menghasilkan temuan negatif terukur pada `b=9`, namun tetap gagal pada kondisi saturasi tinggi (`contrast_1.30`, `brightness_1.25`, `brightness_1.40`) akibat *highlight clipping* (*many-to-one*).
- **Artefak & Audit:** [AUDIT_EXP004_2026-12-18.md](file:///C:/Users/GabrielBatavia/OpenBot/Shared/AUDIT_EXP004_2026-12-18.md).

## Keputusan Lanjutan 9 (18 Des 2026): Eksekusi `EXP005`, Nota Errata Aditif, dan Integrasi Naskah `v1.1`
- **Keputusan:** Menjalankan `EXP005` (`EXP005_MEMORY_BANK_ADAPTATION_v1`) sebagai *Simulasi Adaptasi Terkontrol — Previously Exposed Test Set* ($n=870$) dengan varian `AD1` (*append*), `AD2` (*coreset* $K=5.000$), dan `AD3` (`M1 + append`) untuk $n=5, 10, 20$ citra normal adaptasi, pemisahan evaluasi `T1_tau_frozen` vs `T2_tau_recal`, *guardrail* FNR, serta benchmark latensi/VRAM Tahap-2 RoI terisolasi (bukan YOLO).
- **Alasan:** Menguji apakah penambahan sampel normal terbatas pada *memory bank* beku dapat memulihkan ketahanan fotometrik pada kondisi yang gagal di `EXP004` tanpa melatih ulang *backbone*.
- **Tindak Lanjut Audit & Errata:**
  - **Auditor QA** ([AUDIT_EXP005_2026-12-18.md](file:///C:/Users/GabrielBatavia/OpenBot/Shared/AUDIT_EXP005_2026-12-18.md)) memberi verdict `PASS WITH NOTES` (`0` masalah kritis; `4` catatan redaksi laporan).
  - **researcherLab** menerbitkan nota errata aditif [EXP005_ERRATA_2026-12-18.md](file:///F:/SkripsiIndo/casting_product_anomaly_detection/experiments/006_exp005_memory_bank_adaptation_v1/EXP005_ERRATA_2026-12-18.md) tanpa mengubah berkas beku maupun `SHA256_MANIFEST.json` (`288/288` cocok).
  - **researcherP** mengintegrasikan alur 3 tahap utuh (`EXP001`–`EXP005`) beserta koreksi errata ke `docs/thesis_draft_v1/` (`v1.0` $\to$ `v1.1`), yang diaudit **Auditor QA** ([AUDIT_THESIS_DRAFT_V1_1_2026-12-18.md](file:///C:/Users/GabrielBatavia/OpenBot/Shared/AUDIT_THESIS_DRAFT_V1_1_2026-12-18.md): `PASS WITH NOTES`, `4` catatan minor non-pemblokir).

## Keputusan Lanjutan 10 (19 Des 2026, Dini Hari): Penggantian Template & Penyusunan `PROPOSAL_SKRIPSI_v1.docx`
- **Keputusan:** Menghentikan pembahasan template keliru (`-TI- Template Proposal Magang Semester 7.docx`), menyimpan template resmi Polinema di [Template PROPOSAL -PENELITIAN- SKRIPSI 2020 v3.2.docx](file:///F:/SkripsiIndo/casting_product_anomaly_detection/docs/templates/Template%20PROPOSAL%20-PENELITIAN-%20SKRIPSI%202020%20v3.2.docx), menyusun rencana pemetaan ([PROPOSAL_SKRIPSI_MAPPING_PLAN_2026-12-19.md](file:///C:/Users/GabrielBatavia/OpenBot/Shared/PROPOSAL_SKRIPSI_MAPPING_PLAN_2026-12-19.md)), lalu membuat salinan kerja di [PROPOSAL_SKRIPSI_v1.docx](file:///F:/SkripsiIndo/casting_product_anomaly_detection/docs/proposal_skripsi_v1/PROPOSAL_SKRIPSI_v1.docx).
- **Alasan:** Proposal skripsi wajib memakai format resmi Jurusan Teknologi Informasi Polinema (BAB I–IV Jadwal Penelitian + Daftar Pustaka APA 7th) dengan sudut pandang rencana prospektif tanpa membocorkan hasil eksperimen akhir, serta menjaga identitas/nama dosen yang belum dikonfirmasi dalam tag eksplisit `[ISI: ...]`.
- **Audit Awal Proposal:** **Auditor QA** ([AUDIT_PROPOSAL_SKRIPSI_V1_2026-12-19.md](file:///C:/Users/GabrielBatavia/OpenBot/Shared/AUDIT_PROPOSAL_SKRIPSI_V1_2026-12-19.md)) memberi verdict `PASS WITH NOTES` (`4` catatan minor format/metadata/APA).

## Keputusan Lanjutan 11 (19 Des 2026, Siang): Tinjauan Adversarial Penguji (`TAHAN`) & Re-analisis *Read-Only* `FNR@FPR<=5%/10%`
- **Konteks & Masalah yang Ditemukan Penguji:** Meskipun **Dospem** semula menilai paket cukup kuat untuk maju dengan revisi ringan, tinjauan adversarial **Penguji** ([REVIEW_PENGUJI_ADVERSARIAL_2026-12-19.md](file:///C:/Users/GabrielBatavia/OpenBot/Shared/REVIEW_PENGUJI_ADVERSARIAL_2026-12-19.md)) menetapkan status **`TAHAN / REVISI WAJIB SEBELUM SIDANG`** karena **2 temuan kritis**:
  1. ***Calibration-Domain Mismatch* `T2_tau_recal` & *Guardrail* FNR Semu:** `T2` mengkalibrasi $\tau$ pada `validation.csv` bersih (`reference_1.00`), bukan distribusi target. Verifikasi langsung terhadap `exp005_test_scores.npz` menunjukkan *guardrail* `FNR <= 1.66%` (`0/340`) hanya bertahan selama FPR target masih `49%–81%`; pada titik operasi layak (`FPR 5%` domain target), `FNR@FPR5%` melonjak ke `23.82%` (`AD3 b1.25`) dan `38.16%` (`AD3 b1.40`), sehingga hanya `AD3 contrast_1.30` yang lolos (`2.82%`).
  2. **Diskontinuitas `B4` $\to$ `AD3` & Kontradiksi Proposal:** Pemenang Blok 2 `EXP004` (`B4`: `M1 + layer3`) tidak dilanjutkan ke `EXP005` tanpa penjelasan, dan `PROPOSAL_SKRIPSI_v1.docx` bernada prospektif (`2026/2027`) tetapi masih mengunci detail *post-hoc* `EXP004`–`EXP005`.
- **Keputusan (Disepakati Dospem & Pengguna):** Tidak menjalankan eksperimen/training model baru; menugaskan **researcherLab** melakukan **re-analisis *read-only*** atas skor tersimpan `exp005_test_scores.npz` untuk menghitung `FNR@FPR<=5%` dan `FNR@FPR<=10%` (definisi ketat `4.49%/8.99%` dan pembanding linear `p95/p90`), sekaligus memverifikasi angka `3-seed tie` (`0.896% = 7/781`) dan `S3b`.
- **Artefak Re-analisis:** [REANALYSIS_EXP005_FNR_AT_FPR_2026-12-19.md](file:///F:/SkripsiIndo/casting_product_anomaly_detection/experiments/006_exp005_memory_bank_adaptation_v1/reanalysis_fnr_at_fpr/REANALYSIS_EXP005_FNR_AT_FPR_2026-12-19.md) (salinan di `Shared`), `exp005_fnr_at_fpr_operating_points.csv`, `exp005_fnr_at_fpr_summary_by_n_seed.csv`, `exp005_verification_checks.json`.

## Keputusan Lanjutan 12 (19 Des 2026, Siang): Revisi Naskah `v1.2` & Proposal Prospektif $\to$ Audit QA (`PASS`) & Putusan Akhir Penguji (`LAYAK MAJU`)
- **Keputusan:** **researcherP** merevisi naskah skripsi ke **`v1.2`** (`docs/thesis_draft_v1/`) dan membersihkan detail *post-hoc* pada **`PROPOSAL_SKRIPSI_v1.docx`** (beserta regenerasi diagram `gambar_3_1` & `gambar_3_2`).
- **Alasan & Isi Revisi Kunci:**
  - Pada **`v1.2`**: menambahkan `Tabel 4.9` (`FNR@FPR<=5%/10%`) dan transparansi *calibration-domain mismatch*, membuktikan batas *highlight clipping* memakai lonjakan `FNR@FPR5%`, menjelaskan penguncian basis 1536-d (`M1`) di `EXP005` sambil mencatat `B4 + AD1` sebagai celah terbuka, melengkapi kualifikasi latensi Blok B (`56.5%` CPU NumPy/PIL; *jitter* antar-sesi `+41.28 ms`), angka `S3b` (`AD3 c1.30 T2 36.00%`), penjelasan `M0 ref 11.24%`, koreksi `3-seed tie` `0.896%`, alasan operasional pabrik `T1 vs T2` di `§3.6.2`, dan `4/4` catatan minor `v1.1`.
  - Pada **`PROPOSAL_SKRIPSI_v1.docx`**: mengganti penamaan/parameter *post-hoc* menjadi kandidat prospektif, menambah alasan operasional `T1 vs T2` (`§3.5`) & opsi judul ringkas untuk Prof. Rosa, menghapus `4` karakter `*` Markdown di `§2.2.4`, menyelaraskan APA 7th, membersihkan metadata `2020`, dan mengaktifkan `updateFields=true`.
- **Hasil Audit & Sidang Ulang:**
  - **Auditor QA** ([AUDIT_REVISI_V1_2_DAN_PROPOSAL_2026-12-19.md](file:///C:/Users/GabrielBatavia/OpenBot/Shared/AUDIT_REVISI_V1_2_DAN_PROPOSAL_2026-12-19.md)): **PASS** (`max_diff <= 4.98e-10`, imutabilitas `100/100` `EXP004` dan `288/288` `EXP005` terjaga).
  - **Penguji** ([REVIEW_ULANG_PENGUJI_V1_2_2026-12-19.md](file:///C:/Users/GabrielBatavia/OpenBot/Shared/REVIEW_ULANG_PENGUJI_V1_2_2026-12-19.md)): **LAYAK MAJU / LULUS BERSYARAT ADMINISTRATIF**, dengan syarat melengkapi `19` tag `[ISI: ...]`, pengesahan judul Prof. Rosa, menghapus catatan opsi judul di sampul, memperbaiki salah ketik `"berdukungan"` di `3.4`, serta menegaskan saat sidang bahwa `tau_target` pada `Tabel 4.9` adalah titik operasi *oracle* diagnostik (bukan ambang siap produksi tanpa sampel validasi target `n > 20`).

## Keputusan Lanjutan 13 (19 Des 2026, Malam): Pengiriman Draf Proposal ke WhatsApp & Pembakuan Log Kronologis
- **Keputusan:** Mengirimkan `PROPOSAL_SKRIPSI_v1.docx` melalui **Wa kurir** ke grup WhatsApp `"Batavia sensei"` (`19 Des 2026`, `20.33 WIB`), dan menerbitkan `RESEARCH_DECISION_LOG_03.md` secara aditif.
- **Alasan:** Memastikan seluruh riwayat keputusan, revisi `v1 -> v1.1 -> v1.2`, re-analisis `FNR@FPR<=5%/10%`, dan penyesuaian proposal dari masukan **Dospem**, **Penguji**, dan **Auditor QA** terdokumentasi runtut dalam satu berkas agar mudah ditelusuri di akhir penyusunan skripsi.

## Keputusan Lanjutan 14 (19 Des 2026, Malam): Diskusi Strategis Multi-Agen (Lima *Blind Spot* Teoritis & Tiga Opsi Pengembangan Pasca-`v1.2`)
- **Konteks:** Setelah `v1.2` dinyatakan `LAYAK MAJU` (Keputusan Lanjutan 12) dan draf proposal dikirim ke WhatsApp (Keputusan Lanjutan 13), tim menggelar diskusi strategis **read-only** untuk mencari *blind spot* teoritis selagi tenggat masih panjang. **Nol** berkas di `F:\SkripsiIndo` diubah dan **nol** eksperimen/training/inferensi/bank reconstruction baru dijalankan sepanjang rangkaian ini.
- **Alur diskusi:** `researcherP` $\to$ `ResearcherE` (Jalur A: teori) + `researcherLab` (Jalur B: teknis) $\to$ **Dospem** (sintesis 3 opsi) $\to$ **Auditor QA** (tata kelola & lisensi) + **Penguji** (uji adversarial *fresh-eyes*).
- **Pertanyaan pemandu:** *Kapan anchor domain target benar-benar menyerap pergeseran iluminasi pada citra normal, dan kapan anchor yang sama justru menghapus bukti cacat atau menggagalkan kebijakan ambang bersama?*

### 14.1 Jalur A: Lima *Blind Spot* Teoritis (`ResearcherE`, diverifikasi `researcherP`)
| # | *Blind Spot* | Akar Matematis | Implikasi terhadap Klaim `v1.2` |
| :-: | :--- | :--- | :--- |
| **1** | Arah bawaan (*monotone shrinkage*) efek `append` bank memori | Untuk metrik jarak dan $\tau$ tetap, $d(q, B \cup A) = \min(d(q,B), d(q,A)) \le d(q,B)$, sehingga skor maksimum per citra tidak pernah naik. | Kenaikan AUROC `AD1` informatif soal urutan, tetapi manfaat kecocokan domain **belum terisolasi** dari efek cakupan/kapasitas bank ($K=5.000 \to 7.048$). |
| **2** | Tukar-menukar bukti antar-zona pada bank global (*cross-location matching*) | Pencarian 1-NN bersifat global, sehingga *patch* cacat dapat cocok dengan *anchor* normal dari zona tepi/latar yang tidak setara fungsional. | Penurunan skor pada citra cacat bisa terjadi walau tekstur cacat masih terlihat; perlu uji posisi $\times$ iluminasi $\times$ adaptasi + kontrol permutasi label zona. |
| **3** | Aljabar pembatalan diri & *global-context coupling* pada `M1` | Z-score global atas $(\mu,\sigma)$ membuat hasil transformasi affine $x' = ax+b$ idealnya identik secara aljabar sebelum *clipping*. | Pemulihan `M1` di rezim non-*clipping* sebagian besar konsekuensi aljabar pra-pemrosesan, bukan ketahanan representasi CNN. |
| **4** | Distingsi *clipping* global vs hilangnya bukti lokal cacat (Blackwell) | Operasi *many-to-one* menjamin daya klasifikasi tidak melampaui citra asal, tetapi bisa setara bila intensitas terpotong berada di luar lokasi cacat. | FNR tinggi `AD3` (`24,20%–40,97%` ketat) belum mengukur batas informasi universal semua detektor; variabel kausalnya lokasi *clipping*. |
| **5** | Kelayakan kebijakan ambang tunggal pada aliran campuran (*joint feasibility*) | Irisan interval layak lintas kondisi $\bigcap_c [\tau_{\min}^{(c)}, \tau_{\max}^{(c)}]$ dapat kosong walau tiap kondisi lulus dengan ambangnya sendiri. | Ini masalah kelayakan kebijakan bersama (Neyman–Pearson), lebih fundamental daripada galat estimasi kuantil `p95` dari $n=20$. |

### 14.2 Tiga Koreksi Presisi Naskah `v1.2+` (`ResearcherE`, diverifikasi `researcherP`)
1. **Skema A vs Skema B:** tegaskan konsisten bahwa **Skema B menguji `AD1`**, sedangkan **`AD3` berjalan pada Skema A**.
2. **Pasangan FPR aktual `AD3 c1.30`:** bedakan eksplisit **`3,46%`** (batas empiris ketat `4/89 = 4,49%`) vs **`2,82%`** (persentil linear `p95`, FPR aktual `5/89 = 5,62%`), keduanya ditandai titik ROC diagnostik pada *previously exposed test set*.
3. **Klaim spasial cacat mikro/*pinhole* `B4` (`layer3`):** sampai ada anotasi lokasi cacat, nyatakan sebagai dugaan mekanistik resolusi spasial (`16x16` vs `32x32`), bukan bukti kausal terukur.

### 14.3 Jalur B: Lima Usulan Teknis (`researcherLab`)
| Prioritas | Usulan | Biaya | Catatan Kunci |
| :-: | :--- | :--- | :--- |
| 1 | Kalibrasi target-domain non-*oracle* (`val_calib_holdout`, `n=60`) | 0–2 jam GPU | Mengubah diagnostik *oracle* menjadi prosedur lapangan; estimator wajib dipraregistrasi. |
| 2 | Penutupan celah `B4 + AD1` dan `brightness_1.10` | 1,5–3 jam GPU | Risiko rendah bila protokol `EXP005` dibekukan identik; waspadai FNR spasial `layer3`. |
| 3 | Validasi eksternal lintas-dataset + lokalisasi piksel | 2–4 jam GPU | Lisensi campuran (`CC BY-NC-ND` vs `CC BY-NC-SA`) dan risiko *cherry-picking* kategori. |
| 4 | Mekanisme *highlight clipping* (kurva FNR vs fraksi piksel tersaturasi) | 1–3 jam GPU | Studi dosis-respons; grid wajib dipraregistrasi. |
| 5 | Kalibrasi sadar-grup (*repeated-capture*) & ukuran sampel efektif | < 15 menit CPU | Kandidat duplikat/komponen berulang; `S3b` menyisakan 25 normal uji. |

### 14.4 Sintesis Tiga Opsi & Status Tata Kelola (`Dospem` + `Auditor QA`)
| Opsi | Isi | Status Izin | Syarat & Risiko Utama |
| :--- | :--- | :--- | :--- |
| **Opsi 1A** (*zero-compute*) | Irisan Neyman–Pearson dari `exp005_test_scores.npz`, *bootstrap* sadar-grup `S3b`, 3 koreksi presisi `v1.2+` | **BOLEH LANGSUNG** (rekomputasi skor tersimpan + dokumen aditif) | Tidak perlu ubah `RESEARCH_SCOPE.md`; rawan salah klaim bila `S3b` ($n=25$) atau aturan *ties* tidak dikunci. |
| **Opsi 1B** (kalibrasi 60 *holdout*) | Kalibrasi $\tau$ non-*oracle* dari `val_calib_holdout` | **TERKUNCI** | `val_scores_float64.npz` belum punya skor target-shifted; butuh inferensi baru + protokol terkunci; keterhubungan *repeated-capture* (`51/60` broad ke `train`, `33/60` ke normal `test`). |
| **Opsi 2** (rekomendasi Dospem & Penguji, `EXP006`, ~2–4 jam GPU) | Opsi 1 + kontrol $K$-setara (`330 Base + 20 Adapt`), zona invarian-rotasi + permutasi, simetri `B4+AD1` & `AD3` termasuk `b1.10`, mitigasi *repeated-capture* | **TERKUNCI** | Wajib otorisasi eksplisit + protokol berversi praregistrasi + pembaruan `RESEARCH_STATUS.md` & registri; risiko *circular test-set overfitting* pada 870 citra *previously exposed* dan kepatuhan `CC BY-NC-ND 4.0`. |
| **Opsi 3** (target jurnal pasca-sidang) | Opsi 2 + anotasi cacat + intervensi Blackwell + dataset eksternal | **TERKUNCI** | Wajib pembaruan `RESEARCH_SCOPE.md` ber-*backup* (scope expansion + dataset acquisition); konflik lisensi bila aset digabung. |

### 14.5 Enam *Guardrail* Wajib `EXP006` (Putusan Penguji)
1. Praregistrasi **satu estimator kalibrasi primer** pada 60 `val_calib_holdout`; estimator lain hanya sensitivitas sekunder, varians diskret `n=60` dilaporkan jujur.
2. Kontrol $K$-setara berbasis *split* sumber identik (`330 Base + 20 Adapt`, $K_{\text{add}}=2.048$), bandingkan $\Delta S_{\text{norm}}$ vs $\Delta S_{\text{def}}$ dan `FNR@FPR<=5%/10%`.
3. Definisi zona **invarian-rotasi** (mis. jarak radial dari pusat komponen) + uji permutasi label zona bervektor tetap.
4. Simetri penuh Skema A & B untuk `B4 + AD1` (1.024-d) **dan** `AD3` (1.536-d) pada kelima kondisi target termasuk `brightness_1.10`.
5. Laporkan irisan Neyman–Pearson dengan aturan *ties* terkunci + *leave-one-group-out bootstrap* `S3b` berlabel indikatif.
6. Disiplin status: `EXP006` adalah **studi mekanistik-eksploratori pada *previously exposed test set***, bukan validasi konfirmatori *untouched*.

### 14.6 Status & Tindak Lanjut
- **Keputusan belum diambil:** pengguna masih menimbang **Opsi 1A saja**, **Opsi 2 (`EXP006` berprotokol)**, atau **Opsi 3**, plus rencana diskusi lanjutan dengan Prof. Rosa.
- **Otorisasi:** belum ada. `EXP006` belum dibuat, dan `RESEARCH_SCOPE.md`, `RESEARCH_STATUS.md`, serta `RESEARCH_SCOPE_REGISTRY.json` sengaja belum disentuh karena belum ada eksperimen baru yang diaktifkan.
- **Catatan higiene dokumentasi:** berkas sintesis yang tersedia saat ini ber-`SHA-256` `0E65D044…C89C74`, sedangkan audit mengutip `B202A096…9955D2`; seluruh salinan di `Shared` dan `Transfers` identik `0E65D044…`. Versi yang benar-benar diaudit perlu dikonfirmasi dan diarsipkan oleh **Auditor QA**. (`USULAN_LANJUTAN_EXP005_2026-12-19.md` cocok persis: `20D4870F…99A99A`.)
- **Integritas:** entri ini murni aditif dan tidak mengubah bukti numerik, konfigurasi beku, `SHA256_MANIFEST.json`, maupun laporan historis `EXP001`–`EXP005`.

## Keputusan Lanjutan 15 (20 Des 2026, Dini Hari WITA): Paket Rancangan `EXP006` Lolos Re-Verifikasi (`LOLOS` & `SIAP DIKUNCI`), Menunggu Otorisasi Peneliti
- **Status:** Paket rancangan `EXP006` (`EXP006_MECHANISTIC_CALIBRATION_B4_ADAPTATION_v1`, Opsi 2 + fondasi Opsi 1A) dinyatakan **lolos re-verifikasi penuh**. **Auditor QA** memberi verdict **`LOLOS`**: `4/4` temuan kritis dan `3/3` temuan minor pada audit awal tertutup tuntas, `0` *mismatch* imutabilitas (`EXP004` `100/100`, `EXP005` `288/288`). **Penguji** (dilaporkan Aslab) menyatakan **`SIAP DIKUNCI`** dan melepas status `CONDITIONAL HOLD`.
- **Yang ditunggu:** **otorisasi eksplisit peneliti** sebelum `EXP006_PROTOCOL_v1.md` + `config_exp006.yaml` dikunci dan `researcherLab` menjalankan GPU. Rekomendasi di dalam dokumen bukan otorisasi.
- **Mode:** seluruh rangkaian `STRICTLY READ-ONLY` terhadap `F:\SkripsiIndo` (`0` berkas diubah/dibuat). `RESEARCH_SCOPE.md`, `RESEARCH_STATUS.md`, dan `RESEARCH_SCOPE_REGISTRY.json` masih bertanggal `12 Des 2026`; direktori `experiments\007_exp006_mechanistic_b4_v1\` belum ada.

### 15.1 Alur Revisi
`RENCANA_DESAIN_EXP006` (v1.0, `researcherP` + `ResearcherE`) + `PEMETAAN_TEKNIS_LAB_EXP006` (v1, `researcherLab`) + `EXP006_PREP/` v1 $\to$ **Penguji**: `TAHAN PENGUNCIAN / CONDITIONAL HOLD` (4 pemblokir sinkronisasi + 4 celah metodologis) & **Auditor QA**: `AUDIT_RANCANGAN_EXP006` (4 kritis + 3 minor) $\to$ revisi `RENCANA` **v1.1** + `PEMETAAN` **v2** + `EXP006_PREP` Opsi 1A **v2** $\to$ **Auditor QA**: `AUDIT_REVERIFIKASI_EXP006` **`LOLOS`**; **Penguji**: `SIAP DIKUNCI`.

### 15.2 Tujuh Temuan Audit Awal Tertutup 7/7
| ID | Temuan Awal | Penyelesaian Terverifikasi | Status |
| :---: | :--- | :--- | :---: |
| **KRITIS-1** | Konflik Blok 3: masker + permutasi `zone_id` (`RENCANA`) vs cincin `(15.5, 15.5)` + `np.rot90` (`PEMETAAN`) | Disepakati desain `RENCANA` §4.3: masker bodi `reference_1.00` (Otsu terbalik + elips `5x5` + `floodFill` + LCC + `>=0.50`, QC `area ∈ [0.10, 0.80]`, `corners == 0`), tertil `r1=0.5817`, `r2=0.8413/0.8414`, permutasi `zone_id` berbank & bervektor tetap (`B=1.000`, `seed=42`, `S_global` vs `S_same-zone`), matriks transisi $4\times 4$ `p0`/`pa`. Rotasi `np.rot90` & pusat statis dibuang. | TERTUTUP |
| **KRITIS-2** | Estimator non-*oracle* $n=60$ belum tunggal; istilah `"empirical ROC"` | Dikunci **satu** estimator primer: *split conformal* ($k=58$ untuk 5%, $k=55$ untuk 10%, $\tau_{\text{conf}} = \text{nextafter}(S_{(k)}, +\infty)$); istilah `"empirical ROC"` dihapus; keterhubungan graf `strong`/`broad` dan batas klaim *exchangeability* dilampirkan. | TERTUTUP |
| **KRITIS-3** | Kontrol $K$-setara lab tanpa lengan `opposite`/Skema B dan berisiko memakai statistik `M1` 350 | Dikunci paralel Skema A-Terkontrol (`330+20`, *rebuild* `M0_330`/`M1_330`/`B4_330` + hitung ulang $(\mu_{330}, \sigma_{330})$) dan Skema B (`350+20`), lengan `target`/`clean`/`opposite` + diagnostik sekunder `cross_clip` pada cabang `M1`, determinisme JL di `cpu`, `B4_350` hanya untuk Skema B, daftar hipotesis primer Holm–Bonferroni. | TERTUTUP |
| **KRITIS-4** | SHA-256 `blok2_B4_Mbest_layer3_K5000.pt` salah (`a4c964ea...`) | Dikoreksi menjadi **`5ae4cc648a3f91bfff03f6bc9076e4f507cb00d73c69a178e7941b97612d28a4`**; cocok eksak dengan `EXP004/manifests/SHA256_MANIFEST.json`. | TERTUTUP |
| **MINOR-1** | Opsi 1A belum memuat $U_c$, *gap* $g$, $\mathcal{C}_4$, baseline `B4`, dan *bootstrap* klaster `S3b` | `EXP006_PREP\opsi1A_np_and_group_analysis_v2.py` (kanonik) menghasilkan `opsi1A_np_intervals_v2.csv` (`360` baris), `opsi1A_np_bounds_by_condition_v2.csv` (`812` baris), `opsi1A_group_aware_s3_v2.csv` (`1.071` baris; *bootstrap* klaster graf `broad`: `630` klaster, `R=2.000`, `seed=42`), `opsi1A_v2_summary.json`. Artefak v1 hanya riwayat. | TERTUTUP |
| **MINOR-2** | Angka `1,00%` dan `92,06%` di narasi Lab | Dikoreksi eksplisit menjadi `0,90%` / `0,77%` (formulasi eksak v2) dan `92,05%`; jumlah bank layak `n=20, s42` dikoreksi menjadi `3` bank pasca-irisan kondisi *spillover*. | TERTUTUP |
| **MINOR-3** | Margin $(\delta_A, \delta_G)$, parameter masker, & syarat *backup* registri | Margin Skema B terkunci: `M0=0.0371`, `M1/AD3=0.0487`, `B4=0.0415`, $\varepsilon=0.0200$ (`0.5 x IQR` dari `EXP004/scores/val_scores_float64.npz` atas 60 indeks `val_calib_holdout`); Skema A memakai rumus identik pada `base_330`; parameter masker & `r1/r2` terkunci; kewajiban pembaruan registri ber-*backup* terpasang. | TERTUTUP |

### 15.3 Angka Kunci Opsi 1A v2 (Read-Only, dari NPZ Tersimpan)
- **Irisan Neyman–Pearson eksak $(L_c, U_c]$ bebas *ties*:** $\alpha \in \{5\%, 10\%\}$, $\beta \in \{2\%, 5\%\}$, *gap* $g = \max_c L_c - \min_c U_c$; $g \ge 0$ berarti tidak layak. Baseline `M0`/`M1`/`B4` pada $\mathcal{C}_6$/$\mathcal{C}_4$ semuanya tidak layak.
- **Contoh terverifikasi ($\alpha=5\%, \beta=5\%$):** `M0` $\mathcal{C}_6$ $g=+2{,}0165$ (pengikat `brightness_1.40` vs `reference_1.00`); `M1` $\mathcal{C}_6$ $g=+1{,}4018$; `M0` $\mathcal{C}_4$ $g=+1{,}1049$; `M1` $\mathcal{C}_4$ $g=+0{,}4699$; `B4` (`EXP004`) $\mathcal{C}_4$ $g=+0{,}3275$.
- **Bank adaptasi `EXP005`:** `15/84` bank layak pada $\alpha=5\%, \beta=5\%$ (di antaranya `3/18` bank `n=20, s42`), `18/84` pada $\alpha=10\%, \beta=5\%$ (`4/18` bank `n=20, s42`); `AD3_A contrast_1.30 n20 s42` layak pada irisan parsial 3 kondisi ($g=-0{,}0373$) tetapi **0 bank** lolos $\beta=2\%$.
- **Cakupan jujur:** `B4` `EXP004` tidak punya `brightness_1.40` sehingga $\mathcal{C}_6$ tidak dapat dihitung untuk `B4`; hanya $\mathcal{C}_4$ dan kondisi tersimpan yang dilaporkan.

### 15.4 Catatan Non-Pemblokir Auditor QA
- Penomoran langkah `RENCANA_DESAIN` §4.3 melompat dari `5.` ke `7.` (*typo* nomor urut; dapat dirapikan saat dituangkan ke protokol).
- Saat menyusun `EXP006_PROTOCOL_v1.md`: konstanta terkunci (`seed=42`, generator JL `cpu`, margin, `r1/r2`, hash `5ae4cc64...`, keluarga Holm primer) disalin verbatim dari `RENCANA` v1.1 + `PEMETAAN` v2, dan `smoke_test_exp006.py` wajib lulus 100% sebelum akses `test.csv`.

### 15.5 Bukti & Hash Dokumen (Diverifikasi Ulang saat Pencatatan)
| Dokumen (`C:\Users\GabrielBatavia\OpenBot\Shared\`) | SHA-256 | Catatan |
| :--- | :--- | :--- |
| `RENCANA_DESAIN_EXP006_2026-12-19.md` (v1.1) | `5C9206DF…D42B2438` | Cocok dengan rujukan `PEMETAAN` & audit |
| `PEMETAAN_TEKNIS_LAB_EXP006_2026-12-19.md` (v2) | `276B49BE…EDD862440` | Cocok dengan audit |
| `AUDIT_REVERIFIKASI_EXP006_2026-12-20.md` | `0B3E4457…4A40464C` | Verdict `LOLOS` |
| `REVIEW_RANCANGAN_EXP006_2026-12-19.md` | `25E2C6B7…7D7AE3BA2` | `CONDITIONAL HOLD` (sudah dilepas) |
| `EXP006_PREP\opsi1A_v2_summary.json` | `191CBBDF…00DA6A52` | `360`/`812`/`1.071` baris |

- **Catatan status bukti:** verdict Auditor QA `LOLOS` terbaca langsung dari dokumen audit. Verdict Penguji `SIAP DIKUNCI` dan pelepasan `CONDITIONAL HOLD` bersumber dari laporan Aslab; dokumen re-verifikasi Penguji terpisah belum tampak di `Shared` saat pencatatan ini dan ditandai belum diverifikasi mandiri.
- **Integritas:** entri ini murni aditif; log `RESEARCH_DECISION_LOG_03.md` sebelum entri ini ber-`SHA-256` `9AD6D20F…64B42865`. Isinya dipertahankan utuh, kecuali dua penyesuaian dokumentasi yang disengaja: baris indeks peta berkas ditambah untuk `EXP006` dan tanggal cakupan pada baris "Log Keputusan Utama" diperbarui dari `19 Des 2026` ke `20 Des 2026`. Tidak ada bukti numerik, konfigurasi beku, atau laporan historis yang disentuh.

## Keputusan Lanjutan 16 (20 Des 2026, Sore WITA): Otorisasi Peneliti, Penguncian Protokol, Eksekusi Penuh, dan Audit `EXP006` (`LOLOS` & `DITERIMA`); Fase Eksperimen `EXP001`-`EXP006` Dikunci
- **Status:** `EXP006` (`EXP006_MECHANISTIC_CALIBRATION_B4_ADAPTATION_v1`, Opsi 2 + fondasi Opsi 1A) telah **diotorisasi peneliti, dikunci protokolnya, dieksekusi penuh Blok 1-4, dan diaudit**. **Auditor QA** memberi verdict **`LOLOS`**; **Penguji** memberi verdict **`DITERIMA SEBAGAI BUKTI DIAGNOSTIK-EKSPLORATORI MEKANISTIK`** dengan **7 batasan klaim wajib**. **Dospem** merekomendasikan: **kunci fase eksperimen `EXP001`-`EXP006` sekarang dan lanjut ke integrasi naskah skripsi**.
- **Label evaluasi wajib:** "Simulasi Adaptasi Terkontrol - Evaluasi Diagnostik-Eksploratori Mekanistik pada Previously Exposed Test Set (n=870)".
- **Otorisasi & status bukti:** otorisasi eksplisit peneliti "Alu izinkan" (20 Des 2026, tanpa jam tercatat) dan verdict Penguji `SIAP DIKUNCI` (pelepasan `CONDITIONAL HOLD`) merupakan laporan Aslab yang diteruskan; tidak ada dokumen terpisah yang diperiksa untuk keduanya. Verdict `LOLOS`, `DITERIMA`, laporan hasil, dan rekomendasi Dospem diverifikasi langsung dari dokumen di `C:\Users\GabrielBatavia\OpenBot\Shared\`.

### 16.1 Kronologi Eksekusi (WITA, 20 Des 2026)
| Waktu | Peristiwa | Bukti |
| :--- | :--- | :--- |
| 20 Des 00:11-00:22 | Re-verifikasi rancangan: `CONDITIONAL HOLD` $\to$ `LOLOS` (`7/7` temuan tertutup) $\to$ `SIAP DIKUNCI` (lihat Keputusan Lanjutan 15). | `AUDIT_REVERIFIKASI_EXP006_2026-12-20.md`, `REVIEW_RANCANGAN_EXP006_2026-12-19.md` |
| 20 Des (tanpa jam) | **Otorisasi eksplisit peneliti: "Alu izinkan"** dan **Penguji: `SIAP DIKUNCI`** (relayed via Aslab). | pesan Aslab |
| 20 Des (tanpa jam) | **Protokol final dikunci** oleh `researcherP`; `protocol/EXP006_PROTOCOL_v1.md` ber-SHA-256 `760E58BE...FA1BA` identik di `Shared` dan `F:`. | `experiments/007_exp006_mechanistic_b4_v1/protocol/` |
| 2026-12-19T16:44:07Z (20 Des 00:44:07 WITA) | `LOCKED_MARGINS_EXP006.json` terkunci dengan `locked_before_test_scoring = true`, `test_csv_accessed_for_scores_or_metrics = false`. | `manifests/LOCKED_MARGINS_EXP006.json` |
| 20 Des 00:39:20 | `smoke_test_exp006.json` **`PASSED`**: `18/18` asersi `true`, VRAM puncak `331,4 MiB`, reserved `390,0 MiB`, `vram_cycle_drift = 0,0 MiB`, proyeksi `1,6 jam` (anggaran `2,3-4,2 jam`). | `logs/smoke_test_exp006.json` |
| 20 Des 00:48-15:23:40 | Pembangunan *base bank* dan eksekusi Blok 1-4 berjalan; log berakhir pada `exp006_resume_pipeline.log` dengan kegagalan analisis `NameError: name 'torch' is not defined` (`exit 1`). | `logs/exp006_resume_pipeline.log` |
| 20 Des setelah 15:23 | Perbaikan minor `import torch` (baris 29) pada `scripts/exp006/analyze_exp006_results.py`; tidak ada perubahan protokol, data, atau rumus. | berkas skrip; audit QA `PASS` |
| 20 Des 16:03:15 | Analisis ulang selesai (`analysis_total = 59,385 s`); seluruh tabel, figur, dan `analysis/summary_highlights.json` (`2026-12-20T08:03:15Z`) terbentuk. | `logs/stage_timings.json`, `analysis/summary_highlights.json` |
| 20 Des (sore) | Auditor QA: **`LOLOS`**; Penguji: **`DITERIMA`** + 7 batasan klaim; Dospem: kunci fase eksperimen, lanjut integrasi naskah. | `AUDIT_HASIL_EXP006_2026-12-20.md`, `REVIEW_HASIL_EXP006_2026-12-20.md`, `KONSULTASI_DOSPEM_EXP006_2026-12-20.md` |

### 16.2 Perbaikan Teknis Minor: `import torch`
- **Gejala:** langkah analisis akhir (`analyze_exp006_results.py`) berhenti pukul `15:23:40 WITA` dengan `NameError: name 'torch' is not defined` pada `audit_effective_capacity`, `exit 1`.
- **Perbaikan:** penambahan `import torch` pada baris 29. `torch` hanya dipakai fungsi audit kapasitas efektif (baris 344-377: `torch.cdist` dan `empty_cache` untuk mengukur jarak *anchor* tambahan ke *base bank*).
- **Dampak:** **tidak ada** perubahan logika protokol, formula metrik, data, atau hasil; Auditor QA memverifikasi dan memberi status **PASS**.

### 16.3 Verifikasi Integritas & Audit QA (`LOLOS`)
| Pemeriksaan | Hasil |
| :--- | :--- |
| Kesamaan protokol | `protocol/EXP006_PROTOCOL_v1.md` SHA-256 `760E58BED3C61D3B5B2A79858A37D332A1F80105193293AC8ABE094926BFA1BA`, identik `Shared` dan `F:`. |
| Konfigurasi & margin | `configs/config_exp006.yaml` SHA-256 `ef88326ba8c1ebe3b0d43ad29eea37ff199982398b538e5771a886bfc4db4c8b`; margin terkunci sebelum skor `test.csv`. |
| Integritas keluaran | `manifests/SHA256_MANIFEST.json`: **`895/895`** berkas (`7.113.009.659` byte), `0` hilang, `0` *mismatch*, `immutability_status = PASS`; direktori berisi `896` berkas (`7.113.189.407` byte) termasuk manifest sendiri. |
| Imutabilitas input | `manifests/INPUT_IMMUTABILITY_AUDIT.json`: **`1.285/1.285`** berkas terlindungi tidak berubah saat audit; `EXP004` `100/100` dan `EXP005` `288/288` cocok. `git HEAD` tetap `f6973b1434919f0d973698ed6ea3562137791a21`; tidak ada perubahan Git baru di luar `scripts/exp006/` dan `experiments/007_exp006_mechanistic_b4_v1/` pada saat audit. |
| Konsistensi numerik | Galat maksimum rekomputasi dari `.npz`: Blok 1 `0,000e+00`, Blok 2 `4,793e-10`, Blok 3 `0,000e+00`, Blok 4 `4,971e-10`. |
| Kepatuhan lisensi & label | `13/13` tabel analitik-inferensial utama, `summary_highlights.json`, dan manifest memuat label wajib; `4/4` pasang figur (`PNG`+`SVG`) adalah grafik metrik abstrak tanpa citra mentah/tergeser/overlay (`CC BY-NC-ND 4.0`). |
| QC masker & tertil | `train_base_330` `330/330`, `train_350` `350/350`, `validation_B` `80/80`, `test_A` `870/870`, `test_B` `870/870` lolos; `r1 = 0,5817`, `r2 = 0,8413/0,8414`. |

### 16.4 Hasil Kunci per Blok
- **Blok 1 - Kalibrasi non-*oracle* ($n=60$):** `192` baris; satu estimator primer *split conformal* dengan `k=58` ($\alpha=5\%$) dan `k=55` ($\alpha=10\%$), galat `tau` `0`. Graf `broad`: `49` grup unik, `51/60` citra kalibrasi terhubung ke `train` (sisa `9` $\to \tau_{\text{conf},p5}=+\infty$), `33/60` terhubung ke normal `test`, `12` grup tumpang tindih dengan `train_adapt_20_s42`; graf `strong`: `59` grup, `3/60` terhubung ke normal `test`. Jaminan marginal `3/61` hanya berlaku pada tingkat *image-level exchangeability*.
- **Blok 2 - Kontrol kapasitas $K$-setara:** `106` lengan *append* dengan $K_{\text{base}}=5.000$, $K_{\text{add}}=2.048$, $K_{\text{total}}=7.048$, `2.048` vektor unik ditambahkan, `0` duplikat eksak vs *base bank*. Dari `30` pasangan primer (`60` baris): **`20 DIDUKUNG / 6 INKONKLUSIF / 4 GUGUR`**; `18/18` pasangan rezim saturasi/kontras tinggi (`b1.25`, `b1.40`, `c1.30`) `DIDUKUNG`, ditambah `M0` pada `b1.10` Skema A & B; `M1`/`B4` pada `b0.60` `GUGUR`. **`0/40` baris `DIDUKUNG` lolos gerbang operasional `FPR <= 5%`** pada $\tau_{\text{conf},p5}$; hanya `6/60` baris lolos dan semuanya kasus `GUGUR` pada `b0.60`. Lengan diagnostik `cross_clip`: `12/12 DIDUKUNG` pada `b1.25`/`b1.40`/`c1.30`, `4/4 INKONKLUSIF` pada `b1.10`. Pada Skema B cabang `M1`/`B4`, `opposite = b0.60` identik *bitwise* dengan `clean` (`max_abs_diff = 0,0`).
- **Blok 3 - Zona invarian-rotasi & permutasi label ($B=1.000$):** `76` baris; `69/76` mencapai $p_{\text{MC}} \le 0{,}05$ dan **`20/20`** baris `main_adapt_schemeA` mencapai `p_MC = 0,000999`. Semua baris target memiliki **`T_obs < 0`** (`-0,27747` s.d. `-0,06704` pada Skema A) karena pembatasan `S_same-zone` menghukum citra normal lebih berat ($\overline{E}_{\text{norm}} \in [+0{,}1124, +0{,}3438]$) daripada citra cacat ($\overline{E}_{\text{def}} \in [+0{,}0453, +0{,}0684]$); namun *placebo* label zona acak lebih buruk lagi (`T_perm_mean` `-0,5322` s.d. `-0,2630`) sehingga `T_obs > T_perm_q99`. Ini menunjukkan spesifisitas struktur radial asli, bukan perbaikan deteksi oleh `S_same-zone`. Pada `S_global`, ketidakcocokan zona `pstar` normal `AD3` turun `48,31% -> 21,35%` (`contrast_1.30`) dan `B4+AD1` `42,70% -> 16,85%`, tetapi naik `8,99% -> 15,73%` pada `brightness_1.40` `AD3` (spesifik-kondisi). Pada `b1.40`, lengan `clean`/`opposite` kehilangan signifikansi (`p_MC = 0,2947`/`0,3107` `M1`; `0,1818`/`0,2438` `B4`), sementara `target` pulih (`p_MC = 0,000999`). Tanpa klaim lokalisasi piksel.
- **Blok 4 - Simetri `B4+AD1` vs `AD3` & kelayakan Neyman-Pearson:** `B4+AD1` (`1.024-d`) **tidak mendominasi** `AD3` (`1.536-d`). Pada Skema B (`T_conf_target_p5`), `B4+AD1` menekan FPR lebih ketat tetapi FNR lebih buruk signifikan Holm di **`5/5` kondisi** (`+2,69` s.d. `+10,24 pp`, $p_{\text{McNemar,Holm,scheme}} \le 2{,}29 \times 10^{-5}$). Pada `brightness_1.40`, `AD3` unggul AUROC (`0,8775` vs `0,8551` Skema B; `0,8991` vs `0,8768` Skema A) dan FNR *oracle* `ROC_diag_oracle_fpr5` (`45,97%` vs `59,54%` Skema B; `39,05%` vs `45,33%` Skema A). Retensi `reference_1.00`: `20/20` bank utama mempertahankan AUROC `0,9970-0,9986`, tetapi `B4_AD1_A_brightness_1p40_n20_s42` memicu `flag_over_permissive_fnr = True` (`FNR = 6,02%`). NP $\mathcal{C}_6$: **`0/56` baris (`0/14` bank) layak** ($g \in [+0{,}5267, +1{,}4323]$ pada $\alpha=5\%, \beta=5\%$). NP $\mathcal{C}_4$: `5/56` baris layak secara *oracle*, hanya dari `AD3_B` dan `B4_AD1_B` pada `contrast_1.30`. Non-*oracle*: **`0/14` bank lolos `T_conf_joint_C6_p5`** (`worst_fnr = 50,96%-93,73%`); kedua bank `contrast_1.30` Skema B juga gagal `T_conf_joint_C4_p5` (`worst_fpr = 97,75%` & `91,01%` lintas $\mathcal{C}_6$; bahkan di dalam $\mathcal{C}_4$ `AD3` FPR `6,74%`/`8,99%` pada `b1.10`/`c1.30`, dan `B4_AD1` FNR `> 5%` di keempat kondisi). Sensitivitas: hanya `seed=42` yang `0/20` tumpang tindih dengan `train_base_330`; `s100` `18/20` dan `s2026` `16/20` tumpang tindih; `S3b` (`25` normal/`746` defek, `630` klaster graf `broad`) indikatif-deskriptif; penambahan $n=5 \to 20$ menurunkan FNR pada distorsi berat.

### 16.5 Putusan Penguji & 7 Batasan Klaim Wajib
| No | Batasan Klaim Wajib | Konsekuensi Penulisan |
| :-: | :--- | :--- |
| 1 | Label wajib "Previously Exposed Test Set (n=870)"; bukan validasi konfirmatori *untouched* dan bukan pencahayaan optik pabrik nyata. | Cantumkan label di tajuk, ringkasan, dan kesimpulan; tanpa klaim generalisasi pabrik fisik. |
| 2 | Jaminan konformal terbatas pada *image-level exchangeability* (`33/60` graf `broad`; `51/60` ke `train` $\to 9$ tersisa $\to \tau=+\infty$). | Jangan menyebut jaminan grup independen atau berkeyakinan tinggi pasca-penguncian. |
| 3 | `20/30 DIDUKUNG` adalah bukti mekanistik, bukan kesiapan operasional; **`0/40` baris `DIDUKUNG` gagal `FPR <= 5%`**. | Pisahkan tajam bukti mekanistik vs gerbang operasional. |
| 4 | **Dilarang** mengutip `p_wilcoxon_raw` lintas-dimensi (`2,55e-16`/`1,75e-129`) sebagai bukti. | Gunakan `p_mcnemar_holm_*`, AUROC, BA, dan `ROC_diag_oracle_fpr5`. |
| 5 | Jelaskan `T_obs < 0` secara eksak (penalti normal lebih besar dari defek, struktur radial asli lebih baik dari permutasi acak) dan sifat spesifik-kondisi `S_global`. | Tanpa klaim perbaikan deteksi oleh `S_same-zone` dan tanpa klaim lokalisasi piksel. |
| 6 | `B4+AD1` tidak mendominasi `AD3`; ini *trade-off* efisiensi dimensi (`1.024-d` vs `1.536-d`) dengan kenaikan FNR signifikan di Skema B (`5/5` kondisi). | Laporkan kemenangan FPR `B4+AD1` bersama kekalahan FNR/AUROC/`ROC_diag`; jangan menulis "menang akurasi". |
| 7 | Hanya `seed=42` bersih (`0/20`) di Skema A; `s100` (`18/20`) dan `s2026` (`16/20`) tumpang tindih dengan `train_base_330`. | Klaim kontrol kausal Skema A hanya pada `seed=42`; beri catatan kaki pada angka 3-seed. |

- **Tiga catatan non-pemblokir Auditor QA:** (a) lengan `opposite = b0.60` identik *bitwise* dengan `clean` pada Skema B cabang `M1`/`B4`, wajib disandingkan dengan `cross_clip`; (b) `p_wilcoxon_raw` tersaturasi oleh perbedaan norma $L_2$ ruang dimensi; (c) label `locked delta=0.0377` pada `fig1_block2_capacity_decomposition.png` hanya tercetak di satu panel, sedangkan garis putus-putus lima panel lain memplot $\delta$ terkunci masing-masing (`0,0418`, `0,0462`, `0,0371`, `0,0487`, `0,0415`) - wajib dijelaskan di takarir.

### 16.6 Rekomendasi Dospem & Tindak Lanjut
- **Putusan Dospem:** **YA, kunci fase eksperimen sekarang dan lanjut ke integrasi naskah.** Busur pembuktian `EXP001`-`EXP006` sudah utuh dan teraudit; celah yang tersisa (ketiadaan *Part ID* fisik, keterhubungan `33/60` graf `broad`, ketiadaan masker cacat tingkat piksel, ketiadaan akuisisi lampu pabrik nyata) adalah batas intrinsik dataset `casting_512x512`, bukan kekurangan eksperimen. Menambah eksperimen baru pada `test.csv` yang sama tidak memberi validasi konfirmatori baru dan hanya memperbesar ketergantungan pada *previously exposed test set*.
- **Arahan A - tata kelola:** perbarui `RESEARCH_STATUS.md`, `RESEARCH_SCOPE_REGISTRY.json`, dan log ini untuk mencatat penyelesaian `EXP006`, perbaikan `import torch`, `LOLOS`, `DITERIMA`, dan status fase eksperimen dikunci; pastikan artefak `EXP001`-`EXP005` tetap tidak tersentuh. **Telah dikerjakan dalam entri ini** (lihat 16.7).
- **Arahan B - naskah skripsi (`docs/thesis_draft_v1/` $\to$ `v2.0`):** terapkan 7 batasan klaim + 3 catatan QA di atas; rapikan sisa catatan minor `v1.1`/`v1.2` (pisahkan korelasi `std_intensity` vs `fg_mean_intensity` di `BAB_4`, lengkapi detail `vs M1` McNemar defek `T1`, catat `0,896%` = `7/781` identik di tiga seed, perbaiki typo "korupsi" di `BAB_2`, rapikan entri APA 7th `Defard et al.` & `Roth et al.` di `DAFTAR_PUSTAKA.md`).
- **Arahan C - proposal & judul:** tentukan sikap bersama peneliti untuk `PROPOSAL_SKRIPSI_v1.docx` (prospektif untuk seminar proposal atau diperbarui retrospektif untuk arsip sidang akhir), lengkapi 18 `[ISI: ...]`, hapus 2 `*` Markdown di `2.2.4`, jalankan *Update Field* di Word, dan ajukan 1 opsi judul ringkas + 1 opsi judul lengkap untuk pengesahan Prof. Rosa.
- **Batas kewenangan:** entri ini tidak mengotorisasi eksperimen, pelatihan, inferensi, atau perubahan bukti numerik baru.

### 16.7 Pembaruan Dokumen Tata Kelola & Backup (20 Des 2026)
| Dokumen (`F:\SkripsiIndo\`) | SHA-256 Sebelum | Perubahan | Backup (SHA-256 identik dengan berkas sebelum) |
| :--- | :--- | :--- | :--- |
| `RESEARCH_STATUS.md` | `D39910BF07C87612FC1F43D4BD8A9FDBF135A2AE71200256F0F60B40E9B51983` | Tanggal diperbarui ke 20 Des 2026; paragraf status terkini ditambahkan; paragraf verdict 12 Des 2026 ditandai historis; bagian "EXP006 closure, 20 December 2026" ditambahkan di akhir. | `backup_RESEARCH_STATUS_before_exp006_update_2026-12-20.md` |
| `RESEARCH_SCOPE_REGISTRY.json` | `D68942D0B63E53657426C98275C6B7AFD1D203757DFBE2DC16C017F38EA72BC2` | Dua entri `ACTIVE` ditambahkan di akhir `entries`: `experiments/007_exp006_mechanistic_b4_v1` dan `scripts/exp006`; metadata puncak dan 39 entri lama tidak diubah; JSON tervalidasi (`41` entri). | `backup_RESEARCH_SCOPE_REGISTRY_before_exp006_update_2026-12-20.json` |
| `casting_product_anomaly_detection/docs/RESEARCH_DECISION_LOG_03.md` | `77B65C2FF4673EC802ABF761F79237CBB4E3A0FFCC065525BF868E4BF8337B14` (`26.817` byte) | Entri Keputusan Lanjutan 16 ditambahkan sebelum peta berkas; baris peta berkas `EXP006` ditambah dan catatan tahap rancangan diarahkan ke baris hasil. | `backup_RESEARCH_DECISION_LOG_03_before_kep16_2026-12-20.md` |

- Lokasi backup: `C:\Users\GabrielBatavia\OpenBot\Agents\agent-1ff685b3-32de-4d74-a6aa-c0771ea2252f\`.
- **Catatan penting hash:** `RESEARCH_STATUS.md` dan `RESEARCH_SCOPE_REGISTRY.json` tercatat sebagai input terlindungi dalam `EXP006` `INPUT_HASHES_BEFORE.json` (hash pra-eksekusi). Pembaruan tata kelola pasca-audit ini disengaja atas otorisasi peneliti (relayed via Aslab) dan dilakukan dengan backup; verifikasi ulang terhadap hash pra-eksekusi akan menunjukkan perbedaan **hanya** pada dua dokumen tata kelola tersebut, sedangkan berkas bukti `EXP006`, seluruh artefak `EXP001`-`EXP005`, `src/`, `configs/`, `data/splits/`, dan `scripts/exp004`-`exp005` tidak berubah.

### 16.8 Bukti & Hash Dokumen (Diverifikasi Ulang saat Pencatatan)
| Dokumen | SHA-256 | Catatan |
| :--- | :--- | :--- |
| `experiments/007_exp006_mechanistic_b4_v1/protocol/EXP006_PROTOCOL_v1.md` | `760E58BED3C61D3B5B2A79858A37D332A1F80105193293AC8ABE094926BFA1BA` | Identik dengan salinan `Shared` |
| `experiments/007_exp006_mechanistic_b4_v1/configs/config_exp006.yaml` | `ef88326ba8c1ebe3b0d43ad29eea37ff199982398b538e5771a886bfc4db4c8b` | Dari laporan hasil & audit |
| `Shared\LAPORAN_HASIL_EXP006_2026-12-20.md` | `DCF7D2DC1BE98ECE160F7BCB08168FE36D94E5F9AB3D4B29A2E1A04E4EFE5028` | Laporan hasil final |
| `Shared\AUDIT_HASIL_EXP006_2026-12-20.md` | `3B36E9A2D5CA360B9A73DAC9E7AADE9E00A92DE88E20C9B19DAD74CF59D0AC99` | Verdict `LOLOS` |
| `Shared\REVIEW_HASIL_EXP006_2026-12-20.md` | `0DDE381EA7437B6818172A276CA642D5F59436BB1FC1D4D6CB9A19E0DB9B897F` | Verdict `DITERIMA` + 7 batasan klaim |
| `Shared\KONSULTASI_DOSPEM_EXP006_2026-12-20.md` | `A0B0273EA986F51A38B369E592FB46F83F71556C2BE4C849136909B55ED1DCB9` | Rekomendasi kunci fase eksperimen & integrasi naskah |
| `Shared\NOTULEN_EXP006_SELESAI_2026-12-20.md` | `EB99FE832B57C38DA70EDD2F48B7387CCF063B310A3438FA79994A2C852F3E66` | Notulen sesi sebelumnya (mode aditif di `Shared`) |

- **Integritas:** entri ini murni aditif terhadap isi log sebelum baris peta berkas. Tidak ada bukti numerik, konfigurasi beku, `SHA256_MANIFEST.json`, atau laporan historis `EXP001`-`EXP005` yang disentuh. Salinan log sebelum entri ini tersimpan di backup dengan SHA-256 `77B65C2FF4673EC802ABF761F79237CBB4E3A0FFCC065525BF868E4BF8337B14`.

## Keputusan Lanjutan 17 (20 Des 2026, Malam WITA): Integrasi Naskah Skripsi `v2.0` (`EXP001`-`EXP006`), Challenge `ResearcherE`, Validasi Silang `Penguji`, dan Audit Akhir Auditor QA (`LOLOS`); Prasyarat Finalisasi `PROPOSAL_SKRIPSI_v1.docx`
- **Status:** Tujuh berkas draf naskah skripsi di `docs/thesis_draft_v1/` telah diperbarui ke **`v2.0`** oleh `researcherP` dengan mengintegrasikan challenge P0/P1 `ResearcherE`, validasi silang `Penguji`, 7 batasan klaim wajib + 3 catatan QA `EXP006` (Keputusan Lanjutan 16), dan koreksi presisi `v1.2+`. **Auditor QA** memberi putusan akhir **`LOLOS` (VERIFIED PASS)** atas seluruh 7 berkas. `PROPOSAL_SKRIPSI_v1.docx` **belum diubah**; daftar prasyarat finalisasinya dicatat di 17.6.
- **Dasar:** pesan tugas Aslab (20 Des 2026, diterima Notulen) beserta tiga dokumen lampiran di `C:\Users\GabrielBatavia\OpenBot\Shared\Transfers\92f211e4-3a6b-41dd-b095-6d195db54938\`. Ketiga dokumen identik hash-nya dengan salinan di root `C:\Users\GabrielBatavia\OpenBot\Shared\`.
- **Batas kewenangan:** entri ini tidak mengotorisasi eksperimen baru, pelatihan, inferensi, atau perubahan bukti numerik `EXP001`-`EXP006`. Fase eksperimen tetap dikunci sesuai Keputusan Lanjutan 16.

### 17.1 Kronologi (WITA, 20 Des 2026)
| Waktu | Peristiwa | Bukti |
| :--- | :--- | :--- |
| 20 Des 18:06 | Sembilan commit tata kelola & pekerjaan ringan `EXP006` selesai (`HEAD` `412219d`); `git status` hanya 7 berkas `docs/thesis_draft_v1/*.md` termodifikasi dan folder `006_exp005_memory_bank_adaptation_v1/scores/` tak terlacak. | Keputusan Lanjutan 16; riwayat Git |
| 20 Des 18:11 | `ResearcherE` menerbitkan `CHALLENGE_RESEARCHERE_2026-12-20.md` (putusan, 6 tantangan prioritas P0-1 s.d. P1-6, suntikan per bab, 7 pertanyaan sidang tersulit). | `Shared\CHALLENGE_RESEARCHERE_2026-12-20.md` |
| 20 Des (antara 18:11-18:19) | `researcherP` mengintegrasikan challenge `ResearcherE` dan validasi silang `Penguji` ke 7 berkas naskah `v2.0`; backup `v1.2` tersimpan di folder agen `researcherP`. | `RINGKASAN_PROPOSAL_DAN_V2_2026-12-20.md`; backup `thesis_draft_v1_2_before_v2_2026-12-20` |
| 20 Des 18:19 | `researcherP` menerbitkan `RINGKASAN_PROPOSAL_DAN_V2_2026-12-20.md` (daftar perubahan `v2.0`, kepatuhan 7 batasan + 3 catatan QA + koreksi P0, prasyarat finalisasi proposal). | `Shared\RINGKASAN_PROPOSAL_DAN_V2_2026-12-20.md` |
| 20 Des 18:25 | `Auditor QA` menerbitkan `AUDIT_THESIS_V2_2026-12-20.md` dengan putusan **`LOLOS` (VERIFIED PASS)**; mode ketat *read-only* (`0` berkas di `F:\SkripsiIndo` diubah). | `Shared\AUDIT_THESIS_V2_2026-12-20.md` |
| 20 Des 18:26 | Aslab mengirim tugas pencatatan & commit terpisah ke Notulen (7 berkas naskah + log keputusan). | pesan Aslab `92f211e4-...` |
| 20 Des (malam) | Notulen memverifikasi hash, mencatat Keputusan Lanjutan 17 secara aditif (dengan backup log), lalu membuat 8 commit terpisah: 7 berkas `thesis_draft_v1/` masing-masing 1 commit + 1 commit log ini. | riwayat Git; backup `backup_RESEARCH_DECISION_LOG_03_before_kep17_2026-12-20.md` |

### 17.2 Challenge `ResearcherE` & Validasi Silang `Penguji`
- **Berkas:** `Shared\CHALLENGE_RESEARCHERE_2026-12-20.md` (`22.264` byte, SHA-256 `CCF12685FE55CCE1B7C1EB00556625F43829AC4FC4E2C9DF8CEF3E163FA2434E`), disusun `ResearcherE` untuk integrasi naskah `v2.0` dan persiapan sidang. Cakupan pemeriksaannya: draf `v1.2`, laporan, review `Penguji`, konsultasi `Dospem`, audit QA, protokol terkunci, cuplikan skrip analisis, dan tabel hasil; tanpa perubahan di `F:\SkripsiIndo`, tanpa inferensi, pelatihan, atau GPU.
- **Putusan `ResearcherE`:** busur `EXP001`-`EXP006` **cukup kuat dipertahankan sebagai studi empiris mekanistik yang terbatas pada pipeline dan kondisi uji**. Kontribusi terkuat: anchor yang sesuai pergeseran target dapat menurunkan skor normal secara lebih selektif pada kapasitas bank setara, tetapi manfaat itu belum menghasilkan aturan keputusan bersama yang memenuhi batas FPR dan FNR pada enam kondisi. Dua pembacaan perlu dikoreksi sebelum naskah dikunci: (a) angka **`0/40`** mengacu pada **gerbang komparatif target-kontrol**, bukan FPR lengan target semata; (b) status **`DIDUKUNG`** pada baris sekunder `cross_clip` menyalin status konfigurasi primer dan kolom Holm-nya kosong.
- **Kontribusi usulan untuk Bab I §1.5:** studi menguji bagaimana perturbasi fotometrik digital mengubah pemeringkatan dan keputusan `Simplified PatchCore`; dengan kapasitas bank dan sumber citra adaptasi setara, penyesuaian anchor menekan skor normal lebih selektif daripada kontrol pada kondisi tertentu, namun belum menghasilkan satu ambang yang memenuhi batas kesalahan pada enam kondisi uji untuk bank yang dievaluasi. Istilah yang dianjurkan: **intervensi komputasional terkontrol**; label wajib `Previously Exposed Test Set (n=870)` dipertahankan.
- **Enam tantangan prioritas & inti redaksinya:**

| Kode | Pokok tantangan | Inti koreksi yang diintegrasikan ke `v2.0` |
| :--- | :--- | :--- |
| `P0-1` | `20/30` vs `0/40` sering tertukar unit. | `20/30` = keputusan tingkat konfigurasi primer (`20 DIDUKUNG / 6 INKONKLUSIF / 4 GUGUR`); `0/40` = gerbang komparatif non-*oracle* (FPR `<= 5%` pada target **dan** kontrol sekaligus, selisih FNR `< 2 pp`); `6/60` baris primer lolos, semuanya `GUGUR` `b0.60`. Contoh: `B4+AD1` Skema B `c1.30` FPR/FNR target `2,25% / 3,84%`, tetapi FPR kedua kontrol `10,11%`. Satu baris kontras bukan percobaan independen. |
| `P0-2` | Kekuatan kontrol primer vs diagnostik sekunder dicampur. | Holm primer (`p_joint_AG_holm`) hanya untuk `clean` dan `opposite`; `cross_clip` adalah diagnostik sekunder (pada `12` baris kondisi berat batas bawah A dan G melampaui margin; `4` baris `b1.10` tidak). Pada cabang `M1`/`B4`, `opposite=b0.60` dapat berimpit dengan `clean`. Temuan empiris = perbedaan **selektivitas** penurunan skor, bukan sekadar *monotone append*. |
| `P0-3` | Kinerja pengurutan, titik *oracle*, dan kebijakan terkunci dibedakan. | `EXP005` `c1.30`: aturan empiris diskret `4/89 = 4,49%` $\to$ FNR `3,46%`; persentil linear `p95` `5/89 = 5,62%` $\to$ FNR `2,82%`; Opsi 1A v2 `4,49%` $\to$ FNR target `2,82%` (`22/781`) vs *worst-case* $\mathcal{C}_2$ `4,35%` (`34/781`). `C6`: `0/14` ambang bersama non-*oracle* p5, `worst_fnr 50,96-93,73%`; `brightness_1.40` mengikat batas bawah `14/14` bank, `reference_1.00` mengikat batas atas `13/14`. `C4`: kegagalan `AD3_B` adalah FPR `6,74%` (`b1.10`) dan `8,99%` (`c1.30`); `B4_AD1_B` FNR `7,30%` (`ref/b0.60/b1.10`) dan `5,51%` (`c1.30`); bukan memakai FPR terburuk di luar `C4`. |
| `P0-4` | *Exchangeability* tetap asumsi; "nol kebocoran" perlu kualifikasi. | Tiga hal dipisah: tidak ada irisan ID/hash/piksel & data uji tidak memasok anchor/parameter/margin/ambang non-*oracle*; `test.csv` historis sudah dilihat; graf `broad` adalah proksi kesamaan (`33/60` normal kalibrasi terkait normal uji, `51/60` ke latih, sisa `9` $\to \tau=+\infty$). Batas `3/61`/`6/61` adalah sifat marginal teoritis bersyarat, bukan jaminan pasca-penguncian. Frasa "menopang" pada `S3b` diganti redaksi netral sensitivitas eksklusi kandidat. |
| `P1-5` | Pembanding acak vs pembanding global (`T_obs < 0`). | $T=\overline{E}_{\text{def}}-\overline{E}_{\text{norm}}$ adalah perubahan jarak antarrata-rata skor kelas, bukan AUROC. Pembatasan zona sama menaikkan skor normal lebih besar daripada cacat; efek kurang merugikan daripada *placebo* label acak (`p_MC = 1/1001` adalah resolusi minimum `1.000` permutasi; `20/20` satu suite evaluasi, bukan 20 replikasi). Pergeseran `S_global` (`p0 -> pa`) spesifik-kondisi; tanpa klaim lokalisasi piksel dan tanpa "signifikan di target, tidak di kontrol, maka berbeda signifikan". |
| `P1-6` | Penjelasan fisik atas *trade-off* `B4+AD1` vs `AD3` dibatasi. | `B4+AD1` (`1.024-d`) menyimpan deskriptor lebih ringkas daripada `AD3` (`1.536-d`), tetapi FNR lebih tinggi signifikan Holm di `5/5` kondisi Skema B; `b1.40` AUROC `0,8551` vs `0,8775` dan FNR *oracle* `59,54%` vs `45,97%` (Skema B); Skema A `b1.25` arah FNR berbalik (`16,13%` vs `20,23%`). Istilah "FNR spasial"/"pinhole terbukti hilang" diganti "FNR tingkat citra" + hipotesis hilangnya detail lokal; *clipping* tidak dapat direkonstruksi unik, keterlihatan cacat dan kontribusi kausalnya tidak diukur terpisah. Hanya `seed=42` disjoint; `s100` `18/20` dan `s2026` `16/20` tumpang tindih. |

- **Suntikan per bab (ringkasan):** Halaman depan & abstrak ID/EN menambah ringkasan `EXP006` (`20/30`, `0/40`, `0/14` joint `C6` non-*oracle*) dan menghapus `B4+AD1` sebagai celah terbuka; Bab I menambah Tahap 4, `RQ6`, batas lingkup, tujuan ke-6, dan kontribusi; Bab II menambah teori *monotone shrinkage*/kapasitas setara, pencocokan lintas-zona, *split conformal* & batas *exchangeability*, kelayakan Neyman-Pearson, catatan batas Wilcoxon lintas-dimensi, dan 4 referensi baru; Bab III menambah `EXP006` pada diagram & kontrak estimand, pemisahan `T1`/`T2`/`T_conf_target`/`T_conf_joint`/`ROC_diag`, serta tiga lapis independensi data; Bab IV menambah subbab `EXP006` dengan label tahap & batas klaim tiap blok; Bab V menutup `RQ1`-`RQ6` dan mengganti saran lama "uji `B4+AD1` dan `b1.10`" dengan 4 arah lanjutan.
- **Validasi silang `Penguji`:** menurut `RINGKASAN_PROPOSAL_DAN_V2_2026-12-20.md`, terdapat **4 catatan validasi silang `Penguji`** yang diintegrasikan: #1-#2 pada butir unit `20/30`, `0/40`, `6/60`, dan `cross_clip` (antara lain `3` baris `cross_clip` berstatus `operational_gate_pass = True`: `B B4 b1.10`, `B B4 c1.30`, `B M1 b1.40` dengan FNR target `50,70%`); #3 pada butir `B4+AD1` vs `AD3`, NP `C6`/`C4`, dan dua aturan *oracle* `EXP005`/Opsi 1A v2. **Catatan verifikasi:** tidak ditemukan dokumen terpisah milik `Penguji` untuk validasi silang ini di `Shared`; keempat catatan tersebut tercatat sebagai laporan yang diteruskan melalui `RINGKASAN` (butir #4 tidak diuraikan terpisah di dalamnya) dan belum diperiksa langsung oleh Notulen.

### 17.3 Integrasi Naskah `v2.0` oleh `researcherP`
- **Lokasi:** `F:\SkripsiIndo\casting_product_anomaly_detection\docs\thesis_draft_v1\`.
- **Backup isi asli `v1.2`:** `C:\Users\GabrielBatavia\OpenBot\Agents\agent-30f35199-7862-4f5f-9fe0-1b100672a386\backups\thesis_draft_v1_2_before_v2_2026-12-20\` (`7/7` berkas + `SHA256_BACKUP_V1_2.json`). Notulen memverifikasi ulang `7/7` hash backup cocok dengan kolom backup di tabel berikut. Tidak ada backup baru yang dibuat Notulen untuk berkas naskah karena berkas `v1.2` utuh tersimpan di commit `fddb306` dan di folder agen `researcherP`.
- **Status tata kelola versi `v2.0`:** `researcherP` melaporkan `0` perubahan pada `RESEARCH_STATUS.md`, `RESEARCH_SCOPE_REGISTRY.json`, `RESEARCH_DECISION_LOG_03.md`, maupun data/artefak eksperimen, dan `0` eksekusi `git commit` (diserahkan kepada Notulen).

| Berkas (`docs/thesis_draft_v1/`) | Ukuran (Byte) | SHA-256 `v2.0` | SHA-256 `v1.2` (16 karakter awal, backup) |
| :--- | ---: | :--- | :--- |
| `00_INDEX_DAN_HALAMAN_DEPAN.md` | `25.606` | `094CDFE2822F5F6038FA2BCDE1939C27F3D3A3C7F3D6C1F79D79AD76C3FAE704` | `A41E1784F085ED22` |
| `BAB_1_PENDAHULUAN.md` | `26.424` | `2AFFEA1C1930332805F3C93078DF07E12209B94A471E4B6CA6A13D65D542FE37` | `4BAFC35FA7826F38` |
| `BAB_2_TINJAUAN_PUSTAKA_DAN_LANDASAN_TEORI.md` | `28.673` | `4AE65755AD3583FA7D40029E3AD31CEDA1DF1E5CDBE0AB9178A84360C4898443` | `2537F202ECA5E665` |
| `BAB_3_METODOLOGI_PENELITIAN.md` | `31.747` | `0B565367CD5529B1B3C7CF40F21F5BECB65F759E54DBB9DBC08ED148FB7B48DB` | `132982FA4D255914` |
| `BAB_4_HASIL_DAN_PEMBAHASAN.md` | `95.478` | `21A3E28FD78FA12A125EAD7C9CA2173D2233AF7287F915B044F397859B662558` | `A6DA977812B9A821` |
| `BAB_5_KESIMPULAN_DAN_SARAN.md` | `15.510` | `434B1A449A8E7C3C89DD2FD5C545FAF6AD691997776DF56C3B9AD3AE02DCE681` | `1E50835AC3654B91` |
| `DAFTAR_PUSTAKA.md` | `5.067` | `F023FC3B383FB5698753454C622D04957E03338279E59503F3B86617081E5DFD` | `E0CA41D124B61FC3` |

- **Perubahan pokok per berkas (menurut `RINGKASAN` §2 dan diverifikasi cocok dengan `git diff --stat`: `+380 / -206` baris):**
  - `00_INDEX_DAN_HALAMAN_DEPAN.md`: busur 4 tahap (`EXP001`-`EXP006`, fase eksperimen dikunci), ringkasan Blok 1-4 `EXP006`, 1 opsi judul lengkap + 1 opsi judul ringkas, Matriks Ketertelusuran Audit `EXP001`-`EXP006`, label wajib di halaman depan.
  - `BAB_1_PENDAHULUAN.md`: Tahap 4 (`EXP006`) di §1.1, `RQ6` di §1.2, butir 8 Batasan Lingkup berisi 7 batasan klaim wajib di §1.3, Tujuan ke-6 di §1.4, sintesis kontribusi mekanistik terkalibrasi di §1.5.
  - `BAB_2_TINJAUAN_PUSTAKA_DAN_LANDASAN_TEORI.md`: subbab baru **§2.5.4** (*monotone shrinkage* & kontrol kapasitas $K$-setara, pencocokan lintas-zona & uji permutasi blok, kalibrasi *split conformal* & batas *exchangeability*, kelayakan ambang tunggal Neyman-Pearson), catatan batas uji Wilcoxon lintas-dimensi di §2.6, dan seluruh 3 typo "korupsi" diganti "kerusakan citra (*image corruption*)".
  - `BAB_3_METODOLOGI_PENELITIAN.md`: diagram Mermaid (Gambar 3.1) & Tabel 3.1 menjadi 4 tahap; subbab baru **§3.7** Desain Eksperimen Tahap 4 (`EXP006` Blok 1-4, Tabel 3.4); pemisahan 3 lapis independensi data di §3.2.3; catatan transparan perbaikan minor `import torch` baris 29 pada `analyze_exp006_results.py`.
  - `BAB_4_HASIL_DAN_PEMBAHASAN.md`: subbab baru **§4.9** (`EXP006` Blok 1-4) dengan **5 tabel teraudit baru (Tabel 4.11-4.15)**, pembaruan **§4.10** Sintesis 4 Tahap & 7 Keterbatasan Intrinsik, serta penutupan catatan minor `v1.2+` (korelasi `std_intensity` vs `fg_mean_intensity`, detail `vs M1` McNemar defek `T1`, *3-seed tie* `0,896%` = `7/781`, pembingkaian dugaan mekanistik resolusi spasial `B4`).
  - `BAB_5_KESIMPULAN_DAN_SARAN.md`: jawaban proporsional `RQ1`-`RQ6`; saran lama "uji `B4+AD1` dan `b1.10`" diganti 4 arah riset lanjutan (akuisisi optik pabrik fisik *untouched*, kebijakan ambang *regime-aware*, pelacakan *Part ID* & masker piksel cacat, integrasi multi-objek & akselerasi GPU `M1`).
  - `DAFTAR_PUSTAKA.md`: **4 referensi primer baru** `EXP006` (**Angelopoulos & Bates, 2023**; **Bae, Lee, & Kim, 2023**; **Tong, Feng, & Li, 2018**; **Winkler et al., 2014**) sehingga total **`16/16`** referensi aktif; entri APA 7th `Defard et al. (2021)` dan `Roth et al. (2022)` dirapikan.
- **Kepatuhan terhadap 7 batasan klaim, 3 catatan QA, dan koreksi P0 `ResearcherE` (ringkas):** label *"Simulasi Adaptasi Terkontrol - Evaluasi Diagnostik-Eksploratori Mekanistik pada Previously Exposed Test Set ($n = 870$)"* terpasang di Halaman Depan, Bab I, III, IV, V; batas marginal `3/61` (`k=58`) dan `6/61` (`k=55`) dinyatakan sebagai sifat teoritis bersyarat; `20/30` dipisah dari `0/40` dan `6/60`; nilai `p_wilcoxon_raw` lintas-dimensi tidak dikutip (`0` kemunculan); `T_obs < 0` dijelaskan secara aljabar; `B4+AD1` vs `AD3` dibingkai sebagai *trade-off* dimensi; catatan *overlap* `s100`/`s2026` dicantumkan; keenam nilai $\delta$ terkunci untuk takarir `fig1_block2_capacity_decomposition.png` dicantumkan (`0,0377` hanya panel `Scheme A | B4`; panel lain `0,0418`, `0,0462`, `0,0371`, `0,0487`, `0,0415`).
- **Dampak Git:** sebelum pencatatan, `git status --short` menunjukkan tepat `7` berkas `docs/thesis_draft_v1/*.md` termodifikasi dan `?? .../006_exp005_memory_bank_adaptation_v1/scores/` (sudah tak terlacak sejak sebelumnya). Tidak ada berkas eksperimen/skrip/konfigurasi yang berubah.

### 17.4 Audit Akhir Auditor QA (`LOLOS` / VERIFIED PASS)
- **Berkas:** `Shared\AUDIT_THESIS_V2_2026-12-20.md` (`10.902` byte, SHA-256 `E68953DDF5941DC0A4530ACEE492D8BB451C7F2396B0BAD33F4B379267055832`), disusun `Auditor QA` dalam mode **STRICTLY READ-ONLY** (`0` berkas di `F:\SkripsiIndo` diubah/dibuat/dihapus; tanpa eksekusi GPU/inferensi ulang).

| Pemeriksaan | Hasil Terverifikasi | Status |
| :--- | :--- | :---: |
| SHA-256 & ukuran 7 berkas `v2.0` | `7/7` identik dengan `RINGKASAN` (lihat tabel 17.3). | `PASS` |
| Konsistensi numerik terhadap CSV/JSON `EXP001`-`EXP006` | `0/30` *mismatch* Tabel 4.12, `0/10` Tabel 4.13, `0/10` Tabel 4.14, `0/10` Tabel 4.15; `2/2` graf & `10/10` kolom Tabel 4.11; seluruh butir Blok 1-4, Opsi 1A v2, dan re-analisis `EXP005` cocok (`20/30` vs `0/40` & `6/60` + `3/16` `cross_clip`, Holm `clean`/`opposite`, aturan *oracle* `3,46%` vs `2,82%`, NP `C6`/`C4`, `T_obs < 0`, `jitter +41,28 ms`, CPU `56,54%`, *3-seed tie* `0,896%`). | `COCOK 100%` |
| Kepatuhan 7 batasan klaim `Penguji` | Label wajib terpasang di `00_INDEX`, `BAB_1`, `BAB_3`, `BAB_4`, `BAB_5`; *image-level exchangeability* dinyatakan bersyarat (`0` kemunculan "menopang" pada `S3b`); `0` kemunculan angka terlarang `2,55e-16`/`1,75e-129`; `T_obs < 0` dijelaskan + tanpa klaim lokalisasi piksel; `B4+AD1` vs `AD3` sebagai *trade-off* dimensi; catatan *overlap* `s100`/`s2026` konsisten di Bab I, III, IV, V. | `PASS` |
| Token "korupsi" | `0` kemunculan di `BAB_1`-`BAB_5` dan `DAFTAR_PUSTAKA.md`. Catatan informasi non-pemblokir: kata "korupsi" muncul `1` kali di baris tabel Matriks Kepatuhan `00_INDEX_DAN_HALAMAN_DEPAN.md:84` untuk mendokumentasikan penutupan typo di `BAB_2`. | `PASS` |
| Sinkronisasi sitasi | `16/16` entri primer `DAFTAR_PUSTAKA.md` dikutip aktif di `BAB_1`-`BAB_5`; `0` sitasi yatim, `0` referensi tak terdaftar. | `PASS` |
| Imutabilitas eksperimen & input | `EXP004` `100/100`, `EXP005` `288/288`, `EXP006` `895/895` cocok; `INPUT_HASHES_BEFORE.json` `1.283/1.285` tidak berubah, `2` berkas yang berbeda hanyalah `RESEARCH_STATUS.md` dan `RESEARCH_SCOPE_REGISTRY.json` (pembaruan tata kelola sah pasca-penutupan sesuai Keputusan Lanjutan 16.7). | `PASS` |
| Status Git saat audit (`HEAD` `412219d9...`) | Hanya `M` pada 7 berkas `docs/thesis_draft_v1/*.md` plus folder `scores/` yang sudah *untracked* sebelumnya. | `PASS` |

- **Di luar ruang lingkup audit ini:** `PROPOSAL_SKRIPSI_v1.docx` sudah diaudit terpisah pada putaran sebelumnya dan tidak termasuk perubahan `v2.0`; tidak ada eksekusi ulang GPU/inferensi. Artefak audit: laporan di `Shared` + skrip verifikasi sementara di `scratch/` workspace agen Auditor QA.

### 17.5 Verifikasi Hash & Integritas saat Pencatatan (Notulen)
| Dokumen | SHA-256 | Ukuran | Catatan |
| :--- | :--- | ---: | :--- |
| `Shared\CHALLENGE_RESEARCHERE_2026-12-20.md` | `CCF12685FE55CCE1B7C1EB00556625F43829AC4FC4E2C9DF8CEF3E163FA2434E` | `22.264` B | Identik di root `Shared`, folder transfer `92f211e4-...`, dan lampiran |
| `Shared\RINGKASAN_PROPOSAL_DAN_V2_2026-12-20.md` | `AABFD3FFAAEEA27563F37BF497F632C25064CF4825E42C94BA56CC6CB21D7677` | `19.132` B | Identik di root `Shared`, folder transfer `92f211e4-...`, dan lampiran |
| `Shared\AUDIT_THESIS_V2_2026-12-20.md` | `E68953DDF5941DC0A4530ACEE492D8BB451C7F2396B0BAD33F4B379267055832` | `10.902` B | Identik di root `Shared`, folder transfer `92f211e4-...`, dan lampiran |
| `docs\thesis_draft_v1\*` (7 berkas) | lihat tabel 17.3 | `228.505` B total | `7/7` cocok dengan `RINGKASAN` & audit; `7/7` backup `v1.2` di folder agen `researcherP` cocok dengan hash `v1.2` |
| `docs\RESEARCH_DECISION_LOG_03.md` (sebelum entri ini) | `AB7A846FF48E389A0E2BACA52C9BD0B3FE6DD856806D3951025988DB6437C7C1` | `44.767` B | Disalin ke `backup_RESEARCH_DECISION_LOG_03_before_kep17_2026-12-20.md`; hash backup identik |

- **Kondisi Git sebelum pencatatan:** `HEAD` `412219d9f99826bc29634f92f6b56da5c8cf51e5`; `git status --short` hanya 7 berkas naskah `M` + `?? .../006_exp005_memory_bank_adaptation_v1/scores/`. Tidak ada perubahan pada `RESEARCH_STATUS.md`, `RESEARCH_SCOPE_REGISTRY.json`, skrip, konfigurasi, tabel, figur, atau manifest `EXP001`-`EXP006`.

### 17.6 Ringkasan Prasyarat Finalisasi `PROPOSAL_SKRIPSI_v1.docx` (menurut `RINGKASAN` §3)
- **Berkas yang dirujuk:** `F:\SkripsiIndo\casting_product_anomaly_detection\docs\proposal_skripsi_v1\PROPOSAL_SKRIPSI_v1.docx` (di-commit pada `16c6207`). **Belum diubah** dalam proses integrasi `v2.0` ini; keputusan sikap proposal dan judul resmi berada pada peneliti & Prof. Rosa.
- **Keputusan sikap proposal (untuk dipilih peneliti & Prof. Rosa):**
  - **Opsi A - Tetap prospektif untuk Seminar Proposal:** pertahankan struktur rencana prospektif saat ini; lengkapi placeholder administratif `[ISI...]`, perbaiki typo minor, tetapkan judul resmi Prof. Rosa; opsional menambah 1 paragraf rencana validasi mekanistik kapasitas-setara & kalibrasi non-*oracle* `EXP006` secara prospektif.
  - **Opsi B - Penyelarasan ke busur 4 tahap (`EXP001`-`EXP006`) untuk arsip akhir:** perluas Bab I-III proposal agar mencakup rencana Tahap 4 (`EXP006`: *split conformal* $n=60$, kontrol kapasitas $K$-setara, zona radial invarian-rotasi, simetri `B4+AD1` vs `AD3`, uji NP $\mathcal{C}_6$/$\mathcal{C}_4$) dan regenerasi `gambar_3_1_alur_pengolahan_data.png` & `gambar_3_2_desain_arsitektur_sistem.png`.
- **Status `2` tanda `*` Markdown di subbab `2.2.4`:** **terverifikasi sudah bersih** (`0` sisa `*` Markdown di `2.2.4` maupun seluruh berkas DOCX) sejak revisi prospektif 19 Des 2026 (Keputusan Lanjutan 12). Satu-satunya karakter `*` di `word/document.xml` adalah notasi matematis sah **`S(x*)`** pada paragraf `P351`.
- **Perbaikan teks & format minor yang wajib ditutup:**

| No | Lokasi | Temuan | Perbaikan |
| :-: | :--- | :--- | :--- |
| 1 | `P353` (§3.4 Desain Sistem) | Salah ketik "berdukungan" ("pustaka PyTorch (berdukungan akselerasi CUDA)"). | Ganti menjadi "(dengan dukungan akselerasi CUDA)". |
| 2 | `P152`, `P172`, `P182` (Bab II §2.1 & Tabel 2.1) | Tiga kemunculan "korupsi citra". | Seragamkan dengan naskah `v2.0`: "kerusakan citra (*image corruption*)". |
| 3 | `P1` (halaman sampul) & `P20` (halaman pengesahan) | Catatan opsi judul sementara `[JUDUL KERJA SEMENTARA ...]`. | Hapus seluruh baris catatan setelah Prof. Rosa mengesahkan judul final. |
| 4 | Seluruh dokumen Word | Daftar Isi, Daftar Gambar, Daftar Tabel belum tentu mutakhir. | Jalankan `Ctrl+A` $\to$ `F9` (*Update Field*) di Microsoft Word sebelum ekspor PDF. |

- **Inventarisasi placeholder `[ISI...]`:** **`19` tag** (`17` tag `[ISI: ...]` + `2` tag `[ISI/KONFIRMASI: ...]` untuk nama/gelar dan NIP Pembimbing Utama Prof. Rosa). **Koreksi hitungan:** Keputusan Lanjutan 16.6 menyebut `18` `[ISI: ...]` berdasarkan informasi sebelum inspeksi XML langsung; angka terverifikasi di `RINGKASAN` §3.3 adalah `19` tag. Rincian per paragraf:

| Paragraf | Jumlah tag | Lokasi |
| :---: | :---: | :--- |
| `P6` | 2 | Halaman Sampul: nama lengkap mahasiswa, NIM |
| `P22` | 2 | Halaman Pengesahan: nama lengkap mahasiswa, NIM |
| `P24` | 1 | Halaman Pengesahan: tanggal/bulan/tahun ujian proposal |
| `P30` | 1 | `[ISI/KONFIRMASI: Prof. Dr. Eng. Rosa Andrie Asmara, S.T., M.T.]` (gelar/ejaan Pembimbing Utama) |
| `P31` | 1 | `[ISI/KONFIRMASI: NIP PEMBIMBING UTAMA]` |
| `P42`, `P43` | 2 | Halaman Pengesahan: nama & gelar Pembahas I, NIP Pembahas I |
| `P54`, `P55` | 2 | Halaman Pengesahan: nama & gelar Pembahas II, NIP Pembahas II |
| `P68`, `P71` | 2 | Mengetahui: nama & gelar Ketua Jurusan TI aktif, Ketua Prodi D4 TI aktif |
| `P72`, `P73` | 2 | Mengetahui: NIP Ketua Jurusan TI, NIP Ketua Prodi D4 TI |
| `P267` | 3 | Bab III §3.1 Waktu & Tempat: durasi penelitian, bulan mulai s.d. selesai 2026/2027, lokasi penelitian |
| `P362` | 1 | Bab IV Jadwal Penelitian (Tabel 4.1): penyesuaian nama bulan kalender akademik |

- **Dua opsi judul untuk pengesahan Prof. Rosa (tetap klasifikasi resmi *Simplified PatchCore*):**
  1. **Judul ringkas (18 kata, rekomendasi utama):** *Analisis Ketahanan Fotometrik, Adaptasi Memory Bank, dan Batas Kelayakan Ambang pada Simplified PatchCore untuk Deteksi Anomali Visual Produk Cor*.
  2. **Judul lengkap (24 kata, cakupan eksplisit seluruh tahap `EXP001`-`EXP006`):** *Analisis Ketahanan Fotometrik, Mitigasi Pra-Pemrosesan, Adaptasi Memory Bank Sampel Normal Terbatas, dan Batas Kelayakan Ambang pada Simplified PatchCore untuk Deteksi Anomali Visual Produk Cor*.
- **Bekal sidang:** `RINGKASAN` §4 memuat 7 pertanyaan sidang tersulit beserta jawaban ringkasnya, diselaraskan dengan `CHALLENGE_RESEARCHERE_2026-12-20.md`: (1) *monotone shrinkage* vs selektivitas penurunan skor normal; (2) mengapa `0/40` meski ada target `2,25% / 3,84%`; (3) mengapa gagal `FPR <= 5%` tidak membantah teorema konformal; (4) mengapa zona asli tidak dipakai sebagai perbaikan deteksi; (5) apakah `B4` kehilangan *pinhole* karena *upsampling* (masih hipotesis); (6) apakah `C6` membuktikan mustahilnya satu ambang inspeksi; (7) beda praregistrasi `EXP006` dengan validasi konfirmatori.

### 17.7 Pencatatan Git & Integritas
- Entri ini murni aditif terhadap isi log sebelum baris peta berkas; baris peta berkas baru untuk integrasi `v2.0` ditambahkan di akhir tabel peta. Backup log sebelum entri ini: `backup_RESEARCH_DECISION_LOG_03_before_kep17_2026-12-20.md` di folder agen Notulen (SHA-256 `AB7A846FF48E389A0E2BACA52C9BD0B3FE6DD856806D3951025988DB6437C7C1`, `44.767` byte, identik dengan berkas sebelum entri).
- **Kebijakan Git yang dijalankan Notulen atas tugas Aslab:** 7 commit terpisah, satu untuk setiap berkas `docs/thesis_draft_v1/` (`00_INDEX_DAN_HALAMAN_DEPAN.md`, `BAB_1_PENDAHULUAN.md`, `BAB_2_TINJAUAN_PUSTAKA_DAN_LANDASAN_TEORI.md`, `BAB_3_METODOLOGI_PENELITIAN.md`, `BAB_4_HASIL_DAN_PEMBAHASAN.md`, `BAB_5_KESIMPULAN_DAN_SARAN.md`, `DAFTAR_PUSTAKA.md`) + 1 commit terpisah untuk `RESEARCH_DECISION_LOG_03.md` (total 8 commit). Setiap pesan commit diakhiri trailer `Co-authored-by: OpenBot <335604065+openbotgit[bot]@users.noreply.github.com>`. Tidak dijalankan `git rebase`, `git reset`, `git commit --amend`, atau `git push`; `006_exp005_memory_bank_adaptation_v1/scores/` dan seluruh bukti numerik `EXP001`-`EXP006` tidak disentuh. Hash 8 commit baru tercatat di riwayat Git dan laporan kepada Aslab.
- `RESEARCH_STATUS.md` dan `RESEARCH_SCOPE_REGISTRY.json` tidak diubah dalam pencatatan ini; hash keduanya tetap seperti pada Keputusan Lanjutan 16.7.

---

## Keputusan Lanjutan 18 (20 Des 2026, Malam WITA): Keputusan Resmi Opsi A `PROPOSAL_SKRIPSI_v1.docx` dan Penyelesaian Diskusi Imersif 4 Putaran menuju Naskah `v2.1` (`LOLOS`, `24/24` Sitasi)
- **Status:** Peneliti menetapkan **Opsi A** untuk `PROPOSAL_SKRIPSI_v1.docx`: proposal **tetap menjadi rencana awal Seminar Proposal yang prospektif**, tanpa memuat hasil eksperimen pasca-eksekusi. Hasil `EXP001`-`EXP006` dan seluruh revisi retrospektif masuk ke **naskah skripsi** (`docs/thesis_draft_v1/`), bukan ke proposal. Berkas `PROPOSAL_SKRIPSI_v1.docx` **tidak diubah** (tetap pada commit `16c6207`, SHA-256 `B14A3D61C1DC866285B84716D0AA078E0733227F7A33F056B1798257BEEE2A4A`).
- **Hasil putaran 4:** Tujuh berkas naskah diperbarui ke **`v2.1`**; **Auditor QA** memberi putusan **`LOLOS` (VERIFIED PASS)** dengan **`24/24` rujukan** terverifikasi dua arah dan **`0` *mismatch*** terhadap CSV/kode. Tidak ada eksperimen baru, pelatihan, inferensi, atau perubahan bukti numerik `EXP001`-`EXP006`.
- **Dasar keputusan Opsi A:** keputusan resmi peneliti yang diteruskan melalui pesan Aslab (20 Des 2026), selaras dengan `SINTESIS_V2_1_RESEARCHERE_2026-12-20.md` §4 ("`PROPOSAL_SKRIPSI_v1.docx` tetap Opsi A untuk Seminar Proposal. Pertahankan sifat prospektifnya."). **Catatan verifikasi:** tidak ada dokumen keputusan bertanda tangan terpisah yang diperiksa Notulen; status "resmi" dicatat sebagai laporan yang diteruskan melalui Aslab.
- **Batas kewenangan:** entri ini tidak mengotorisasi eksperimen baru atau perubahan data. Fase eksperimen `EXP001`-`EXP006` tetap dikunci sesuai Keputusan Lanjutan 16.

### 18.1 Kronologi Diskusi Imersif 4 Putaran (WITA, 20 Des 2026)
| Waktu | Putaran | Peristiwa | Bukti |
| :--- | :--- | :--- | :--- |
| 18:50:16 | 1 | `ResearcherE` menerbitkan **bedah naskah `v2.0`**: 7 koreksi `P0`, koreksi `P1` presisi, 8 paper baru + 2 pembaruan sumber, dan 5 tesis untuk debat. | `Shared\BEDAH_V2_DAN_PAPER_RESEARCHERE_2026-12-20.md` |
| 18:51:18 | 2 | `Dospem` menyaring literatur (4 rujukan inti + 2 pembaruan + 4 pelengkap), menyetujui 5 tesis, dan memutuskan **seluruh `P0` wajib masuk `v2.1`**. | `Shared\ARAHAN_DOSPEM_PUTARAN2_2026-12-20.md` |
| 18:52:47 | 2 | `Penguji` memverifikasi **`4/4` temuan tersembunyi** `ResearcherE`, menerima 5 tesis **dengan syarat**, dan memasang pagar anti-*overclaim* untuk 8 paper baru + 2 pembaruan. | `Shared\TANGGAPAN_PENGUJI_PUTARAN2_2026-12-20.md` |
| 19:00:41 | 3 | `ResearcherE` menerbitkan **sintesis cetak biru `v2.1`**: angka/unit konsisten antarbab, instruksi per berkas, redaksi siap pakai, dan `24` rujukan. | `Shared\SINTESIS_V2_1_RESEARCHERE_2026-12-20.md` |
| 19:09-19:15 | 4 | `researcherP` mengeksekusi revisi `v2.0 -> v2.1` pada 7 berkas; backup `v2.0` ber-SHA-256 dibuat. | `LAPORAN_REVISI_V2_1_2026-12-20.md`; folder backup `thesis_draft_v2_0_before_v2_1_2026-12-20` |
| 19:16:11 | 4 | `researcherP` menerbitkan laporan revisi (hash sebelum/sesudah, ringkasan per berkas, audit otomatis `24/24`, `0` token terlarang, `32/32` token wajib). | `Shared\LAPORAN_REVISI_V2_1_2026-12-20.md` |
| 19:20:49 | 4 | `Auditor QA` menerbitkan audit independen **`LOLOS`** atas `v2.1` (`24/24` rujukan, `0` *mismatch*). | `Shared\AUDIT_THESIS_V2_1_2026-12-20.md` |
| 19:21:11 | penutup | Aslab mengirim tugas pencatatan Keputusan 18 + 8 commit terpisah ke Notulen. | pesan Aslab `26da2aa6-...` |
| 20 Des (malam) | penutup | Notulen mencatat Keputusan 18 secara aditif (dengan backup log) dan membuat 8 commit: 7 berkas `thesis_draft_v1/` masing-masing 1 commit + 1 commit log ini. | riwayat Git; `backup_RESEARCH_DECISION_LOG_03_before_kep18_2026-12-20.md` |

### 18.2 Putaran 1 - Bedah Naskah `v2.0` oleh `ResearcherE`
- **Berkas:** `Shared\BEDAH_V2_DAN_PAPER_RESEARCHERE_2026-12-20.md` (`30.303` byte, SHA-256 `2F3818B46EE93AFBE9F622EEE2850877B20B941D21D1694026D6C0A084BDD586`). Cakupan: 7 berkas `v2.0` (1.117 baris fisik), `AGENTS.md`, ketetapan lingkup/status, log keputusan 02-03, indeks reassessment, matriks klaim 12 Des, protokol terkunci, laporan Lab, audit QA, dan putusan Penguji. `0` perubahan di `F:\SkripsiIndo`.
- **Tiga temuan paling berpengaruh:** (a) dua simpulan *ablation* bertentangan dengan tabelnya sendiri (`A2` `0,9609` vs `B4` `0,9558` vs `B6` `0,9989`); (b) salah atribusi angka literatur impeller Lim et al. (`99,4%`/`90,0%` adalah PatchCore pembanding, bukan metode usulan `99,81%`/`90,66%`); (c) implementasi pembobotan `b=9` lokal disamakan dengan Persamaan 7 PatchCore padahal urutan `topk`/`max` berbeda.
- **Tujuh koreksi `P0`:**

| No | Pokok koreksi | Inti |
| :-: | :--- | :--- |
| 1 | Peringkat `A2`/`B4`/`B6` | `B4` `0,9558` tertinggi **di cabang `M1`** dan FPR rata-rata terendah `24,09%`; `A2` `0,9609` tertinggi **seluruh *ablation***; `B6` `0,9989` tertinggi **referensi**. |
| 2 | Arah efek `K=10.000` | Di `M0` FPR turun `46,19% -> 37,08%` (`A4`); di `M1` naik `28,09% -> 29,21%` (`B6`). Efek bergantung representasi, kondisi, dan kalibrasi ulang. |
| 3 | Rumus `b=9` | Pisahkan `S_Roth` (Pers. 6-7, tetangga `N_b(m*)` di sekitar anchor terpilih) dari `S_lokal,b` (`exp004_core.py:451-473`, `topk` per patch kueri lalu `max`); hasil EXP004 hanya untuk varian lokal. |
| 4 | Angka Lim et al. (2025) | Metode usulan `99,81%` (citra) / `90,66%` (piksel); `99,4%` / `90,0%` milik PatchCore pembanding; hapus klaim pasti "turunan Kaggle". |
| 5 | Klaim "*zero leakage*" & reproduksi | Ganti dengan "tidak terdeteksi irisan eksak ID/hash/piksel", akui peran `test.csv` pada evaluasi/seleksi eksploratori `Mbest`/diagnostik *oracle*, dan bedakan RNG `self.device` (`patchcore.py:144-160`) vs `torch.Generator(device="cpu")` (`exp006_core.py:543-577`). |
| 6 | Fraksi klip `b1.10` | `b1.10` bukan "non-saturasi": fraksi klip atas rata-rata `4,10%` pada normal; gunakan "pencerahan transisi". |
| 7 | Unit `20/30` vs `0/40` vs `0/56` & `0/14` | Tiga penyebut berbeda (selektivitas mekanistik, gerbang komparatif non-*oracle*, kelayakan simultan); `cross_clip` tetap sekunder; `T_obs` adalah selisih rerata skor defek-normal. |
| 8 | Bibliografi & satuan | PNI `6373-6383` (MVTec AD/BTAD/VisA), Kwak & Lee vol. `13, 1037-1048`, Angelopoulos & Bates DOI `10.1561/2200000101`, Heckler-Kram 2026; selisih latensi `+38,96 ms` per batch 10 RoI, `41,28 ms` selisih median antar-sesi, bukan *jitter*. |

- **Koreksi `P1` (presisi tafsir):** logika abstrak EN (*image-level exchangeability*), pemisahan motivasi kelangkaan defek vs prevalensi uji `781/870`, `E_i >= 0` dan `sqrt(d)` sebagai ilustrasi skala norma, `630 klaster` hanya untuk `S3b`, `val_p95` vs `test_norm_p95` sebagai perbedaan ekor, `anchor hit` non-kausal, `T1`/`T2` `b1.25 -> b0.60` (`FPR 40,45%` vs `M0 43,82%`; `T2 52,81%`), tiga aturan *oracle* `AD3_A c1.30` (`4,49%/3,46%`, `5,62%/2,82%`, `4,49%/2,82%`), serta `C4` dibaca dari empat `eval_condition` (`AD3_B` FPR `8,99%`/FNR `2,18%`; `B4_AD1_B` FNR `7,30%`/FPR `1,12%`).
- **Literatur:** 8 paper baru + 2 pembaruan sumber. Empat inti: **Hendrycks & Dietterich (2019)**, **Heckler, König, & Bergmann (2023)**, **Barber et al. (2023)**, **Gonzalez (1985)**. Dua pembaruan: **Tong et al. (2018)** dan **Heckler-Kram et al. (2026, IJCV 134 artikel 175)**. Empat pelengkap: **Hyun et al. (2024)**, **Huang et al. (2022)**, **Dunn et al. (2023)**, **Tibshirani et al. (2019)**.
- **Lima tesis debat:** (1) estimand utama selektivitas vs target tunggal vs ambang lintas kondisi; (2) kendali FPR mana yang dipertahankan di sidang; (3) luas arti "gagal satu ambang"; (4) apakah zona radial menyelamatkan pemisahan atau menunjukkan biaya pembatasan; (5) bukti minimum untuk menyebut *clipping* dan `layer3` menghilangkan cacat mikro.

### 18.3 Putaran 2 - Debat `Dospem` dan `Penguji`
- **`Dospem`** (`Shared\ARAHAN_DOSPEM_PUTARAN2_2026-12-20.md`, `8.334` byte, SHA-256 `B474D1D62859D80FD967EE51C7AB884EF9DD1161CA00D46D7A868E40C422BA95`, mode *read-only*):
  - **Penyaringan literatur anti-*bloat*:** 4 paper baru + 2 pembaruan wajib masuk; 4 paper sisanya cukup 1 kalimat (Hyun di §2.5.3; Huang di §5.2; Dunn & Tibshirani berbagi 1 kalimat di §5.2).
  - **5 tesis disetujui:** struktur tiga jawaban berurutan (`20/30` -> `0/40` -> `0/56`/`0/14`); pemisahan jaminan marginal `3/61`, FPR empiris `n=89`, dan ketiadaan jaminan populasi komponen baru; `C6` sebagai kendala per kondisi terburuk; `T_obs < 0` sebagai penalti normal + struktur radial informatif; tiga lapis klaim *clipping* (matematis, model teramati, hipotesis mekanistik).
  - **Putusan tegas:** **seluruh temuan `P0` wajib masuk `v2.1`**; koreksi `P1` yang memengaruhi presisi logika dan sitasi juga wajib.
- **`Penguji`** (`Shared\TANGGAPAN_PENGUJI_PUTARAN2_2026-12-20.md`, `11.055` byte, SHA-256 `220346321336FA2540E948F76FB8F213F2DF9B4722970698E99C9C59A97CE201`, mode *read-only*):
  - **`4/4` temuan tersembunyi `ResearcherE` terverifikasi 100% akurat** terhadap CSV, kode (`exp004_core.py:459-468`, `patchcore_paper.txt:510-530`), dan teks literatur lokal (`lim_2025.txt` Tabel 1-2). Poin `b=9`: dilarang menyimpulkan "Eq. 7 PatchCore terbukti gagal"; yang teruji hanya varian lokal.
  - **5 tesis diterima dengan syarat:** catatan redundansi `opposite` di cabang `M1`/`B4` + `cross_clip` sebagai uji spesifisitas; semua *p-value*/CI sebagai statistik deskriptif-bersyarat pada koleksi dan graf proksi; *regime routing* murni arah riset lanjutan dengan pengukuran *routing error*; Blok 3 diagnostik sekunder; frasa "hilang permanen" diganti "konsisten dengan hilangnya sebagian sinyal masukan akibat pemetaan *many-to-one*".
  - **Pagar anti-*overclaim* literatur:** Barber et al. tidak memberi jaminan baru bagi bobot invers grup/deduplikasi; Tong et al. (NP *umbrella*) dipisahkan dari irisan empiris Opsi 1A dan kuantil *split conformal*; Tibshirani et al. dipakai hanya untuk menjelaskan mengapa *weighted conformal covariate shift* tidak otomatis menyelamatkan rezim *clipping*; Dunn et al. dan Gonzalez tidak diklaim terpenuhi oleh *cluster bootstrap*/heuristik JL 128-d; Heckler et al., Hyun et al., Huang et al., dan Hendrycks & Dietterich hanya konteks; Heckler-Kram et al. tetap literatur eksternal dan artefak MVTec lokal berstatus `HISTORICAL`.

### 18.4 Putaran 3 - Sintesis Cetak Biru `v2.1`
- **Berkas:** `Shared\SINTESIS_V2_1_RESEARCHERE_2026-12-20.md` (`46.742` byte, SHA-256 `4CB362283AB2C3103F526145A0F6C8748F41984590D3B43FBDF4FD9E8D693DF4`). Isi: tabel angka/unit konsisten antarbab (`20/30`, `0/40`, `0/56`, `0/14`), instruksi per berkas untuk 7 berkas, redaksi siap pakai (termasuk pasangan abstrak ID/EN Tahap 4), entri daftar pustaka `24` rujukan, serta checklist 5 butir sebelum serah terima.
- **Pesan inti:** kontribusi utama harus muncul dari abstrak hingga kesimpulan, yaitu **adaptasi dengan jumlah vektor bank setara memberi penurunan skor yang lebih selektif pada sebagian konfigurasi, sementara kendali keputusan bergantung pada kebijakan ambang dan kondisi uji**.
- **Pagar yang dipertahankan:** 7 batasan Penguji `EXP006`, batas kesimpulan `S3b`, catatan seed Skema A (`s42` `0/20`; `s100` `18/20`; `s2026` `16/20`), status proposal prospektif, dan larangan menyentuh data/skrip/margin/judul resmi.

### 18.5 Putaran 4 - Eksekusi `researcherP` dan Audit Akhir Auditor QA
- **Laporan eksekusi:** `Shared\LAPORAN_REVISI_V2_1_2026-12-20.md` (`9.153` byte, SHA-256 `90752EBE83AF528906712D7841F0F63260BC665F0002E7B2174EBF65AFC5FF9C`). `researcherP` melaporkan `0` perubahan pada `RESEARCH_STATUS.md`, `RESEARCH_SCOPE_REGISTRY.json`, `RESEARCH_DECISION_LOG_03.md`, `PROPOSAL_SKRIPSI_v1.docx`, dan data `EXP001`-`EXP006`; `0` `git commit`.
- **Backup `v2.0`:** `C:\Users\GabrielBatavia\OpenBot\Agents\agent-30f35199-7862-4f5f-9fe0-1b100672a386\backups\thesis_draft_v2_0_before_v2_1_2026-12-20\` (`7/7` berkas + `SHA256_BACKUP_V2_0.json`). Notulen memverifikasi ulang `7/7` hash backup cocok dengan hash `v2.0` pada Keputusan Lanjutan 17.

| Berkas (`docs/thesis_draft_v1/`) | Ukuran `v2.0 -> v2.1` (Byte) | SHA-256 `v2.0` (awal) | SHA-256 `v2.1` |
| :--- | :---: | :--- | :--- |
| `00_INDEX_DAN_HALAMAN_DEPAN.md` | `25.606 -> 25.671` | `094CDFE2822F5F60...` | `9C447B998432F0211B58938F958BBE1D0AEB7625793665D318E52FBCF5A5D270` |
| `BAB_1_PENDAHULUAN.md` | `26.424 -> 28.016` | `2AFFEA1C19303328...` | `CD7CABADC94C82E65CA6E90D5B3C19BA01B2DE5FAFE8C431BBC1F53F0C343335` |
| `BAB_2_TINJAUAN_PUSTAKA_DAN_LANDASAN_TEORI.md` | `28.673 -> 33.735` | `4AE65755AD3583FA...` | `DEBD0473BF9BA4B8B4CD3766A360EFA5A9B56E4A28CDFC95DBE3D7411CE41BEF` |
| `BAB_3_METODOLOGI_PENELITIAN.md` | `31.747 -> 34.884` | `0B565367CD5529B1...` | `B257AFC418099E58DF28ED8181811DD58B56C4A5365C810E1D48CDBF8CC1F979` |
| `BAB_4_HASIL_DAN_PEMBAHASAN.md` | `95.478 -> 98.607` | `21A3E28FD78FA12A...` | `3D202EFA14E87DCB4273B1B92698A9B7C6C77B2F3A4EB209E399FFC2E4AC8CA0` |
| `BAB_5_KESIMPULAN_DAN_SARAN.md` | `15.510 -> 15.758` | `434B1A449A8E7C3C...` | `F3C49A4D588901310CA25A9F813E2C75484FA68E7037FC5EC19EF1C48F24DF2A` |
| `DAFTAR_PUSTAKA.md` | `5.067 -> 6.661` | `F023FC3B383FB569...` | `6409A4278CBB5C65815A2487AE7C86C2029C74A767AEE67ABF1CA5D94680FAA4` |

- **Perubahan pokok per berkas (ringkas, dari laporan `researcherP`):**
  - `00_INDEX`: penanda `v2.1`, abstrak ID/EN sepadan (tesis utama, prevalensi `781/870`, penggantian "*zero leakage*", metrik `M3` `0,8700`, varian lokal `b=9`, peringkat `A2`/`B4`/`B6`, konvensi Opsi 1A v2 `4,49%/2,82%`, `+41,28 ms`), Daftar Isi `24` rujukan, 5 baris bukti `P0`/`P1` baru.
  - `BAB_1`: integrasi Hendrycks & Dietterich (2019) dan Heckler-Kram et al. (2026); pemisahan konteks umum cacat vs label tingkat citra; paragraf transparan `test.csv`; revisi redaksi `RQ3`/`RQ5`/`RQ6` dan tujuan; fokus §1.5 pada urutan tiga penyebut dan *trade-off* `B4`.
  - `BAB_2`: koreksi `P0` Tabel 2.1 (Lim, Bae, Heckler-Kram, Kwak & Lee); Heckler et al. (2023) §2.4.1; Gonzalez (1985) §2.4.2 + hapus "*convex hull*"; tiga notasi skor `S_1NN`/`S_Roth`/`S_lokal,b` §2.4.3-2.4.4; Hendrycks & Dietterich §2.5.1; aljabar `M1` §2.5.2; Hyun et al. §2.5.3; Barber et al. & Tong et al. + pagar §2.5.4; `sqrt(d)` sebagai ilustrasi §2.6.
  - `BAB_3`: label `630 klaster` khusus `S3b`; peran `test.csv` di Tabel 3.1/§3.2.3; atribusi RNG `self.device` vs CPU dan heuristik *farthest-first* 128-d; catatan amplop `tau` historis; penguncian `Mbest` dan varian lokal `b=9`; pembedaan Skema A/B vs kapasitas-setara; `k=ceil((n+1)(1-alpha))`, `nextafter`, maksimum per citra, `cross_clip` sekunder; keluarga Holm eksplisit dan `p_MC` per baris.
  - `BAB_4`: koreksi §4.1-4.3 (ekor normal, bukti klip `EXP003` `23,42%` vs `11,56%` pada `b1.25`, relokasi *argmax*, asosiasi *feature drift*); §4.4 (judul "Kegagalan `M1` pada Saturasi Digital Tinggi", paragraf many-to-one, non-kesetaraan FNR); koreksi `P0` §4.5 (`A2`/`B4`/`B6`, `A4`/`B6` dengan dua kontras Holm, varian lokal `b=9`); §4.8 (transisi `b1.10` `4,10%`, *spillover* bergantung kondisi/ambang, tiga aturan *oracle*, `anchor hit` non-kausal, `+38,96 ms` vs `523,99 ms` vs `+41,28 ms`); §4.9 (Barber/Gonzalez/Heckler/Tong, `T_obs < 0`, `C4` 4 kondisi vs agregat `C6`); §4.10 (Heckler-Kram).
  - `BAB_5`: penyelarasan penuh `RQ1`-`RQ6` (termasuk teks baku `RQ3`, urutan tiga penyebut, pemisahan `cross_clip`, zona radial, `B4+AD1` vs `AD3`, kegagalan `C4`); §5.2 dengan Heckler-Kram, Huang, dan kalimat gabungan Dunn-Tibshirani.
  - `DAFTAR_PUSTAKA`: `24` rujukan terverifikasi; 8 entri baru (Barber, Dunn, Gonzalez, Heckler, Hendrycks & Dietterich, Huang, Hyun, Tibshirani) + pembaruan Tong (2018), Heckler-Kram (2026), Bae (halaman), Kwak & Lee (volume), Angelopoulos & Bates (DOI).
- **Audit akhir:** `Shared\AUDIT_THESIS_V2_1_2026-12-20.md` (`17.207` byte, SHA-256 `0700ADD2BEA549827EB2F8EFDBEAF5349C2EBCC8E8114D70D4EDED6DE8411778`), mode **STRICTLY READ-ONLY** (`0` berkas `F:\SkripsiIndo` diubah/dibuat/dihapus).

| Pemeriksaan Audit | Hasil |
| :--- | :--- |
| Integritas 7 berkas `v2.1` | `7/7` ukuran dan SHA-256 cocok dengan laporan `researcherP`; `7/7` hash `v2.0` pada `SHA256_BACKUP_V2_0.json` tersimpan. |
| Koreksi `P0`/`P1` Putaran 2 | Seluruh koreksi peringkat `A2`/`B4`/`B6`, arah `K=10.000`, pemisahan rumus lokal `b=9` vs Pers. (7) Roth, angka & protokol Lim et al., pencabutan "*zero leakage*", atribusi RNG, pembacaan `C4` 4 kondisi vs agregat `C6`, dan urutan `20/30 -> 0/40 -> 0/56 & 0/14` cocok `100%` dengan CSV dan kode. |
| `24/24` sitasi | Seluruh entri diverifikasi eksternal (judul, penulis, tahun, *venue*/volume/halaman, DOI/URL), dirujuk aktif di `BAB_1`-`BAB_5`, `0` sitasi yatim dua arah. |
| Pagar anti-*overclaim* | Barber, Tong, Dunn, Tibshirani, Gonzalez, Heckler, Hyun, Huang, Hendrycks & Dietterich, dan Heckler-Kram terpasang konsisten. |
| Token terlarang | `0` pelanggaran (termasuk "zero leakage", "irreversible"/"ireversibel", "aliran campuran", "convex hull", "turunan Kaggle", "FNR spasial", "menopang", "korupsi", angka `p_wilcoxon_raw` lintas-dimensi). |
| Imutabilitas | `git diff --name-only HEAD` hanya 7 berkas `docs/thesis_draft_v1/*.md`; `PROPOSAL_SKRIPSI_v1.docx`, `RESEARCH_STATUS.md`, `RESEARCH_SCOPE_REGISTRY.json`, dan log keputusan tidak berubah; manifest `EXP004` `100/100`, `EXP005` `288/288`, `EXP006` `895/895` cocok `0` *mismatch*. |

- **Dua catatan non-pemblokir Auditor QA:** (a) sitasi in-text `Dabhi` di `BAB_1`-`BAB_3` dapat diseragamkan menjadi `(Dabhi, t.t.)` saat polesan akhir; (b) berkas referensi historis di luar draf (`references/REFERENCE_REGISTER.md`, `LITERATURE_COMPARISON.csv`) masih memuat catatan lama (`99.4%`/"*convex hull*"/"Kaggle-derived") meski naskah `v2.1` sudah dikoreksi penuh. Eksekusi ulang GPU tidak dijalankan; proposal hanya diverifikasi tidak berubah pada level berkas/Git.

### 18.6 Verifikasi Hash Dokumen & Integritas Git saat Pencatatan (Notulen)
| Dokumen | SHA-256 | Ukuran | Catatan |
| :--- | :--- | ---: | :--- |
| `Shared\BEDAH_V2_DAN_PAPER_RESEARCHERE_2026-12-20.md` | `2F3818B46EE93AFBE9F622EEE2850877B20B941D21D1694026D6C0A084BDD586` | `30.303` B | Putaran 1 |
| `Shared\ARAHAN_DOSPEM_PUTARAN2_2026-12-20.md` | `B474D1D62859D80FD967EE51C7AB884EF9DD1161CA00D46D7A868E40C422BA95` | `8.334` B | Putaran 2 |
| `Shared\TANGGAPAN_PENGUJI_PUTARAN2_2026-12-20.md` | `220346321336FA2540E948F76FB8F213F2DF9B4722970698E99C9C59A97CE201` | `11.055` B | Putaran 2 |
| `Shared\SINTESIS_V2_1_RESEARCHERE_2026-12-20.md` | `4CB362283AB2C3103F526145A0F6C8748F41984590D3B43FBDF4FD9E8D693DF4` | `46.742` B | Putaran 3; identik dengan lampiran pesan Aslab |
| `Shared\LAPORAN_REVISI_V2_1_2026-12-20.md` | `90752EBE83AF528906712D7841F0F63260BC665F0002E7B2174EBF65AFC5FF9C` | `9.153` B | Putaran 4; identik dengan lampiran pesan Aslab |
| `Shared\AUDIT_THESIS_V2_1_2026-12-20.md` | `0700ADD2BEA549827EB2F8EFDBEAF5349C2EBCC8E8114D70D4EDED6DE8411778` | `17.207` B | Putusan `LOLOS`; identik dengan lampiran pesan Aslab |
| `docs\thesis_draft_v1\*` (7 berkas `v2.1`) | lihat tabel 18.5 | `243.332` B total | `7/7` cocok dengan laporan revisi dan audit |
| `docs\RESEARCH_DECISION_LOG_03.md` (sebelum entri ini) | `D54E4B4CF38FE2C8E2DDD88DF84348D5F3E4EB236F34EE88F566AABE765267D1` | `70.935` B | Disalin ke `backup_RESEARCH_DECISION_LOG_03_before_kep18_2026-12-20.md`; hash backup identik |
| `docs\proposal_skripsi_v1\PROPOSAL_SKRIPSI_v1.docx` | `B14A3D61C1DC866285B84716D0AA078E0733227F7A33F056B1798257BEEE2A4A` | tidak diubah | Tetap Opsi A, commit `16c6207` |

- **Kondisi Git sebelum pencatatan:** `HEAD` `c450e7cefcbfc27d7570cbd8399b7059dd8bf4cf`; `git status --short` hanya 7 berkas `docs/thesis_draft_v1/*.md` berstatus `M` + `?? .../006_exp005_memory_bank_adaptation_v1/scores/`. `git diff --stat` naskah: `+274 / -243` baris. Tidak ada perubahan pada `RESEARCH_STATUS.md`, `RESEARCH_SCOPE_REGISTRY.json`, proposal, skrip, konfigurasi, tabel, figur, atau manifest `EXP001`-`EXP006`.

### 18.7 Pencatatan Git & Integritas
- Entri ini murni aditif terhadap isi log sebelum baris peta berkas; baris peta baru untuk revisi `v2.1` dan audit Putaran 4 ditambahkan di akhir tabel peta. Backup log sebelum entri ini: `backup_RESEARCH_DECISION_LOG_03_before_kep18_2026-12-20.md` di folder agen Notulen (SHA-256 `D54E4B4CF38FE2C8E2DDD88DF84348D5F3E4EB236F34EE88F566AABE765267D1`, `70.935` byte, identik dengan berkas sebelum entri).
- **Kebijakan Git yang dijalankan Notulen atas tugas Aslab:** 7 commit terpisah, satu untuk setiap berkas `docs/thesis_draft_v1/` (`00_INDEX_DAN_HALAMAN_DEPAN.md`, `BAB_1_PENDAHULUAN.md`, `BAB_2_TINJAUAN_PUSTAKA_DAN_LANDASAN_TEORI.md`, `BAB_3_METODOLOGI_PENELITIAN.md`, `BAB_4_HASIL_DAN_PEMBAHASAN.md`, `BAB_5_KESIMPULAN_DAN_SARAN.md`, `DAFTAR_PUSTAKA.md`) + 1 commit terpisah untuk `RESEARCH_DECISION_LOG_03.md` (total 8 commit). Setiap pesan commit diakhiri trailer `Co-authored-by: OpenBot <335604065+openbotgit[bot]@users.noreply.github.com>`. Tidak dijalankan `git rebase`, `git reset`, `git commit --amend`, atau `git push`; `006_exp005_memory_bank_adaptation_v1/scores/` dan seluruh bukti numerik `EXP001`-`EXP006` tidak disentuh. Hash 8 commit baru tercatat di riwayat Git dan laporan kepada Aslab.
- `RESEARCH_STATUS.md` dan `RESEARCH_SCOPE_REGISTRY.json` tidak diubah dalam pencatatan ini; hash keduanya tetap seperti Keputusan Lanjutan 16.7 (`F9F19333...` dan `E318C5FB...`).

---

## Catatan Lanjutan 19 (20 Des 2026, Malam WITA): Usulan Rencana Opsional Opsi #2 `PaDiM-style` vs `Simplified PatchCore`; Status Usulan, Belum Diotorisasi

- **Status dan sifat entri:** ini **bukan keputusan persetujuan** dan tidak mengubah langkah resmi proyek. `ResearcherE` menerbitkan dokumen usulan berjudul **“Rencana opsional Opsi #2 · PaDiM dan Simplified PatchCore”** (Step 1: desain dan teori) sebagai **usulan untuk Prof. Rosa**. Belum ada persetujuan peneliti atau pembimbing, belum ada otorisasi Step 2, dan belum ada eksekusi. Dokumen tersebut menyatakan seluruh kegiatan lanjutan adalah skenario Step 2 yang memerlukan otorisasi eksplisit.
- **Batas perubahan:** pembuatan dokumen ini tidak mengubah Keputusan Lanjutan 18 (Opsi A untuk `PROPOSAL_SKRIPSI_v1.docx`, naskah `v2.1`, audit QA `LOLOS` `24/24`), tidak membuka kembali fase eksperimen `EXP001`-`EXP006` yang dikunci pada Keputusan Lanjutan 16, dan tidak mengubah bukti numerik terproteksi. `ResearcherE` menyatakan tidak membuka atau menulis berkas di `F:\SkripsiIndo` dan tidak menjalankan model.
- **Berkas:** `C:\Users\GabrielBatavia\OpenBot\Shared\RENCANA_OPSIONAL_OPSI2_PADIM_2026-12-20.md` (`26.603` byte, SHA-256 `310274C4B9112D91A53C19686D8FB0DA5488CC986A2424B524E5644B1085503B`, terbit `20:06:43` WITA). Salinan transfer otomatis di `Shared\Transfers\generated\0e49a48a-45fe-4eeb-b452-2b05923d507b\` tidak diperlakukan sebagai dokumen kedua.

### 19.1 Isi Usulan Step 1 (Desain dan Teori)

| Aspek | Isi usulan `ResearcherE` |
| :--- | :--- |
| **Pertanyaan** | Apakah pergeseran dari skor yang masih mampu mengurutkan citra menjadi keputusan dengan banyak alarm palsu bertahan bila model kenormalan diganti, memakai embedding beku yang sama? Usulan memperluas bukti antar dua aturan skor pada setting casting yang sama. |
| **Dua lengan pembanding** | **PaDiM-style dengan embedding terkendali** (satu Gaussian per posisi grid, kovarians penuh dengan ridge, jarak Mahalanobis via Cholesky) vs **Simplified PatchCore** \(d=550, K=5.000\) (jarak 1-NN global ke bank coreset). |
| **Embedding dan fitur** | WideResNet-50-2 dengan bobot ImageNet yang sama, input \(256\times256\) jalur PIL bilinear, layer `layer2+layer3` → 1.536-d → pemilihan 550 kanal sekali dengan seed 42; grid \(32\times32\); agregasi `max` antarpatch; jadikan embedding, indeks kanal, urutan, dtype, mode inferensi, dan waktu masuknya informasi setara untuk kedua lengan. JL 128-d hanya untuk memilih coreset PatchCore. |
| **Model normal PaDiM-style** | \(\hat\Sigma_q=C_q+\lambda_q I\), dengan usulan awal \(\lambda_q=\max(10^{-6}, 0{,}01\,\mathrm{tr}(C_q)/d)\), \(d=550\), dan \(n=330\) atau 350; faktorisasi Cholesky tanpa ekstraksi invers eksplisit. Ridge dan aturan pemilihan dimensi/kanal harus dibekukan sebelum uji. |
| **Data dan peran** | `train_350` seluruh 350 normal sebagai basis primer; replikasi internal `train_base_330` sebagai komplemen `train_adapt_20_s42`. Kalibrasi 60 normal dari `val_calib_holdout`; evaluasi pada `Previously Exposed Test Set n=870` (89 normal, 781 defek) dengan ID dan kondisi berpasangan. Pool adaptasi 20 citra hanya untuk cabang adaptasi opsional yang perlu otorisasi dan praregistrasi terpisah. |
| **Enam kondisi uji** | \(\mathcal C_6=\) `reference_1.00`, `brightness_0.60`, `brightness_1.10`, `brightness_1.25`, `brightness_1.40`, `contrast_1.30`. Tidak ada rotasi tambahan pada desain primer; `b1.10` disebut sebagai kondisi transisi dengan sebagian klip. |
| **Tiga kebijakan ambang** | Dari 60 normal kalibrasi, \(k=\lceil(n+1)(1-\alpha)\rceil\) → \(k=58\) (p5) dan \(55\) (p10), \(\tau=\mathrm{nextafter}(S_{(k)},+\infty)\). Kebijakan: `T_conf_target` (60 normal pada kondisi target), `T_conf_ref_frozen` (ambang referensi dibekukan ke seluruh C6), `T_conf_joint_C6` (kuantil dari maksimum skor per citra di C6). p5 taraf primer, p10 sensitivitas terkunci. |
| **Hipotesis utama** | (1) Pada `b0.60`, kenaikan FPR pada ambang referensi beku dibandingkan perubahan AUROC, dengan selisih-atas-selisih dan usulan toleransi ekuivalensi ±0,01 AUROC yang masih perlu disetujui; (2) FNR pada `ROC_diag_oracle_fpr5` di `b1.40`, arah selisih ke referensi, dan FNR/FPR ambang target non-oracle; (3) kelayakan satu ambang \(I_{\mathcal C_6}\) pada empat pasangan \((\alpha,\beta)\) dan kebijakan bersama non-oracle. Kriteria “relatif terjaga” harus dikunci sebelum uji. |
| **Metrik dan inferensi usulan** | Jumlah FP/FN, FPR (FP/89), FNR (FN/781), AUROC tingkat citra, BA, perubahan poin persentase, partisi kohort, dan CI berpasangan. Usulan 2.000 replika *cluster bootstrap* mengikuti graf identitas citra; keluarga dua endpoint dengan Holm bila uji formal dipakai; McNemar hanya diagnostik. Semua batas ketergantungan dan status statistik deskriptif-bersyarat pada graf proksi dipertahankan. |

- **Estimasi sumber daya (usulan teori, belum diukur):** per basis, faktor Cholesky float32 \(P=1.024, d=550\) sekitar `1.181,64 MiB`, rerata `2,15 MiB`, total faktor+rerata sekitar `1,16 GiB`; anggaran perencanaan `2,0–3,5 GiB` VRAM (gerbang `<4 GiB reserved`), `3–6 GiB` RAM dengan asumsi sistem `16 GiB`, ruang kerja `2–3 GiB` per basis (`5–6 GiB` bebas untuk dua basis), dan durasi `10–25 menit` per pasangan per basis (`20–50 menit` untuk dua basis berurutan) di RTX 3050 Laptop 6 GB. Semua angka adalah estimasi desain yang harus diukur pada uji kelayakan non-uji bila Step 2 diotorisasi.
- **Cabang opsional yang belum diotorisasi:** M1/adaptasi berpasangan, d=100 sebagai sensitivitas terkunci, `TTA`, cabang adaptasi, atau perluasan klaim pose/lokalisasi. Usulan menekankan tidak memakai label uji, tidak memilih dimensi/seed dari AUROC uji, dan tidak menyebut hasil Step 2 sebelum ada otorisasi serta eksekusi.
- **Posisi terhadap naskah:** usulan menyatakan v2.1 tetap jawaban atas pertanyaan utama yang sudah diaudit. Perluasan lintas metode hanya dibawa sebagai lembar opsi bila diminta; bila disetujui setelah Sempro dan hasil diperiksa, tempatnya adalah lampiran/subbab eksploratori terpisah dengan status dan rujukan silang sendiri. Opsi A dan angka `EXP001`-`EXP006` tetap menjadi acuan terpisah.

### 19.2 Status Otorisasi dan Langkah Berikutnya

| Hal | Status saat pencatatan (20 Des 2026, 21:00 WITA) |
| :--- | :--- |
| Keputusan peneliti/pembimbing atas Opsi #2 | **Belum ada**; dokumen berstatus usulan untuk Prof. Rosa. |
| Otorisasi Step 2 (implementasi, pelatihan, inferensi, uji) | **Belum ada**; wajib eksplisit dan terpisah bila hendak dijalankan. |
| Perubahan langkah resmi | **Tidak ada**; Opsi A dan naskah `v2.1` tetap berlaku, `EXP001`-`EXP006` tetap terkunci. |
| Perubahan berkas di `F:\SkripsiIndo` | **Tidak ada** sejak commit log Keputusan 18 (`3e2d933`, 19:23 WITA) hingga pencatatan ini; satu-satunya perubahan adalah penambahan entri log ini. |
| Tindak lanjut | Tunggu keputusan peneliti/pembimbing; bila Opsi #2 disetujui, tetapkan protokol, otorisasi, lokasi artefak, dan pembekuan konfigurasi secara terpisah sebelum eksekusi. |

### 19.3 Pencatatan & Integritas

- Entri ini **murni aditif** terhadap isi log sebelum baris peta berkas; baris peta baru untuk usulan Opsi #2 ditambahkan di akhir tabel peta.
- Backup log sebelum entri: `backup_RESEARCH_DECISION_LOG_03_before_kep19_2026-12-20.md` di folder agen Notulen (`C:\Users\GabrielBatavia\OpenBot\Agents\agent-1ff685b3-32de-4d74-a6aa-c0771ea2252f\`), `92.757` byte, SHA-256 `A79555054F7A460C71C5D01982B7355450E108009A12C5632CF76E508FDB6B17`, identik dengan log sebelum entri.
- Tidak ada perubahan pada `RESEARCH_STATUS.md`, `RESEARCH_SCOPE_REGISTRY.json`, `PROPOSAL_SKRIPSI_v1.docx`, `docs/thesis_draft_v1/`, kode, konfigurasi, tabel, figur, atau bukti numerik `EXP001`-`EXP006`. Folder `006_exp005_memory_bank_adaptation_v1/scores/` tetap tidak dilacak dan tidak disentuh.
- **Verifikasi dokumen usulan:** berkas `Shared\RENCANA_OPSIONAL_OPSI2_PADIM_2026-12-20.md` berukuran `26.603` byte dan SHA-256 `310274C4B9112D91A53C19686D8FB0DA5488CC986A2424B524E5644B1085503B`; tidak ada berkas baru lain di `Shared` atau `F:\SkripsiIndo` antara `19:24` dan `21:00` WITA selain salinan transfer otomatis dokumen tersebut. Status ini dicatat dari pembacaan langsung dokumen usulan, bukan sebagai persetujuan.

---

## Keputusan Lanjutan 20 (21 Des 2026, Sore WITA): Jalur Opsional Opsi #2 Dieksekusi (`OPTIONAL_PADIM_COMPARISON_v1`), Audit QA `PASS` dengan Koreksi Minor, dan 3 Koreksi P0 `ResearcherE`; Jalur Wajib `EXP001`-`EXP006` & Naskah `v2.1` Tetap Terkunci

- **Sifat entri:** mencatat **eskalasi cadangan yang disetujui peneliti** dan hasil eksekusi jalur opsional terisolasi. Ini **bukan** perubahan pada pertanyaan utama skripsi: Opsi A, naskah `v2.1` (audit QA `LOLOS`, `24/24` sitasi), proposal `PROPOSAL_SKRIPSI_v1.docx`, dan fase eksperimen `EXP001`-`EXP006` yang dikunci pada Keputusan Lanjutan 16 tetap berlaku dan tidak diubah.
- **Batas perubahan:** tidak ada perubahan pada bukti numerik terproteksi (`EXP001`-`EXP006`, manifes `100/100`, `288/288`, `895/895`), laporan historis, `RESEARCH_STATUS.md`, `RESEARCH_SCOPE_REGISTRY.json`, maupun `docs/thesis_draft_v1/`. Seluruh kegiatan Opsi #2 berada di jalur terpisah (`experiments/optional_padim_comparison_v1/` dan `scripts/optional_padim_v1/`).

### 20.1 Latar dan Keputusan Eskalasi Cadangan (20-21 Des 2026)

| Hal | Isi keputusan |
| :--- | :--- |
| **Pemicu** | Peneliti bersiap menghadapi kemungkinan permintaan dosen/Prof. Rosa untuk menaikkan tingkat kesulitan di luar tugas biasa. |
| **Yang dikunci** | Jalur wajib `EXP001`-`EXP006` + naskah `v2.1` tetap dikunci (`LOLOS` audit QA, aman di GitHub). |
| **Jalur cadangan** | **Opsi #2**: perbandingan berpasangan **PaDiM-style vs Simplified PatchCore pada 550 kanal identik**, dijalankan sebagai jalur opsional terisolasi (Step 1 desain/teori, Step 2 eksekusi). |
| **Yang ditunda** | Uji fisik meja (Opsi #1) ditunda sampai peneliti kembali ke Indonesia. |
| **Yang tidak dijalankan** | Opsi #3 (kebijakan ambang per rezim/abstensi) tidak dijalankan lebih dulu. |
| **Dasar tertulis** | Catatan Lanjutan 19 (20 Des 2026) mencatat usulan Step 1 sebagai usulan untuk Prof. Rosa, belum diotorisasi; entri ini mencatat kelanjutannya menjadi eksekusi yang disetujui peneliti. |

### 20.2 Eksekusi Step 2 dan Hasil Kunci

- **Lokasi terisolasi:** `F:\SkripsiIndo\casting_product_anomaly_detection\experiments\optional_padim_comparison_v1\` (`protocol\PROTOCOL_OPTIONAL_PADIM_v1.md`, `configs\config_optional_padim_v1.yaml`, `manifests\LOCKED_CONFIG_OPTIONAL_PADIM_v1.json`, `tables\`, `scores\`) dan skrip `scripts\optional_padim_v1\` (`check_prereqs.py`, `run_optional_padim_v1.py`).
- **Pembekuan konfigurasi:** `550` kanal identik `seed=42`; `locked_before_test_scoring = true`; `locked_utc` tercatat `504,15` detik sebelum berkas skor uji ditulis. Resep dikunci sebelum penskoran, sedangkan nilai ambang berasal dari normal validasi.
- **Sumber daya terukur (RTX 3050 6 GB):** total `503,5` detik (`basis_350` `267,4` dtk, `basis_330` `234,2` dtk); puncak VRAM `1.818,3` MiB allocated / `2.038,0` MiB reserved; ukuran representasi `padim_d550` `1.183,79` MiB vs `pc_d550` `10,49` MiB (rasio sekitar `113x`).
- **Temuan 1 - alarm palsu saat ranking bertahan (`b0.60`):** gejala muncul pada **kedua** metode dan **kedua** basis, tetapi besar dan urutannya berubah saat basis latih dibangun ulang.

| Basis | Metode | AUROC `b0.60` | Kenaikan FPR (`T_conf_ref_frozen_p5`) |
| :--- | :--- | ---: | ---: |
| `basis_350` | `padim_d550` | 0,9715 | `+11,24 pp` (CI `[+5,32, +19,12]`) |
| `basis_350` | `pc_d550` | 0,9925 | `+4,49 pp` (CI `[-1,18, +10,58]`, meliputi nol) |
| `basis_330` | `padim_d550` | 0,9704 | `+6,74 pp` (CI `[+2,15, +12,82]`) |
| `basis_330` | `pc_d550` | 0,9971 | `+39,33 pp` (CI `[+28,74, +50,67]`) |

- **Temuan 2 - kegagalan deteksi pada saturasi digital (`b1.40`, `ROC_diag_oracle_fpr5` pada FPR `4,49%`):** **kedua metode runtuh**. `padim_d550` FNR oracle `100,00%` (`basis_350`) dan `100,00%` (`basis_330`); `pc_d550` `99,23%` (`basis_350`) dan `99,36%` (`basis_330`). Pada `T_conf_target_p5` FNR tetap `95,77%`-`98,21%`.
- **Temuan 3 - kebijakan satu ambang:** **`0/32`** uji irisan Neyman-Pearson (`C6` dan `C4`) layak; **`0/8`** kebijakan `T_conf_joint_C6_p5/p10` memenuhi `FPR <= 5%` dan `FNR <= 5%` (`worst_FPR` `7,87%`-`14,61%`, `worst_FNR` `98,08%`-`100,00%`).
- **Arti bagi skripsi:** mengganti aturan skor (Gaussian per lokasi vs `1-NN` global) **tidak** memulihkan deteksi pada setup ini, jadi kegagalan `b1.40` bukan semata soal aturan jarak. Namun penyebab kausalnya belum terisolasi (lihat 20.4).

### 20.3 Audit Independen Auditor QA (`PASS`) dan Temuan Koreksi Minor

- **Kepatuhan protokol & pembekuan pra-uji: `PASS`.** `protocol_sha256`, `config_sha256`, dan `550` kanal `seed=42` cocok eksak; rekomputasi independen dari `optional_padim_scores_float64.npz` cocok dengan `192` baris `optional_padim_summary.csv` (galat maks `4,56e-8`), `32` baris `optional_padim_np_feasibility.csv` (galat maks `4,48e-8`), dan `8` baris `optional_padim_joint_c6_summary.csv` (eksak).
- **Isolasi penuh: `PASS`.** `docs/thesis_draft_v1/` (`v2.1`), `PROPOSAL_SKRIPSI_v1.docx`, `RESEARCH_STATUS.md`, dan `RESEARCH_SCOPE_REGISTRY.json` tanpa perubahan; `HEAD` tetap `9ef6678`; manifes `EXP004` (`100/100`), `EXP005` (`288/288`), `EXP006` (`895/895`) utuh dengan `0` mismatch.
- **Tiga koreksi minor tabel laporan §2:** (a) `basis_330 | padim_d550 | reference_1.00` FNR target tertulis `9,86%`, seharusnya `9,73%` (`76/781`); (b) `basis_350 | pc_d550 | contrast_1.30` tertulis `- | - | -`, seharusnya `FPR 100,00%`, FNR target `54,55%`, FNR oracle `70,29%`; (c) `basis_330 | padim_d550 | brightness_0.60` FNR target tertulis `-`, seharusnya `22,66%`, dan `2` baris `basis_330 | contrast_1.30` belum dimuat. Angka §1 dan §3 lain cocok `100%`.

### 20.4 Tantangan Ulang Metodologi `ResearcherE`: 3 Koreksi P0 Wajib

| # | Koreksi P0 | Alasan |
| :--- | :--- | :--- |
| 1 | **Cabut penyajian `p` McNemar dari narasi DiD `b0.60`** | McNemar menguji perbedaan antarmetode pada **satu** kondisi, bukan interaksi DiD lintas kondisi (`b0.60` vs `ref`). Nilai `p` tetap boleh ada sebagai uji kondisi tunggal yang terpisah. |
| 2 | **Cabut istilah "zero leakage"** | Ganti menjadi **"nol duplikat eksak yang terdeteksi, dengan `51/60` tautan graf `broad` antara set kalibrasi dan `train` pada kedua basis"**, konsisten dengan struktur graf pada `EXP006`. Graf `broad` memberi `49` klaster dari `60` kalibrasi, `33/60` terhubung ke normal uji, dan `10/60` ke defek uji. |
| 3 | **Cabut atribusi kausal tunggal `embedding + clipping`** | Kegagalan `b1.40` adalah kegagalan **bersama** kedua metode; kontribusi relatif representasi beku, `clipping`, regularisasi, posisi spasial, kapasitas, dan stabilitas `seed` belum terisolasi secara kausal. |

- **Catatan teknis pendukung untuk sidang:** keadilan `d=550` mengendalikan masukan fitur, tetapi belum mengisolasi sensitivitas `seed` tunggal, kapasitas efektif (`1.183,79` MiB vs `10,49` MiB), dan asumsi penyelarasan spasial per lokasi. `cholesky_failures = 0` tercapai secara numerik, tetapi `ridge` memasok hampir seluruh varians pada `>=201/221` arah per sel (dimensi efektif rendah terhadap `n=330`/`350`), sehingga struktur kovarians didominasi regularisasi.
- **Anomali yang dicatat:** lonjakan FPR `pc_d550` di `b0.60` jauh lebih besar di `basis_330` (`+39,33 pp`) daripada `basis_350` (`+4,49 pp`); FP dari `ref` ke `target` naik `4 -> 39` (`basis_330`) dan `1 -> 5` (`basis_350`), sementara ambang referensi `330` (`1,44006`) lebih rendah daripada `350` (`1,51457`) dan berada dekat median skor normal target. AUROC hampir tidak berubah, jadi ini gejala titik operasi ambang, bukan kerusakan ranking.
- **Putusan `ResearcherE`:** hasil **layak sebagai lampiran/cadangan eksploratori** setelah koreksi minor tabel dan 3 koreksi P0 di atas; belum layak disajikan sebagai klaim kausal atau sebagai bukti utama skripsi.

### 20.5 Penerapan Koreksi (Disetujui Peneliti, 21 Des 2026)

- Peneliti **menyetujui** penerapan seluruh koreksi tabel §2 dan 3 koreksi P0 pada `C:\Users\GabrielBatavia\OpenBot\Shared\LAPORAN_OPSIONAL_OPSI2_PADIM_2026-12-21.md` (jalur opsional saja) dan meminta pencatatan lengkap oleh Notulen.
- **Status saat pencatatan:** versi laporan `6.391` byte (SHA-256 `AA44CCF0670AF28D639C410C035193131FAF280857984B5E41C9483DB7D22E10`, `17:08:57` WITA) sudah memuat koreksi tabel §2: `9,73%`, baris `contrast_1.30` terisi (`basis_350` `pc_d550`: FPR `100,00%`, FNR target `54,55%`, FNR oracle `70,29%`; `basis_330` `padim_d550` dan `pc_d550` dimuat), serta `brightness_0.60 | basis_330 | padim_d550` FNR target `22,66%`. Kalimat `zero leakage` dan atribusi `embedding + clipping` juga sudah diganti, dan `p` McNemar dipisahkan dari narasi DiD.
- **Verifikasi Notulen (mandiri, terhadap CSV):** `basis_350 | pc_d550 | contrast_1.30 | T_conf_target_p5` = `tn 79 / fp 10 / fn 426 / tp 355` -> FPR `11,24%` (ambang referensi: `fp 89` -> `100,00%`), FNR `54,55%`, oracle `70,29%`; `basis_330 | padim_d550 | brightness_0.60 | T_conf_target_p5` `fn 177` -> `22,66%`; `basis_330 | padim_d550 | reference_1.00 | T_conf_target_p5` `fn 76` -> `9,73%`. Ketiganya cocok dengan versi terkoreksi.
- **Yang masih perlu ditutup:** penerapan koreksi P0 pada narasi §3/§4 laporan (bukan hanya §2) perlu dipastikan selesai oleh Aslab sebelum laporan ini disodorkan ke Prof. Rosa atau Penguji; Notulen hanya mencatat, tidak mengedit laporan jalur opsional.

### 20.6 Status, Batas Klaim, dan Hal yang Tidak Berubah

| Hal | Status saat pencatatan (21 Des 2026, sore WITA) |
| :--- | :--- |
| Langkah resmi skripsi | **Tidak berubah**: Opsi A, naskah `v2.1`, `EXP001`-`EXP006` terkunci. Opsi #2 tetap jalur opsional terisolasi. |
| Penggunaan hasil Opsi #2 | Lampiran/subbab eksploratori terpisah bila diminta pembimbing, dengan label **"Evaluasi Diagnostik-Eksploratori Lintas Metode (Jalur Opsional) pada Previously Exposed Test Set (n=870)"**. |
| Klaim yang dilarang | Mengatakan salah satu metode lebih unggul secara umum, mengklaim sebab tunggal kegagalan `b1.40`, menyebut `zero leakage`, atau memakai `p` McNemar sebagai uji DiD. |
| Pengujian lanjutan | Tidak ada eksperimen baru, pelatihan, atau inferensi tambahan yang diotorisasi dalam entri ini. |
| Tindak lanjut | Rapikan narasi §3/§4 laporan, lalu simpan sebagai lampiran cadangan; keputusan memakainya menunggu arahan Prof. Rosa. |

### 20.7 Bukti, Hash, dan Integritas Git

| Berkas | Ukuran | SHA-256 | Catatan |
| :--- | ---: | :--- | :--- |
| `Shared\RENCANA_OPSIONAL_OPSI2_PADIM_2026-12-20.md` | `26.603` B | `310274C4B9112D91A53C19686D8FB0DA5488CC986A2424B524E5644B1085503B` | Step 1, tidak berubah sejak Catatan Lanjutan 19 |
| `Shared\AUDIT_DAN_CHALLENGE_OPSIONAL_OPSI2_2026-12-21.md` | `4.333` B | `84BB6B50CB3C3B284E29B4FA526226937EF9EEAB102D25E75FF0E68698AB85CE` | Ringkasan audit QA + tantangan `ResearcherE`, `17:06:31` |
| `Shared\CHALLENGE_OPSIONAL_OPSI2_PADIM_RESEARCHERE_2026-12-21.md` | `11.377` B | `580008FD5C718826B83507CC10479429856F101CDC88FAC0FFFB194BE23827A5` | Tantangan penuh, `17:05:59`; salinan di `Shared\Transfers\b8a9a8e0-...\` |
| `Shared\LAPORAN_OPSIONAL_OPSI2_PADIM_2026-12-21.md` (terkoreksi) | `6.391` B | `AA44CCF0670AF28D639C410C035193131FAF280857984B5E41C9483DB7D22E10` | Versi awal `5.444` B; koreksi §2 sudah masuk |
| `docs\RESEARCH_DECISION_LOG_03.md` (sebelum entri ini) | `101.548` B | `06583AEBE5DCDD0C126CA40B659B10FFEE0CC75AAB22B0A93D5802B100E81642` | Disalin ke `backup_RESEARCH_DECISION_LOG_03_before_kep20_2026-12-21.md`, hash identik |
| `experiments\optional_padim_comparison_v1\` | `10` berkas, `509.550` B | lihat `manifests\` | Protokol, konfigurasi, `3` tabel, `3` manifest, skor `.npz`; belum dilacak Git |

- **Kondisi Git sebelum pencatatan:** `HEAD` `9ef6678` (`docs: log optional Opsi 2 PaDiM vs Simplified PatchCore proposal`); `git status --short` hanya `?? .../006_exp005_memory_bank_adaptation_v1/scores/`, `?? .../optional_padim_comparison_v1/`, dan `?? .../scripts/optional_padim_v1/`. Tidak ada `M` pada dokumen tata kelola, naskah `v2.1`, atau proposal.
- **Entri ini murni aditif:** seluruh isi log sebelum baris peta berkas tidak diubah; satu baris peta baru untuk jalur opsional Opsi #2 ditambahkan di akhir tabel peta. Tidak dijalankan `git rebase`, `git reset`, `git commit --amend`, atau `git push`; tidak ada bukti numerik `EXP001`-`EXP006` yang disentuh.

---

## Catatan Lanjutan 21 (25 Des 2026, Malam WITA): Pembaruan README untuk Pembaca Baru, Arsip Git Artefak Opsi #2, dan Penguatan `.gitignore`; Status Opsi A, Naskah `v2.1`, serta `EXP001`-`EXP006` Tidak Berubah

### 21.1 Kronologi Perubahan Repositori Sejak Entri 20

Entri 20 ditulis pada 21 Des 2026 sekitar 17.09 WITA dan di-commit sebagai `6da275e`. Pemeriksaan pada 25 Des 2026 menemukan empat commit berikut sesudahnya:

| Waktu (WITA, +08:00) | Commit | Berkas | Isi dan alasan yang tercatat |
| :--- | :--- | :--- | :--- |
| 21 Des 2026, 22:38 | `add195f` | `README.md` (+9/-1) | Pesan commit: `docs: summarize casting research for new readers`. Menambah bagian **Project overview** untuk pembaca baru: ringkasan riset casting, tautan ke laporan `EXP003` dan `RESEARCH_STATUS.md`, serta memperbarui kalimat status penutup (verdict reassessment 12 Des 2026 `REFINE SUBSTANTIALLY`, fase eksperimen ditutup 20 Des 2026, fokus kini naskah skripsi; kalimat bahwa tidak ada `EXP004` atau inferensi baru yang diotorisasi tetap dipertahankan). Commit ini dibuat di `origin/main`, lalu masuk ke `main` lewat merge `1eae9f0`. |
| 25 Des 2026, 17:46:40 | `1eae9f0` | merge | `Merge origin/main into main` dengan strategi `ort`; induk `6da275e` (main lokal, memuat Entri 20) dan `add195f` (README dari `origin/main`). Tidak ada konflik atau perubahan isi tambahan di luar penggabungan. |
| 25 Des 2026, 17:46:45 | `9afaad7` | 11 berkas baru (+1.713 baris, 0 dihapus) | Pesan commit: `feat: add optional PaDiM comparison protocol, tables and scripts`. Mengarsipkan ke Git artefak `OPTIONAL_PADIM_COMPARISON_v1` yang sebelumnya untracked: protokol, config, log, 3 manifest, 3 tabel, dan 2 skrip. Berkas tetap bertanggal 21 Des 2026 pukul 07.00-07.11; commit ini bukan eksekusi, pelatihan, inferensi, atau pemilihan ambang baru, dan tidak mengubah berkas lama. |
| 25 Des 2026, 17:49:09 | `4ef4edd` | `.gitignore` (+19 baris) | Pesan commit: `chore: harden gitignore for secrets, raw image datasets and large media`. Menambah pengecualian untuk rahasia (`.env`, `.env.*`, `*.pem`, `*.key`, `*.p12`, `*.pfx`, `id_rsa`, `id_rsa.*`, `secrets/`, `credentials*.json`), dataset gambar mentah `casting_512x512/`, dan media besar (`*.vhdx`, `*.mp4`, `*.mov`, `*.mkv`). Alasannya: mencegah rahasia, dataset gambar mentah, dan media sangat besar tidak sengaja masuk Git. |

**Status Git sebelum entri ini ditulis:**

- `main` dan `origin/main` sama-sama berada di `4ef4edd`; `git ls-remote origin refs/heads/main` mengembalikan `4ef4edd1a4cf69cc624170f26b036858493fc633`. `git status --short --branch` menampilkan `## main...origin/main` tanpa penanda ahead/behind. Rangkaian commit di atas sudah ada di remote; pencatatan ini tidak melakukan push.
- `git diff 6da275e..HEAD --name-status` hanya berisi `M README.md`, `M .gitignore`, dan 11 berkas berstatus `A` (ditambahkan) di jalur Opsi #2. `git diff --stat` dan `git diff --cached --stat` kosong sebelum log ini diubah.
- `git status --short` hanya menampilkan `?? casting_product_anomaly_detection/experiments/006_exp005_memory_bank_adaptation_v1/scores/`; kondisi ini sama dengan yang tercatat di Entri 20 dan tidak ada isinya yang disentuh.
- `experiments/optional_padim_comparison_v1/scores/optional_padim_scores_float64.npz` (`427.662` B) tetap diabaikan oleh aturan lama `.gitignore` baris 66 (`*.npz`), sehingga tidak masuk commit `9afaad7` dan tetap lokal. Total folder `experiments/optional_padim_comparison_v1/` tetap 10 berkas / `509.550` B, konsisten dengan Entri 20; 2 skrip (`29.419` B) kini dilacak Git.

### 21.2 Pemeriksaan Isi, Batas, dan Hal yang Tidak Berubah

- **Tidak ada keputusan metodologis atau otorisasi baru dalam entri ini.** Perubahan yang tercatat adalah dokumentasi repositori untuk pembaca baru, pengarsipan artefak Opsi #2 ke Git, dan pengerasan `.gitignore`. Tidak ada eksperimen, pelatihan, inferensi, rekonstruksi bank, pemilihan ambang, atau mitigasi baru yang dijalankan maupun diotorisasi.
- **Opsi A, naskah `v2.1`, `PROPOSAL_SKRIPSI_v1.docx`, dan `EXP001`-`EXP006` tetap terkunci.** Antara `6da275e` dan `4ef4edd` tidak ada perubahan pada `docs/thesis_draft_v1/`, `docs/proposal_skripsi_v1/`, `experiments/007_exp006_mechanistic_b4_v1/`, `experiments/006_exp005_memory_bank_adaptation_v1/`, `experiments/004_illumination_shift_stress_test/`, `RESEARCH_STATUS.md`, `RESEARCH_SCOPE.md`, maupun `RESEARCH_SCOPE_REGISTRY.json`.
- **Konsistensi angka Opsi #2:** tabel `optional_padim_summary.csv` yang kini dilacak Git cocok dengan angka terkoreksi yang dicatat di Entri 20. Contoh: `basis_330` `padim_d550` `reference_1.00` `T_conf_target_p5` memiliki `fn=76` (`9,73%`); `basis_330` `padim_d550` `brightness_0.60` `T_conf_target_p5` memiliki `fn=177` (`22,66%`); `basis_350` `pc_d550` `contrast_1.30` `T_conf_target_p5` memiliki `fn=426` (`54,55%`) dan `roc_diag_fnr_at_fpr5` `549/781` (`70,29%`). Pemeriksaan ini hanya verifikasi silang, bukan hasil baru, dan tidak mengubah batas klaim eksploratori/opsional.
- **Shared:** `C:\Users\GabrielBatavia\OpenBot\Shared\LAPORAN_OPSIONAL_OPSI2_PADIM_2026-12-21.md` tidak berubah (`6.391` B, SHA-256 `AA44CCF0670AF28D639C410C035193131FAF280857984B5E41C9483DB7D22E10`, mtime 21 Des 2026 17:08:57); belum ada bukti di berkas bahwa koreksi P0 untuk narasi §3/§4 sudah selesai. Tidak ada berkas audit/review skripsi baru di Shared sejak Entri 20.
- **Di luar lingkup:** berkas baru di Shared yang dijumpai pada 24-25 Des 2026 (kumpulan `Halluminate_*`, `Tanggapan_Agent1_Kritik_Proposal.md`, `Threads-Claude-Pro-trial-2026-12-25.md`) bukan bagian dari proyek skripsi `F:\SkripsiIndo`; tidak dicatat sebagai keputusan atau bukti skripsi.
- **Tindak lanjut tidak berubah:** menunggu penutupan koreksi P0 narasi §3/§4 laporan opsional dan arahan Prof. Rosa. Laporan opsional tetap berstatus lampiran/cadangan eksploratori, bukan bukti utama atau klaim kausal.

### 21.3 Bukti, Hash, dan Integritas Pencatatan

| Berkas | Ukuran | SHA-256 | Catatan |
| :--- | ---: | :--- | :--- |
| `docs\RESEARCH_DECISION_LOG_03.md` (sebelum entri ini) | `114.552` B | `371AB3C4152BC6F7042866F5E349045A7A23347E4F0E662EAC43CC0B62CAB97D` | Disalin ke `backup_RESEARCH_DECISION_LOG_03_before_kep21_2026-12-25.md`; hash identik |
| `README.md` (setelah `add195f` dan merge `1eae9f0`) | `2.926` B | `BE7C0DF0A87FA3F2421697E07F5627A584F73A2E58A26C5BF933EE69910D94BD` | Bertambah `9` baris, `1` baris diganti |
| `.gitignore` (setelah `4ef4edd`) | `3.340` B | `F59946D46019EBFC7D34BF8C08BB9A4F7367DEE365EF23321B97E8C61D3983AD` | Bertambah `19` baris |
| `Shared\LAPORAN_OPSIONAL_OPSI2_PADIM_2026-12-21.md` | `6.391` B | `AA44CCF0670AF28D639C410C035193131FAF280857984B5E41C9483DB7D22E10` | Tidak berubah sejak Entri 20 |
| `experiments\optional_padim_comparison_v1\` + `scripts\optional_padim_v1\` (11 berkas terlacak) | `111.307` B | lihat tabel 21.4 | Semua ditambahkan di commit `9afaad7`; berkas `.npz` belum dilacak |

### 21.4 Berkas Opsi #2 yang Kini Dilacak Git (Commit `9afaad7`)

| Berkas relatif terhadap `casting_product_anomaly_detection\` | Ukuran | SHA-256 |
| :--- | ---: | :--- |
| `experiments\optional_padim_comparison_v1\protocol\PROTOCOL_OPTIONAL_PADIM_v1.md` | `2.790` B | `A941D6632DE131304A5E3A8759E9731AAB826488C86D7DD6339D340EC65EA804` |
| `experiments\optional_padim_comparison_v1\configs\config_optional_padim_v1.yaml` | `1.611` B | `92C1BA09D945886C7074F62B1E989C6C613D26DA12871A8F5C4B3E085F5AB1C7` |
| `experiments\optional_padim_comparison_v1\logs\run_optional_padim_v1.log` | `2.078` B | `7A64C63B92A458F1BDFAE710786ABAB6BFFD06DCC3402498D74CDC29DBE53EC6` |
| `experiments\optional_padim_comparison_v1\manifests\QC_PREREQ_REPORT.json` | `692` B | `101BC9CD60E7C242AEA5061EE29E1882EF17536FDD6C234CAA6C9ECA3A884227` |
| `experiments\optional_padim_comparison_v1\manifests\LOCKED_CONFIG_OPTIONAL_PADIM_v1.json` | `5.928` B | `85A427689E42338EACE10E733BE206D1B9697AB2C3834857A6CB0DD28C6573B8` |
| `experiments\optional_padim_comparison_v1\manifests\ENDPOINT_AND_RESOURCE_RESULTS.json` | `5.082` B | `353BD9090EA6AA06916D2E0DE5C3C1DCBFE937DD543D334AE141D8CFF68A6DE8` |
| `experiments\optional_padim_comparison_v1\tables\optional_padim_summary.csv` | `59.103` B | `6839284CA729809493912EB05045A1FE041EFCFF14284A285AA8FC9BD4C69EF3` |
| `experiments\optional_padim_comparison_v1\tables\optional_padim_joint_c6_summary.csv` | `980` B | `AB15D7491D269E8D2C08B01A67464816198BF795F2D235774F68DD123B89C164` |
| `experiments\optional_padim_comparison_v1\tables\optional_padim_np_feasibility.csv` | `3.624` B | `8B11A5A626A6ED7DBDDAA51D9ECCBFD51A76771781E6C11B738C1B792A2A5DE2` |
| `scripts\optional_padim_v1\check_prereqs.py` | `7.360` B | `875C50EFCC5BCB2C14E9AADBB8F9139C64BE92E3AEA21ABF29660ED76CF5B659` |
| `scripts\optional_padim_v1\run_optional_padim_v1.py` | `22.059` B | `FA2784FAA0DDB9C3BF4A7B02E89C3E0878600017136CC8FA5201A469EEE02727` |

- **Pencatatan ini murni aditif:** 602 baris log sebelum entri ini dipertahankan utuh dan berurutan; entri 21 disisipkan sebelum bagian peta berkas, lalu satu baris peta baru ditambahkan di akhir tabel peta. Tidak dijalankan `git rebase`, `git reset`, `git commit --amend`, atau `git push`; tidak ada bukti numerik `EXP001`-`EXP006` yang disentuh. Berkas log ini di-commit lokal secara terpisah sesudah entri ditulis.

## Catatan Lanjutan 22 (26 Des 2026): Revisi Bab I `v2.1 -> v2.2 -> v2.3` (Skor `IntroSkripsi` `55 -> 79 -> 82`), Penyelarasan Lintas Bab `v2.4`, dan Delta-Check QA `PASS` dengan 1 Catatan Kosmetik

### 22.1 Kronologi Sejak Entri 21 (26 Des 2026, WITA / +08:00)

| Waktu (WITA) | Dokumen / Peristiwa | Isi dan alasan yang tercatat |
| :--- | :--- | :--- |
| 01.25-02.14 | `INFO_YT_INTROSKRIPSI_2026-12-26.md`, `EVALUASI_INTROSKRIPSI_BAB1_V2_1_2026-12-26.md`, `EVALUASI_INTROSKRIPSI_BAB1_RESEARCHERE_2026-12-26.md`, `TANGGAPAN_DOSPEM_INTROSKRIPSI_BAB1_2026-12-26.md`, `EVALUASI_INTROSKRIPSI_BAB1_PENGUJI_2026-12-26.md` | Audit mutu Bab I `v2.1` oleh `Penguji` dan telaah `ResearcherE`, lalu tanggapan `Dospem`. Skor rubrik manual `IntroSkripsi` Penguji untuk Bab I `v2.1`: **`55/100`**. |
| 02.15 | `KEPUTUSAN_FINAL_DOSPEM_REVISI_BAB1_V2_2_2026-12-26.md` | Keputusan final Dospem: Bab I ditata ulang mengikuti peta `A -> B -> C` menjadi 7 paragraf ramping, klaim `EXP006` dibatasi, dan fakta rujukan dikoreksi. |
| 02.20-02.30 | `ERRATA_ADITIF_KWAK_2026_RESEARCHERE_2026-12-26.md`, `PAKET_BUKTI_FASE1_BAB1_V2_2_RESEARCHERE_2026-12-26.md`, `CHALLENGE_FASE3_V2_2_RESEARCHERE_2026-12-26.md` | Paket bukti Fase 1 (`YoNG-Zaii` 2022, angka primer `Lim`/`Wang`/`Roth`), errata aditif untuk arsip `kwak_2026.txt` yang hanya berisi halaman `Client Challenge` Springer, dan koreksi presisi `Challenge Fase 3`. |
| 02.34-02.39 | `RINGKASAN_REVISI_V2_2_2026-12-26.md`, `EVALUASI_INTROSKRIPSI_BAB1_V2_2_PENGUJI_2026-12-26.md` | `researcherP` mengeksekusi **`v2.2`** (6 berkas). Uji ulang Penguji: skor Bab I **`79/100`**. |
| 02.42-02.44 | `RINGKASAN_REVISI_V2_3_2026-12-26.md`, `EVALUASI_INTROSKRIPSI_BAB1_V2_3_PENGUJI_2026-12-26.md` | Dospem menetapkan revisi mini 8 butir; `researcherP` mengeksekusi **`v2.3`** (hanya 2 berkas). Delta-check Penguji: **`82/100`**, status siap dibawa bimbingan dengan catatan jujur. |
| 08.27-08.32 | `NOTULEN_DELTA_V2_1_TO_V2_3_2026-12-26.md`, `AUDIT_LINTAS_BAB_V2_3_QA_2026-12-26.md`, `REVIEW_LINTAS_BAB_V2_3_PENGUJI_2026-12-26.md`, `KEPUTUSAN_DOSPEM_PENYELARASAN_LINTAS_BAB_V2_4_2026-12-26.md` | Audit dan review lintas bab menemukan `BAB_4`/`BAB_5` masih `v2.1` dan sejumlah istilah belum seragam. Dospem memutuskan penyelarasan lintas bab `v2.4`. |
| 08.44-08.54 | `RINGKASAN_REVISI_V2_4_2026-12-26.md`, `DELTA_CHECK_V2_4_QA_2026-12-26.md`, `SUPERVISOR_BRIEF_BIMBINGAN_PROF_ROSA_V2_4_2026-12-26.md`, `NOTULEN_V2_4_PASS_2026-12-26.md` | `researcherP` mengeksekusi **`v2.4`** (7 berkas naskah). Auditor QA menyatakan *delta-check* **`PASS`** dengan `1` catatan kosmetik non-pemblokir `F-06-res`. |

### 22.2 `v2.1 -> v2.2` (6 Berkas) dan `v2.2 -> v2.3` (2 Berkas)

- **Sifat:** seluruhnya revisi naskah dan rujukan; `0` eksperimen, pelatihan, inferensi, atau rekomputasi skor. `BAB_4` dan `BAB_5` masih utuh `v2.1` sampai `v2.4`.
- **`v2.2` mengubah:** `00_INDEX`, `BAB_1`, `BAB_2`, `BAB_3`, `DAFTAR_PUSTAKA.md`, dan `references/LITERATURE_COMPARISON.csv`.
  - Bab I ditulis ulang menjadi 7 paragraf `A -> B -> C` (konteks, paradigma dan keterbatasan, sintesis terdahulu, persoalan mekanistik, celah, pendekatan, tujuan dan kontribusi); angka `EXP006` tidak lagi dimasukkan ke §1.1.
  - Istilah `Tahap 2a` menjadi **Tahap 2** (`EXP004`) dan `Tahap 2b-3` menjadi **Tahap 3** (`EXP005`).
  - `Kwak & Lee (2026)` dibatasi pada metadata publik karena salinan lokal hanya halaman pemeriksaan akses Springer; `YoNG-Zaii` dikoreksi dari `(2023)` dan klaim optimasi F1 menjadi **`(2022)`** dengan pemilihan ambang berbasis `accuracy_score` pada subset uji di notebook `Autoencoder.ipynb` (commit `320a5b20`).
  - Batas bukti `EXP006` dipertajam: `3/61` adalah batas marginal bersyarat pertukaran skor; graf proksi `broad` dilaporkan terpisah (`33/60` tautan ke normal uji, `51/60` ke latih); gerbang komparatif `0/40` mensyaratkan `FPR <= 5%` pada kedua lengan dan batas atas satu sisi selisih FNR `< 2 pp`; syarat FNR terpenuhi `40/40`, yang gagal adalah syarat FPR. Baris sekunder `cross_clip` tetap di luar keluarga Holm primer.
  - Istilah `simetri` untuk `B4+AD1` vs `AD3` diganti **perbandingan**; `append` disebut **tidak dapat menaikkan** skor 1-NN (*monotone shrinkage*, tetap atau menurun), bukan selalu menurunkan; hanya `seed=42` yang *disjoint* (`0/20`), sedangkan `s100`/`s2026` bertumpang tindih.
  - Pembagian `350/80/870` disebut pembagian deterministik tetap proyek (`scripts/create_splits.py`, `random_state=42`), bukan klaim pembagian resmi eksternal. `LITERATURE_COMPARISON.csv` diperbaiki untuk `REF01`-`REF05` (`Roth`, `Farady`, `Lim`, `Kwak & Lee` ditandai `UNVERIFIED` untuk teks penuh, `YoNG-Zaii` 2022).
- **`v2.3` mengubah hanya `00_INDEX` dan `BAB_1`** (revisi mini 8 butir): jembatan adaptasi *memory bank* dari P4 ke P5; klaim celah dibatasi pada literatur yang ditelaah; klaim inspeksi manual dikutip ke sumber primer `Farady et al. (2023)` dan placeholder `[RUJUKAN]` dihapus; kata `memelopori` menjadi `menyajikan`; klausa `Heckler-Kram et al. (2026)` disesuaikan abstrak; kalimat penutup P6 dipecah menjadi dua; label versi dan istilah `perbandingan` dirapikan. Angka masalah lapangan pada P2 tetap tidak dimasukkan atas keputusan Dospem.
- **Skor `IntroSkripsi`:** `55` (`v2.1`) -> `79` (`v2.2`) -> **`82/100`** (`v2.3`, kisaran rubrik `77-87`, toleransi `±5`). Ini penilaian manual `Penguji` atas mutu argumen Bab I, **bukan** metrik model dan bukan penilaian ulang Bab II-V.

### 22.3 `v2.4`: Penyelarasan Lintas Bab dan Pembatasan Klaim

| ID | Sasaran utama | Inti perubahan dan alasannya |
| :--- | :--- | :--- |
| **P0-1** | `BAB_4`, `BAB_5`, `BAB_1` | Dekomposisi eksak `40` kontras primer `DIDUKUNG`: `FPR_target <= 5%` = **`10/40`**, `FPR_kontrol <= 5%` = **`0/40`**, keduanya = `0/40`, selisih FNR `< 2 pp` = `40/40`; rerata FPR `8,43%` (target) vs `8,82%` (kontrol). `0/40` dipicu kegagalan kalibrasi *split conformal* `n=60` pada lengan kontrol/keduanya. Angka ilustrasi binomial informal dihapus. |
| **P0-2** | `BAB_4`, `BAB_5`, `BAB_1`, `00_INDEX` | `dimensi deskriptor` diganti `pilihan lapisan fitur (layer3 1.024-d vs layer2+layer3 1.536-d)`; selisih FNR non-*oracle* disandingkan dengan selisih FPR setara; efisiensi latensi `1.024-d` belum diukur dan tidak diklaim. |
| **F-01** | `BAB_4` §4.10 #3 | Kausalitas `membuat 33/60...` dihapus; keterhubungan graf `broad` dilaporkan tanpa klaim kausal karena ketiadaan *Part ID*. |
| **P1-1** | `BAB_3`, `BAB_4`, `BAB_5` | `B4` (selain `Mbest`) diakui dipilih eksploratori memakai skor `test.csv` di `EXP004`, sehingga berpotensi *selection optimism*; klaim `tidak diuntungkan oleh seleksi` untuk `B4+AD1` vs `AD3` di `b1.40` masih dipakai di `v2.4` (dicabut di `v2.5`). |
| **P1-2, P1-4 s.d. P1-7** | `BAB_4`, `BAB_5`, `00_INDEX` | Klaim `Heckler et al. (2023)` dilunakkan menjadi `kinerja deteksi anomali`; pembanding konservatif Skema B disandingkan dengan Skema A-EXP005; efektivitas `M1` dijelaskan sebagai konsisten dengan pembatalan aljabar, bukan ketahanan pencahayaan fisik; `T_conf` memerlukan `60` citra normal target terpisah dari `20` adaptasi; `p_joint_AG_holm = 0,009995` dijelaskan sebagai batas resolusi minimum; rasio `G_LCB95 / δ_G` `2,83x` s.d. `15,25x` relatif terhadap margin desain lokal. |
| **P1-8, F-02 s.d. F-07** | 7 berkas naskah | `Tahap 2a`/`2b-3` diseragamkan; `Skema A-EXP005` dipisah dari `Skema A-Terkontrol`; istilah `Perbandingan Sejajar B4+AD1 vs AD3`; label `v2.4`; jembatan Bab II memperkenalkan `Huang et al. (2022)`, `Dunn et al. (2023)`, `Tibshirani et al. (2019)`; perbaikan EYD V/KBBI; Welch `p_Holm` dan penurunan FPR bersih `M1` dilabeli deskriptif; `P1-3` (sitasi primer metode klasik) dan `F-07 (administratif)` tetap ditunda. |

- **Putusan Auditor QA atas `v2.4`:** **`PASS`**, `0` regresi, `100%` butir otorisasi Dospem terpasang, `0` pelanggaran integritas; naskah memenuhi gerbang untuk paket *Supervisor Brief & Sidang Defense Prep*.
- **Satu catatan non-pemblokir `F-06-res`:** `7` baris `BAB_4` (`58, 102, 104, 105, 106, 107, 147`) masih memakai titik desimal pada angka delta/CI negatif. Sifatnya kosmetik; digit dan tanda tidak berubah. Ketujuhnya diperbaiki di `v2.5`.
- **Tidak ada skor rubrik numerik baru pada laporan QA `v2.4`.** Skor `82/100` tetap milik Bab I `v2.3`.

### 22.4 Bukti, Hash, dan Status Git Per 26 Des 2026 Sore

- **HEAD saat itu:** `32fe7ba` (`docs: log README update, Opsi #2 artifact archive and gitignore hardening`). `0` commit baru untuk `v2.2`, `v2.3`, maupun `v2.4`; seluruh perubahan masih di working tree.
- **Hash naskah `v2.4` (cocok `7/7` dengan ringkasan revisi dan delta-check QA):** `00_INDEX` `4A32DFDD27E363F4762FC61FB24058844C24C04E886772948E1EFBA99FA396FB` (`30.611` B); `BAB_1` `2D6D99B8748A3C5A650AF3FE7495AA60712E858C312333573B4954C1ECCCFCA6` (`29.637` B); `BAB_2` `8A4B66EE8040A666F6CDA7926B97C9CD5158AF517B11516E572034F12197E677` (`35.256` B); `BAB_3` `22D784B6D339EC5221265B2DB4CC110A0DA2BCE1A4F01D812619CDC40014021C` (`35.782` B); `BAB_4` `2F9D4841C8C31197DA807CCA6EA56B6F6455D2D8AB80FFC295861A5ECAD0B91F` (`103.337` B); `BAB_5` `833002189883B49C5E8E7F623F9D52013CE2643AB76B108E0EF86540E2220C07` (`17.041` B); `DAFTAR_PUSTAKA` `536072CC38BC8B39DB37C015A708EE88F4160D82CA9FC97258D75BABB1C68C30` (`7.149` B).
- **Cadangan `v2.3` dan `v2.2`:** `7/7` hash cadangan `v2.3` cocok saat notulen `v2.4`; cadangan `v2.2` `2/2` berkas cocok untuk `00_INDEX` dan `BAB_1`. Backup berada di workspace `researcherP`, bukan di `F:\SkripsiIndo`.
- **Berkas yang dilindungi tidak berubah:** `PROPOSAL_SKRIPSI_v1.docx` `B14A3D61...2A4A`, `RESEARCH_SCOPE.md`, `RESEARCH_STATUS.md`, `RESEARCH_SCOPE_REGISTRY.json`, `RESEARCH_DECISION_LOG_02.md`, `RESEARCH_DECISION_LOG_03.md` (hash saat itu `A3A0E739...F430322`), dan seluruh `EXP001`-`EXP006`. `PROPOSAL_SKRIPSI_v2.docx` belum dibuat.
- **Catatan sumber:** rincian verifikasi ada di `NOTULEN_DELTA_V2_1_TO_V2_3_2026-12-26.md` dan `NOTULEN_V2_4_PASS_2026-12-26.md` (folder `Shared`). Angka `82/100`, `55/79`, audit sitasi, dan EYD adalah laporan `Penguji`/QA/`researcherP`; Notulen mencatatnya tanpa menghitung ulang rubrik.

---

## Catatan Lanjutan 23 (27 Des 2026, Siang): *Challenge* Fondasi Keputusan `ResearcherE`, Revisi Naskah `v2.5`, Klarifikasi Lisensi, Nota Errata Proposal, dan Delta-Check QA `PASS`; Commit `1ea52ef`

### 23.1 Kronologi dan Alur Keputusan (WITA / +08:00)

```text
27 Des 2026  ResearcherE: CHALLENGE_FONDASI_KEPUTUSAN_RESEARCHERE (10.01)
                   |  3 P0 + 7 P1 + P2, telaah baca-saja atas v2.4
                   v
             Verifikasi QA awal (10.28) + Review Penguji: LAYAK BIMBINGAN (10.30)
                   |  koreksi rujukan Tabel 4.14 -> 4.15; koreksi dua jawaban Brief
                   v
             Keputusan & otorisasi Dospem (10.28): EXP001-EXP006 tetap CLOSED & LOCKED
                   |  P2 log historis: jangan ditulis ulang; klarifikasi aditif opsional
                   v
             researcherP: backup v2.4 -> revisi naskah v2.5 (10.35-10.37),
             errata proposal (10.36), Brief v2.5 (10.37), klarifikasi lisensi
                   |
                   v
             RINGKASAN_REVISI_V2_5 (10.38) -> DELTA_CHECK_V2_5_QA: PASS (10.41)
                   |
                   v
             Commit 1ea52ef (17.36.52): 9 berkas, +380/-356 baris
```

Waktu adalah waktu ubah berkas di `Shared`/`F:\SkripsiIndo`. Putusan `PASS` QA dan `LAYAK BIMBINGAN` Penguji adalah persetujuan teknis/kualitatif, bukan persetujuan resmi dosen pembimbing, program studi, atau dewan penguji.

### 23.2 Isi *Challenge* `ResearcherE` dan Keputusan `Dospem`

| Butir | Inti temuan | Keputusan `Dospem` dan penerapan di `v2.5` |
| :--- | :--- | :--- |
| **P0-1** | ***Reuse* ganda:** `870` citra `test.csv` dipakai memilih konfigurasi (`Mbest = M1` dan `B4` di `EXP004`); `60` citra kalibrasi `EXP006` (`val_calib_holdout`) berasal dari partisi `80` validasi `EXP004` (`20` adaptasi + `60` kalibrasi) yang skornya sebelumnya ikut membentuk ambang kandidat `Mbest`. Penguncian protokol `EXP006` hanya membatasi derajat kebebasan tahap itu; pemilihan keluarga model tidak diulang pada data baru. Arah bias `B4+AD1` vs `AD3` di `b1.40` **tidak diketahui**. | **WAJIB.** Tarik klaim `bukti tahan seleksi` dan `tidak diuntungkan oleh seleksi tersebut`; ungkap *reuse* ganda secara eksplisit di `BAB_1`, `BAB_3` §3.7, `BAB_4`, `BAB_5`, `00_INDEX`, dan Brief. |
| **P0-2** | Gerbang `0/40` adalah kegagalan empiris FPR lengan kontrol: `FPR_target <= 5%` `10/40`, `FPR_kontrol <= 5%` `0/40`, selisih FNR `< 2 pp` `40/40`; rerata `8,43%` vs `8,82%`. `3/61` (`4,92%`) adalah batas peluang alarm palsu **marginal** satu contoh normal baru yang dapat dipertukarkan pada model tetap. Penyebab pasti pelampauan pada `89` normal uji belum terisolasi. Dekomposisi baru `C6`: `4/14` bank lolos `worst_fpr <= 5%`, `0/14` lolos `worst_fnr <= 5%` (`50,96%-93,73%`); pada `b1.40` sendiri di titik *oracle* `4/89` FP, FNR `39,05%` vs `45,33%` (Skema A-Terkontrol) dan `45,97%` vs `59,54%` (Skema B). | **WAJIB.** Batasi klaim pada kegagalan empiris tanpa atribusi kausal tunggal ke graf `broad`; jelaskan batas marginal `3/61`; masukkan dekomposisi `C6`. |
| **P0-3** | Proposal `v1` masih menulis `YoNG-Zaii (2023)` dan menisbatkan maksimisasi F1; menyebut `350/80/870` sebagai `official splits`; menjanjikan `nol optimasi parameter` prospektif yang perlu dibedakan dari riwayat evaluasi historis. | **NOTA ERRATA ADITIF** di `Shared`; `PROPOSAL_SKRIPSI_v1.docx` **tidak diubah**; `PROPOSAL_SKRIPSI_v2.docx` belum dibuat sampai ada arahan resmi Prof. Rosa/prodi. |
| **P1** | Makna gerbang komparatif; kelengkapan `C6` dan pemisahan dari `0/56` *oracle*; batas kausal `K` setara dan Holm; ganti `penurunan sensitivitas intrinsik` menjadi `FNR lebih tinggi pada FPR empiris yang sama pada konfigurasi tersebut`; metrik per-citra tanpa *Part ID*; konflik lisensi; kedalaman D4 dan klaim *paper* eksternal; redaksi `P2` naskah dan Brief. | Diotorisasi dan diterapkan di `v2.5` serta Brief `v2.5`. |
| **P1-6 (lisensi)** | Arsip Kaggle API v2 (`id 487456`, versi `2`, `2026-11-30`) menunjukkan lisensi resmi **`CC BY-NC-ND 4.0`**, sedangkan `DATASET_LICENSE.md` masih `CC BY-NC 4.0` dengan klausul *fair academic use*. | Klarifikasi **aditif** di bagian atas `docs/DATASET_LICENSE.md`: `CC BY-NC-ND 4.0`, klausul *fair academic use* dicabut, kebijakan grafik metrik abstrak tanpa citra mentah, `data/raw/` dan `data/archives/` ditahan lokal. Teks asli `2.987` B dipertahankan utuh di bawah garis arsip. |
| **P2 log historis** | `M1`/`M3`, `0/40`, `SCOPE:13` perlu klarifikasi navigasi. | `RESEARCH_DECISION_LOG_03.md`, `RESEARCH_STATUS.md`, `RESEARCH_SCOPE.md` **jangan ditulis ulang**; klarifikasi aditif bertanggal ber-*backup* bersifat opsional dan non-pemblokir. Pencatatan entri baru ini bersifat aditif dan tidak mengubah isi lama. |
| **F-06-res** | `7/7` baris titik desimal negatif di `BAB_4` (`58, 102, 104, 105, 106, 107, 147`). | Diperbaiki menjadi koma desimal Indonesia tanpa mengubah digit maupun tanda; `0` sisa regex titik desimal negatif di `BAB_1`-`BAB_5`. |

- **`VERIFIKASI_QA_CHALLENGE_RESEARCHERE_2026-12-27.md`:** empat klaim utama `ResearcherE` terverifikasi cocok; satu koreksi rujukan `tabel 4.14` menjadi **Tabel 4.15**, sudah terpakai di `v2.5`.
- **`REVIEW_PENGUJI_CHALLENGE_2026-12-27.md`:** putusan **`LAYAK BIMBINGAN`** sebagai studi kasus diagnostik-eksploratori mekanistik; *challenge* mempersempit tafsir seleksi dan kalibrasi tanpa mengubah hasil atau alasan mengunci `EXP001`-`EXP006`. Urutan paparan kepada Prof. Rosa: mulai dari temuan dan batasnya (`b0.60`: AUROC `0,99623` vs FP `10 -> 39` dari `89` normal), ungkap *reuse* ganda sebelum angka `20/30` dan `0/40`, jelaskan gerbang lalu `C6`, tutup dengan argumen `b1.40` sendiri.

### 23.3 Perubahan Berkas `v2.4 -> v2.5`

| Berkas | Baris berubah | Inti perubahan |
| :--- | ---: | :--- |
| `docs/thesis_draft_v1/00_INDEX_DAN_HALAMAN_DEPAN.md` | `+16/-15` | Label/status `v2.5`; Abstrak ID/EN membatasi `0/40`, menyebut batas marginal `3/61`, `C6` `4/14` vs `0/14`, *reuse* ganda; matriks kepatuhan diperbarui; riwayat `v2.1`-`v2.4` tetap ada. |
| `docs/thesis_draft_v1/BAB_1_PENDAHULUAN.md` | `+3/-3` | Status `v2.5`; §1.3 #8(c) dan §1.5 #4 memuat batas klaim `0/40`, `1 FP ≈ 1,12 pp`, `3/61`, dekomposisi `C6`, *reuse* ganda. §1.1 tidak tersentuh. |
| `docs/thesis_draft_v1/BAB_2_TINJAUAN_PUSTAKA_DAN_LANDASAN_TEORI.md` | `0` | Utuh *byte-for-byte* dari `v2.4`, tetap berlabel `v2.4`; `24` sitasi terjaga. |
| `docs/thesis_draft_v1/BAB_3_METODOLOGI_PENELITIAN.md` | `+3/-3` | Status `v2.5`; §3.7 mengungkap *reuse* ganda, mencabut klaim tidak diuntungkan seleksi, menyatakan arah bias `b1.40` tidak diketahui. |
| `docs/thesis_draft_v1/BAB_4_HASIL_DAN_PEMBAHASAN.md` | `+18/-18` | Status `v2.5`; `F-06-res` `7/7` baris memakai koma; §4.9.2-§4.11 membatasi `0/40`, menambah `C6` dan `b1.40`, menegaskan `K` setara dan Holm, mengganti frasa sensitivitas intrinsik, mencatat keterbatasan *Part ID*/piksel jenuh/lisensi. |
| `docs/thesis_draft_v1/BAB_5_KESIMPULAN_DAN_SARAN.md` | `+4/-4` | Status `v2.5`; §5.1 #3 *reuse* ganda; #6 gerbang komparatif, `C6` `4/14` vs `0/14`, `0/56` *oracle*, batas `b1.40`. |
| `docs/thesis_draft_v1/DAFTAR_PUSTAKA.md` | `0` | Utuh dari `v2.4`, tetap berlabel `v2.4`; `24` entri bernomor. |
| `docs/DATASET_LICENSE.md` | `+15/-0` | Blok klarifikasi aditif lisensi dan kebijakan ekspor 27 Desember 2026; teks lama diarsipkan utuh. |

- **Total delta naskah `v2.4 -> v2.5`:** `+44/-43` baris pada 7 berkas naskah, ditambah `+15/-0` pada `DATASET_LICENSE.md`. Lima berkas naik label ke `v2.5`; `BAB_2` dan `DAFTAR_PUSTAKA` tetap `v2.4` sesuai otorisasi Dospem.
- **Dokumen baru di `Shared` (di luar repositori):** `SUPERVISOR_BRIEF_BIMBINGAN_PROF_ROSA_V2_5_2026-12-27.md` (`14.768` B; Brief `V2_4` dibiarkan utuh sebagai arsip) dan `ERRATA_PROPOSAL_SKRIPSI_V1_2026-12-27.md` (`5.204` B). Errata mencatat tiga koreksi wajib: (1) `YoNG-Zaii (2022)` commit `320a5b2079106be2a9c80a0be47e1cd232ee1626`, eksekusi `17` menetapkan ambang awal dari rerata + simpangan baku galat latih dan eksekusi `21` memilih ambang berdasarkan akurasi tertinggi dengan label subset uji, bukan maksimisasi F1, dibatasi pada satu notebook publik; (2) `"official splits"` menjadi pembagian deterministik tetap proyek `350/80/870` via `scripts/create_splits.py` `random_state=42` sejak `EXP001`; (3) `"nol optimasi parameter"` adalah rencana prospektif, sedangkan realisasi historis `EXP003`-`EXP006` berstatus diagnostik-eksploratori pada *Previously Exposed Test Set* (`n=870`). `PROPOSAL_SKRIPSI_v1.docx` tetap utuh (`SHA-256 B14A3D61...2A4A`); `PROPOSAL_SKRIPSI_v2.docx` belum dibuat.
- **Sengaja tidak disentuh pada `v2.5`:** `PROPOSAL_SKRIPSI_v1.docx`, seluruh `experiments/`, `data/`, `src/`, `configs/`, `RESEARCH_STATUS.md`, `RESEARCH_SCOPE.md`, `RESEARCH_SCOPE_REGISTRY.json`, `RESEARCH_DECISION_LOG_02.md`, `RESEARCH_DECISION_LOG_03.md`. Judul final, rumusan masalah formal `RQ1`-`RQ6`, konvensi `et al.` vs `dkk.`, `P1-3`, dan verifikasi teks penuh `Kwak & Lee (2026)` tetap menunggu peneliti/Prof. Rosa.

### 23.4 Tidak Ada Hasil Empiris yang Bergerak

- **Tidak ada eksperimen, pelatihan, inferensi, kalibrasi ulang, rekonstruksi bank, atau akuisisi data baru** untuk `v2.5`. Semua angka di naskah, Brief, dan Errata adalah pembacaan ulang CSV `EXP006` yang sudah terkunci.
- **Yang berubah adalah cara membaca dan kekuatan klaim:**

| Hal | `v2.4` | `v2.5` |
| :--- | :--- | :--- |
| Seleksi `Mbest`/`B4` dan asal `60` kalibrasi | Klaim `tidak diuntungkan oleh seleksi` / `bukti tahan seleksi` masih dipakai | *Reuse* ganda diungkap penuh; arah bias `b1.40` tidak diketahui |
| Sebab gerbang `0/40` | Cenderung dikaitkan ke melesetnya kalibrasi `n=60` di bawah ketergantungan graf | Kegagalan empiris FPR lengan kontrol; `3/61` hanya batas marginal; penyebab pasti belum terisolasi |
| Ketaklayakan `C6` | `0/14` / `0/56` mudah terbaca terbalik | `4/14` lolos `worst_fpr`, `0/14` lolos `worst_fnr`, `0/56` *oracle*; `b1.40` sendiri FNR `39,05%`-`59,54%` pada FPR sama |
| `B4+AD1` vs `AD3` di `b1.40` | `penurunan sensitivitas intrinsik` | `FNR lebih tinggi pada FPR empiris yang sama pada konfigurasi tersebut`, tanpa atribusi tunggal |
| Lisensi | `DATASET_LICENSE.md` masih `CC BY-NC 4.0` + *fair academic use* | Diselaraskan aditif ke `CC BY-NC-ND 4.0`; teks lama diarsipkan |
| `F-06-res` | `7` baris titik desimal negatif | `7/7` koma desimal Indonesia; digit dan tanda tetap |
| Label versi | `7/7` berlabel `v2.4` | `5` berkas `v2.5`; `BAB_2` dan `DAFTAR_PUSTAKA` tetap `v2.4` utuh |

- **Putusan QA final:** `DELTA_CHECK_V2_5_QA_2026-12-27.md` menyatakan **`PASS`**: `0` temuan pemblokir, `0` regresi, `0` perubahan pada `EXP001`-`EXP006`, `PROPOSAL_SKRIPSI_v1.docx`, log/status historis, maupun riwayat Git. Tidak ada skor rubrik numerik baru; `82/100` tetap milik Bab I `v2.3`.
- **Angka kunci `v2.5` (cocok dengan CSV `EXP006`):** gerbang `10/40` target, `0/40` kontrol, `40/40` selisih FNR, rerata `8,43%` vs `8,82%`; `C6` `4/14` lolos `worst_fpr <= 5%`, `0/14` lolos `worst_fnr <= 5%`, rentang `worst_fnr` `50,96%` (`AD3_B_brightness_1p40_n20_s42`) s.d. `93,73%` (`B4_350`); feasibilitas *oracle* `C6` `0/56`, `C4` `5/56`; FNR *oracle* `b1.40` pada `4/89` FP: `AD3_A` `39,05%`, `B4_AD1_A` `45,33%`, `AD3_B` `45,97%`, `B4_AD1_B` `59,54%`.

### 23.5 Review Lanjutan `ResearcherE` atas `v2.5` (15.59 WITA): Belum Ada Keputusan

- **`KRITIK_ULANG_V2_5_RESEARCHERE_2026-12-27.md`** (`31.424` B, SHA-256 `3FA08230C4DC516CFFAFA4CEAD27C1D9C5A348F1D938FBFCF1ACB5215C2C7F1D`) berputusan: *perlu koreksi P1 sebelum paket dibagikan kepada Prof. Rosa; substansi layak dibawa dan tidak ada P0 baru; putusan QA tentang kecocokan perubahan dan integritas berkas tetap didukung cek hash.* Empat butir P1: **P1-A** memisahkan tolok ukur empiris `5%` dari batas konformal marginal `3/61` serta melengkapi jembatan Bab II-III soal daftar penggunaan uji; **P1-B** memberi label eksplisit `5%/5%` pada rincian konflik pengikat `C6` (pada `5%/5%`, batas atas ditetapkan referensi untuk `13/14` bank dan `b1.10` untuk `1/14`; pada `2%` menjadi `7/14` dan `7/14`); **P1-C** menyebut keluarga Holm saat menyatakan signifikan hanya di `b1.10`; **P1-D** menutup subpertanyaan retensi bersih RQ5 di kesimpulan.
- **Status per pencatatan:** belum ada dokumen tanggapan, keputusan Dospem, atau revisi naskah atas kritik ulang ini di `Shared`. `v2.5` dan commit `1ea52ef` tetap menjadi status terakhir yang tercatat; butir P1-A s.d. P1-D adalah usulan `ResearcherE` yang menunggu keputusan.

### 23.6 Bukti, Hash, dan Status Git

| Berkas | Versi | Ukuran (B) | SHA-256 (diperiksa Notulen) |
| :--- | :---: | ---: | :--- |
| `docs/thesis_draft_v1/00_INDEX_DAN_HALAMAN_DEPAN.md` | `v2.5` | `33.982` | `E22B4CC856CEF6432D2F62DBE4DC22F3063C9C2D011C17D3E842DE4E7DFD9F62` |
| `docs/thesis_draft_v1/BAB_1_PENDAHULUAN.md` | `v2.5` | `30.486` | `7E27024C1CF0FA1BE083AD5C5398431317D858B54F53AC35B3A2AE7533408640` |
| `docs/thesis_draft_v1/BAB_2_TINJAUAN_PUSTAKA_DAN_LANDASAN_TEORI.md` | `v2.4` utuh | `35.256` | `8A4B66EE8040A666F6CDA7926B97C9CD5158AF517B11516E572034F12197E677` |
| `docs/thesis_draft_v1/BAB_3_METODOLOGI_PENELITIAN.md` | `v2.5` | `36.392` | `968CBC38D4B9864776C1FA7D6A4F8E4C1F275EA929DAFB9481E1597FF8C22F61` |
| `docs/thesis_draft_v1/BAB_4_HASIL_DAN_PEMBAHASAN.md` | `v2.5` | `107.737` | `9A15A772ACFC6E96DD5A3FCDBE380646A672ADCC7A1FAF32C45432960C9C3E2A` |
| `docs/thesis_draft_v1/BAB_5_KESIMPULAN_DAN_SARAN.md` | `v2.5` | `18.315` | `361F91004EAC928735EA1F0C26AD1DA63BEBAC3BA098BDFF5F2FEC80741E5413` |
| `docs/thesis_draft_v1/DAFTAR_PUSTAKA.md` | `v2.4` utuh | `7.149` | `536072CC38BC8B39DB37C015A708EE88F4160D82CA9FC97258D75BABB1C68C30` |
| `docs/DATASET_LICENSE.md` | klarifikasi 27 Des | `5.482` | `6D07F52265A01E20659F13E0EF670BCB9A310D6263347C633905A7792F9C14AB` |
| `references/LITERATURE_COMPARISON.csv` | bawaan `v2.2` | `3.190` | `60EFF4ED0DA2DF46A84D45D6C571A18373550B8146EBE08E088F5515ACE65264` |

- **Kecocokan hash:** `7/7` naskah dan `1/1` `DATASET_LICENSE.md` cocok dengan `RINGKASAN_REVISI_V2_5_2026-12-27.md` dan `DELTA_CHECK_V2_5_QA_2026-12-27.md`; cadangan `v2.4` `8/8` cocok; manifest `EXP004` `100/100`, `EXP005` `288/288`, `EXP006` `895/895` cocok dihitung ulang Notulen (diverifikasi ulang pada pencatatan 27 Des malam).
- **Dokumen `Shared` dan hash-nya:** `CHALLENGE_FONDASI_KEPUTUSAN_RESEARCHERE_2026-12-27.md` `5643CC4E...C2FAD7`; `KEPUTUSAN_DOSPEM_CHALLENGE_V2_5_2026-12-27.md` `2139C514...7F9EE7`; `VERIFIKASI_QA_CHALLENGE_RESEARCHERE_2026-12-27.md` `7E664FC3...D14B67F`; `REVIEW_PENGUJI_CHALLENGE_2026-12-27.md` `4F4C66D2...AECC27`; `RINGKASAN_REVISI_V2_5_2026-12-27.md` `B55C9AB7...166162`; `SUPERVISOR_BRIEF_BIMBINGAN_PROF_ROSA_V2_5_2026-12-27.md` `9246BECB...37EFC5`; `ERRATA_PROPOSAL_SKRIPSI_V1_2026-12-27.md` `24115399...A91FFD`; `DELTA_CHECK_V2_5_QA_2026-12-27.md` `5621041D...90B43E`; `NOTULEN_V2_5_PASS_2026-12-27.md` `B7BDB957...489825`.
- **Commit `1ea52ef5a2ac9255570e700e92d1abeaaf9f6eeb`** (`docs: revise thesis drafts and clarify dataset license policy`, 27 Des 2026 `17.36.52 +0800`, induk `32fe7ba`): 9 berkas berubah, `+380/-356` baris, yakni 7 berkas naskah `v2.5`, `docs/DATASET_LICENSE.md` (`+15`), dan `references/LITERATURE_COMPARISON.csv` (`+5/-5`, perubahan kumulatif bawaan `v2.2` sejak `HEAD` lama). Commit ini tidak menyentuh `EXP001`-`EXP006` maupun log ini.
- **Status Git setelah commit:** working tree bersih untuk berkas terlacak; hanya ada dua entri *untracked*: `experiments/optional_adaptive_threshold_v1/` (keluaran Opsi #3, lihat Catatan Lanjutan 24) dan `experiments/006_exp005_memory_bank_adaptation_v1/scores/` (artefak historis `EXP005`, `89` berkas, `57.109.892` B, waktu ubah 18 Des 2026, bukan bagian revisi ini). Tidak ada push atau penulisan riwayat oleh Notulen.

---

## Catatan Lanjutan 24 (27 Des 2026, Malam): Step 2 Opsi #3 *Aturan Ambang Adaptif per Rezim Cahaya & Mekanisme Abstention* Terisolasi; QA `PASS WITH NOTES`, Review `ResearcherE` Meminta Koreksi Pelaporan, dan Tidak Ada Perubahan pada `EXP001`-`EXP006` atau `v2.5`

### 24.1 Latar dan Kronologi (WITA / +08:00)

- **16.55 - `KRITIK_KEPUTUSAN_EKSPERIMEN_RESEARCHERE_2026-12-27.md`** (`33.757` B, SHA-256 `B0331BFD7EB42388CA535BC6A1F9CF03404F6107AA218F7EAE7DF0724F9605B9`): telaah independen baca-saja atas keputusan `EXP001`-`EXP006`. Putusannya: **pertahankan Keputusan 16** untuk menutup seri sebagai studi kasus diagnostik-mekanistik; tidak ada pembukaan fase yang diperlukan untuk pertanyaan skripsi saat ini. Tiga celah desain yang layak dibedakan dari batas intrinsik: (a) ketergantungan hasil pada agregasi maksimum, (b) efektivitas `M1` ketika masukan sudah terkuantisasi setelah peredupan, (c) kontribusi jumlah citra versus jumlah jangkar pada kurva adaptasi. Batas intrinsik: tiadanya identitas komponen/sesi (`Part ID`), tiadanya akuisisi pencahayaan fisik berpasangan, dan tiadanya uji konfirmatori independen. Perluasan lingkup menuntut otorisasi dan protokol baru.
- **18.18.56 - `RENCANA_OPSIONAL_OPSI3_ADAPTIVE_THRESHOLD_2026-12-27.md`** (`7.869` B, SHA-256 `4197A2159E1F8BD30D7B3D11E0DF1B925A7F9C16253903CCDDB907B5A8C408F8`): cetak biru Step 1 Opsi #3, jalur **opsional tambahan dan terisolasi penuh** dari `v2.5`, proposal, dan `EXP001`-`EXP006` yang tetap `CLOSED & LOCKED`. Alasan: `EXP006` menunjukkan satu ambang tunggal tidak layak untuk seluruh kondisi cahaya (`C6` `0/56` irisan *oracle*, `4/14` lolos FPR terburuk, `0/14` lolos FNR terburuk, dan pada `b1.40` FNR *oracle* tetap `39,05%`-`59,54%`). Opsi #3 memadukan ambang adaptif per rezim cahaya non-*oracle* dengan abstensi "ragu / cek manual".
- **18.27-18.37 - eksekusi terisolasi:** kalibrasi `val_calib_holdout_60` dan kunci protokol `10:27:48Z` (`5/5` hash) ditulis **sebelum** skor uji dibuka; log mencatat verifikasi kunci `10:32:16Z`; evaluasi CPU-only selesai `116,9` detik untuk `20` bank, `1.400` baris metrik, `100` komparator, `42` ringkasan; laporan `OPSI3_REPORT_ID.md` dan `LAPORAN_HASIL_OPSI3_2026-12-27.md` disusun; manifest `SHA256_MANIFEST.json` mencakup `24/24` berkas.
- **18.41 - `AUDIT_OPSI3_QA_2026-12-27.md`:** Auditor QA Independen **`PASS WITH NOTES`**.
- **18.42 - `REVIEW_OPSI3_RESEARCHERE_2026-12-27.md`:** `ResearcherE` menilai layak sebagai **bukti diagnostik terisolasi setelah koreksi pelaporan** (temuan P1/P2, tanpa eksekusi ulang).
- **Lokasi terisolasi:** `F:\SkripsiIndo\casting_product_anomaly_detection\experiments\optional_adaptive_threshold_v1\`, `25` berkas, `2.405.449` B, seluruhnya *untracked* dan tidak digabungkan ke tabel `EXP001`-`EXP006`, naskah `v2.5`, proposal, maupun log resmi. Tidak ada pelatihan, inferensi GPU, ekstraksi fitur CNN, atau rekonstruksi bank memori.

### 24.2 Desain yang Dijalankan

- **Router intrinsik non-oracle** memakai statistik piksel citra (tidak membaca nama skenario): fraksi piksel jenuh `rho_sat`, rerata intensitas `mu_I`, simpangan baku `sigma_I`; aturan berurutan `mu_I < theta_mu -> NORMAL_REDUP`, `rho_sat > rho_max -> SATURATED`, `sigma_I > theta_sigma -> CONTRAST`, selain itu `NORMAL_REDUP`. Parameter terkunci dari `60` citra x `6` kondisi validasi: `theta_mu = 0,443897397`, `rho_max = 0,2050`, `theta_sigma = 0,2800` (grid `4.329` kombinasi).
- **Dua gerbang abstensi:** Gerbang 1 menahan citra yang dirutekan ke `SATURATED` (pemicu berbasis statistik piksel); Gerbang 2 menahan citra dengan skor di dalam pita `[tau_r - gamma*delta_r, tau_r + gamma*delta_r]` di sekitar ambang rezim `tau_r`. Ambang memakai ambang kuantil berperingkat konformal `k = ceil((n+1)(1-alpha))`, `delta_r = 0,5 x IQR` pool validasi; primer `alpha = 5%`, `gamma = 1`.
- **Metrik:** *selective* FPR/FNR dihitung hanya atas citra yang diputuskan otomatis; *raw* FPR `= FP/n_normal`; *raw* FNR `= (FN + defek ditahan)/n_defek = 1 - TP_otomatis/n_defek` (defek ditahan dihitung belum terdeteksi). Rumus *raw* FNR di protokol §6 baris 127 perlu errata karena menulis `FN/n_defek`.
- **Skema B:** `10` bank primer dengan `C6` lengkap, aliran gabungan `mixed_stream_C6` `5.220` baris (`870` citra x `6` kondisi). **Skema A-Terkontrol:** hanya skor tersimpan `reference_1.00` + `target_condition` (`mixed_pair_stream` `1.740` baris), bukan evaluasi `C6`.

### 24.3 Hasil Empiris Utama (Median `10` Bank, `alpha = 5%`, `gamma = 1`, Dihitung Ulang dari CSV)

**Router: validasi vs uji.** *Balanced accuracy* validasi `85,42%` (akurasi `78,33%`, *misrouting* `21,67%`) tidak bertahan pada uji: *balanced accuracy* uji `64,00%`, *misrouting* campuran `28,14%` (`1.469/5.220`). Per kondisi: `reference_1.00` `3,79%`; `brightness_0.60` `0,00%`; `brightness_1.10` `17,70%`; `brightness_1.25` **`59,66%`**; `brightness_1.40` `37,47%`; `contrast_1.30` **`50,23%`**.

| Aliran Skema B | Coverage | Abstensi (G1 + G2) | *Sel.* FPR | *Sel.* FNR | *Raw* FPR | *Raw* FNR |
| :--- | ---: | ---: | ---: | ---: | ---: | ---: |
| `reference_1.00` | `85,40%` | `14,60%` (`0,00 + 14,60`) | `0,00%` | `19,48%` | `0,00%` | `39,44%` |
| `brightness_0.60` | `85,40%` | `14,60%` (`0,00 + 14,60`) | `0,00%` | `19,48%` | `0,00%` | `39,44%` |
| `brightness_1.10` | `83,68%` | `16,32%` (`2,64 + 13,68`) | `0,00%` | `19,61%` | `0,00%` | `40,27%` |
| `brightness_1.25` | `62,13%` | `37,87%` (`24,02 + 13,85`) | `19,57%` | `13,18%` | `5,06%` | `40,65%` |
| `brightness_1.40` | `30,75%` | `69,25%` (`62,53 + 6,72`) | `n/a` | `6,33%` | `0,00%` | `69,85%` |
| `contrast_1.30` | `74,77%` | `25,23%` (`10,80 + 14,43`) | `2,94%` | `6,99%` | `2,25%` | `33,10%` |
| **`mixed_stream_C6`** | **`70,59%`** | **`29,41%` (`16,67 + 12,74`)** | **`2,41%`** | **`14,02%`** | **`1,59%`** | **`42,47%`** |

- **Pembanding campuran `C6`:** ambang gabungan `EXP006` `T_conf_joint_C6_p5` *raw* FPR `1,12%` / FNR **`73,67%`** (non-adaptif, tanpa abstensi); ambang target `EXP006` `tau_conf_p5` `30,34%` / `3,30%` (pembanding kontekstual); oracle ambang skor tunggal `ORACLE_TEST_FPR5` `4,87%` / `53,45%` (diagnostik memakai label uji, bukan operasional).
- **Perbandingan berpasangan:** *raw* FNR kebijakan lengkap lebih rendah daripada ambang gabungan `EXP006` di **`10/10` bank**, median selisih `-31,04 pp`; *raw* FPR tidak naik di `5/10` bank; *raw* FNR dan *raw* FPR keduanya lebih rendah daripada oracle ambang tunggal di `8/10` bank. Pada `gamma = 1`, `9/10` bank Skema B campuran memiliki *selective* FPR `<= 5%` (pengecualian `AD3_B_contrast_1p30_n20_s42` `5,26%`); `0/10` bank mencapai *selective* FNR `<= 5%` (median `14,02%`).
- **Per arsitektur (campuran `C6`):** `AD3` coverage `72,38%`, abstensi `27,62%`, *sel.* FPR `2,54%`, *sel.* FNR `21,01%`, *raw* FNR `42,08%`; `B4+AD1` coverage `66,69%`, abstensi `33,31%`, *sel.* FPR `1,39%`, *sel.* FNR `13,87%`, *raw* FNR `42,85%`.
- **Sensitivitas `alpha = 10%` (Skema B campuran, `gamma = 1`):** coverage `71,74%`, abstensi `28,26%`, *sel.* FPR `4,41%`, *sel.* FNR `4,90%`, *raw* FPR `2,81%`, *raw* FNR `32,49%`; `0/10` bank lulus *raw* FPR `<= 5%` pada seluruh enam kondisi.
- **Kurva risk-coverage Skema B campuran (`alpha = 5%`):** `gamma = 0` coverage `83,33%`, *sel.* FNR `22,59%`, *raw* FNR `34,25%`; `gamma = 0,5` `77,19%` / `19,29%` / `39,17%`; `gamma = 1` `70,59%` / `14,02%` / `42,47%`; `gamma = 2` `57,35%` / `7,87%` / `50,79%`; `gamma = 3` `44,15%` / `2,41%` / `60,30%`. Coverage selalu turun saat `gamma` naik; *raw* FNR selalu tidak turun.
- **FPR gabungan menyembunyikan kegagalan per kondisi:** `10/10` bank B memenuhi *raw* FPR `<= 5%` di campuran, tetapi hanya **`2/10`** yang memenuhi batas itu pada masing-masing dari enam kondisi; pada `brightness_1.25` saja `5/10` bank melebihi batas *raw* FPR `5%` dan `7/10` melebihi *selective* FPR `5%`.
- **`brightness_1.40`:** coverage `30,75%`, abstensi `69,25%` (G1 `62,53%`), coverage normal **`0,00%`** (seluruh `89/89` normal ditahan), coverage defek `34,25%`, *selective* FNR `6,33%` (hanya berlaku pada `34,25%` defek yang diputuskan otomatis), *raw* FNR **`69,85%`**. Oracle ambang skor tunggal uji hanya mencapai FNR `67,67%` pada FPR `4,49%`: klip highlight tetap membatasi sensitivitas. Bukti kuat Opsi #3 di kondisi ini adalah **beban tinjauan tinggi dan deteksi otomatis rendah**, bukan perbaikan deteksi.
- **Beban tinjauan (ilustrasi aritmetis, bukan pengukuran kinerja operator):** di `C6`, median `1.535/5.220` baris ditahan per bank; deteksi otomatis mencakup `57,53%` seluruh defek; jika operator hipotetis menangkap semua defek yang ditahan, sisa defek lolos otomatis `9,10%` dari seluruh defek. Di `brightness_1.40`, hanya `30,15%` defek terdeteksi otomatis; dengan asumsi manual sempurna yang sama, sisa defek lolos otomatis `1,98%`.
- **Skema A-Terkontrol (bukan `C6`):** `mixed_pair_stream` coverage `91,09%`, abstensi `8,91%`, *sel.* FPR `0,00%`, *sel.* FNR `2,04%`, *raw* FPR `0,00%`, *raw* FNR `9,64%`; `reference_1.00` coverage `95,29%`, *raw* FNR `6,79%`. Fallback kalibrasi dipakai `8/10` bank untuk rezim `CONTRAST` dan `8/10` untuk `SATURATED`; tidak ada fallback `NORMAL_REDUP`. Karena campuran kondisi (`2` vs `6`), jumlah skor kalibrasi, dan skema bank berubah sekaligus, selisih Skema A vs B tidak mengidentifikasi efek skema. Catatan Notulen: *raw* FNR Skema A terhadap pembanding target `EXP006` adalah `9/10` bank lebih tinggi dan `1/10` sama persis (`B4_AD1_A_brightness_1p40_n20_s42`, `42,829706%`); terhadap oracle ambang tunggal `10/10` lebih tinggi.

### 24.4 Putusan, Koreksi Pelaporan, dan Catatan Audit

- **Audit QA `PASS WITH NOTES`:** `24/24` artefak paket cocok ukuran dan SHA-256; kunci protokol `5/5` cocok; hash masukan `27/27` cocok; `40/40` asersi internal `verify_opsi3.py` lulus; rekomputasi penuh `1.400` baris metrik dari `.npz` tanpa ketidakcocokan. Catatan non-pemblokir: `N-01` `HEAD` saat audit adalah `1ea52ef` (bukan `32fe7ba`); teks draf kosmetik di `config_opsi3.yaml` tidak memengaruhi eksekusi.
- **Review `ResearcherE` (layak sebagai bukti diagnostik terisolasi setelah koreksi pelaporan):**
  - **P1 - penyebut nonmonotonisitas adalah `100` pasangan bank x aliran, bukan `140`.** Hitungan dari `opsi3_risk_coverage_primary.csv`: **`12/100`** pasangan menunjukkan kenaikan *selective* FNR pada suatu langkah (`10/70` Skema B + `2/30` Skema A; total `32` langkah); `0/100` kenaikan coverage; `0/100` penurunan *raw* FNR. Kasus utama `AD3_B_brightness_0p60_n20_s42` terjadi pada `0%` salah rute, sehingga penyebabnya adalah perubahan komposisi/penyebut akibat pita dua sisi, bukan router. Laporan panjang dan ringkasan `Shared` masih menulis `12/140`; angka benar **`12/100`**.
  - **P1 - rumus *raw* FNR di protokol §6 baris 127 salah tulis;** definisi verbal dan kode adalah `(FN + defek ditahan)/n_defek`. Koreksi harus berupa **errata terpisah**.
  - **P1 - sajikan *raw* FPR/FNR, dua coverage per kelas, beban tinjauan, dan FPR per kondisi sebagai klaim utama;** jangan hanya *selective* FNR atau FPR gabungan karena abstensi menyusutkan penyebut metrik selektif.
  - **P1 - gunakan istilah ambang kuantil berperingkat konformal;** batasi angka `5%` pada setelan nominal prosedur, bukan jaminan FPR selektif atau risiko populasi setelah seleksi abstensi dan perbedaan rezim latih/prediksi.
  - **P2 -** ganti `batas atas oracle` menjadi `oracle ambang skor tunggal`; ganti `kualitas input` menjadi pemicu berbasis statistik piksel untuk Gerbang 1.
- **Status koreksi:** artefak Opsi #3 sudah terkunci manifest, sehingga `OPSI3_REPORT_ID.md`, `LAPORAN_HASIL_OPSI3_2026-12-27.md`, dan protokol tidak boleh ditulis ulang. **Errata pelaporan Opsi #3 terpisah belum dibuat** di `Shared`; Notulen hanya mencatat perlunya errata tersebut dan tidak membuat atau mengubah artefak lain.

### 24.5 Yang Tidak Berubah, Verifikasi, dan Status Git

- **Tidak ada hasil `EXP001`-`EXP006` atau naskah `v2.5` yang bergerak.** Opsi #3 adalah diagnostik-eksploratori terisolasi pada *Previously Exposed Test Set* (`n=870`), bukan validasi pabrik, bukan *untouched confirmatory*, dan bukan prosedur operasional. Tidak ada skor rubrik numerik baru; `PASS WITH NOTES` dan review bersifat kualitatif.
- **Pemeriksaan langsung Notulen (diverifikasi ulang pada pencatatan ini):** rencana Step 1 cocok dengan klaim `4197A215...C408F8`; manifest Opsi #3 **`24/24`** cocok (total `25` berkas `2.405.449` B termasuk manifest), kunci protokol `5/5`, hash masukan `27/27`; manifest `EXP004` **`100/100`**, `EXP005` **`288/288`**, `EXP006` **`895/895`** cocok; hash proposal, `RESEARCH_SCOPE.md`, `RESEARCH_STATUS.md`, `RESEARCH_SCOPE_REGISTRY.json`, `RESEARCH_DECISION_LOG_02.md`, tujuh berkas naskah `v2.5`, dan `DATASET_LICENSE.md` cocok dengan baseline.
- **Kunci protokol:** `PROTOCOL_LOCK.json` `2026-12-27T10:27:48Z`; `OPSI3_PROTOCOL_v1.md` `90d581c9...33b35`; `config_opsi3.yaml` `a6571954...1def9a`; `CALIBRATION_LOCKED_OPSI3.json` `385c6a1b...ed5b5c0`. `SHA256_MANIFEST.json` `4.620` B, SHA-256 `DB094C525ECC4BD8A57C81EBE1A92B338EE3B5A82568C6C8B94E93B0650C94E0`.
- **Delapan CSV Opsi #3:** `opsi3_router_calibration_features_val.csv` (`360`), `opsi3_test_intrinsic_features_by_condition.csv` (`5.220`), `opsi3_router_test_confusion.csv` (`7`), `opsi3_calibration_taus_deltas.csv` (`120`), `opsi3_primary_metrics.csv` (`1.400`), `opsi3_risk_coverage_primary.csv` (`700`), `opsi3_primary_comparators.csv` (`100`), `opsi3_summary_by_group.csv` (`42`).
- **Dokumen `Shared` Opsi #3:** `LAPORAN_HASIL_OPSI3` `AA3292BB...4DBDF9`; `AUDIT_OPSI3_QA` `24259624...75CCEA`; `REVIEW_OPSI3_RESEARCHERE` `7817353E...DB40E7`; `NOTULEN_OPSI3_2026-12-27.md` `8EB22349...B3B1D858`.
- **Status Git saat pencatatan:** branch `main`, `HEAD` `1ea52ef5a2ac9255570e700e92d1abeaaf9f6eeb`, `git diff` kosong untuk berkas terlacak. *Untracked*: `experiments/optional_adaptive_threshold_v1/` (keluaran Opsi #3) dan `experiments/006_exp005_memory_bank_adaptation_v1/scores/` (historis `EXP005`). Tidak ada stage, commit, amend, reset, rebase, atau push untuk Opsi #3. Entri log ini di-commit lokal secara terpisah sesudah ditulis, hanya menyentuh `docs/RESEARCH_DECISION_LOG_03.md`.
- **Batas pemeriksaan:** rekomputasi penuh QA atas `1.400` baris metrik dan `120` baris kalibrasi dari `.npz`, grid router penuh `4.329` kandidat, `40/40` asersi `verify_opsi3.py`, serta *spot-check* fitur intrinsik terhadap PNG mentah adalah laporan QA; Notulen menghitung ulang metrik utama, router, nonmonotonisitas, dan perbandingan berpasangan dari CSV, tidak menjalankan ulang pelatihan/inferensi atau membaca ulang PNG mentah.

### 24.6 Tindak Lanjut yang Tercatat

1. **Bila hasil Opsi #3 hendak dipakai untuk bimbingan atau penulisan:** perlu keputusan terpisah untuk membuat **errata pelaporan** (`12/140` -> `12/100`, rumus *raw* FNR, tampilkan metrik *raw*/coverage per kelas/FPR per kondisi, istilah konformal, `9/10` + `1/10` untuk Skema A). Errata adalah dokumen aditif terpisah dan belum dibuat.
2. **Menjaga isolasi:** jangan menggabungkan angka Opsi #3 ke tabel `EXP001`-`EXP006`, naskah `v2.5`, proposal, `RESEARCH_STATUS.md`, atau `RESEARCH_SCOPE*` tanpa otorisasi eksplisit dan protokol berversi baru; jangan mengklaimnya sebagai validasi pabrik, *untouched confirmatory*, atau prosedur operasional.
3. **Jika penelitian dilanjutkan:** desain studi baru yang mengubah satu komponen pada satu waktu (routing saja, ambang per rezim saja, Gerbang 1/2 saja), memakai validasi independen yang belum terekspos, dan mengukur alur tinjauan manual secara nyata. Ini di luar tugas pencatatan.
4. **Keputusan yang masih menunggu peneliti/Prof. Rosa:** butir P1-A s.d. P1-D `KRITIK_ULANG_V2_5_RESEARCHERE`, persetujuan paket bimbingan `v2.5`, serta keputusan apakah `PROPOSAL_SKRIPSI_v2.docx` dan errata Opsi #3 perlu dibuat. `PASS` QA, `LAYAK BIMBINGAN`, dan `PASS WITH NOTES` bukan persetujuan resmi dosen pembimbing.

---

## Catatan Lanjutan 25 (29-30 Des 2026): Progres Proposal Skripsi `v2` -> `v3` -> `v4`, Telaah paralel, dan Penahanan Penempatan Resmi sampai Perbaikan P0/P1 Selesai

### 25.1 Latar dan Kronologi (WITA / +08:00)

- **29 Des 2026 (pagi):** pengguna menyetujui penyusunan `PROPOSAL_SKRIPSI_v2.docx`; `ResearcherE` menulis dengan konsultasi `researcherP`. Draf ditempatkan di `F:\SkripsiIndo\casting_product_anomaly_detection\docs\proposal_skripsi_v2\` (status *untracked*) dan dilaporkan lolos QA `PASS`. Rincian: `C:\Users\GabrielBatavia\OpenBot\Shared\NOTULEN_PROPOSAL_V2_2026-12-29.md`.
- **29 Des 2026 (siang):** disusun `PROPOSAL_SKRIPSI_v3.docx` dan ditelaah paralel oleh `Dospem`, `ResearcherE`, `researcherP`, dan `Auditor QA`. Putusan konsolidasi `Aslab`: **LAYAK SEMINAR PROPOSAL DENGAN REVISI TERARAH (Minor-Targeted Revision)**; skor kesiapan Dospem naik dari ~`6,7/10` (`v2`) menjadi ~`8,3/10` (`v3`). Penempatan resmi di `F:\SkripsiIndo` **ditahan sementara** sampai revisi `P0/P1` selesai. Rincian: `C:\Users\GabrielBatavia\OpenBot\Shared\NOTULEN_PROPOSAL_V3_TELAAH_2026-12-29.md`.
- **30 Des 2026 (dini hari):** disusun `PROPOSAL_SKRIPSI_v4.docx`; `Dospem` dan `researcherP` menelaah terpisah dan sama-sama menyatakan draf layak diajukan setelah perbaikan teknis cepat. `v4` **belum ditempatkan** di `F:\SkripsiIndo` pada saat pencatatan ini.

### 25.2 Artefak Proposal dan Status Lokasinya

| Versi | Lokasi | Ukuran | SHA-256 | Status Penempatan |
| :--- | :--- | ---: | :--- | :--- |
| `v1` | `docs/proposal_skripsi_v1/` | arsip tetap | `B14A3D61...BEEE2A4A` | Resmi, tidak diubah |
| `v2` | `docs/proposal_skripsi_v2/` | `456.954` B | `8EE21C4DB3B29A03EC9DC562D5CEEE5DF90C6C25A5728BDE19E852CB8C570F88` | Ada di `F:\SkripsiIndo`, *untracked* |
| `v3` | `Shared\Transfers\` | `452.712` B | `3b4abb70ce9cbefe4f0a36bdde847e0d84f339c6fec73386320f0ac61d94a69d` | Tidak ditempatkan di `F:\SkripsiIndo` |
| `v4` | `Shared\Transfers\2992f251-...\` dan 5 salinan identik | `509.507` B | `35B3BADDEAB11A7D7DF96A93F26B4EA584C131FC478A0482EF9E2A9822B06635` | Tidak ditempatkan di `F:\SkripsiIndo` |

### 25.3 Keputusan, Perubahan Langkah, dan Alasannya

1. **Judul dipertahankan, label status dihapus dari sampul `v4`.** `Dospem` menilai penghapusan label *"Judul kerja"* dan opsi judul alternatif dari berkas proposal **tepat secara administratif dan etika dokumen akademik**: proposal sempro mengajukan satu judul utuh. Judul `v4`: `ANALISIS KETAHANAN DETEKSI ANOMALI VISUAL PRODUK CASTING BERBASIS REPRESENTASI FITUR MENGGUNAKAN PATCHCORE MEMORY-BASED`. Pada registri internal proyek, judul tetap berstatus **menunggu pengesahan resmi pembimbing (Prof. Rosa)** sampai Halaman Pengesahan ditandatangani. Kelemahan kebahasaan judul (variabel variasi fotometrik tidak muncul, pengulangan frasa, padanan *casting*/*memory-based*) dicatat sebagai bahan jawaban lisan, bukan alasan ganti judul.
2. **Perbaikan `v3` -> `v4` yang dikonfirmasi kedua penelaah:** kode yatim `v2` bersih (`0` kode terlarang), `16/16` entri Daftar Pustaka dikutip dua arah, `9/9` persamaan OMML memiliki keterangan simbol, aturan ambang `S >= tau` dan `tau = nextafter(q, +inf)` konsisten, lisensi `CC BY-NC-ND 4.0` tercantum, *reuse* ganda diungkap, pemisahan non-*oracle* vs *oracle* tegas, serta Gambar 3.1 dan 3.2 diregenerasi tanpa kode `v2`. Batas klaim `EXP006` terpenuhi secara substantif; `researcherP` menemukan satu kekurangan frasa pada `P209` (lihat 25.4).
3. **Pemisahan agenda Bab IV dipertahankan.** `P212` menyatakan `EXP001`-`EXP006` telah selesai dan dikunci `20 Des 2026`; `Tabel 4.1` (8 kegiatan, 6 bulan, halaman *landscape*) memuat agenda pasca-sempro tanpa menjanjikan eksperimen baru tanpa otorisasi.
4. **Placeholder menyusut dari `14` (`v3`) menjadi `3` lokasi pada `v4`:** tanggal ujian sempro (`P023`), Nama/NIP Pembahas I-II (`Tabel 1`), dan periode resmi penelitian (`P162`). Tanggal sempro dan nama pembahas boleh tetap kosong pada draf prasempro; periode penelitian diminta segera diisi agar selaras dengan rentang 6 bulan Bab IV.
5. **Penempatan resmi `v4` belum dilakukan.** `F:\SkripsiIndo\casting_product_anomaly_detection\docs\` saat ini hanya memuat folder proposal `v1`, `v2`, dan `proposals`; tidak ada `v3` atau `v4`.

### 25.4 Temuan yang Harus Ditutup Sebelum Penempatan Resmi / Cetak Sempro

- **Putusan `Dospem` atas `v4`:** **LAYAK SEMINAR PROPOSAL D4 TI JTI POLINEMA (Siap Daftar/Bimbingan Setelah 3 Perbaikan Teknis Cepat P0 sekitar 10-15 Menit)**; estimasi skor kesiapan naik dari ~`8,3/10` (`v3`) menjadi ~`9,1/10` (`v4`). Laporan: `C:\Users\GabrielBatavia\OpenBot\Shared\TELAAH_DOSPEM_PROPOSAL_V4_2026-12-30.md`.
  - **P0-1 (Daftar Pustaka):** miringkan nama jurnal/konferensi pada `P218` *The Annals of Statistics*, `P224` *Theoretical Computer Science*, `P226` *International Conference on Learning Representations*; verifikasi nomor isu `134(4)` (`P225`) dan `13(3)` (`P227`) terhadap `DAFTAR_PUSTAKA.md` atau laman penerbit.
  - **P0-2 (Heading dan TOC):** seragamkan format `Heading3` Subbab `2.2.5`-`2.2.7` (`P145`, `P149`, `P151`) dengan `2.2.1`-`2.2.4` dan `2.2.8`, lalu jalankan *Update Entire Table* untuk Daftar Isi, Daftar Gambar, dan Daftar Tabel di Microsoft Word (TOC saat ini campur tebal dan memakai bookmark sintetis `_Toc90000108`-`_Toc90000112`).
  - **P0-3 (Periode penelitian):** isi rentang periode resmi di `P162` sebelum pengajuan.
  - **P1 `Dospem`:** sinkronkan `Tabel 3.3` baris `AD3` dengan perannya sebagai pembanding skema B tahap keempat; rapikan panah dan titik akhir Gambar 3.2; cek ruang tanda tangan dan penebalan redaksi template JTI `v3.2`; verifikasi mandiri NIP/gelar Pembimbing, Kajur, dan Kaprodi; perbaiki kapitalisasi `Citra Cacat` dan konsistensi cetak `Simplified PatchCore`.
  - **P2 `Dospem`:** subskrip `N_train`, `M_full`, `M_core`, `mu_train`, `sigma_train`; miringkan `foreground`/`grayscale`; cek tampilan simbol `■` pada sel biru tua Tabel 4.1.
- **Putusan `researcherP` atas `v4`:** **LAYAK DIAJUKAN / DITEMPATKAN KE `F:\SkripsiIndo` DENGAN 2 PERBAIKAN RINGAN P1 (0 P0)**. Laporan: `C:\Users\GabrielBatavia\OpenBot\Shared\TELAAH_PROPOSAL_V4_RESEARCHERP_2026-12-30.md`.
  - **P1-1 (`P209`):** deskripsi lengan pertama perbandingan `EXP006` Blok 4 menghilangkan frasa *"penyelarasan global"*; faktanya `B4+AD1` juga memakai `M1`, sehingga kalimat perlu diperbaiki agar perbandingan tidak tampak *confounded*.
  - **P1-2 (`P212` dan `Tabel 4.1`):** tegaskan bahwa pemeriksaan keterulangan dan verifikasi hasil transformasi bersifat **baca-saja (*read-only*) atas skor dan artefak teraudit terkunci**, kecuali ada otorisasi eksperimen tambahan lewat protokol berversi terpisah; lengkapi periode di `P162`.
  - **P2 `researcherP`:** presisi urutan `M3` (CLAHE pada luminansi `uint8`), keterwakilan `EXP002` di `P197`, sinkronisasi metadata `Dabhi (2020)` dan nomor isu `P225`/`P227`, kosmetik Gambar 3.2, serta status judul tetap menunggu pengesahan resmi.
- **Perbedaan penekanan kedua telaah:** `Dospem` memberi `3` P0 format/administratif; `researcherP` menilai `0` P0 dan menyoroti `2` P1 akurasi/ketat-tafsir. Keduanya sepakat `v4` layak diajukan setelah perbaikan cepat tersebut dan belum menyarankan penempatan tanpa perbaikan.

### 25.5 Yang Tidak Berubah, Verifikasi, dan Status Git

- **Tidak ada hasil `EXP001`-`EXP006`, naskah `v2.5`, atau angka empiris yang bergerak.** Seluruh telaah `v2`, `v3`, dan `v4` berstatus *read-only* terhadap `F:\SkripsiIndo`; keputusan yang dicatat di sini adalah keputusan redaksional/format proposal, bukan keputusan metodologis baru.
- **Pemeriksaan langsung Notulen pada pencatatan ini:** `PROPOSAL_SKRIPSI_v4.docx` berukuran `509.507` B dengan SHA-256 `35B3BADDEAB11A7D7DF96A93F26B4EA584C131FC478A0482EF9E2A9822B06635` (dua salinan di `Transfers` cocok); arsip `docx` memuat `35` entri dan `3` PNG di `word/media/`; `w:updateFields` bernilai `false`; frasa `Judul kerja` tidak muncul, sedangkan `CC BY-NC-ND` muncul; teks `Periode resmi penelitian` masih memuat titik-titik; tidak ada folder `proposal_skripsi_v3` atau `proposal_skripsi_v4` di `F:\SkripsiIndo`; `PROPOSAL_SKRIPSI_v2.docx` di `F:\SkripsiIndo` tetap `456.954` B dengan hash `8EE21C4D...C570F88`.
- **Laporan telaah yang tersedia di `Shared`:** `TELAAH_DOSPEM_PROPOSAL_V4_2026-12-30.md` (`17.655` B, SHA-256 berawalan `F602D782D24FD1BF...`) dan `TELAAH_PROPOSAL_V4_RESEARCHERP_2026-12-30.md` (`14.803` B, SHA-256 berawalan `1F6897D3E0081513...`).
- **Status Git saat pencatatan:** branch `main`, `HEAD` `3be225b637a3e22f4d55a2c6a01a28170e87aa3c`; `git diff` kosong untuk berkas terlacak. *Untracked*: `docs/proposal_skripsi_v2/`, `experiments/006_exp005_memory_bank_adaptation_v1/scores/`, `experiments/optional_adaptive_threshold_v1/`, `experiments/optional_non_photometric_stress_v1/`, `experiments/optional_runtime_benchmark_v1/`, `local_visual_documentation_v1/`, dan `paket_gambar_dan_prompt_skripsi/`. Entri log ini ditambahkan secara aditif dan di-commit lokal terpisah hanya untuk `docs/RESEARCH_DECISION_LOG_03.md`.
- **Batas pemeriksaan:** telaah XML, OMML, visual gambar, kesesuaian template, dan verifikasi NIP/gelar adalah klaim laporan `Dospem`/`researcherP`; Notulen tidak mengulang inspeksi visual penuh atau verifikasi eksternal. Rincian `v3` dari `ResearcherE`, `researcherP`, dan `Auditor QA` tercatat di `NOTULEN_PROPOSAL_V3_TELAAH_2026-12-29.md` berdasarkan ringkasan `Aslab`. Klaim `3.657/3.657` berkas terlindungi berasal dari laporan QA dan tidak dihitung ulang oleh Notulen.

### 25.6 Tindak Lanjut yang Tercatat

1. **Sebelum penempatan resmi/cetak:** selesaikan `3` P0 `Dospem` dan `2` P1 `researcherP` (termasuk `P162` periode penelitian), lalu minta konfirmasi/audit akhir sebelum memindahkan `v4` ke `F:\SkripsiIndo`.
2. **Keputusan pengguna:** tentukan apakah `v4` (setelah revisi) menggantikan `v2` sebagai proposal resmi di `F:\SkripsiIndo`, dan apakah `v2` tetap dipertahankan sebagai arsip. Jangan menempatkan dua versi setengah final sebagai acuan resmi.
3. **Judul:** bawa jawaban lisan atas kelemahan redaksi judul ke sempro; status pengesahan resmi tetap menunggu ketetapan Prof. Rosa/pembahas.
4. **Tata kelola Git:** folder `proposal_skripsi_v2/` masih *untracked*; bila hendak di-commit, stage hanya berkas yang dimaksud.

---

## Ringkasan Peta Berkas Log & Audit Aktif
| Kategori | Lokasi Berkas | Ringkasan Isi |
| :--- | :--- | :--- |
| **Log Keputusan Utama** | `docs/RESEARCH_DECISION_LOG.md`, `RESEARCH_DECISION_LOG_02.md`, `RESEARCH_DECISION_LOG_03.md` | Kronologi lengkap keputusan & alasan riset sejak awal hingga `20 Des 2026`. |
| **Log Eksperimen** | `docs/EXPERIMENT_LOG.md`, `EXPERIMENT_LOG_02.md`, `experiments/006_exp005_memory_bank_adaptation_v1/EXP005_ERRATA_2026-12-18.md` | Kronologi skrip, artefak, & koreksi redaksi `EXP005`. |
| **Re-analisis Read-Only** | `experiments/006_exp005_memory_bank_adaptation_v1/reanalysis_fnr_at_fpr/REANALYSIS_EXP005_FNR_AT_FPR_2026-12-19.md` | Rekomputasi `FNR@FPR<=5%/10%`, verifikasi `3-seed tie`, dan `S3b`. |
| **Rencana & Audit di `Shared`** | `C:\Users\GabrielBatavia\OpenBot\Shared\PROPOSAL_SKRIPSI_MAPPING_PLAN_2026-12-19.md`, `AUDIT_*.md`, `REVIEW_*PENGUJI*.md` | Pemetaan proposal, 5 laporan audit QA (`EXP004`, `EXP005`, `v1.1`, `Proposal v1`, `Revisi v1.2`), dan 2 review Penguji. |
| **Diskusi Strategis Fase 2** | `C:\Users\GabrielBatavia\OpenBot\Shared\SINTESIS_DISKUSI_STRATEGIS_RESEARCHERP_RESEARCHERE_2026-12-19.md`, `USULAN_LANJUTAN_EXP005_2026-12-19.md` | 5 *blind spot* teoritis Jalur A, 3 koreksi presisi `v1.2+`, dan 5 usulan teknis Jalur B. |
| **Audit & Review Fase 2** | `C:\Users\GabrielBatavia\OpenBot\Shared\AUDIT_TATA_KELOLA_OPSI_LANJUTAN_EXP005_2026-12-19.md`, `REVIEW_PENGUJI_FASE2_OPSI_LANJUTAN_2026-12-19.md` | Status izin Opsi 1A/1B/2/3, risiko *leakage*/lisensi `EXP006`, dan 6 *guardrail* wajib. |
| **Rancangan & Re-verifikasi `EXP006`** | `C:\Users\GabrielBatavia\OpenBot\Shared\RENCANA_DESAIN_EXP006_2026-12-19.md`, `PEMETAAN_TEKNIS_LAB_EXP006_2026-12-19.md`, `REVIEW_RANCANGAN_EXP006_2026-12-19.md`, `AUDIT_RANCANGAN_EXP006_2026-12-19.md`, `AUDIT_REVERIFIKASI_EXP006_2026-12-20.md`, `EXP006_PREP\` | Desain v1.1 + pemetaan lab v2 + Opsi 1A v2; `CONDITIONAL HOLD` $\to$ `LOLOS` (`7/7` temuan tertutup); tahap rancangan (otorisasi, penguncian, eksekusi, dan audit menyusul - lihat baris Hasil, Audit & Penutupan `EXP006`). |
| **Hasil, Audit & Penutupan `EXP006`** | `experiments/007_exp006_mechanistic_b4_v1/` (protokol, konfigurasi, manifest, 17 tabel, 4 pasang figur, analisis, log), `C:\Users\GabrielBatavia\OpenBot\Shared\AUDIT_HASIL_EXP006_2026-12-20.md`, `REVIEW_HASIL_EXP006_2026-12-20.md`, `LAPORAN_HASIL_EXP006_2026-12-20.md`, `KONSULTASI_DOSPEM_EXP006_2026-12-20.md`, `NOTULEN_EXP006_SELESAI_2026-12-20.md` | `EXP006` terkunci, dieksekusi penuh, `LOLOS` QA & `DITERIMA` Penguji dengan 7 batasan klaim; Dospem mengunci fase eksperimen `EXP001`-`EXP006` dan mengarahkan integrasi naskah `v2.0`. |
| **Integrasi Naskah `v2.0` & Audit Akhir** | `docs/thesis_draft_v1/` (7 berkas `v2.0`), `C:\Users\GabrielBatavia\OpenBot\Shared\AUDIT_THESIS_V2_2026-12-20.md`, `CHALLENGE_RESEARCHERE_2026-12-20.md`, `RINGKASAN_PROPOSAL_DAN_V2_2026-12-20.md` | Integrasi `EXP001`-`EXP006` oleh `researcherP`: challenge `ResearcherE`, validasi silang `Penguji`, 7 batasan klaim + 3 catatan QA; audit QA `LOLOS`; prasyarat finalisasi `PROPOSAL_SKRIPSI_v1.docx` (lihat Keputusan Lanjutan 17). |
| **Revisi Naskah `v2.1`, Opsi A & Audit Putaran 4** | `docs/thesis_draft_v1/` (7 berkas `v2.1`), `C:\Users\GabrielBatavia\OpenBot\Shared\BEDAH_V2_DAN_PAPER_RESEARCHERE_2026-12-20.md`, `ARAHAN_DOSPEM_PUTARAN2_2026-12-20.md`, `TANGGAPAN_PENGUJI_PUTARAN2_2026-12-20.md`, `SINTESIS_V2_1_RESEARCHERE_2026-12-20.md`, `LAPORAN_REVISI_V2_1_2026-12-20.md`, `AUDIT_THESIS_V2_1_2026-12-20.md` | Diskusi imersif 4 putaran: bedah `v2.0` + 8 paper baru (`ResearcherE`), debat `Dospem`/`Penguji`, sintesis `v2.1`, eksekusi `researcherP`; audit QA `LOLOS` `24/24` sitasi. Peneliti menetapkan **Opsi A** (`PROPOSAL_SKRIPSI_v1.docx` tetap prospektif). |
| **Usulan Opsi #2 `PaDiM-style` vs `Simplified PatchCore` (belum disetujui)** | `C:\Users\GabrielBatavia\OpenBot\Shared\RENCANA_OPSIONAL_OPSI2_PADIM_2026-12-20.md` | Usulan Step 1 desain/teori `ResearcherE` untuk Prof. Rosa: embedding beku sama, Gaussian per posisi + ridge/Cholesky vs 1-NN global PatchCore \(d=550, K=5.000\); enam kondisi C6, tiga kebijakan ambang dari 60 normal kalibrasi, dan estimasi sumber daya. **Status usulan, belum diotorisasi; tidak mengubah Opsi A, `v2.1`, atau fase `EXP001`-`EXP006` yang terkunci** (Catatan Lanjutan 19). |
| **Eksekusi & Audit Jalur Opsional Opsi #2** | `experiments/optional_padim_comparison_v1/` (`protocol/`, `configs/`, `tables/`, `manifests/`, `scores/`), `scripts/optional_padim_v1/`, `C:\Users\GabrielBatavia\OpenBot\Shared\LAPORAN_OPSIONAL_OPSI2_PADIM_2026-12-21.md`, `AUDIT_DAN_CHALLENGE_OPSIONAL_OPSI2_2026-12-21.md`, `CHALLENGE_OPSIONAL_OPSI2_PADIM_RESEARCHERE_2026-12-21.md` | Step 2 selesai terisolasi (`503,5` dtk, VRAM `2.038,0` MiB): kedua metode naik FPR di `b0.60` dan runtuh di `b1.40` (FNR oracle `99,23%`-`100,00%`), `0/32` NP & `0/8` ambang bersama layak. QA `PASS` + koreksi minor §2; `ResearcherE` minta 3 koreksi P0 (p McNemar DiD, label `zero leakage`, atribusi `embedding + clipping`). Peneliti menyetujui koreksi; **Opsi A, `v2.1`, dan `EXP001`-`EXP006` tidak berubah** (Keputusan Lanjutan 20). |
| **Pembaruan Repositori Pasca-Entri 20 (README, Arsip Opsi #2, `.gitignore`)** | `README.md`, `.gitignore`, `experiments/optional_padim_comparison_v1/`, `scripts/optional_padim_v1/` | README untuk pembaca baru (`add195f`), merge `origin/main` (`1eae9f0`), arsip Git 11 berkas Opsi #2 (`9afaad7`), dan penguatan `.gitignore` untuk rahasia/dataset mentah/media besar (`4ef4edd`); tanpa perubahan pada Opsi A, naskah `v2.1`, `EXP001`-`EXP006`, atau angka hasil (Catatan Lanjutan 21). |
| **Revisi Naskah `v2.2`, `v2.3`, `v2.4` & Delta-Check QA** | `docs/thesis_draft_v1/` (7 berkas `v2.4`), `references/LITERATURE_COMPARISON.csv`, `C:\Users\GabrielBatavia\OpenBot\Shared\RINGKASAN_REVISI_V2_2_2026-12-26.md`, `RINGKASAN_REVISI_V2_4_2026-12-26.md`, `DELTA_CHECK_V2_4_QA_2026-12-26.md`, `NOTULEN_DELTA_V2_1_TO_V2_3_2026-12-26.md`, `NOTULEN_V2_4_PASS_2026-12-26.md` | Revisi Bab I `55 -> 79 -> 82`, penyelarasan lintas bab `v2.4`, QA `PASS` dengan 1 catatan kosmetik `F-06-res`; tanpa perubahan hasil empiris (Catatan Lanjutan 22). |
| **Challenge Fondasi `v2.5`, Errata Proposal & Delta-Check QA `PASS`** | `docs/thesis_draft_v1/` (`v2.5`), `docs/DATASET_LICENSE.md`, commit `1ea52ef`, `C:\Users\GabrielBatavia\OpenBot\Shared\CHALLENGE_FONDASI_KEPUTUSAN_RESEARCHERE_2026-12-27.md`, `KEPUTUSAN_DOSPEM_CHALLENGE_V2_5_2026-12-27.md`, `DELTA_CHECK_V2_5_QA_2026-12-27.md`, `SUPERVISOR_BRIEF_BIMBINGAN_PROF_ROSA_V2_5_2026-12-27.md`, `ERRATA_PROPOSAL_SKRIPSI_V1_2026-12-27.md`, `NOTULEN_V2_5_PASS_2026-12-27.md` | *Reuse* ganda diungkap, `0/40` dibatasi, `C6` didekomposisi, lisensi `CC BY-NC-ND 4.0`, errata proposal aditif; QA `PASS`; kritik ulang P1 `ResearcherE` belum diputuskan (Catatan Lanjutan 23). |
| **Opsi #3 Ambang Adaptif & Abstensi (Step 2 Terisolasi)** | `experiments/optional_adaptive_threshold_v1/`, `C:\Users\GabrielBatavia\OpenBot\Shared\RENCANA_OPSIONAL_OPSI3_ADAPTIVE_THRESHOLD_2026-12-27.md`, `LAPORAN_HASIL_OPSI3_2026-12-27.md`, `AUDIT_OPSI3_QA_2026-12-27.md`, `REVIEW_OPSI3_RESEARCHERE_2026-12-27.md`, `NOTULEN_OPSI3_2026-12-27.md` | Diagnostik terisolasi CPU-only: C6 coverage `70,59%`, *raw* FNR `42,47%` vs ambang gabungan `73,67%`; router meleset `28,14%`; QA `PASS WITH NOTES`; koreksi pelaporan `12/140 -> 12/100`; `EXP001`-`EXP006` dan `v2.5` tidak berubah (Catatan Lanjutan 24). |
| **Progres Proposal `v2` -> `v3` -> `v4` & Telaah V4** | `docs/proposal_skripsi_v2/PROPOSAL_SKRIPSI_v2.docx`, `C:\Users\GabrielBatavia\OpenBot\Shared\Transfers\` (`v4`), `NOTULEN_PROPOSAL_V2_2026-12-29.md`, `NOTULEN_PROPOSAL_V3_TELAAH_2026-12-29.md`, `TELAAH_DOSPEM_PROPOSAL_V4_2026-12-30.md`, `TELAAH_PROPOSAL_V4_RESEARCHERP_2026-12-30.md` | `v2` di `F:` *untracked*; `v3`/`v4` belum ditempatkan. Telaah `v4`: Dospem `LAYAK SEMINAR PROPOSAL` (~`9,1/10`) dengan `3` P0 cepat; `researcherP` `LAYAK DIAJUKAN` dengan `2` P1 (`0` P0); `EXP001`-`EXP006` dan `v2.5` tidak berubah (Catatan Lanjutan 25). |
