# Prioritas pekerjaan lanjutan

12 Desember 2026, Asia/Taipei. Reviewer: Codex.

## MANDATORY sebelum seminar

Tentukan pertanyaan dan kontribusi S1 bersama pembimbing; gunakan judul kerja yang dibatasi pada perturbasi digital. Koreksi narasi yang menyamakan reproducibility dengan validity, pHash dengan leakage, atau AUROC dengan operational reliability. Rujuk evidence matrix dan hasil hitung ulang; jangan mengubah laporan lama. Tulis unit analisis, keluarga statistik, data exposure, keterbatasan lisensi dan metadata. Ini pekerjaan dokumentasi/reanalysis, tidak membutuhkan training/inference baru.

## Rancangan pekerjaan dan kriteria keputusan

| Prioritas/usulan | Pertanyaan dan hipotesis | Data, konfigurasi, variabel/kontrol | Metrik/falsifikasi | Biaya/risiko dan keputusan |
|---|---|---|---|---|
| STRONGLY RECOMMENDED: audit presisi/calibration dari artefak | Apakah kesimpulan besar bertahan atas ketidakpastian tau/rounded scores? H: arah kenaikan FP bertahan |80 saved validation,870 saved test; bank dan tau asli tetap; endpoint hanya sensitivitas |FPR/FNR/BA/CI; bila arah berubah, persempit klaim |CPU rendah, tidak memilih tau test-optimal; artifacts dapat menjawab |
| STRONGLY RECOMMENDED: satukan ketidakpastian/dependence | H: efek besar bertahan pada strong/broad candidate sensitivity |CSV lama, grouping heuristic dibekukan; source image dipasangkan |Delta FPR/AUC dan cluster intervals; jika hilang, laporkan rapuh |CPU rendah; graph bukan serial truth; artifacts cukup |
| OPTIONAL: expert defect visibility | Apakah severe shifts menghapus bukti cacat? H: sebagian error terkait visibility |Panel asli/shift dengan sampling aturan tertulis, ahli blinded terhadap score; tanpa fit |Agreement dan visibility versus errors; label tidak konsisten membatasi kesimpulan |Tidak perlu inference; perlu akses ahli, selection bias; diperlukan hanya bila klaim information loss dipertahankan |
| DEFERRED C: upper-tail aggregation | H: menurunkan FP tanpa mengorbankan sensitivitas di luar toleransi yang disetujui |Grid test ada, tetapi perlu validation patch scores dan credible heldout untuk superiority; baseline max tetap; pilih k dari development saja |Paired FPR/FNR/BA/AUC; falsified bila FP tidak membaik atau FN melewati margin |Bank tidak perlu dibangun ulang; kemungkinan inference validation, risiko tiny defects dan adaptivity; belum diizinkan |
| DEFERRED D: komponen casting independen | H: pola bertahan pada komponen/sesi baru |Ledger serial dan capture setting; frozen pipeline/tau; kondisi nuisance dan visibility tercatat |Paired metrics dan intervals per komponen; tidak bertahan membatasi generalisasi |Data baru+inference, biaya belum diketahui; hanya wajib bagi klaim generalisasi/mitigasi baru |
| NOT NECESSARY untuk A: official reference/new model | Generalisasi ke official PatchCore bukan pertanyaan primer |Bila nanti dipilih, matched split/preprocess/capacity harus ditetapkan |Perbedaan respons antar-pipeline |Komputasi tambahan tidak menyelesaikan physical independence |

Tidak ada eksperimen training/inference baru yang mandatory bagi penyelesaian studi deskriptif A. Jika universitas mengharuskan superiority metode baru atau konfirmasi fisik, kebutuhan berubah dan harus diputuskan terlebih dahulu. Threshold-only correction tidak dipresumsikan memulihkan ranking collapse. Jangan menjalankan seluruh daftar hanya untuk menambah eksperimen.
