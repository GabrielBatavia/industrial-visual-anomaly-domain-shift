# Laporan implementasi audit website

2 Desember 2026, Asia/Taipei. Audit dan roadmap awal disimpan sebelum perubahan aplikasi. Dokumen ini mencatat perubahan nyata, bukan seluruh rencana masa depan.

## Hasil

Lab tetap personal research workbench dengan FastAPI/SQLite, React, BlockNote, Plotly, Bridge, source registry, presentasi dan logbook. Ditambahkan jalur belajar di http://127.0.0.1:8421/study, dapat dibuka dari Overview dan sidebar. Tidak dibuat ulang sistem yang sudah bekerja.

| Temuan | Perubahan yang diimplementasikan | Berkas |
|---|---|---|
| AUD01/08/13 | Panduan Bahasa Indonesia: enam langkah, tujuan, prasyarat, penjelasan, sumber, pertanyaan cek pemahaman dengan petunjuk yang dapat dibuka, dan peta BabI–V beserta kekurangannya. Label sintesis/lang=id eksplisit. | frontend/src/Study.tsx; main.tsx; Research.tsx; styles.css |
| AUD02 | Results membaca tab/condition dari query string; aksi memperbarui URL, invalid value memakai fallback; reload dan history mempertahankan konteks. | frontend/src/Research.tsx |
| AUD03 | Review mendukung tab/query/severity URL dan mempertahankan record deep links lama; tab baru mereset filter lama yang tidak relevan. | frontend/src/Research.tsx |
| AUD04 | Tab membungkus ke baris berikutnya. Main overflow diperiksa, bukan hanya document. | frontend/src/styles.css; scripts/browser_learning_audit.py |
| AUD05 | Jumlah hasil, empty message dan reset pada Knowledge/Review; loading/error existing tetap digunakan. | frontend/src/Research.tsx |
| AUD06 | API membaca uncertainty.json reviewer tanpa menghitung ulang; UI baseline menampilkan FP/normal-test denominator, Wilson interval tersimpan dan asumsi sumber. Missing/invalid interval menjadi unavailable, tanpa nol palsu. | backend/app/api/results.py; frontend/src/Research.tsx |
| AUD07 | Journey menampilkan metode, related documents, status, related experiments, serta supporting sources yang dapat dipetakan ke approved root. Unknown/ambiguous reference tetap teks. | frontend/src/Research.tsx; EvidenceLinks.tsx |
| AUD10 | Semua distinct threshold points dipertahankan; ties digabung; PR memakai step precision per recall increment. ROC tetap menghubungkan titik empiris, termasuk ties; tidak memaksakan staircase yang akan mengubah interpretasi area pada tied scores. AP dibedakan dari trapezoidal PR area. | backend/app/api/results.py; frontend/src/Research.tsx |
| AUD17 | Resource response menyimpan identitas request path; respons lama tidak diexpose pada render path baru. Late responses dari effect yang dibersihkan diabaikan. Memperbaiki crash saat EXP001→EXP003 dan risiko tampilan konteks lama lintas request. | frontend/src/common.tsx; useResource.test.tsx |
| AUD14 | Simpan pemeriksaan manifest sebelum/sesudah dan perbandingan; exception run.cmd yang sudah ada tetap dilaporkan. Manifest tidak diubah. | runtime/qa/comprehensive-audit/integrity-comparison.json; laporan validasi |

Tautan level teori kini menyimpan conceptual/mathematical/implementation di URL. Penjelasan dan hasil tidak disalin menjadi database baru. Panduan tidak mempunyai progress percentage, skor readiness, eksperimen palsu, atau sistem catatan kedua. Research pages, existing Q&A dan Meetings tetap dipakai.

## Pengujian yang ditambahkan

- tests/test_audit_results.py: tie handling dan area conventions, seluruh threshold di atas cap lama, single-class unavailable, kesamaan uncertainty dengan sumber, missing/malformed optional artifact tidak mengganti metrik baseline.
- frontend/src/EvidenceLinks.test.tsx: Windows case-insensitive longest-root mapping, encoding, unknown references, traversal/network/URI rejection.
- frontend/src/useResource.test.tsx: tidak ada render respons eksperimen sebelumnya pada path baru; respons lama yang terlambat diabaikan.
- scripts/browser_learning_audit.py:37 tautan unik panduan,25 sumber journey, keyboard hints, deep links/history/fallbacks, empty/reset/error/retry,24 viewport cases, kontras terhitung dan screenshot.

## Verifikasi dan perlindungan

65 backend tests dan 9 frontend tests lulus; tsc/Vite production build lulus. Semua 20 route lama tetap lulus smoke tanpa browser error, route ke-21 /study diuji terpisah. Seluruh 37 link panduan diklik dan 25 source links journey mengembalikan HTTP 200; A/B/D/E juga dibuka melalui UI. Sebanyak 24 kombinasi viewport/route tidak overflow pada document maupun main. Chart-return mempertahankan family/metric/zoom; 36 projector cases tidak overflow. Rincian, kondisi dan limit ada di VALIDATION_REPORT.md.

Server Lab dimulai ulang dengan owned launcher agar kode backend baru aktif; server tetap127.0.0.1:8421. Bridge session audit:1edadf91aad040189c8af3822925a3b4. Ini pekerjaan software/dokumentasi, bukan eksperimen ilmiah.

Semua perubahan baru berada di Lab. Tidak mengubah datasets, checkpoint, predictions, konfigurasi eksperimen, threshold, split, sumber reviewer atau external research repositories. Tidak menjalankan scientific training/inference/mitigation/EXP004, migration refresh, approval penelitian, atau publikasi. Existing user modifications dipertahankan dan tidak ada commit/staging. Build menghasilkan dist lokal; QA outputs berada di runtime, bukan artefak penelitian.

## Yang belum diimplementasikan

- AUD09: source-generation refresh/stale indicator. Memerlukan desain import/snapshot lintas endpoint dan approval untuk perubahan arsitektural.
- AUD11/15: renderer domain lebih luas, types lebih ketat dan optimasi bundle terukur. JSON detail dan Plotly chunk besar masih ada.
- AUD19: retained draft/conflict recovery khusus prompt teori. Server revision guard ada, tetapi proposal teks pada prompt belum disimpan persisten. Gunakan Research Pages yang sudah memiliki recovery untuk draft panjang; ini tidak menyelesaikan defect teori tersebut.
- AUD18: formatter percentage-point terfokus; tabel raw masih dapat menampilkan noise floating point. Jangan memperbaikinya dengan global rounding yang mengubah p-value kecil menjadi nol.
- AUD12: physical-component independence, fresh confirmatory evidence, physical lighting, pixel masks, causal mechanism dan fair model comparison tidak menjadi terbukti oleh perubahan website.
- AUD16: graph, readiness score dan sistem catatan/progress kedua ditunda karena belum ada bukti manfaat dibanding solusi sederhana.

## Langkah berikut yang disarankan

Gunakan panduan untuk satu sesi belajar dan satu bimbingan, lalu rekam bagian yang masih sulit dijelaskan. Prioritaskan conflict recovery teori dan proposal cache freshness sebelum menambah banyak fitur. Sepakati scope, judul/gap, serta kecukupan studi empiris dengan pembimbing; keputusan itu tidak boleh diambil otomatis oleh aplikasi atau audit ini.
