# Rekonstruksi dan perbandingan implementasi

12 Desember 2026, Asia/Taipei. Reviewer: Codex.

Nama yang disarankan: **Simplified PatchCore**, dengan definisi operator yang eksplisit. Modified PatchCore juga dapat dipakai bila semua modifikasi dijelaskan. Menyebut hanya PatchCore tanpa kualifikasi memberi kesan ekuivalensi yang belum diuji; PatchCore-inspired tepat tetapi tidak wajib.

Sumber langsung: [casting_product_anomaly_detection/src/models/patchcore.py](/F:/SkripsiIndo/casting_product_anomaly_detection/src/models/patchcore.py); preprocessing [casting_product_anomaly_detection/src/dataset/dataset.py](/F:/SkripsiIndo/casting_product_anomaly_detection/src/dataset/dataset.py); konfigurasi [casting_product_anomaly_detection/experiments/001_patchcore_baseline/config.yaml](/F:/SkripsiIndo/casting_product_anomaly_detection/experiments/001_patchcore_baseline/config.yaml); scoring batch EXP003 [casting_product_anomaly_detection/scripts/run_exp003_illumination_shift.py](/F:/SkripsiIndo/casting_product_anomaly_detection/scripts/run_exp003_illumination_shift.py).

| Komponen | Implementasi casting | Referensi dan konsekuensi |
|---|---|---|
| Backbone | WideResNet50-2 IMAGENET1K_V1, eval, parameter frozen | Keluarga backbone sesuai; normal-only mengacu target bank, bukan seluruh riwayat pretraining |
| Input | PIL bilinear 512→256, RGB, ToTensor, ImageNet normalization; tanpa center crop | Berbeda dari preprocessing referensi umum resize/crop; batas berlaku untuk pipeline ini |
| Fitur | layer2 512 kanal, layer3 1024; layer3 bilinear ke layer2 | Grid 32×32 pada input256, bukan mask defect |
| Deskriptor | concatenate lalu avgpool3×3 stride1 pad1, 1.536 dimensi | Official code patchifies tiap layer lalu MeanMapper/Aggregator adaptive pooling; operator tidak identik |
| Bank | 350×1024=358.400 kandidat normal; target_capacity5000 lebih prioritas daripada ratio0.1 | Rasio efektif1,395%; bukan bank10%; kontrol kapasitas sah, bukan novelty otomatis |
| Coreset | Gaussian projection1536→128 untuk seleksi; random first anchor lalu farthest-first minimum-distance update | Heuristik k-center, bukan optimum atau jaminan seluruh distribusi; bank akhir tetap1536D |
| Jarak | torch.cdist Euclidean 1-NN, chunk1024 baseline /2048 EXP003 | Official FAISS default squared L2; kuadrat monotone tidak mengubah ranking max bila fitur sama, tetapi skala/map berbeda |
| Image score | maksimum1024 skor patch, tanpa density reweighting | Paper membahas reweighting; official default code juga perlu dibedakan dari formula paper. Jangan menganggap kode resmi selalu reweighting |
| Threshold | P95 dari80 validation normal, tau presisi penuh2,3677060484886168 | Aturan studi, bukan jaminan FPR populasi5%; keputusan EXP003 >=tau |
| Peta | bilinear ke256 dan scipy gaussian sigma4; skor citra sebelum smoothing | Tidak ada evaluasi akurasi lokalisasi pada protokol casting tanpa mask |
| Checkpoint | bank+metadata, tidak menyimpan state backbone/proyeksi/ownership anchor lengkap | Reproduksi perlu bobot V1/cache dan source yang sama; metadata guard saja bukan integritas lengkap |

Perbandingan eksternal: [paper](https://arxiv.org/html/2106.08265v2), [official model](https://github.com/amazon-science/patchcore-inspection/blob/main/src/patchcore/patchcore.py), [official common](https://github.com/amazon-science/patchcore-inspection/blob/main/src/patchcore/common.py). Detail operator diperiksa langsung; efek numerik dari perbedaan fitur belum diukur dalam review ini. Tidak ada alasan metodologis mewajibkan official comparator jika estimand adalah perilaku satu pipeline yang didefinisikan. Comparator diperlukan sebelum menggeneralisasi temuan sebagai sifat PatchCore resmi atau mengklaim keunggulan metode baru.
