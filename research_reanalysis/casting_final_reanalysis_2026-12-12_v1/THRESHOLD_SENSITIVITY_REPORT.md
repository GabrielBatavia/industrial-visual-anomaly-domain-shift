# Sensitivitas threshold

12 Desember 2026, Asia/Taipei. Retrospective exploratory reanalysis; no new inference.

Domain utama dari validasi saja **[2.329275000,2.485835000]**. Sebanyak201 grid points plus tau/endpoints; semua21 kondisi dipertahankan. Domain sekunder dari minimum–maksimum validation[2.12196, 2.56269]. Tidak ada threshold test-optimal dipilih, disarankan atau dipasang.

Pemeriksaan semua empirical decision steps pada domain tetap memberi delta FPR utama minimum **5.62pp**, maksimum **46.07pp**, seluruhnya positif. Jadi arah bertahan, tetapi besarnya bergantung threshold. Pada domain validasi penuh minimum–maksimum delta=1.12–66.29pp. Ini batas observed curve, bukan interval statistik atau bukti recalibration sukses.

Pada grid domain utama, delta sensitivitas berkisar+0,38 sampai+2,30pp dan delta balanced accuracy−22,71 sampai−1,72pp. Tidak ada practical margin yang disetujui, sehingga angka tersebut tidak dinyatakan acceptable atau meaningful secara operasional. FNR/sensitivitas dan BA lengkap ada pada threshold_sensitivity.csv; perubahan trade-off harus dilaporkan, bukan hanya false alarm. AUROC tetap sama pada seluruh threshold karena hanya mengukur ranking. Severe brightness1.40 AUROC~0,425 tetap buruk meskipun threshold dipindah; tidak ada klaim threshold-only repair.

![FPR/FNR](figures/05_threshold_curves.png)
![BA](figures/06_threshold_curves.png)
![Delta FPR](figures/07_delta_fpr_threshold.png)

Scenario-specific primary curves juga tersedia pada scenario_threshold_sensitivity.csv. Kurva tersebut mengubah threshold hipotetis saja, tidak membangun ulang bank atau menghapus bias adaptif.
