# Laporan validasi

2 Desember 2026, Asia/Taipei. Pengujian memakai environment Lab dan layanan localhost yang nyata. Pengujian software tidak menjadi eksperimen baru atau validasi seluruh kesimpulan ilmiah.

## Perintah dan hasil aktual

Semua perintah dari F:\SkripsiIndo\Lab kecuali pemeriksaan status Git. File QA lokal tidak perlu di-stage.

| Perintah | Hasil | Bukti / cakupan |
|---|---|---|
| .\.venv\Scripts\python.exe -m pytest tests -q | PASS:65 tests,22.84s | Output terminal aktual; termasuk59 existing tests dan6 case hasil/uncertainty baru. Satu Starlette TestClient deprecation warning. Database fixture di runtime/tests. |
| npm --prefix frontend test | PASS:9 tests,3 files | runtime/qa/comprehensive-audit/frontend-tests.log; source mapping dan request identity/late response termasuk. |
| npm --prefix frontend run build | PASS:tsc -b dan Vite, final build28.68s | runtime/qa/comprehensive-audit/build.log. Plotly chunk4,841.27kB minified masih memunculkan chunk-size warning. Ini bukan klaim ukuran transfer atau performa pengguna. |
| prettier --check pada8 berkas frontend berubah | PASS | Study, EvidenceLinks/tests, Research, main, styles, common, useResource tests; tidak ada lint script di package.json, tidak mengklaim ESLint dijalankan. |
| git diff --check | PASS | Tidak ada whitespace error; Git memberi informational LF/CRLF warnings pada Windows. |
| .\.venv\Scripts\python.exe scripts\browser_smoke.py | PASS:20 route lama + search/presentation return;0 browser errors | runtime/qa/comprehensive-audit/smoke.log dan runtime/qa/browser-report.json. Dataset juga dicek390/1280/1920px. |
| .\.venv\Scripts\python.exe scripts\browser_learning_audit.py | PASS:37 link panduan,25 sumber journey,24 viewport cases,0 unexpected browser errors | runtime/qa/comprehensive-audit/learning-browser-report.json dan learning-browser.log. |
| .\.venv\Scripts\python.exe scripts\browser_chart_return.py | PASS:family/metric dan exact axis ranges sama | runtime/qa/chart-return-state.json. |
| .\.venv\Scripts\python.exe scripts\browser_presentation.py | PASS:36 slide/resolution cases,0 overflow | runtime/qa/presentation-layout.json. Dua resolusi projector,18 slide existing. |
| .\.venv\Scripts\python.exe scripts\capture_protected_manifest.py --verify --verify-output runtime\qa\audit-integrity-before.json | EXIT1, exception pre-existing | Original manifest tidak memuat run.cmd yang sudah ada pada awal task. Tidak ada changed/missing baseline files. |
| Perintah manifest sama dengan output runtime\qa\comprehensive-audit\integrity-after.json | EXIT1, exception sama | Seluruh7 root selain parent metadata utuh menurut kebijakan asli; root metadata hanya penambahan run.cmd119bytes. |
| Perbandingan before/after discrepancy dan SHA256 shortcut | PASS:no new protected discrepancies | runtime/qa/comprehensive-audit/integrity-comparison.json. Tidak mengubah manifest atau mengubah hasil exit1 menjadi green. |

## Pengujian browser yang lebih dalam

- Setiap37 href unik dalam panduan diklik, termasuk anchor, sumber, teori tiga level, hasil/condition, review tab dan peta bab. Enam petunjuk dapat dibuka/ditutup dengan Enter.
- Tab/condition Results bertahan sesudah reload dan Back/Forward; invalid query fallback aman. Review record F01 lama tetap satu hasil; questions25 dan insights8 dapat ditautkan, di-refresh, dicari dan di-reset.
-25 mapped journey sources merespons200; sumber PhaseA/B/D/E diklik pada UI. Parent README yang tidak mempunyai approved viewer root tetap teks, tanpa URL buatan.
- Panduan, Review, Journey dan baseline Results diperiksa pada320/390/768/1024/1366/1920px:24 cases. document.scrollWidth dan main.scrollWidth diperiksa. Perbaikan review menghapus main overflow yang semula774px pada client375px.
- Baseline menampilkan10/89, interval Wilson6.22%–19.46% dari uncertainty.json dan asumsi capture dependence unresolved. API tests membandingkan JSON ke sumber yang sebenarnya; angka ini bukan confidence interval baru yang dihitung oleh audit.
- Mock HTTP503 hanya untuk teori memunculkan error dan tombol Retry memulihkan29 konsep. Satu console error503 adalah fixture yang disengaja, dicatat terpisah dari unexpected browser errors.
- Kontras dihitung, bukan diperkirakan: teks utama terhadap white dan warm-neutral; teks muted terhadap white; link blue terhadap white; focus ring terhadap white. Semua teks yang diperiksa >=4.5:1 dan focus ring4.470:1>=3:1. Ini pemeriksaan pasangan baru/reused yang relevan, bukan audit kontras setiap pixel aplikasi.

## Defect yang ditemukan saat validasi

Smoke route langsung tidak menangkap crash ketika mengubah EXP001 ke EXP003: useResource sempat mengekspos response lama sebelum effect membersihkan data. Hook kini mengikat response ke path, dan dua unit test memeriksa setiap render/late response. Browser transitions lulus setelah fix. Dua percobaan awal suite juga memerlukan koreksi selector harness: tombol EXP002 menggunakan uppercase; Condition lebih andal dipilih lewat role combobox dan accessible name. Selector corrections bukan perubahan hasil ilmiah.

## Screenshot yang diperiksa secara visual

- runtime/qa/comprehensive-audit/overview-before.png dan overview-after.png: entry belajar ditambahkan dengan gaya dokumen existing.
- study-desktop.png dan mobile-study.png: indeks, judul, line wrapping dan hierarki panduan.
- mobile-review.png: semua tab terlihat setelah wrap.
- baseline-context.png: denominator, interval, source assumptions dan link sumber terlihat dekat metrik.
- journey-before.png menyimpan kondisi awal untuk perbandingan; tidak mengklaim screenshot setiap halaman diperiksa pixel-by-pixel.

## Delivery gate untuk perubahan UI dalam task ini

Scope gate adalah authored guide, konteks baseline, navigasi/empty states yang diubah, dan request transition; tidak mengesahkan seluruh legacy UI, seluruh interpretasi sumber, atau findings yang memang ditunda.

- Hard Gate PASS:37 link diklik;6 hint keyboard;24 layout cases; missing uncertainty punya unavailable; empty/error/retry diuji; tidak ada hasil/statistik/testimonial baru yang dibuat-buat, em dash authored baru, ghost navigation, media dekoratif atau theme toggle baru. Source quotations/legacy records dipertahankan sebagai bukti.
- Purpose Gate PASS:canvas/Inter/blue existing dipertahankan sesuai DESIGN.md; source links menjelaskan provenance; urutan6 langkah mengikuti dependency penelitian; tanpa gradient, glow, pattern atau animasi baru. Alasan desain tertulis dalam LEARNING_EXPERIENCE_REVIEW.md.
- Liveliness PASS:ENERGY1/RHYTHM2/MOTION1 eksplisit; heading dan indeks adalah fokus awal; bagian penjelasan, pertanyaan, sumber dan peta bab punya peran/hierarki berbeda. Screenshot desktop/mobile diperiksa.
- Craftsmanship PASS:tsc/Vite dan9 component tests lulus;0 unexpected browser errors pada suite akhir; fixed light theme sesuai produk existing; metrik dipanggil dari sumber, AP tidak diturunkan dari garis display, dan batas klaim tertulis. Catatan tentang coverage dan temuan tertunda tidak dihilangkan.

## Batas validasi

Tidak melakukan scientific rerun, real-world lighting test, replicate bootstrap, systematic literature review, full WCAG certification, pengujian malicious same-user, atau long-duration performance run. Tidak membuat snapshot/PDF baru karena jalur ekspornya tidak berubah; projector dan return diuji ulang karena navigasi/shared styles relevan. Mutation suites editor/proposal/meeting tidak dijalankan ulang pada database pengguna; backend existing coverage tetap dijalankan di fixture DB. Konflik prompt teori AUD19 belum diperbaiki/diuji sebagai interaksi dua writer; dicatat sebagai pekerjaan berikutnya. Kebijakan manifest dataset bulk adalah census dan deterministic samples, bukan hash seluruh bulk data.

Lulusnya pengujian software membuktikan perilaku yang diuji, bukan bahwa skripsi final siap atau evidence ilmiah telah bertambah.
