# BAB II
# TINJAUAN PUSTAKA DAN LANDASAN TEORI

> **Status Dokumen:** Draf Naskah Skripsi v2.0 (20 Desember 2026; Berbasis 16 Referensi Primer Terverifikasi di `casting_product_anomaly_detection/references/`, `independent_review/literature/`, dan referensi metodologis primer terverifikasi untuk `EXP006`). Seluruh sitasi pada bab ini terikat langsung pada `DAFTAR_PUSTAKA.md`.

---

## 2.1 Tinjauan Penelitian Terdahulu

Penelitian mengenai deteksi anomali visual industri telah berkembang pesat dari pendekatan rekonstruksi citra hingga pemodelan representasi fitur pra-latih berbasis *patch*, penekanan konteks posisi spasial, serta analisis ketat kalibrasi dan kelayakan keputusan. Tabel 2.1 merangkum penelitian primer yang menjadi rujukan langsung dalam penentuan posisi ilmiah skripsi ini.

**Tabel 2.1 Ringkasan dan Posisi Penelitian Terdahulu**

| Penulis (Tahun) | Domain & Dataset | Metode Utama | Fokus Ketahanan / Kalibrasi / Spasial | Relevansi & Batas Perbandingan |
| :--- | :--- | :--- | :--- | :--- |
| **Roth et al. (2022)** | Inspeksi permukaan industri (MVTec AD, MTD, mSTC) | **PatchCore** (`Wide-ResNet-50-2`, `layer2+layer3`, *minimax greedy coreset*, skor 1-NN + *density reweighting* $b=9$) | Fokus utama AUROC dan *segmentation* PRO; tidak mengevaluasi *sweep* fotometrik produk cor dengan $\tau$ tetap maupun adaptasi *memory bank* pasca-geser | Fondasi arsitektur penelitian ini; implementasi lokal adalah varian *Simplified PatchCore*, bukan reproduksi numerik resmi. |
| **Defard et al. (2021)**; **Cohen & Hoshen (2020)** | Inspeksi anomali industri (MVTec AD) | PaDiM (pemodelan Gaussian per-*patch*) dan SPADE (*deep pyramid correspondences* $k$-NN) | Pemanfaatan fitur CNN pra-latih tanpa *fine-tuning* | Konteks evolusi metode berbasis fitur pra-latih sebelum PatchCore mengintroduksi *coreset* lokal. |
| **Deng & Li (2022)** | Inspeksi anomali industri | *Reverse Distillation* (distilasi *teacher–student* satu kelas) | Representasi multiskala berbasis divergensi kosinus | Paradigma pembanding berbasis distilasi yang turut diuji ketahanannya terhadap kerusakan citra (*image corruption*) di studi Wang et al. (2024). |
| **Bae et al. (2023)** | Inspeksi anomali industri (MVTec AD, BTAD, ICCV 2023) | **PNI** (*Position and Neighborhood Information*) berbasis *memory bank* | Menyoroti kelemahan pencarian 1-NN global tanpa kendala posisi dan memodelkan distribusi posisi/ketetanggaan *patch* | Landasan konseptual investigasi pencocokan lintas-zona (*cross-zone matching*) dan struktur zona radial invarian-rotasi pada `EXP006` Blok 3. |
| **Farady et al. (2023)** | Produk manufaktur & komponen cor non-ideal (*Sensors*, MDPI) | **HIT-MiLF** (*Hierarchical Image Transformation* + fitur multiskala + GMM) | Evaluasi perturbasi *brightness*, *contrast*, bayangan, dan *noise* | Menunjukkan bahwa evaluasi ketahanan fotometrik pada komponen cor sudah diteliti, sehingga penelitian ini tidak mengklaim sebagai studi ketahanan pertama, melainkan berfokus pada karakterisasi *fixed-threshold*, mitigasi, adaptasi *memory bank*, dan validasi mekanistik PatchCore pada `casting_512x512`. |
| **Wang et al. (2024)** | Benchmark ketahanan anomali (**MVTec-C**, *JUSTC*) | Evaluasi 5 paradigma deteksi anomali + modul *Feature Alignment* (FAM) pada PatchCore | 8 tipe kerusakan citra (*image corruption*, 5 tingkat keparahan); analisis modul multiskala, ketetanggaan, dan rasio *coreset* PatchCore | Mengonfirmasi bahwa *feature drift* akibat degradasi citra (*image corruption*) merupakan isu krusial pada PatchCore dan bahwa kajian komponen serta penyelarasan PatchCore terhadap ketahanan telah menjadi agenda riset aktif. |
| **Lim et al. (2025)** | Impeller cor (*Casting-impeller-dataset* turunan Kaggle, *JKIIE*) | *Unsupervised deep learning* berbasis *autoencoder* dengan konvolusi transposisi | Laporan AUROC citra 99,4% dan piksel 90,0% memakai masker anotasi kustom | Anotasi masker terkait langsung dengan dataset Kaggle sehingga bukan himpunan konfirmasi independen; tidak digabungkan ke protokol aktif agar menjaga kemurnian split `casting_512x512`. |
| **Heckler-Kram et al. (2025)** | Benchmark industri lanjut (**MVTec AD 2**, `arXiv:2503.21622`) | Evaluasi berbagai metode deteksi anomali mutakhir pada skenario menantang | Menyediakan perubahan kondisi pencahayaan fisik saat akuisisi nyata | Dirujuk murni sebagai **literatur eksternal** untuk membedakan ruang lingkup perturbasi fotometrik digital pada penelitian ini dari pergeseran pencahayaan fisik nyata; artefak eksperimen MVTec lokal berstatus historis dan tidak digunakan. |
| **Kwak & Lee (2026)** | Permukaan produk cor (*IJPEM-GT*, Springer) | *Dual-Encoder Generative Anomaly Detection* (WGAN-GP) berbasis sampel normal | Konsistensi multiruang (citra, laten, rekonstruksi) | Pembanding paradigma generatif; metode *memory bank* seperti PatchCore menghindari ketidakstabilan pelatihan adversarial (*mode collapse*) serta memungkinkan adaptasi cepat tanpa melatih ulang jaringan. |
| **YoNG-Zaii (2023)** | Impeller pompa celup (Kaggle Casting Dataset, GitHub) | Isolation Forest, LOF, OC-SVM, *Convolutional Autoencoder* | Banyak skrip publik mencampur data teraugmentasi dan memilih ambang lewat F1 maksimum data uji | Mengungkap celah metodologis (*test-label leakage*) yang secara tegas dicegah dalam protokol penelitian ini melalui kalibrasi $\tau$ murni pada validasi normal. |

Sintesis pustaka di atas menegaskan dua hal penting. Pertama, kepekaan model deteksi anomali terhadap pergeseran pencahayaan serta peran *feature drift* dan posisi *patch* merupakan fenomena yang telah diakui secara luas (Farady et al., 2023; Bae et al., 2023; Wang et al., 2024; Heckler-Kram et al., 2025), sehingga penelitian ini secara jujur **tidak** mengklaim penemuan fenomena atau hukum universal baru. Kedua, penelitian ini diposisikan secara ketat sebagai **studi diagnostik-mekanistik *intra-pipeline*** pada satu keluarga varian *Simplified PatchCore* untuk produk cor `casting_512x512` — menghubungkan diagnosis kerapuhan ambang tetap (`EXP001`–`EXP003`), evaluasi mitigasi pra-pemrosesan fotometrik dan *ablation* komponen (`EXP004`), uji terkontrol adaptasi *memory bank* beku beserta *calibration-domain mismatch* (`EXP005`), hingga validasi mekanistik kapasitas-setara, kalibrasi non-*oracle* *split conformal*, uji permutasi zona radial, simetri `B4+AD1` vs `AD3`, dan pembuktian batas kelayakan kebijakan ambang tunggal Neyman–Pearson (`EXP006`) — bukan uji tanding lintas arsitektur SOTA sehingga tidak mengklaim keunggulan empiris terhadap PaDiM, *Reverse Distillation*, PNI, HIT-MiLF, maupun FAM.

---

## 2.2 Inspeksi Visual Otomatis dan Karakteristik Cacat Produk Cor

Dalam sistem manufaktur modern, inspeksi optik otomatis (*Automated Optical Inspection*, AOI) berperan mendeteksi deviasi fisik pada permukaan produk secara cepat dan konsisten. Objek penelitian ini adalah **impeller pompa celup** (*submersible pump impeller*) hasil proses pengecoran logam (*die casting* atau *sand casting*) yang diambil citranya secara tegak lurus dari tampak atas (*front view*) di bawah pencahayaan LED putih terhadap latar gelap (Dabhi).

Secara metalurgi, cacat permukaan yang umum muncul pada impeller cor meliputi:
1. ***Blowholes* dan *Gas Porosity*:** Rongga atau lubang halus (*pinholes*) akibat gas yang terperangkap saat pembekuan logam cair.
2. ***Shrinkage Cavities*:** Cekungan permukaan atau retakan mikro (*micro-cracks*) akibat penyusutan volume logam yang tidak seragam.
3. ***Burrs* dan *Flash*:** Kelebihan logam tipis di sepanjang garis sambungan cetakan (*parting line*).
4. **Deformasi atau Gompal Bilah (*Vane Deformity/Chipping*):** Perubahan kontur geometris pada bilah impeller yang berpotensi mengganggu keseimbangan hidrodinamika pompa.

Tantangan visual utama komponen cor adalah sifat permukaannya yang memiliki kekasaran tekstur logam inheren sekaligus reflektansi tinggi, serta orientasi sudut rotasi impeller yang bervariasi antarsampel. Cacat seperti *pinhole* sering berukuran kecil dan terlokalisasi, sementara perubahan intensitas cahaya langsung memengaruhi pantulan spekular di permukaan logam dan dapat menyamarkan atau justru meniru sinyal tekstur anomali.

---

## 2.3 Deteksi Anomali Berbasis Sampel Normal Murni (*Normal-Only Learning*)

Pada klasifikasi biner terawasi, model dilatih memakai sampel normal ($y=0$) dan sampel cacat ($y=1$) secara bersamaan. Pendekatan ini menghadapi dua hambatan fundamental di lantai produksi: ketimpangan kelas ekstrem (*extreme class imbalance*) karena produk cacat jarang terjadi, serta asumsi dunia tertutup (*closed-world assumption*) yang membuat model rentan gagal saat menjumpai bentuk cacat baru yang belum pernah ada di data latih.

Deteksi anomali satu kelas (*one-class / normal-only anomaly detection*) memformulasi pelatihan hanya dari himpunan sampel normal murni:
$$\mathcal{D}_{\text{train}} = \{ x_i \in \mathcal{X} \mid y_i = 0 \}_{i=1}^{N_{\text{train}}}$$

Seluruh representasi normalitas dibangun tanpa menyertakan satu pun citra cacat. Selanjutnya, kalibrasi ambang batas keputusan operasional $\tau$ dilakukan secara ketat hanya pada himpunan validasi normal $\mathcal{D}_{\text{val}}$ (baik memakai persentil ke-95 distribusi skor validasi normal maupun kuantil *split conformal* sampel terbatas), tanpa pernah melihat label maupun distribusi skor data uji $\mathcal{D}_{\text{test}}$. Protokol ini meniadakan kebocoran label uji (*post-hoc test peeking*) yang sering ditemukan pada eksperimen tidak terkontrol (YoNG-Zaii, 2023).

---

## 2.4 Arsitektur PatchCore dan Klasifikasi Resmi *Simplified PatchCore*

### 2.4.1 Ekstraktor Fitur `Wide-ResNet-50-2` dan Agregasi *Patch* Multiskala

PatchCore (Roth et al., 2022) memanfaatkan jaringan konvolusional pra-latih **Wide-ResNet-50-2** (Zagoruyko & Komodakis, 2016) dengan bobot ImageNet-1K yang dibekukan sepenuhnya (*frozen*, tanpa *fine-tuning*). Wide-ResNet menggandakan lebar kanal pada blok residual (faktor lebar $k=2$) sehingga menyediakan deskriptor tekstur dan bentuk yang kaya tanpa memperdalam jaringan secara berlebihan.

Alih-alih memakai lapisan paling akhir yang terlalu bias terhadap semantik kelas ImageNet dan beresolusi spasial rendah, PatchCore mengekstraksi peta aktivasi dari lapisan menengah **`layer2`** (512 kanal) dan **`layer3`** (1.024 kanal). Untuk menyelaraskan resolusi spasial, keluaran `layer3` diinterpolasi secara bilinear agar seukuran dengan `layer2`, lalu digabungkan (*concatenation*) sepanjang dimensi kanal menjadi 1.536 dimensi:
$$\Phi(x) = \left[ \phi_2(x) \mathbin{\Vert} \text{BilinearResize}\big(\phi_3(x), (H_2, W_2)\big) \right] \in \mathbb{R}^{H_2 \times W_2 \times 1536}$$

Untuk meningkatkan toleransi terhadap pergeseran spasial kecil dan menangkap konteks ketetanggaan lokal, diterapkan *average pooling* $3 \times 3$ (*stride* 1, *padding* 1):
$$m(h, w) = \text{AvgPool}_{3\times 3}(\Phi(x))_{(h, w)} \in \mathbb{R}^{1536}$$

Pada resolusi citra masukan $256 \times 256$, ukuran grid fitur `layer2` adalah $32 \times 32$, sehingga setiap citra menghasilkan $1.024$ vektor *patch* lokal.

### 2.4.2 Pembentukan *Memory Bank* dan *Minimax Greedy Coreset Subsampling*

Seluruh *patch* dari $N_{\text{train}}$ citra normal latih dihimpun menjadi *memory bank* mentah $\mathcal{M}_{\text{full}}$ (untuk 350 citra latih: $350 \times 1.024 = 358.400$ vektor 1.536 dimensi). Untuk menekan biaya memori dan pencarian *nearest neighbor* sambil mempertahankan cakupan geometris ruang fitur normal (*convex hull*), PatchCore menerapkan *minimax greedy coreset subsampling* (Roth et al., 2022):
$$\mathcal{M}_{\text{core}} = \arg\min_{\mathcal{S} \subset \mathcal{M}_{\text{full}},\; |\mathcal{S}| = K} \; \max_{m \in \mathcal{M}_{\text{full}}} \min_{s \in \mathcal{S}} \| m - s \|_2$$

Untuk mempercepat perhitungan jarak selama seleksi *greedy* iteratif, fitur 1.536 dimensi diproyeksikan terlebih dahulu ke ruang berdimensi lebih rendah ($d^* = 128$) melalui proyeksi acak linier berbasis teorema Johnson–Lindenstrauss (Roth et al., 2022), sementara vektor yang disimpan di $\mathcal{M}_{\text{core}}$ tetap berupa vektor asli 1.536 dimensi (atau 1.024 dimensi pada varian `layer3` tunggal `B4`).

### 2.4.3 Skoring Anomali: 1-NN $L_2$ Murni versus *Local Density Reweighting* ($b=9$)

Untuk setiap *patch* uji $p \in \mathcal{P}(x^*)$, jarak Euclidean terdekat ke *memory bank* dihitung sebagai:
$$s^*(p) = \min_{m \in \mathcal{M}_{\text{core}}} \| p - m \|_2$$

Pada formulasi resmi Roth et al. (2022, Persamaan 7), skor *patch* diberi pembobotan densitas lokal menggunakan $b$ tetangga terdekat ($d_1 \le d_2 \le \dots \le d_b$, default $b=9$) di dalam *memory bank*:
$$s_{b}(p) = \left( 1 - \frac{\exp(d_1)}{\sum_{j=1}^{b} \exp(d_j)} \right) d_1 = \left( 1 - \frac{1}{\sum_{j=1}^{b} \exp(d_j - d_1)} \right) d_1$$

Skor anomali tingkat citra ditentukan oleh nilai maksimum di seluruh lokasi grid *patch*:
$$S(x^*) = \max_{p \in \mathcal{P}(x^*)} s(p)$$

Sedangkan keputusan biner operasional menggunakan ambang batas $\tau$ hasil kalibrasi normal murni (persentil ke-95 pada `EXP001`–`EXP005`, atau kuantil *split conformal* pada `EXP006`):
$$\hat{y}(x^*) = \begin{cases} 1 \text{ (Defektif)}, & \text{jika } S(x^*) \ge \tau \\ 0 \text{ (Normal)}, & \text{jika } S(x^*) < \tau \end{cases}$$

Untuk visualisasi deskriptif, matriks skor *patch* $32 \times 32$ diinterpolasi secara bilinear ke ukuran citra masukan lalu dihaluskan dengan filter Gaussian ($\sigma = 4{,}0$).

### 2.4.4 Perbedaan Resmi *Simplified PatchCore* terhadap PatchCore Resmi

Demi kejujuran ilmiah sesuai `RESEARCH_DECISION_LOG_02.md`, penelitian ini mengklasifikasikan pipeline aktif sebagai ***Simplified/Modified PatchCore*** karena tiga perbedaan eksplisit terhadap implementasi resmi Roth et al. (2022):
1. **Ukuran input tanpa *center crop*:** Citra $512 \times 512$ langsung diubah ukurannya (*PIL Bilinear*) menjadi $256 \times 256$ (implementasi resmi umumnya memakai `resize 256` diikuti `center crop 224` agar menyisakan area tengah, sedangkan pada impeller cor seluruh tepi luar bilah tetap harus terinspeksi).
2. **Kapasitas *coreset* dasar tetap ($K=5.000$):** Parameter `target_capacity = 5000` menghasilkan rasio subsampling efektif sebesar **$1{,}395\%$** ($5.000 / 358.400$), bukan $10\%$ ($35.840$ vektor).
3. **Skoring 1-NN $L_2$ murni pada baseline:** Baseline `EXP001`–`EXP003` dan adaptasi `EXP005`–`EXP006` menggunakan $s^*(p)$ tanpa pembobotan densitas $b=9$; efek pembobotan $b=9$ diuji secara terkontrol pada *ablation* `EXP004` Blok 2.

---

## 2.5 Pergeseran Fotometrik, Mitigasi, Adaptasi *Memory Bank*, dan Landasan Mekanistik `EXP006`

### 2.5.1 Model Pergeseran Fotometrik dan Mekanisme *Highlight Clipping*

Variasi pencahayaan pada citra digital dapat dimodelkan melalui tiga keluarga transformasi intensitas pada domain piksel ternormalisasi $x \in [0, 1]$:
1. **Pergeseran Kecerahan Multiplikatif (*Brightness*):** $x' = \text{clip}(\alpha \cdot x, 0, 1)$, yang memodelkan perubahan penguatan paparan cahaya global.
2. **Transformasi Gama (*Gamma Correction*):** $x' = \text{clip}(x^{\gamma}, 0, 1)$, yang memodelkan perubahan respons non-linier kontras nada tengah tanpa memotong batas intensitas $[0, 1]$.
3. **Pergeseran Kontras (*Contrast*):** $x' = \text{clip}(\mu_x + \beta (x - \mu_x), 0, 1)$, yang meregangkan atau menyempitkan simpangan intensitas terhadap rerata citra $\mu_x$.

Secara matematis, perubahan fotometrik memengaruhi PatchCore melalui dua mekanisme berbeda. Pertama, pada transformasi tanpa pemotongan batas (seperti peredupan $\alpha < 1$), perubahan skala intensitas tetap menggeser magnitudo aktivasi CNN sehingga memperbesar jarak $L_2$ *patch* normal ke *memory bank* beku; bahkan jika urutan skor antara citra normal dan defek tetap terpisah (AUROC tinggi), skor citra normal dapat melampaui $\tau$ tetap dan memicu inflasi FPR. Kedua, ketika $\alpha > 1$ atau $\beta > 1$ mendorong nilai piksel melampaui batas atas `1.0`, terjadi pemotongan saturasi (***highlight clipping***) yang bersifat *many-to-one* (tidak dapat dibalik). Informasi gradien dan tekstur permukaan pada area yang jenuh hilang secara permanen sebelum mencapai ekstraktor fitur CNN.

### 2.5.2 Mitigasi Pra-Pemrosesan Fotometrik Berbasis Statistik Normal Murni (`EXP004`)

Untuk menguji sejauh mana pra-pemrosesan tingkat citra (*zero-shot* terhadap kondisi target) dapat menstabilkan representasi tanpa melatih ulang jaringan maupun melihat data uji, penelitian ini mengevaluasi tiga strategi mitigasi yang dikalibrasi murni dari statistik normal latih (`EXP004`):
1. **Penyelarasan *Global Z-Score* (`M1`):** Menstandarkan rerata dan simpangan baku setiap citra masukan agar selaras dengan rerata ($\mu_{\text{train}}$) dan simpangan baku ($\sigma_{\text{train}}$) citra normal latih:
   $$y = \text{clip}\left( \frac{x - \mu_x}{\sigma_x + \epsilon} \cdot \sigma_{\text{train}} + \mu_{\text{train}},\; 0,\; 1 \right)$$
   Secara aljabar, `M1` membatalkan seluruh transformasi afin positif $(a x + b)$ sebelum *clipping* terjadi; konsekuensinya, pada pergeseran gelap non-*clipping* seperti `brightness_0.60`, citra hasil `M1` hampir identik dengan kondisi bersih (pemulihan bersifat aljabar pada pra-pemrosesan, bukan ketahanan intrinsik bobot CNN).
2. **Penyelarasan Berbasis Masker *Foreground* (`M2`):** Menghitung statistik $(\mu_{\text{fg}}, \sigma_{\text{fg}})$ hanya pada area permukaan objek (piksel dengan luminansi $\ge \theta_{\text{Otsu}}$ dari citra latih normal), lalu menerapkan transformasi afin tersebut terhadap target $(\mu_{\text{fg,train}}, \sigma_{\text{fg,train}})$ dengan mekanisme *guard fallback* apabila area *foreground* mengalami degenerasi.
3. ***Contrast Limited Adaptive Histogram Equalization* Terkontrol (`M3`, CLAHE):** Pemerataan histogram lokal adaptif per ubin (*tile grid*) dengan pembatasan amplifikasi kontras (*clip limit*) pada kanal luminansi untuk menormalkan distribusi pencahayaan lokal, namun memiliki risiko mengubah kontras mikro tekstur permukaan logam yang justru dibaca PatchCore sebagai ciri anomali.

### 2.5.3 Adaptasi *Memory Bank* dengan Sampel Normal Terbatas Tanpa Pelatihan Ulang (`EXP005`)

Karena struktur PatchCore bersifat non-parametrik berbasis *memory bank* $\mathcal{M}_{\text{core}}$ dengan ekstraktor fitur CNN yang dibekukan, penyelarasan terhadap rezim pencahayaan baru yang tak terpulihkan oleh pra-pemrosesan citra (`M1`)—seperti saturasi *highlight* atau amplifikasi kontras ekstrem—dapat ditempuh pada **ruang fitur** dengan memperluas atau memperbarui *memory bank* memakai sejumlah kecil citra normal kondisi target $\mathcal{D}_{\text{adapt}}^{(c^*)}$ ($n \in \{5, 10, 20\}$ citra normal) tanpa memperbarui bobot jaringan (`requires_grad = False`).

Dari $n$ citra normal tergeser yang diekstraksi menjadi $\mathcal{P}_{\text{adapt}}$ ($n \times 1.024$ vektor *patch*), diseleksi himpunan *anchor* tambahan $\mathcal{M}_{\text{add}}$ melalui *minimax greedy coreset* (rasio $10\%$, sehingga $K_{\text{add}} \in \{512, 1.024, 2.048\}$), lalu ditinjau tiga formulasi pembaruan:
1. **Ekspansi Aditif (`AD1_append_coreset`):** $\mathcal{M}_{\text{AD1}} = \mathcal{M}_{\text{base}} \cup \mathcal{M}_{\text{add}}$ ($K_{\text{total}} = 5.000 + K_{\text{add}} \in \{5.512, 6.024, 7.048\}$).
2. **Kompresi Ulang Anggaran Tetap (`AD2_fixed_budget_K5000`):** $\mathcal{M}_{\text{AD2}} = \text{Coreset}_{K=5.000}(\mathcal{M}_{\text{base}} \cup \mathcal{M}_{\text{add}})$.
3. **Kombinasi Pra-Pemrosesan dan Ekspansi (`AD3_M1_plus_append`):** Menerapkan prapemrosesan `M1` secara konsisten pada citra adaptasi dan uji lalu menambahkan $\mathcal{M}_{\text{add}}$ ke *memory bank* `M1` (diuji pada `layer2+layer3` 1.536-d di `EXP005` dan `EXP006`, serta dibandingkan secara simetris terhadap `B4 + AD1` 1.024-d di `EXP006`).

Adaptasi *memory bank* non-parametrik memiliki dua risiko fundamental: (1) **risiko *over-permissive bank*** (lonjakan FNR apabila *anchor* tersaturasi ikut menarik jarak *patch* cacat), dan (2) ***calibration-domain mismatch*** apabila ambang `T2_tau_recal` tetap dikalibrasi pada citra validasi domain bersih padahal evaluasi dilakukan pada domain pencahayaan target.

### 2.5.4 Landasan Teoretis Validasi Mekanistik dan Batas Kelayakan Ambang (`EXP006`)

Untuk mengangkat kajian dari evaluasi empiris deskriptif menjadi pembuktian mekanistik dan teoretis-operasional yang tahan kritik metodologis, `EXP006` berpijak pada empat fondasi formal:

1. **Sifat *Monotone Shrinkage* & Kontrol Kapasitas Bank $K$-Setara:** Untuk sembarang ruang metrik jarak 1-NN, operasi penambahan *anchor* $\mathcal{M}_a = \mathcal{M}_{\text{base}} \cup \mathcal{M}_{\text{add}}^{(a)}$ selalu memenuhi:
   $$d(p, \mathcal{M}_a) = \min\big(d(p, \mathcal{M}_{\text{base}}),\; d(p, \mathcal{M}_{\text{add}}^{(a)})\big) \le d(p, \mathcal{M}_{\text{base}})$$
   sehingga penurunan skor citra $R_i^a = \max_p d_0(p) - \max_p d_a(p) \ge 0$ merupakan konsekuensi matematis bawaan dari bertambahnya kapasitas bank (*monotone shrinkage*). Oleh karena itu, klaim penyerapan pergeseran domain spesifik tidak cukup dibuktikan oleh $R_i^{\text{target}} > 0$ saja, melainkan wajib membandingkan lengan **`target`** terhadap kontrol berkapasitas identik ($K_{\text{total}} = 7.048$ dari 20 citra sumber identik) berupa **`clean`** (`reference_1.00`), **`opposite`** (pergeseran berlawanan), dan **`cross_clip`** (distorsi saturasi/kontras berlawanan pada cabang `M1`/`B4`), lalu mengukur keunggulan bersih penurunan skor normal $A_j = \overline{D}_{\text{norm}}^j$ dan pelebaran celah pemisahan normal–defek $G_j = \overline{D}_{\text{norm}}^j - \overline{D}_{\text{def}}^j$ dengan $D_i^j = R_i^{\text{target}} - R_i^j$ terhadap margin praregistrasi $(\delta_A, \delta_G)$.
2. **Pencocokan Lintas-Zona (*Cross-Zone Matching*) & Uji Permutasi Label Zona Bervektor Tetap:** Karena pencarian 1-NN PatchCore bersifat global tanpa kendala koordinat spasial, *patch* dari suatu wilayah anatomis komponen (misalnya pusat atau tepi bilah) dapat mencocokkan diri ke *anchor* dari zona lain yang tidak setara secara fungsional (Bae et al., 2023). Pada impeller yang mengalami variasi rotasi, partisi zona spasial harus bersifat **invarian terhadap rotasi** (berbasis jarak radial ternormalisasi $r = \|p - m\|_2 / R_{\text{eq}}$ terhadap pusat massa dan radius ekuivalen masker bodi komponen). Untuk menguji apakah struktur zona radial benar-benar informatif pada bank tetap (bukan artefak penyusutan jumlah kandidat per zona), dihitung selisih $E_i = S_{\text{same-zone}, i} - S_{\text{global}, i} \ge 0$ dan statistik $T = \overline{E}_{\text{def}} - \overline{E}_{\text{norm}}$, lalu dibandingkan terhadap distribusi null *placebo* hasil permutasi acak label zona *anchor* di dalam strata blok `(source_image_id × role)` dengan vektor fitur dan jumlah kandidat per zona identik (Winkler et al., 2014).
3. **Kalibrasi Non-*Oracle* *Split Conformal* & Batas *Exchangeability*:** Dalam kerangka *split conformal prediction* (Angelopoulos & Bates, 2023), untuk $n$ skor kalibrasi normal $S_1, \dots, S_n$ yang *exchangeable* dengan skor uji normal pada model tetap dan taraf risiko alarm palsu $\alpha \in (0, 1)$, kuantil sampel terbatas ditentukan oleh peringkat $k = \lceil (n+1)(1 - \alpha) \rceil$ dengan batas keputusan tolak bila $S > S_{(k)}$ (atau setara $S \ge \tau_{\text{conf}} = \text{nextafter}(S_{(k)}, +\infty)$ pada aritmetika *floating-point* `float64`), yang memberikan batas probabilitas alarm palsu marginal tepat $\le (n + 1 - k)/(n + 1)$ (untuk $n = 60$: $k = 58 \Rightarrow 3/61 \approx 4{,}92\%$ pada $\alpha = 5\%$; $k = 55 \Rightarrow 6/61 \approx 9{,}84\%$ pada $\alpha = 10\%$). Namun, jaminan ini **hanya berlaku secara marginal di bawah asumsi *exchangeability***: ketergantungan antarcitra lintas peran (seperti kandidat *repeated capture* antara kalibrasi, latih, dan uji) membatasi klaim jaminan hanya pada tingkat *image-level exchangeability* dan tidak memberikan jaminan grup independen maupun jaminan bersyarat berkeyakinan tinggi pasca-penguncian satu himpunan kalibrasi.
4. **Kelayakan Kebijakan Ambang Tunggal dalam Paradigma Neyman–Pearson:** Mengikuti paradigma klasifikasi Neyman–Pearson yang membatasi laju kesalahan tipe I dan tipe II secara asimetris (Tong et al., 2018), untuk satu bank tetap pada kondisi pencahayaan $c$ dengan skor normal terurut $N_{(1)} \le \dots \le N_{(n_0)}$ dan skor defek terurut $D_{(1)} \le \dots \le D_{(n_1)}$, syarat $\text{FPR}_c(\tau) \le \alpha$ dan $\text{FNR}_c(\tau) \le \beta$ terpenuhi secara eksak (termasuk bila ada skor seri/*ties*) jika dan hanya jika $\tau \in (L_c, U_c]$ dengan $L_c = N_{(n_0 - \lfloor \alpha n_0 \rfloor)}$ dan $U_c = D_{(\lfloor \beta n_1 \rfloor + 1)}$. Satu ambang batas tunggal layak secara simultan lintas himpunan kondisi $\mathcal{C}$ jika dan hanya jika irisan $\bigcap_{c \in \mathcal{C}} (L_c, U_c]$ tidak kosong, yakni *infeasibility gap*:
   $$g(\mathcal{C}) = \max_{c \in \mathcal{C}} L_c - \min_{c \in \mathcal{C}} U_c < 0$$
   Apabila $g(\mathcal{C}) \ge 0$, maka secara matematis **tidak ada satu pun ambang batas tunggal** (bahkan secara *oracle*) yang mampu memenuhi batas $(\alpha, \beta)$ secara serentak pada aliran campuran kondisi $\mathcal{C}$. Untuk kalibrasi bersama non-*oracle* pada $n = 60$ citra kalibrasi, kuantil *split conformal* diterapkan pada skor maksimum lintas-kondisi per citra $M_i = \max_{c \in \mathcal{C}} S_{i,c}$ agar transformasi berulang pada citra yang sama tidak menggelembungkan ukuran sampel efektif.

---

## 2.6 Metrik Evaluasi dan Landasan Uji Statistik Berpasangan

Karena himpunan uji `casting_512x512` memiliki ketimpangan kelas yang tajam (89 citra normal berbanding 781 citra defek), akurasi keseluruhan (*accuracy*) dapat menyesatkan — misalnya, model trivial yang menolak seluruh citra sebagai defek tetap memperoleh akurasi $781/870 = 89{,}77\%$ dan FNR $0\%$, padahal *specificity*-nya $0\%$ dan FPR-nya $100\%$. Oleh karena itu, evaluasi penelitian ini bertumpu pada empat metrik primer komplementer:

1. **AUROC (*Area Under ROC Curve*):** Mengukur kualitas pemeringkatan skor anomali secara bebas ambang batas (*threshold-free*).
2. **FPR (*False Positive Rate*):** $\text{FPR} = \frac{\text{FP}}{\text{FP} + \text{TN}}$, proporsi produk normal yang keliru ditolak sebagai cacat.
3. **FNR (*False Negative Rate*):** $\text{FNR} = \frac{\text{FN}}{\text{FN} + \text{TP}}$, proporsi produk cacat yang keliru lolos sebagai normal (sangat kritis bagi keselamatan mutu industri).
4. ***Balanced Accuracy* (BA):** $\text{BA} = \frac{1}{2}\big((1 - \text{FPR}) + (1 - \text{FNR})\big)$, yang memberi bobot setara bagi kelas normal dan defek.

Metrik sekunder (*Average Precision* / AP, *Precision*, *Recall*, *Specificity*, *F1-score*, matriks `TN/FP/FN/TP`, serta titik operasi diagnostik `FNR@FPR<=5%` dan `FNR@FPR<=10%`) turut dilaporkan untuk kelengkapan. Untuk mengukur ketidakpastian dan signifikansi perubahan pada pasangan citra yang identik antar kondisi atau antar varian model, digunakan:
- ***Image-Stratified Paired Bootstrap* & *Cluster-Aware Graph Bootstrap* (2.000 resampel):** Menghasilkan interval kepercayaan (CI) 95% bagi metrik dan selisih berpasangan ($\Delta\text{FPR}$, $\Delta\text{FNR}$, $\Delta\text{AUROC}$, $\Delta\text{BA}$); pada `EXP006`, estimasi varians juga diperkuat dengan *bootstrap* komponen graf klaster sadar-grup (`630` klaster graf `broad`) guna menguji sensitivitas terhadap ketergantungan *repeated-capture*.
- **Uji McNemar Eksak Dua Sisi:** Menguji perubahan keputusan biner pada pasangan diskordan ($b$ error baru vs $c$ error hilang) secara terpisah untuk kelas normal (FPR) dan kelas defek (FNR).
- **Uji *Wilcoxon Signed-Rank* Dua Sisi (Khusus Dimensi Setara):** Menguji pergeseran sistematis distribusi skor anomali kontinu berpasangan **hanya bila kedua model berada pada ruang fitur berdimensi sama** (misalnya 1.536-d vs 1.536-d). Pada perbandingan lintas-dimensi seperti `B4+AD1` (`1.024-d`) versus `AD3` (`1.536-d`), jarak $L_2$ mentah secara geometris berskala $\propto \sqrt{d}$ sehingga skor `1.024-d` hampir selalu lebih kecil daripada `1.536-d`; oleh karena itu, uji inferensial lintas-dimensi yang sah adalah **uji McNemar terkoreksi Holm–Bonferroni atas keputusan biner pasca-kalibrasi $\tau_{\text{conf}}$**, bersama metrik bebas-skala AUROC, BA, dan titik ROC diagnostik *oracle* (`ROC_diag_oracle_fpr5`).
- **Koreksi Multiplisitas Holm–Bonferroni:** Mengendalikan *family-wise error rate* secara bertahap (*step-down*) di dalam setiap keluarga hipotesis primer agar pelaporan signifikansi tidak bias akibat banyaknya perbandingan.
