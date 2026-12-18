# Paparan test dan batas konfirmasi

12 Desember 2026, Asia/Taipei. Reviewer: Codex.

Sumber: split_config.json, EXP001 config/log, RESEARCH_DECISION_LOG_02.md, EXP003 config.yaml, Phase1 EXPERIMENT_PROTOCOL.yaml, Phase2 PHASE2_RESEARCH_PROTOCOL.yaml. Bukti kronologi adalah dokumen/source yang tersedia; percakapan tidak lengkap tidak direkonstruksi sebagai fakta.

| Tahap | Penggunaan data | Implikasi |
|---|---|---|
| Bank EXP001 |350 normal train | Pembentukan representasi target normal-only |
| Tau EXP001 |80 normal validation | Kalibrasi source, tidak memakai test labels untuk tau asli |
| EXP001 evaluation/AUDIT002 |870 test dan review kesalahan | Test sudah diketahui setelah baseline |
| EXP002/EXP003 |Test historis membentuk analisis fotometrik dan pertanyaan stress | Hasil diagnostik eksploratori |
| Phase1 |15 kondisi870 gambar; bank/tau dibekukan | Reproduksi internal dan analisis fitur, bukan holdout baru |
| Phase2 |Kontrol dipilih sesudah hasil lama, parameter kontrol ditetapkan sebelum pengukuran baru | Protokol kontrol terencana tetapi pada data terpapar; tetap eksploratori |
| Hipotesis agregasi |Diusulkan dari relocation/selection findings | Belum diuji; bukan winning algorithm |

Seluruh1.300 citra primer telah diaudit dan seluruh870 test dinilai. Train/validation bukan holdout yang belum terpakai. Tidak ada untouched casting sample yang terverifikasi dalam koleksi primer. Koleksi augmented dan anotasi ORAIL yang berasal dari Kaggle tidak otomatis independen.

Mengulang frozen detector tidak melatih parameter dengan test labels. Namun pemilihan cerita, corruption, kontrol dan intervensi dipengaruhi hasil sehingga ada adaptive test bias. Resplit gambar yang sudah dieksplorasi tidak menghapus pengetahuan itu; refitting bank akan menjawab studi sensitivitas baru, bukan konfirmasi independen.

Konfirmasi independen dibutuhkan untuk klaim superiority/generalization intervensi. Bisa berasal dari akuisisi casting baru dengan serial/sesi terpisah, tanpa mengganti jenis dataset utama, bila akses tersedia. Akses itu belum diketahui. Studi deskriptif saat ini dapat selesai tanpa mengklaim konfirmasi.
