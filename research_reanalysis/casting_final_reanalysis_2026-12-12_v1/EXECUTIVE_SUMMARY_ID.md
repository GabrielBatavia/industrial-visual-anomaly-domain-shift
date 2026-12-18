# Ringkasan reanalisis final

12 Desember 2026, Asia/Taipei. Retrospective exploratory reanalysis; no new inference.

Temuan utama bertahan: deltaFPR **32.58pp**, CI95% image-level **[22.47,42.70]pp**; deltaAUROC **-0.001108**, CI **[-0.003453,0.000921]**. Ini tidak membuktikan equivalence ranking. Perubahan terbesar dari interpretasi lama adalah besarnya FP inflation harus dinyatakan kondisional terhadap tau: calibration-supported observed range **5.62–46.07pp**.

Observed canonical delta FPR tetap positif pada seluruh skenario dengan range29.73–32.58pp; broad exclusion25 normal perlu kehati-hatian. Sebaliknya, deltaAUROC berubah dari negatif menjadi positif pada broad exclusion dan semua CI primary AUROC mencakup nol. Jadi arah perubahan ranking kecil tidak stabil terhadap asumsi populasi evaluasi, dan equivalence belum dibuktikan. Numerical precision yang diuji tidak mengubah keputusan utama. Interval uncertainty source-image dan candidate-group bersifat conditional heuristic, bukan estimasi tanpa asumsi tentang komponen fisik.

Phase1 full-dimensional L2/cosine/layer-relative drift dan nearest-neighbor changes tetap direct computational observations dalam extraction terdahulu, bukan identifikasi mekanisme fisik. PCA berbasis sama adalah visual supporting view. Phase2 A+B merupakan mathematical property yang terukur; korelasi drift adalah association; clipping/counterfactual tone controls merupakan hypothesis probes. Falsifikasi terbatas: clipping tidak diperlukan untuk seluruh FP inflation. Clipping masih dapat berkontribusi pada severe ranking collapse.

Technical package mendukung penulisan hasil studi deskriptif. Tidak ada evidence untuk production robustness, official method equivalence, intervention superiority atau independent confirmation. Kalibrasi exact dari original unrounded validation BLOCKED, tetapi rounded envelope konsisten dengan tau canonical sehingga tidak memblokir deskripsi terbatas. Tidak ada additional mandatory CNN experiment untuk tujuan ini; jika klaim diperluas, persetujuan protokol/data baru diperlukan.

**Putusan teknis: READY FOR THESIS DRAFTING**, untuk penelitian deskriptif terbatas. Scope tetap casting; tidak ada training/inference/mitigation/EXP004. Baca claim matrix sebelum memakai angka pada bab hasil; persetujuan akademis dan judul masih terpisah.
