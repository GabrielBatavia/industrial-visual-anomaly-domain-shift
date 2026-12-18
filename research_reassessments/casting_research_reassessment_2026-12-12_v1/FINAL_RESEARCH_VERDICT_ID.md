# Putusan independen casting

12 Desember 2026, Asia/Taipei. Reviewer: Codex.

**REFINE SUBSTANTIALLY.** Putusan ini menilai active casting saja. Tidak ada bukti bahwa studi deskriptif yang dibatasi tidak dapat dipertahankan sebagai S1, sehingga PIVOT/RESTART belum beralasan. Kecukupan novelty formal kampus belum diverifikasi.

1. **Apakah casting defensibel?** Ya, sebagai studi kasus eksploratori respons pipeline terhadap operator digital; tidak sebagai validasi produksi.

2. **Apakah dataset sesuai?** Ya untuk estimand tersebut; independensi komponen dan sesi belum terjamin.

3. **Temuan terkuat?** Pada brightness0,60, AUROC tetap0,996231 sementara FPR39/89; ranking tinggi tidak menjamin stabilitas threshold.

4. **Kelemahan terberat?** Identitas fisik/holdout independen tidak tersedia dan pertanyaan lanjutan memakai test terpapar.

5. **Kontribusi yang dapat dibela?** Karakterisasi digital berpasangan yang menautkan representasi, skor dan keputusan, dengan falsifikasi terbatas dan sensitivity audit.

6. **Yang belum dapat dibela?** Keunggulan algoritme baru, physical-light robustness, kausalitas clipping universal dan akurasi lokalisasi.

7. **Eksperimen berguna?** EXP001, reproduction A/B, AUDIT002, EXP002 dengan batas mask, EXP003, Phase1 dan Phase2.

8. **Yang dikeluarkan?** MVTec lokal/acoustic dari evidence casting; klaim foreground valid, dua mekanisme kausal terpisah, zero leakage dan mitigation superiority.

9. **Eksperimen tambahan mandatory?** Tidak untuk aim deskriptif; mandatory adalah konsistensi protokol, klaim dan bukti serta kesepakatan kontribusi S1.

10. **Dataset kedua perlu?** Tidak untuk karakterisasi casting. Konfirmasi eksternal hanya untuk klaim transfer yang ditentukan; tidak otomatis mengganti primary.

11. **Algoritme baru perlu?** Tidak untuk evaluasi/failure characterization. Ya hanya bila tuntutan institusi yang terverifikasi memang mensyaratkannya.

12. **Official PatchCore perlu?** Tidak untuk satu pipeline yang didefinisikan; diperlukan untuk klaim official equivalence atau sifat umum PatchCore.

13. **Arah sekarang dipertahankan?** Ya, dengan penyempitan substansial klaim dan penegasan studi eksploratori.

14. **Langkah langsung?** Baca review, tetapkan satu kontribusi dan judul/RQ kerja dengan pembimbing; jangan mulai EXP004.

Keputusan peneliti: scope casting tetap. Rekomendasi reviewer: strategi A+B reanalysis, belum approval supervisor atau intervensi baru. Kritik tetap material: novel architecture/production claim tidak boleh dipertahankan hanya karena scope dipilih. Sumber numerik baru: recomputed_metrics.csv, dataset_verification.json, stored_grid_verification.json; sumber protokol ada pada experiment inventory.
