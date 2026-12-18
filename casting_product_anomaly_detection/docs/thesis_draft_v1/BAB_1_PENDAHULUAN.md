# BAB I
# PENDAHULUAN

> **Status Dokumen:** Draf Naskah Skripsi v1 (Berbasis Bukti Teraudit `EXP001`–`EXP004`, 18 Desember 2026).  
> **Catatan Pengesahan:** Redaksi judul akhir dan rumusan masalah formal pada naskah ini merupakan **draf kerja (*working draft*) yang menunggu pengesahan resmi dosen pembimbing (Pak Rosa)** sesuai `F:\SkripsiIndo\AGENTS.md` dan `RESEARCH_SCOPE.md`.

---

## 1.1 Latar Belakang

Jaminan mutu (*quality assurance*) pada industri manufaktur logam modern menuntut deteksi dini terhadap cacat permukaan komponen mekanis sebelum produk dirakit atau dikirim ke pelanggan. Salah satu komponen industri yang sensitif terhadap cacat permukaan adalah impeller pompa celup (*submersible pump impeller*) hasil proses pengecoran logam (*metal casting*). Ketidaksempurnaan termodinamika selama pengecoran dan pendinginan dapat memunculkan beragam cacat permukaan maupun geometris, seperti lubang gas (*blowholes* dan *pinholes*), rongga penyusutan (*shrinkage cavities*), sirip kelebihan logam (*burrs/flash*), serta retak atau gompal pada bilah impeller. Inspeksi visual secara manual oleh operator manusia rentan terhadap kelelahan penglihatan, subjektivitas penilai, dan keterbatasan konsistensi pada kecepatan produksi tinggi. Oleh karena itu, sistem inspeksi optik otomatis (*Automated Optical Inspection*, AOI) berbasis *computer vision* dan *deep learning* menjadi alternatif penting untuk meningkatkan objektivitas inspeksi (Roth et al., 2022; Lim et al., 2025).

Secara paradigmatik, inspeksi cacat industri sulit diselesaikan secara optimal dengan klasifikasi biner terawasi (*supervised classification*). Pada lini produksi nyata, sampel komponen cacat jauh lebih langka dibandingkan komponen normal, dan bentuk cacat baru (*unseen defect types*) dapat muncul sewaktu-waktu tanpa pernah tercakup pada data latih. Pendekatan deteksi anomali visual tanpa supervisi berbasis sampel normal murni (*normal-only unsupervised anomaly detection*) menjawab keterbatasan tersebut dengan memodelkan distribusi representasi komponen normal saja, lalu menandai setiap deviasi yang melampaui ambang batas keputusan ($\tau$) sebagai anomali (Roth et al., 2022; Kwak & Lee, 2026). Di antara berbagai pendekatan modern, **PatchCore** (Roth et al., 2022) banyak dijadikan rujukan karena memanfaatkan representasi *patch* lokal multiskala dari jaringan konvolusional pra-latih (*pretrained* `Wide-ResNet-50-2`), menyusun *memory bank* ringkas melalui *minimax greedy coreset subsampling*, serta tidak memerlukan pelatihan ulang bobot jaringan atau pelatihan adversarial yang tidak stabil.

Meskipun metode berbasis representasi fitur seperti PatchCore sering melaporkan nilai *Area Under the Receiver Operating Characteristic Curve* (AUROC) yang sangat tinggi pada kondisi pencitraan statis, tingginya kinerja pemeringkatan (*ranking*) pada kondisi laboratorium tidak otomatis menjamin keandalan keputusan operasional saat citra mengalami variasi fotometrik (Farady et al., 2023; Wang et al., 2024; Heckler-Kram et al., 2025). Pada lingkungan inspeksi komponen logam cor yang bersifat reflektif, perubahan kecerahan (*brightness*), kurva gama (*gamma*), maupun kontras dapat menggeser distribusi aktivasi fitur konvolusional secara sistematis. Bila ambang batas keputusan $\tau$ dibekukan berdasarkan kalibrasi citra normal kondisi referensi (*source-calibrated threshold*), pergeseran skor citra normal akibat variasi pencahayaan berpotensi memicu ledakan laju alarm palsu (*False Positive Rate*, FPR) meskipun urutan pemeringkatan AUROC masih tampak tinggi. Lebih jauh lagi, pada kondisi pencahayaan terlalu terang atau kontras berlebihan, pemotongan intensitas piksel (*highlight clipping*) dapat menghilangkan informasi tekstur permukaan secara permanen sehingga meruntuhkan kemampuan pemisahan antara komponen normal dan cacat.

Selain isu ketahanan fotometrik, evaluasi sistem deteksi anomali pada repositori publik untuk dataset produk cor Kaggle (*Real-Life Industrial Dataset of Casting Product*, Dabhi) kerap mengandung dua kelemahan metodologis: (1) pencampuran koleksi citra teraugmentasi (`casting_data`, $300\times 300$) ke dalam pemisahan latih–uji yang membuka peluang kebocoran data lintas varian augmentasi, serta (2) pemilihan ambang batas keputusan dengan memaksimalkan *F1-score* secara *post-hoc* menggunakan label data uji (YoNG-Zaii, 2023). Praktik tersebut menghasilkan estimasi kinerja yang terlalu optimistis dan tidak mencerminkan kondisi pemasangan sistem di lini produksi yang hanya memiliki sampel normal saat kalibrasi.

Berangkat dari permasalahan tersebut, penelitian ini melakukan karakterisasi empiris secara terstruktur, dapat direproduksi, dan diaudit terhadap satu pipeline ***Simplified PatchCore*** (varian yang disederhanakan dari PatchCore dengan kapasitas bank memori tetap $K=5.000$ dan jarak 1-NN $L_2$ murni) pada koleksi tidak teraugmentasi **`casting_512x512`** (1.300 citra). Penelitian tidak berhenti pada diagnosis kerapuhan baseline (`EXP001`–`EXP003` serta reanalisis mekanistik dan statistik), melainkan melanjutkannya ke tahap evaluasi terkontrol atas tiga metode mitigasi pra-pemrosesan fotometrik berbasis statistik normal murni (`M1` *global z-score alignment*, `M2` *foreground-masked alignment*, dan `M3` CLAHE terkontrol), studi *ablation* komponen arsitektur (`layer2` vs `layer3` vs gabungan, ukuran *coreset* $K$, serta pembobotan densitas $b=9$), dan pemrofilan biaya komputasi tahap-2 PatchCore (*Region of Interest*, RoI) pada perangkat GPU kelas menengah (`EXP004`). Dengan memisahkan secara ketat antara hasil mitigasi parsial pada rentang fotometrik moderat dan batas kegagalan fisik pada rezim saturasi tinggi, penelitian ini diharapkan memberikan landasan ilmiah yang jujur, terukur, dan dapat dipertanggungjawabkan untuk pengembangan sistem inspeksi visual komponen cor.

---

## 1.2 Rumusan Masalah

> **Catatan Status:** Rumusan masalah berikut merupakan rumusan kerja yang diselaraskan dengan bukti eksperimen `EXP001`–`EXP004` dan masih menunggu pengesahan formal dosen pembimbing.

Berdasarkan latar belakang di atas, rumusan masalah dalam penelitian ini adalah sebagai berikut:

1. **RQ1 (Karakterisasi Kerapuhan Baseline & Bias Fotometrik):** Bagaimana kinerja baseline *Simplified PatchCore* terkalibrasi normal murni pada koleksi citra `casting_512x512`, apakah terdapat bias fotometrik observasional antar-kelas dalam dataset, dan bagaimana perturbasi fotometrik digital (*brightness*, *gamma*, dan *contrast*) memengaruhi pemeringkatan (AUROC), keputusan ambang batas tetap (FPR, FNR, *Balanced Accuracy*), serta pergeseran representasi fitur dan skor *patch* maksimumnya?
2. **RQ2 (Efektivitas dan Batas Mitigasi Pra-Pemrosesan Fotometrik):** Sejauh mana metode mitigasi pra-pemrosesan fotometrik yang dikalibrasi murni dari data normal latih/validasi (*global z-score alignment* `M1`, *foreground-masked alignment* `M2`, dan CLAHE terkontrol `M3`) mampu menekan lonjakan FPR tanpa merusak AUROC bersih maupun menaikkan FNR secara berarti, serta pada kondisi fotometrik mana metode tersebut mengalami batas kegagalan?
3. **RQ3 (Sensitivitas Komponen Arsitektur PatchCore):** Bagaimana pengaruh pilihan lapisan fitur (`layer2`, `layer3`, `layer2+layer3`), ukuran *coreset* ($K \in \{1.000, 5.000, 10.000\}$), dan mekanisme skoring jarak (1-NN $L_2$ murni vs *local density reweighting* $b=9$ dengan kalibrasi ulang $\tau$) terhadap ketahanan fotometrik dan *trade-off* FPR–FNR?
4. **RQ4 (Keandalan Statistik & Profil Biaya Komputasi):** Apakah pola temuan utama tetap stabil di bawah analisis sensitivitas kalibrasi $\tau$ (`p90`–`p99` beserta *bootstrap* validasi) dan eksklusi kandidat *repeated-capture* (`S0`, `S3a`, `S3b`), serta bagaimana profil latensi dan penggunaan VRAM tahap-2 PatchCore RoI terisolasi untuk beban $N \in \{1, 2, 5, 10\}$ citra pada GPU RTX 3050 Laptop 6GB?

---

## 1.3 Batasan Masalah dan Deklarasi Lingkup Penelitian

Agar kesimpulan penelitian tetap akurat secara ilmiah dan terhindar dari klaim berlebih (*overclaiming*), penelitian ini menetapkan batasan lingkup yang ketat:

1. **Dataset Aktif dan Kepatuhan Lisensi:** Penelitian hanya menggunakan koleksi tidak teraugmentasi **`casting_512x512`** (1.300 citra: 519 normal, 781 defek) dari *Real-Life Industrial Dataset of Casting Product* (Dabhi, Kaggle) dengan pemisahan resmi tetap (`train` 350 normal, `validation` 80 normal, `test` 870 = 89 normal + 781 defek). Koleksi teraugmentasi `casting_data` ($300\times 300$) tidak digunakan untuk pelatihan maupun evaluasi guna mencegah kebocoran data. Eksperimen historis pada MVTec AD 2 dan data akustik MIMII-DUE berada di luar lingkup aktif dan tidak dicampurkan ke dalam bukti penelitian ini (publikasi ilmiah MVTec AD 2 hanya dirujuk sebagai literatur eksternal). Sesuai konfirmasi lisensi Kaggle **CC BY-NC-ND 4.0**, citra mentah dan citra turunan tidak didistribusikan ulang ke publik.
2. **Klasifikasi Metode (*Simplified PatchCore*):** Metode yang diimplementasikan adalah ***Simplified/Modified PatchCore*** (`wide_resnet50_2` pra-latih ImageNet-1K yang dibekukan, input $256\times 256$ tanpa *center crop*, `layer2+layer3` 1.536 dimensi, `target_capacity` $K=5.000$ atau rasio efektif $1{,}395\%$ dari 358.400 *patch*, serta skor 1-NN $L_2$ murni pada baseline). Penelitian ini **bukan** reproduksi numerik identik dari implementasi resmi `amazon-science/patchcore-inspection`, meskipun pembobotan densitas $b=9$ turut diuji pada studi *ablation* `EXP004`.
3. **Perturbasi Fotometrik Digital vs Pencahayaan Fisik Nyata:** Seluruh variasi pencahayaan pada `EXP003` dan `EXP004` merupakan **perturbasi fotometrik digital terkontrol** (15 kondisi *brightness*, *gamma*, dan *contrast*). Penelitian tidak melakukan akuisisi ulang menggunakan kamera atau sumber lampu pabrik fisik nyata, sehingga hasil tidak boleh diekstrapolasi langsung sebagai jaminan ketahanan produksi lapangan.
4. **Status Evaluasi Diagnostik-Eksploratori (*Previously Exposed Test Set*):** Karena 870 citra pada `test.csv` telah digunakan sejak `EXP001`–`EXP003` untuk mendiagnosis kerapuhan fotometrik, seluruh hasil pada `EXP003`, reanalisis lanjutan, dan `EXP004` (termasuk pemilihan kandidat `Mbest = M1` dan penunjukan deskriptif `B4`) secara eksplisit berlabel **"Evaluasi Diagnostik-Eksploratori pada *Previously Exposed Test Set*"**, bukan validasi konfirmatori pada himpunan uji baru yang belum tersentuh (*untouched confirmatory holdout*).
5. **Cakupan Blok 2, Sensitivitas `S3b`, dan Ketiadaan Masker Lokalisasi:**
   - Studi *ablation* `EXP004` Blok 2 dilaksanakan pada **9 dari 15 kondisi fotometrik** yang dikunci sebelum eksekusi berdasarkan aturan gerbang waktu *smoke test* ($>240$ detik/varian).
   - Skenario eksklusi *broad* `S3b` pada uji sensitivitas *repeated-capture* hanya menyisakan **25 citra normal** (dari 89), sehingga estimasinya berinterval kepercayaan lebar dan bersifat indikatif.
   - Dataset `casting_512x512` tidak memiliki anotasi masker cacat tingkat piksel (*spatial ground truth*) maupun identitas seri komponen fisik (*physical part ID*); oleh karena itu, peta panas (*heatmap*) hanya disajikan secara deskriptif-kualitatif dan bukan bukti akurasi lokalisasi piksel.
6. **Batas Pemaknaan Benchmark Komputasi (Blok 3):** Pengukuran latensi dan VRAM pada `EXP004` Blok 3 adalah **profil biaya komputasi tahap-2 PatchCore RoI terisolasi** pada $N \in \{1, 2, 5, 10\}$ citra uji nyata. Sistem tidak memasang detektor objek (seperti YOLO) dan **tidak** mengklaim akurasi deteksi multi-objek.
7. **Status Usulan Lanjutan (`EXP005`):** Rancangan adaptasi *memory bank* dengan sampel normal terbatas ($n \in \{5, 10, 20\}$ citra) disiapkan terpisah sebagai *draft proposal* untuk dikonsultasikan kepada dosen pembimbing dan ditempatkan pada Bab V sebagai saran penelitian lanjutan, bukan bagian dari bukti empiris Bab IV.

---

## 1.4 Tujuan Penelitian

Sejalan dengan rumusan masalah di atas, tujuan penelitian ini adalah:

1. Membangun, memverifikasi reproduktibilitas, dan mengaudit baseline *Simplified PatchCore* berbasis sampel normal murni pada koleksi `casting_512x512`, serta mengkarakterisasi bias fotometrik dan respons kegagalan baseline di bawah 15 kondisi perturbasi fotometrik digital (`EXP001`–`EXP003`, Phase 1/2, dan Reanalisis Final).
2. Mengevaluasi secara terukur efektivitas dan batas kegagalan tiga metode mitigasi pra-pemrosesan fotometrik berbasis statistik normal murni (`M1`, `M2`, `M3`) terhadap FPR, FNR, AUROC, dan *Balanced Accuracy* lintas 15 kondisi iluminasi (`EXP004` Blok 1).
3. Menganalisis pengaruh komponen arsitektur PatchCore (pilihan lapisan `layer2`/`layer3`, kapasitas *coreset* $K$, dan skoring *density reweighting* $b=9$) terhadap ketahanan fotometrik dan *trade-off* FPR–FNR pada 9 kondisi terkunci (`EXP004` Blok 2).
4. Memverifikasi kestabilan hasil di bawah uji statistik berpasangan (bootstrap 2.000, McNemar eksak, Wilcoxon, Holm-Bonferroni), sensitivitas kalibrasi $\tau$, dan sensitivitas kandidat *repeated-capture*, serta memetakan profil latensi dan puncak VRAM tahap-2 PatchCore RoI pada GPU RTX 3050 Laptop 6GB (`EXP004` Blok 3).

---

## 1.5 Manfaat dan Kontribusi Penelitian

Kontribusi utama penelitian ini bersifat **empiris-diagnostik yang terukur dan dapat direproduksi**, bukan klaim penemuan algoritma baru maupun jaminan kelayakan lini produksi:

1. **Kontribusi Empiris-Metodologis:** Menyediakan karakterisasi berpasangan yang diaudit atas respons representasi, pemeringkatan, dan keandalan keputusan *fixed-threshold* pada satu pipeline *Simplified PatchCore* untuk produk cor di bawah variasi fotometrik digital, lengkap dengan audit imutabilitas, sensitivitas kalibrasi $\tau$, dan sensitivitas kandidat *repeated-capture*.
2. **Kontribusi Diagnostik & Komparatif Mitigasi:** Menunjukkan secara terukur bahwa penyelarasan fotometrik sederhana (`M1`) bersama fitur semantik lebih dalam (`layer3`) memberikan perbaikan parsial yang bermakna pada rentang fotometrik moderat, sekaligus mendokumentasikan secara jujur batas kegagalan fisiknya pada rezim saturasi *clipping*, hasil negatif pembobotan densitas `b=9`, serta kelemahan desain `M2` dan `M3`.
3. **Kontribusi Praktis untuk Perencanaan Komputasi:** Menyediakan profil latensi (*sequential* vs *batched*) dan jejak VRAM tahap-2 PatchCore RoI yang terukur pada perangkat keras kelas menengah (RTX 3050 Laptop 6GB) beserta rancangan protokol penelitian lanjutan (`EXP005`) yang siap dievaluasi.

---

## 1.6 Sistematika Penulisan

Naskah skripsi ini disusun dalam lima bab yang saling berkesinambungan:

- **Bab I Pendahuluan:** Menguraikan latar belakang permasalahan inspeksi visual produk cor dan kerapuhan fotometrik deteksi anomali, rumusan masalah, batasan lingkup, tujuan, kontribusi, dan sistematika penulisan.
- **Bab II Tinjauan Pustaka dan Landasan Teori:** Membahas penelitian terdahulu yang terverifikasi, karakteristik cacat cor impeller, paradigma *normal-only anomaly detection*, formulasi matematis *Simplified PatchCore*, mekanisme pergeseran fotometrik dan metode mitigasi pra-pemrosesan, serta landasan evaluasi statistik berpasangan.
- **Bab III Metodologi Penelitian:** Menjelaskan alur eksperimen berversi (`EXP001`–`EXP004`), kurasi dataset `casting_512x512` dan kebijakan anti-kebocoran data, spesifikasi implementasi dan protokol audit imutabilitas, desain blok mitigasi/ablation/latensi `EXP004`, rencana statistik, serta konfigurasi lingkungan komputasi.
- **Bab IV Hasil dan Pembahasan:** Menyajikan dan menganalisis secara kritis seluruh temuan empiris teraudit mulai dari baseline (`EXP001`–`AUDIT002`), bias fotometrik (`EXP002`), uji stres iluminasi dan mekanisme *feature/patch drift* (`EXP003`–Phase 2), mitigasi pra-pemrosesan, *ablation* arsitektur, profil latensi/VRAM, uji sensitivitas `EXP004`, hingga sintesis keterbatasan penelitian.
- **Bab V Kesimpulan dan Saran:** Merangkum jawaban terukur atas seluruh rumusan masalah secara proporsional serta merumuskan saran teknis dan arah penelitian lanjutan, termasuk rancangan *Limited-Normal-Sample Memory Bank Adaptation* (`EXP005`).
