# BAB V
# KESIMPULAN DAN SARAN

> **Status Dokumen:** Draf Naskah Skripsi v1 (Seluruh kesimpulan dibatasi secara ketat pada bukti teraudit `EXP001`–`EXP004` pada koleksi `casting_512x512` dengan metode *Simplified PatchCore*; arah penelitian lanjutan merujuk langsung pada *draft proposal* `EXP005` yang belum dieksekusi).

---

## 5.1 Kesimpulan

Berdasarkan rangkaian eksperimen berversi yang telah diaudit (`EXP001`–`EXP004`, Phase 1/2, Reanalisis Final 12 Desember 2026, serta Audit Independen `EXP004` berstatus **`PASS WITH NOTES`**) pada koleksi citra produk cor tidak teraugmentasi **`casting_512x512`** dengan metode ***Simplified PatchCore*** (seluruh evaluasi uji berlabel **diagnostik-eksploratori pada *previously exposed test set***, $n = 870$), dapat ditarik empat kesimpulan utama:

1. **Kerapuhan Asimetris Baseline Beku & Bias Fotometrik (`RQ1`):**
   - Pada kondisi bersih asli (`reference_1.00`), baseline *Simplified PatchCore* (`M0`, $K=5.000$, $\tau_{\text{p95}} = 2.367706$) mencapai AUROC `0.99734`, FNR `0.77%`, dan FPR `11.24%` (`BA = 0.9400`), dengan reproduktibilitas *memory bank* identik secara *bitwise*.
   - Dataset mengandung bias fotometrik observasional signifikan (citra normal lebih terang $+10{,}40$ tingkat keabuan dari defektif, $d = 1.186$, $p_{\text{Holm}} = 5.12 \times 10^{-79}$).
   - Di bawah 15 kondisi perturbasi fotometrik digital (`EXP003`), kegagalan operasional berbentuk **ledakan FPR asimetris** melalui dua rezim: (a) peredupan non-saturasi (`brightness_0.60`) yang menaikkan FPR sebesar $+32.58\text{ pp}$ (CI 95% `[22.47, 42.70]` pp; menjadi `43.82%`) walau AUROC tetap `0.99623`, yang dipicu oleh *feature drift* dan relokasi *patch* maksimum tanpa memerlukan *hard clipping* (`hard_clip = 0`); serta (b) saturasi *highlight clipping* dan amplifikasi kontras ekstrem (`brightness_1.25/1.40`, `contrast_1.30`) yang meruntuhkan AUROC hingga `0.4932` / `0.4254` / `0.8680` dengan FPR `100.00%`.

2. **Efektivitas Parsial `M1`, Batas Fisik Saturasi, dan Kegagalan Komparatif `M2`/`M3` (`RQ2`):**
   - Penyelarasan *global z-score* berbasis statistik normal latih (`M1`) memberikan perbaikan paling konsisten di rentang fotometrik moderat: menurunkan FPR rata-rata 15 kondisi dari **`38.13%`** (`M0`) menjadi **`24.42%`** (`M1`), menaikkan AUROC rata-rata dari `0.9055` ke `0.9390`, dan menurunkan FPR kondisi bersih dari `11.24%` ke `2.25%` (FNR `0.77% -> 1.15%`), dengan penurunan FPR signifikan pasca-Holm pada `brightness_0.60`, `0.75`, `1.10`, dan `contrast_1.15` tanpa kenaikan FNR signifikan pasca-Holm ($p_{\text{Holm}} \ge 0.547$).
   - Namun, `M1` **tetap gagal pada rezim saturasi tinggi** (`brightness_1.25` FPR `97.75%`, `brightness_1.40` `100.00%`, `contrast_1.30` `93.26%`), yang menunjukkan batas fisik permanen akibat *clipping* menghilangkan sinyal permukaan sebelum ekstraksi fitur.
   - Sebagai perbandingan desain, `M2` (*foreground-masked alignment*) gagal pada pergeseran gelap karena ambang Otsu statis memicu `153/870` *fallback* pada `brightness_0.60` (FPR `100.00%`, FPR rata-rata memburuk menjadi `45.69%`), sedangkan `M3` (CLAHE terkontrol) merusak sinyal tekstur anomali sehingga menurunkan AUROC rata-rata menjadi `0.8700` dan menaikkan FNR rata-rata menjadi `1.57%`.

3. **Pengaruh Komponen Arsitektur dan Hasil Negatif `b = 9` (`RQ3`):**
   - Pada studi *ablation* 9 kondisi terkunci (`EXP004` Blok 2), fitur **`layer3` tunggal** konsisten lebih tahan terhadap pergeseran kontras dan kecerahan dibandingkan `layer2` maupun gabungan `layer2+layer3`. Secara deskriptif, kombinasi **`B4` (`M1 + layer3 + K=5000 + 1-NN`)** mencatat FPR rata-rata terendah (`24.09%`, referensi `1.12%`) dan AUROC rata-rata tertinggi (`0.9558`, referensi `0.9981`), namun tetap tidak mampu mengatasi kolaps di `brightness_1.25` (`97.75%`).
   - Kapasitas *coreset* `K = 1000` memicu lonjakan FNR tajam (`6.52%` di bawah `M0`; `2.89%` di bawah `M1`), sementara `K = 10000` hanya sedikit menaikkan AUROC bersih tanpa memperbaiki FPR pergeseran melebihi `K = 5000`.
   - Penerapan *local density reweighting* **`b = 9`** (dengan kalibrasi ulang $\tau$) **tidak memperbaiki** ketahanan fotometrik (`A5` `47.07%` vs `M0` `46.19%`; `B2` `29.21%` vs `M1` `28.09%`; `0` kontras normal signifikan pasca-Holm), membuktikan secara empiris bahwa kerapuhan fotometrik bukan sekadar masalah rumus skoring jarak.

4. **Stabilitas Sensitivitas & Profil Biaya Komputasi Tahap-2 (`RQ4`):**
   - Peringkat keunggulan `M1` tetap bertahan di seluruh kebijakan ambang `p90`–`p99` (`29.66%`–`22.02%`), di bawah 2.000 *bootstrap* $\tau$ validasi (rata-rata FPR lintas 15 kondisi `M1` `25.34%` vs `M0` `39.36%`; pada `reference_1.00` `3.28%` vs `11.74%`), serta pada skenario eksklusi *repeated-capture* `S0` (`24.42%`), `S3a` (`23.69%`), dan `S3b` (`26.67%`, indikatif dengan 25 normal).
   - Pada profil biaya komputasi tahap-2 PatchCore RoI terisolasi (`EXP004` Blok 3, bukan akurasi YOLO) di RTX 3050 Laptop 6GB, *batching* `N = 10` (`K = 5.000`) mencapai median **`325.84 ms`** (`30.69 RoI/s`, speedup `1.22x`) untuk `M0` dan **`435.00 ms`** (`22.99 RoI/s`, overhead pra-pemrosesan CPU $+33.5\%$) untuk `M1`, dengan puncak VRAM hanya **`716.74 MiB` *allocated* / `932.0 MiB` *reserved*** (`K = 10.000`).

---

## 5.2 Saran dan Arah Penelitian Lanjutan

Berdasarkan temuan dan batas kegagalan yang teridentifikasi, empat arah pengembangan terstruktur direkomendasikan untuk penelitian selanjutnya:

1. **Adaptasi *Memory Bank* dengan Sampel Normal Terbatas (`EXP005` — Rancangan Siap-Evaluasi):**
   - Untuk menjawab kondisi pergeseran pencahayaan ekstrem yang tidak tertangani oleh pra-pemrosesan `M1`, penelitian lanjutan dapat mengevaluasi **adaptasi *memory bank* beku menggunakan sedikit citra normal kondisi pencahayaan target ($n \in \{5, 10, 20\}$ citra) tanpa melatih ulang bobot CNN**.
   - Rancangan protokol pra-registrasi untuk arah ini telah disusun secara terpisah sebagai *draft proposal* di `casting_product_anomaly_detection/docs/proposals/exp005_memory_bank_adaptation_v1/` (`EXP005_PROTOCOL_PROPOSAL_v1.md`), meliputi pembandingan strategi penambahan *anchor* (`AD1`: $K \in \{5.512, 6.024, 7.048\}$) versus kompresi ulang anggaran tetap (`AD2`: $K = 5.000$), aturan anti-kebocoran keras (sampel adaptasi murni dari `train.csv` serta uji sensitivitas *disjoint* `validation.csv` 20/60, nol sampel dari `test.csv`), evaluasi ganda wajib pada kondisi target sekaligus `reference_1.00` untuk mendeteksi *forgetting*, serta *guardrail* eksplisit terhadap **risiko lonjakan FNR (*over-permissive bank*)** di rezim saturasi tinggi.
2. **Pencegahan *Highlight Clipping* pada Sisi Akuisisi dan Evaluasi Pencahayaan Fisik Nyata:**
   - Karena *clipping* menghilangkan sinyal permukaan secara permanen, mitigasi paling fundamental di lingkungan pabrik adalah pengendalian pencahayaan terpolarisasi/difus, kontrol *auto-exposure* dengan ruang kepala (*headroom*) agar intensitas logam tidak jenuh ke `255`, serta pemasangan detektor saturasi piksel (*clipping alert*) sebelum inferensi PatchCore. Pengujian lanjutan perlu mengumpulkan data pencahayaan fisik nyata pada komponen baru (*untouched confirmatory holdout*) guna menguji validitas eksternal di luar simulasi digital.
3. **Pelacakan ID Komponen Fisik dan Anotasi Masker Cacat Tingkat Piksel:**
   - Akuisisi dataset di masa mendatang sebaiknya mencatat identitas seri komponen fisik (*part ID*) dan sesi kamera agar pembagian latih–uji bebas sepenuhnya dari *repeated capture*, serta menyediakan masker segmentasi cacat tingkat piksel yang tervalidasi pakar untuk mengukur akurasi lokalisasi secara kuantitatif.
4. **Integrasi dan Evaluasi Pipeline Multi-Objek (*End-to-End*):**
   - Apabila inspeksi diterapkan pada konveyor berisi banyak komponen sekaligus dalam satu tangkapan kamera, perlu dirancang protokol dan dataset multi-objek beranotasi *bounding box* yang terpisah untuk mengukur perambatan kesalahan (*error propagation*) dari *jitter* detektor tahap-1 (misalnya YOLO) ke skor ambang batas PatchCore tahap-2, serta mengoptimalkan pra-pemrosesan CPU `M1` (misalnya memindahkan standardisasi ke tensor GPU) untuk menekan latensi total.
