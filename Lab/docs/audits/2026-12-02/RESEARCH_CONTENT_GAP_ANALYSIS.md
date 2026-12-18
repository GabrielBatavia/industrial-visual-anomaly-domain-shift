# Analisis kesenjangan konten riset

2 Desember 2026, Asia/Taipei. Sintesis audit aplikasi; tidak menggantikan verdict reviewer atau keputusan pembimbing.

| Area | Bukti yang tersedia | Kesenjangan / hal yang belum dibuktikan | Tindakan yang sesuai |
|---|---|---|---|
| Latar belakang dan alasan topik | journey A–E, master document, decision logs | Alasan transisi disusun retrospektif; tidak semua memiliki notulen pembimbing primer | Tautkan sejarah, bedakan alasan terdokumentasi dari konfirmasi pembimbing |
| Masalah dan tujuan | overview tightened question, EXP003 protocol | Judul/gap final dan kecukupan studi analitis S1 perlu persetujuan | Gunakan working question; rekam keputusan manusia di Decisions/Meetings |
| Literatur | 9 register entries dan source snapshots; Roth/Farady diperiksa primer pada audit ini | Belum systematic search; prioritas novelty universal tidak terbukti; protokol pembanding berbeda | Tulis matriks dataset/split/calibration/model/metric sebelum membuat klaim komparatif |
| Teori model | 29 konsep tiga level, local code, official/local comparison | Konsep terpisah dari tujuan belajar dan urutan feature → memory → score → decision | Panduan prasyarat dan deep link level; tetap sebut Simplified PatchCore |
| Dataset | manifest 1.300 gambar; 350/80/870 split; 519 normal/781 defective | Gambar bukan ID komponen; repeated-capture candidates belum label identitas; tanpa pixel GT | Laporkan no detected exact duplicates, ketergantungan unresolved, hindari pixel accuracy |
| Implementasi | input256, layer2/3,1536-d, K5000, 128-d projection saat selection, 1-NN max | Identitas method tidak identik paper; backbone provenance historis terbatas | Jelaskan kode aktual; jangan salin klaim paper sebagai hasil lokal |
| Baseline | metrics/predictions/calibration, reviewer independent metrics/uncertainty | FPR hanya 89 normal; P95 dari80 bukan jaminan FPR5%; sumber rounding berbeda | Sajikan jumlah dan CI tersimpan dengan asumsi IID/conditional one bank/split |
| EXP002 | photometric features/statistics, brightness diagnostic | Asosiasi bukan sebab acquisition atau bukti shortcut; high-intensity subset bukan foreground mask | Baca reviewer F01/F12/F13/F14; jangan ajarkan narasi lama tanpa koreksi |
| EXP003 | 15 kondisi unik ×870=13.050 rows, paired scores, frozen tau, CIs | Bukan13.050 sampel independen; grid tidak severity matched; digital bukan physical lighting | Jelaskan changed/controlled variables, paired comparison dan batas transfer |
| Statistik | bootstrap review, Wilson intervals, Holm/paired methods | IID physical dependence unresolved; source point_estimate berisi bootstrap mean, bukan observed delta | Tautkan tabel asli dan correction; jangan mengubah angka sejarah |
| Maps | selected stored raw/smoothed maps, shared validation scale | Delapan case tersimpan tidak mewakili semua; heatmap bukan probability atau pixel validation | Pertahankan unavailable, pisahkan visualization dari localization claim |
| Kontribusi | internal reproduction + descriptive robustness/failure characterization | Tidak ada fair same-protocol competitive model comparison; novelty algoritmik belum didukung | Batasi kontribusi pada case study terukur; diskusikan kelayakan dengan pembimbing |
| Kesimpulan | ranking/threshold distinction dan failure conditions didukung tabel | Dua mekanisme kausal, physical generalization, mitigation efficacy belum terbukti | BabV menyatakan yang teramati; future work adalah usulan |
| Reproduksibilitas | configs, environment, saved predictions/checkpoints, hashes, AUDIT002 | Kesamaan bank lokal bukan jaminan replikasi lintas sistem atau semua initial weight provenance | Cantumkan kondisi reproduksi dan keterbatasan; jangan menjalankan ulang eksperimen |

## Koreksi yang mudah hilang saat menulis

Dokumen root README masih membahas MVTec sheet_metal dengan weighted b=9, zero leakage, dan bahasa peningkatan. Itu bukti fase historis, bukan definisi aktif casting. Decision log02 casting secara eksplisit mengoreksi simplified model, no detected exact leakage, dan exploratory reuse. Website perlu membantu membaca lintas waktu tanpa menghapus dokumen lama.

Baseline precision/AP tinggi dipengaruhi komposisi test yang kaya defect. Ketika kondisi tertentu menolak semua gambar, FNR nol tidak membuktikan detector baik; FPR satu dan balanced accuracy setengah perlu dibaca bersama. Ini dapat dijelaskan dari tabel yang sudah ada tanpa menambah eksperimen.

Tidak ada halaman web yang dapat menyelesaikan identitas fisik komponen, kesetaraan protokol pembanding, bukti physical illumination, validasi segmentasi, atau persetujuan ruang lingkup kampus. Semua itu tetap keterbatasan ilmiah/akademik.

## Pemisahan status pengetahuan

- Teramati: angka sumber dan transisi per gambar pada split/kondisi tercatat.
- Sintesis: penjelasan model, hubungan antar fase, dan interpretasi deskriptif yang menunjuk bukti.
- Usulan: pemilihan scope final, fresh confirmatory protocol, mitigation EXP004.
- Belum terverifikasi: novelty pertama, kausalitas clipping, physical IDs, robustness pabrik, pixel localization accuracy.
