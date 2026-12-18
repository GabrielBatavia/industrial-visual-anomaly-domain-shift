# Kelemahan yang tersisa

12 Desember 2026, Asia/Taipei. Reviewer: Codex.

Risiko utama adalah **validitas eksternal dan independensi fisik**, disertai test yang sudah dieksplorasi. Definisikan estimand sebagai respons satu pipeline/split terhadap operator digital tertentu. Tidak boleh mengekstrapolasi FPR ke lini produksi tanpa asumsi tambahan.

Kalibrasi P95 dari80 normal adalah estimasi tail terbatas. Tau tidak menjamin FPR populasi5%; baseline10/89 tidak sendirinya membuktikan physical domain shift. Review lama mengestimasi ketidakpastian tau dari skor validation dibulatkan; bootstrap tail memiliki cakupan observasi terbatas dan asumsi IID tidak terjamin. Sumber: [casting_product_anomaly_detection/independent_review/reports/METHODOLOGICAL_REVIEW_ID.md](/F:/SkripsiIndo/casting_product_anomaly_detection/independent_review/reports/METHODOLOGICAL_REVIEW_ID.md).

781/870 test defective membuat AP/precision/accuracy tidak mewakili prevalensi pabrik. AUROC tidak otomatis tinggi karena imbalance, tetapi memiliki ketidakpastian yang dipengaruhi sampel normal89. Semua-positif memberi accuracy89,77%, recall100%, specificity0%, balanced accuracy50%.

Keluarga corruption tidak matched dalam tingkat kerusakan visual. Gamma yang lebih stabil pada grid ini tidak intrinsik lebih robust. Clipping/rounding/contrast/information loss berinteraksi. Tidak ada expert visibility labels atau mask defect untuk memisahkan perubahan nuisance dan hilangnya informasi tugas. Mask foreground EXP002 tidak mengisolasi objek menurut audit independen; statistik tersebut tidak menjadi klaim foreground kausal.

Korelasi drift–score dan dekomposisi A+B tidak mengidentifikasi mediator kausal. PCA merupakan proyeksi visual dengan basis sama, bukan fitur penuh scoring atau probabilitas. Coreset-to-source ownership, checkpoint loader yang lengkap, dan reproduksi lintas perangkat belum terjamin. Hindari menyebut semua buffer/source/bank terjamin hanya karena metadata cocok.

Argumen penguji terkuat: fenomena robustness sudah dikenal; mengapa karakterisasi satu pipeline pada data terpapar menambah pengetahuan? Jawaban defensibel adalah studi kasus yang dapat ditelusuri dengan batas klaim dan falsifikasi terukur. Kelayakan S1 bergantung pada persetujuan standar kontribusi pembimbing, bukan klaim arsitektur baru.
