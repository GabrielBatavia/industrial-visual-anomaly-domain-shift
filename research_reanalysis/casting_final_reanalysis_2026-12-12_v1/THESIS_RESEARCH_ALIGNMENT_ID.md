# Usulan penyelarasan penelitian

12 Desember 2026, Asia/Taipei. Retrospective exploratory reanalysis; no new inference.

Status: usulan untuk pembimbing, bukan perubahan judul resmi. Judul terdaftar yang disahkan belum dapat diverifikasi; bila dokumen resmi berbeda, pertahankan sampai perubahan disetujui.

| Unsur | Usulan dan kaitan bukti |
|---|---|
| Judul kerja | Analisis Ketahanan Deteksi Anomali Visual Berbasis Representasi Fitur terhadap Variasi Fotometrik Citra |
| Masalah | Ranking tinggi tidak otomatis menghasilkan keputusan stabil ketika citra berubah secara digital |
| RQ1 | Bagaimana brightness/gamma/contrast mengubah ranking dan keputusan pada tau asli? |
| RQ2 | Apakah temuan utama bertahan terhadap calibration/precision/candidate-dependence sensitivity? |
| RQ pendukung | Bagaimana feature/NN/patch responses berkaitan dengan perubahan keputusan, tanpa klaim kausal? |
| Tujuan | Mengukur perubahan dan batas kestabilannya pada satu pipeline casting |
| Independent variables | Operator/strength historis; hypothetical tau validasi; scenario dependence sebagai analisis asumsi |
| Dependent variables | FPR/FNR/sensitivity/specificity/BA/AUROC; paired transitions; stored feature drift |
| Controls | Source IDs,label,backbone,bank,tau asli,preprocessing selain operator; tidak retrain |
| Metode | Paired metrics, image-stratified bootstrap, whole candidate-cluster bootstrap, validation bootstrap, quantization envelope |
| Bukti | EXP001/AUDIT002/EXP003,Phase1/2; source hashes; CSV/JSON paket ini |
| Kesimpulan defensibel | Digital response kasus ini dan sensitivitasnya; bukan independent physical-domain validation |
