# Kualitas data dan independensi

12 Desember 2026, Asia/Taipei. Reviewer: Codex.

Sumber utama: [casting_product_anomaly_detection/data/manifests/dataset_manifest.csv](/F:/SkripsiIndo/casting_product_anomaly_detection/data/manifests/dataset_manifest.csv), [casting_product_anomaly_detection/data/manifests/download_manifest.json](/F:/SkripsiIndo/casting_product_anomaly_detection/data/manifests/download_manifest.json), [casting_product_anomaly_detection/data/splits/split_config.json](/F:/SkripsiIndo/casting_product_anomaly_detection/data/splits/split_config.json), [casting_product_anomaly_detection/outputs/audit002/near_duplicate_review.csv](/F:/SkripsiIndo/casting_product_anomaly_detection/outputs/audit002/near_duplicate_review.csv). Hasil komputasi ulang tersimpan di dataset_verification.json.

Koleksi aktif casting_512x512 berisi519 normal+781 defective. Split shuffled seed42:350 normal train,80 normal validation,89 normal+781 defective test. Semua defect ada di test; tidak digunakan untuk membentuk bank/kalibrasi. Koleksi casting_data beraugmentasi dikecualikan dan bukan domain independen.

Audit baru membaca ulang1.300 file, decoded pixels dan pHash, lalu memeriksa844.350 pasangan pada Hamming<=4. Interpretasi angka harus mengikuti JSON aktual, bukan hanya catatan lama. Tidak ada exact file/pixel duplicates yang ditemukan dalam koleksi primer bila pemeriksaan selesai tanpa mismatch. Tidak adanya exact duplicates tidak menjamin independensi komponen.

Review kandidat lama mengklasifikasikan772 pasangan:519 similar geometry,140 ambiguous,63 strong repeated-capture candidates,50 cross-label review. Ada310 cross-split candidate edges dan148 train-test edges;15 strong train-test edges menghubungkan15 test normal. Klasifikasi visual ini bersifat judgment, bukan identitas serial terverifikasi. Jangan menyebut772 kebocoran. Tidak ada confirmed physical-identity leakage yang dapat ditetapkan dari metadata yang tersedia.

Tidak ditemukan ledger serial komponen/sesi akuisisi dalam manifes aktif. Ketiadaan metadata lokal tidak membuktikan ledger sumber tidak pernah ada. pHash grouping adalah sensitivity assumption dan bisa false positive/negative; broad graph bahkan memiliki cross-label edges. Phase2 dependence_summary.csv dan candidate_sensitivity.csv mendukung batas ini. Eksklusi strong menaikkan FPR referensi10/74=13,51%; itu analisis sensitivitas, bukan split pengganti yang pasti lebih benar.

Lisensi: metadata primer yang disimpan AUDIT002 menyebut CC BY-NC-ND4.0, sedangkan docs/DATASET_LICENSE.md lama menyebut BY-NC. Konflik tersebut harus diungkap; tidak ada izin distribusi citra turunan yang diasumsikan. Halaman Kaggle dibuka pada review ini tetapi tidak mengembalikan teks, sehingga lisensi live belum diverifikasi ulang. Bukti metadata: [casting_product_anomaly_detection/outputs/audit002/kaggle_metadata_evidence.json](/F:/SkripsiIndo/casting_product_anomaly_detection/outputs/audit002/kaggle_metadata_evidence.json). Tidak dilakukan penetapan legal baru.

Dataset layak untuk skripsi studi kasus digital yang eksploratori dan spesifik pipeline. Ia belum mendukung estimasi generalisasi antar-komponen fisik atau pabrik. Tidak ada kewajiban mengganti dataset untuk kontribusi deskriptif tersebut.
