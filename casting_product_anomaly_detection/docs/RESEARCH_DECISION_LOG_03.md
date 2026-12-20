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
