# Audit website dan lingkungan belajar riset

Tanggal: 2 Desember 2026, Asia/Taipei. Audit awal ditulis sebelum perubahan aplikasi. Status perbaikan dan bukti pengujian akhir ada di IMPLEMENTATION_REPORT.md dan VALIDATION_REPORT.md dalam folder ini.

## Ruang lingkup dan cara pemeriksaan

Lab adalah aplikasi riset personal untuk satu proyek, localhost, monitoring-only. FastAPI menyajikan React/TypeScript, SQLite menyimpan proyeksi artefak dan dokumen kerja. BlockNote, Plotly, Bridge, snapshot, PDF, dan logbook merupakan sistem yang sudah berfungsi dan perlu dipertahankan. Fokus aktif adalah casting Phase E; MIMII dan MVTec merupakan sejarah, bukan eksperimen casting yang dapat dibandingkan langsung.

Pemeriksaan mencakup status Git, AGENTS.md, spesifikasi produk, manifest perlindungan, kontinuitas, pemetaan sumber, struktur seluruh route, komponen bersama, importer, validator, watcher, security boundaries, API hasil, teori, journey, review, arsip, dan pengujian. Seluruh 20 route utama dibuka dengan Chromium/Edge headless; pencarian dan presentation return dijalankan. Probe tambahan memeriksa deep link, empty state, dan delapan tampilan mobile. Screenshot awal: runtime/qa/comprehensive-audit/overview-before.png dan journey-before.png. Hasil probe: discovery.json di folder runtime yang sama. Ini pemeriksaan semua route utama dengan sampling interaksi, bukan sertifikasi setiap kontrol editor atau setiap kalimat seluruh arsip.

Bukti primer lokal yang diperiksa langsung mencakup config/metrics/threshold/predictions EXP001; implementasi extract_patch_features, coreset, predict; transform EXP003 dan tabel condition_metrics; uncertainty.json reviewer; decision log lanjutan; readiness dan literature review independen; laporan pilot MVTec. Modul riset tidak diimpor atau dijalankan. Literatur daring yang diperiksa: [paper PatchCore](https://arxiv.org/abs/2106.08265), [repositori penulis](https://github.com/amazon-science/patchcore-inspection), dan [Farady dkk.](https://www.mdpi.com/1424-8220/23/2/988). Pemeriksaan ini tidak memverifikasi ulang seluruh sembilan referensi atau prioritas novelty.

Checkout awal memiliki perubahan pengguna pada Lab/README.md, empat berkas kontinuitas dan CHANGELOG.md, serta run.cmd belum dilacak. Pertahankan perubahan tersebut. Delapan protected roots mengikuti manifest asli, termasuk dua dataset bulk dengan census dan sampel, bukan full hashing seluruh dataset. Verifikasi sebelum perubahan mengembalikan exit 1 karena tambahan run.cmd pada root metadata; tujuh root lain utuh. Tidak ada perubahan hash berkas baseline. Jangan memperbarui manifest untuk menyembunyikan exception ini.

## Kesimpulan awal

Tidak ditemukan P0 terkonfirmasi dalam pemeriksaan ini. Kekuatan Lab adalah sumber yang terlacak, pemisahan approval dari eksekusi, revisi dokumen, tabel pasangan EXP003, dan pelestarian kritik reviewer. Hambatan terbesar adalah hubungan antara bukti dan pembelajaran: pengguna harus menyusun sendiri urutan belajar, kriteria klaim, dan bahan bab skripsi. Banyak objek masih ditampilkan sebagai JSON, sehingga keberadaan dokumentasi belum menjamin keterpahaman.

Prioritas: P0 integritas/fungsi kritis; P1 pemahaman atau usability berdampak tinggi; P2 perbaikan bermakna; P3 opsional. Jenis temuan membedakan terkonfirmasi, risiko terkonfirmasi dari kode tanpa kejadian pada data saat ini, dan peluang.

## Register temuan

### AUD-01 · P1 · Terkonfirmasi: belum ada titik mulai belajar

- Lokasi: frontend/src/main.tsx groups; Research.tsx Overview dan Knowledge.
- Bukti: 20 destinasi utama; Overview langsung menampilkan judul panjang dan metrik; 29 konsep hanya berupa daftar/filter. Tidak ada urutan prasyarat, tujuan belajar, atau pertanyaan cek pemahaman yang menghubungkannya.
- Dampak: mahasiswa dapat menghafal AUROC tanpa mampu menjelaskan model, split, threshold, dan batas klaim.
- Solusi: satu panduan Bahasa Indonesia, enam langkah yang menautkan konten existing, pertanyaan mandiri, dan hubungan bab. Jangan menggandakan seluruh teori.
- Kompleksitas: sedang. Dependensi/risiko: ID sumber dan route harus valid; penjelasan baru merupakan sintesis, bukan bukti eksperimen.
- Verifikasi: panduan terlihat dari Overview dan sidebar; setiap langkah menuju bukti yang sesuai; layout mobile dan keyboard diuji.

### AUD-02 · P1 · Terkonfirmasi: pilihan Results tidak dapat ditautkan

- Lokasi: Research.tsx Results, state tab/condition hanya lokal.
- Bukti: /results?tab=exp001 tetap membuka EXP003 pada probe awal. Pilihan condition juga tidak dibaca dari URL.
- Dampak: tautan dari catatan/bimbingan tidak menjamin konteks eksperimen yang dimaksud.
- Solusi: URL menyimpan tab dan condition dengan validasi nilai dan fallback; pertahankan kontrak chart/presentation return.
- Kompleksitas: kecil. Risiko: state chart tersimpan terpisah; jangan mereset zoom.
- Verifikasi: deep link, pergantian tab, reload, browser Back/Forward, dan chart-return suite.

### AUD-03 · P1 · Terkonfirmasi: pertanyaan sidang sulit dibagikan

- Lokasi: Research.tsx Review.
- Bukti: /review?tab=questions tetap menampilkan findings; 25 Q&A hanya dapat dicapai dengan klik tab lokal. record mengasumsikan finding/claim.
- Dampak: panduan belajar dan catatan pembimbing tidak dapat menunjuk kategori tanya-jawab dengan andal.
- Solusi: tab dan pencarian pada query string, inferensi record lama tetap didukung.
- Kompleksitas: kecil. Risiko: jangan mengubah verdict atau jawaban reviewer.
- Verifikasi: tautan questions/claims/insights, record lama, refresh dan Back.

### AUD-04 · P1 · Terkonfirmasi: mobile review overflow

- Lokasi: styles.css .tabs; Review memiliki tujuh tombol.
- Bukti: pada viewport 390 px, main.scrollWidth=774 sedangkan clientWidth=375; document.scrollWidth tetap 390 sehingga smoke test lama tidak menangkapnya.
- Dampak: tab di kanan tidak terlihat tanpa geser seluruh konten.
- Solusi: wrap tab, ukur overflow container main selain document.
- Kompleksitas: kecil. Dependensi: cek seluruh penggunaan .tabs, termasuk presentasi.
- Verifikasi: Review dan Results pada 390/768/1366 px; semua tab dapat diakses.

### AUD-05 · P2 · Terkonfirmasi: pencarian kosong tampak seperti konten hilang

- Lokasi: Research.tsx Knowledge dan Review.
- Bukti: /theory?q=__absent_audit__ hanya berisi heading dan filter, tanpa penjelasan hasil nol. DataTable sudah memiliki empty state, tetapi daftar accordion tidak.
- Dampak: pengguna tidak tahu apakah data gagal dimuat atau filter terlalu ketat.
- Solusi: jumlah hasil, empty state dan reset filter; pertahankan loading/error existing.
- Kompleksitas: kecil. Risiko: bedakan nol hasil dari loading.
- Verifikasi: query tidak cocok, reset, API gagal, dan hasil normal.

### AUD-06 · P1 · Terkonfirmasi: ketidakpastian baseline tidak muncul dekat metrik

- Lokasi: results.py get_exp001_results; Research.tsx Results baseline; protected independent_review/evidence/uncertainty.json.
- Bukti: sumber berisi Wilson FPR 95% [0.0621874,0.1946101] untuk 10/89 serta asumsi IID/one split; API baseline tidak memuat berkas itu. Materi lain menyebut angka melalui sintesis terpisah.
- Dampak: 11.24% terlihat lebih pasti daripada bukti 89 citra normal yang mendasarinya.
- Solusi: baca artefak uncertainty secara read-only; tampilkan interval, denominator, asumsi, dan status unavailable jika sumber hilang. Jangan menghitung ulang atau mengklaim cakupan physical-component uncertainty.
- Kompleksitas: kecil-sedang. Risiko: presisi threshold berbeda antar sumber; label sumber harus eksplisit.
- Verifikasi: API cocok berkas primer, missing-file state, denominator dan caveat terlihat di browser.

### AUD-07 · P1 · Terkonfirmasi: journey menyembunyikan relasi yang sudah tersedia

- Lokasi: Research.tsx Journey; /api/journey.
- Bukti: API memiliki methods_investigated, related_documents, related_experiments, status; Fields tidak merendernya. supporting_evidence tampil sebagai JSON/path, bukan link sumber.
- Dampak: pengguna mengetahui urutan tetapi sulit menelusuri perpindahan metode ke eksperimen dan bukti keputusan.
- Solusi: tampilkan field yang hilang dan tautan sumber yang root-nya dapat dipetakan secara pasti. Biarkan referensi ambigu sebagai teks.
- Kompleksitas: sedang. Risiko: path absolut historis dan path relatif tidak boleh diasumsikan berasal dari root yang salah.
- Verifikasi: setidaknya sumber A/B/D/E membuka preview benar; referensi tidak dikenal tidak menjadi ghost link.

### AUD-08 · P1 · Peluang: belum ada pemetaan bukti ke bab skripsi

- Lokasi: navigasi Academic, seed research pages, readiness assessment.
- Bukti: presentasi/logbook tersedia tetapi belum ada peta Bab I–V berisi yang siap ditulis, yang belum terbukti, dan referensi yang perlu dibaca.
- Dampak: transisi dari eksplorasi ke penulisan berisiko mengangkat klaim historis yang sudah dikoreksi.
- Solusi: peta bab provisional dalam panduan; pisahkan bahan tersedia, pekerjaan tersisa, dan larangan interpretasi, tanpa skor persentase kesiapan.
- Kompleksitas: kecil. Dependensi: pedoman kampus dan penilaian pembimbing belum tersedia.
- Verifikasi: setiap bab mempunyai bukti dan kekurangan eksplisit; tidak mengklaim skripsi final siap.

### AUD-09 · P1 · Risiko terkonfirmasi dari kode: cache dan sumber langsung dapat berbeda generasi

- Lokasi: main.py lifespan; migration.py existing_img_count early return; file_watcher.py _flush; results.py.
- Bukti: import dilewati jika jumlah gambar sama; watcher menandai artifact berubah, bukan memperbarui proyeksi scientific; baseline membaca metrics.json langsung sementara predictions berasal SQLite.
- Dampak: pembaruan riset di masa depan dapat mencampur metrik baru dengan prediksi cache lama. Tidak ditemukan bukti campuran pada data sekarang.
- Solusi: rancangan refresh atomik dengan source-generation hashes, last-successful-import banner dan stale indicator lintas endpoint; uji berkas berubah dengan jumlah sama.
- Kompleksitas: besar. Risiko: menyentuh kontrak import, governance dan snapshot. Proposal dahulu, jangan melakukan redesign cache dalam audit ini.
- Verifikasi: fixture perubahan same-count, missing/partial files, snapshot consistency, human-edited records tetap utuh.

### AUD-10 · P2 · Terkonfirmasi: kurva yang ditipiskan tidak diberi label aproksimasi

- Lokasi: results.py _compute_roc_pr_curves, _thin(max_pts=220); baseline ROC/PR traces menggunakan garis linear.
- Bukti: titik threshold dihitung dari skor tersimpan lalu dikurangi menjadi maksimum 220, tetapi docstring menyebut exact step dan UI tidak menjelaskan thinning. AP dari artefak tidak dihitung dari kurva itu.
- Dampak: pembaca dapat menganggap kurva display merupakan seluruh step empiris atau mengintegrasikannya sebagai AP.
- Solusi: keluarkan seluruh distinct threshold points untuk ukuran dataset ini; PR memakai langkah precision per kenaikan recall, sedangkan ROC menghubungkan titik empiris dengan ties yang digabung. Jelaskan AP berbeda dari PR trapezoidal area. Pertimbangkan pembatasan lain jika skala data bertambah.
- Kompleksitas: sedang. Risiko: kontrak chart; cek ties dan single-class fixture.
- Verifikasi: seluruh threshold/tie endpoints tersedia dan monotonic; metrik sumber tidak berubah.

### AUD-11 · P2 · Terkonfirmasi: objek akademik dirender seperti dump data

- Lokasi: common.tsx Value/Fields; Knowledge literature/methodology/experiments dan Review.
- Bukti: objek/array menjadi pre JSON dengan max-height 250 px; key teknis tampil sebagai label; metode/konfigurasi/relasi bercampur dalam accordion.
- Dampak: bahan tersedia tetapi sulit dipelajari lama dan dijelaskan lisan.
- Solusi: bertahap buat renderer domain untuk experiment question/setup/result/interpretation/limits dan literature protocol comparison. Pertahankan raw record sebagai detail sekunder.
- Kompleksitas: sedang-besar. Risiko: jangan menyembunyikan field atau menduplikasi angka secara manual.
- Verifikasi: seluruh data tetap dapat dibaca, sumber diklik, tidak ada klaim baru dari formatter.

### AUD-12 · P1 · Terkonfirmasi sebagai keterbatasan ilmiah, bukan defect software

- Lokasi: split/config EXP001, decision log 02, reviewer readiness/gap/uncertainty.
- Bukti: satu split, 80 normal validation, 89 normal test, 781 defective test; tidak ada physical IDs/pixel masks; test dipakai membentuk EXP002–003. Model adalah Simplified PatchCore, bukan reproduksi setara seluruh paper. Perturbasi digital bukan lampu fisik; clipping association belum sebab terisolasi.
- Dampak: novelty, independensi, generalisasi fisik dan lokalisasi tidak dapat diperbaiki dengan chart atau kata-kata.
- Solusi: pertahankan caveat dekat pembelajaran/hasil; usulkan penelitian tambahan hanya setelah scope klaim disepakati pembimbing. Jangan mengeksekusi EXP004.
- Kompleksitas: kecil untuk presentasi, tinggi/tidak diketahui untuk bukti baru. Dependensi: keputusan akademik manusia.
- Verifikasi: tidak ada klaim final/zero leakage/physical robustness/pixel accuracy baru; semua unresolved tetap jelas.

### AUD-13 · P2 · Terkonfirmasi: penjelasan utama belum mengikuti kebutuhan bahasa terbaru

- Lokasi: Overview/Knowledge/seed_content dan KNOWN_LIMITATIONS.
- Bukti: produk awal menetapkan full English; permintaan terbaru mengutamakan Bahasa Indonesia untuk penjelasan. Sebagian besar sintesis masih English, dokumen reviewer campuran.
- Dampak: revisi cepat dan latihan menjelaskan skripsi membutuhkan terjemahan mental.
- Solusi: panduan baru berbahasa Indonesia, technical terms tetap English, lang=id pada bagian tersebut. Jangan mengubah kutipan/verdict dan catatan pengguna massal.
- Kompleksitas: kecil-sedang. Risiko: terjemahan penuh dapat mengubah makna dan menimpa revisi manusia.
- Verifikasi: penjelasan panduan Indonesia dan sumber tetap utuh.

### AUD-14 · P2 · Terkonfirmasi: hasil proteksi lama tidak menggambarkan checkout sekarang

- Lokasi: docs/PROTECTED_SOURCE_MANIFEST.json; kontinuitas; runtime/qa/audit-integrity-before.json.
- Bukti: check saat ini exit 1 hanya karena run.cmd yang telah ada sebelum task dan diotorisasi pada catatan pengguna sebelumnya; report lama mengklaim zero discrepancies pada pemeriksaan terdahulu.
- Dampak: laporan harus membedakan keadaan historis dari keadaan saat ini. Ini bukan bukti kerusakan dataset.
- Solusi: simpan hasil asli, dokumentasikan exception, verifikasi sesudah dan bandingkan before/after. Jangan hapus shortcut atau ubah manifest.
- Kompleksitas: kecil. Risiko: false green jika exception disembunyikan.
- Verifikasi: discrepancy set sebelum/sesudah identik; hash shortcut juga tetap sama.

### AUD-15 · P2 · Risiko maintainability: kontrak domain dan kapasitas frontend

- Lokasi: main.tsx eager imports; Research.tsx/Academic.tsx; package.json/tsconfig; Plot.tsx.
- Bukti: modul besar, banyak any; Plotly dynamic import tetapi chunk besar sudah diakui; build script menjalankan tsc dan Vite, tidak ada lint script.
- Dampak: type check tidak menjamin field research benar; perubahan route dapat memuat lebih banyak UI daripada yang diperlukan.
- Solusi: domain types dan split per route secara bertahap setelah correctness; ukur sebelum optimasi. Jangan mengganti plotting/editor tanpa kebutuhan.
- Kompleksitas: sedang-besar. Risiko: refactor menambah regression tanpa manfaat belajar langsung.
- Verifikasi: kontrak API diuji, initial-load diukur, build/route suite tetap lulus.

### AUD-16 · P3 · Peluang yang ditolak untuk implementasi sekarang

- Lokasi: fitur baru hipotetis: knowledge graph, skor readiness, streak, catatan/progress baru.
- Bukti: kebutuhan belajar sudah dapat dilayani link, native details dan research pages existing. Tidak ada bukti kebutuhan sistem catatan kedua.
- Dampak: graph/score dapat menambah maintenance dan memberi kesan kesiapan akademik terukur tanpa rubrik tervalidasi.
- Solusi: gunakan panduan berurutan dan pertanyaan berbukti. Nilai ulang fitur interaktif setelah penggunaan nyata.
- Kompleksitas: sedang-besar jika diterapkan. Risiko: duplikasi storage dan angka semu.
- Verifikasi: tidak menambah database/progress score tanpa kebutuhan yang teramati.

## Kekuatan yang harus dipertahankan

Normal-only split terpisah; proteksi sumber; source preview; scientific blocks menunjuk ID/metric key; reviewer immutable; human approval; revision conflict; pairing EXP003; reference unik; missing maps tidak dipalsukan; presentation drill-down/return dan frozen exports. Smoke awal lulus seluruh 20 route dengan nol browser errors. Ini bukti coverage awal yang baik, bukan bukti semua alur atau seluruh kesimpulan ilmiah benar.

## Temuan tambahan selama validasi interaktif

### AUD-17 · P1 · Terkonfirmasi: respons lama dapat dirender di tab hasil baru

- Lokasi: frontend/src/common.tsx useResource; Research.tsx Results.
- Bukti: setelah baseline EXP001 dimuat, klik EXP003 membuat pemilihan condition tidak muncul; transisi merender response baseline sebelum effect membersihkan data. Response baseline tidak memiliki conditions/tables yang diharapkan EXP003. Direct route smoke tidak menguji transisi ini.
- Dampak: halaman dapat crash; pola yang sama berisiko menampilkan data permintaan sebelumnya di konteks yang baru. Ini berbeda dari AUD09 yang menyangkut generasi sumber/cache backend.
- Solusi: simpan identitas path bersama response, expose null ketika render meminta path berbeda; abaikan response terlambat dari effect yang sudah dibersihkan.
- Kompleksitas: kecil-sedang. Risiko: hook dipakai lintas halaman, sehingga seluruh route dan beberapa transisi perlu diuji ulang.
- Verifikasi: regression unit test memeriksa setiap render lintas path dan response terlambat; browser EXP001→EXP003, refresh, Back/Forward dan seluruh route.

### AUD-18 · P2 · Terkonfirmasi: presisi biner mengganggu tabel perubahan metrik

- Lokasi: Research.tsx DeltaIntervals, common.tsx Value.
- Bukti: tabel percentage-point menampilkan 32.583999999999996 dan 14.607000000000001 akibat aritmetika floating point, bukan presisi ilmiah tambahan.
- Dampak: tabel lebih sulit dibaca dan dapat memberi kesan presisi berlebihan.
- Solusi: formatter domain khusus untuk percentage points, pertahankan nilai sumber dan akses raw. Jangan membulatkan seluruh Value secara global karena p-value kecil dapat berubah menjadi nol.
- Kompleksitas: kecil. Risiko: hilangnya informasi jika formatter global dipakai sembarangan.
- Verifikasi: snapshot tabel/fixture angka kecil; underlying source/plot values tetap sama. Ditunda sebagai perbaikan renderer terfokus AUD11.

### AUD-19 · P1 · Risiko data-loss terkonfirmasi dari kode: draft teori pada conflict

- Lokasi: Research.tsx Knowledge edit prompt.
- Bukti: expected_revision dikirim, tetapi catch hanya menampilkan e.message; teks yang diketik di prompt tidak disimpan sebagai proposal lokal dan current revision tidak di-fetch ulang di jalur gagal. Tidak dilakukan race write terhadap catatan teori pengguna untuk membuktikan kehilangan secara langsung.
- Dampak: revision gate melindungi server dari overwrite, tetapi pengguna dapat kehilangan teks usulan saat dua editor bersamaan. Editor BlockNote mempunyai mekanisme draft tersendiri yang tidak mencakup prompt teori.
- Solusi: editor teori dengan retained draft per concept/level, recovery dari 409, dan explicit retry menggunakan revision terbaru. Terapkan pada software fixture, jangan menguji dengan menimpa teori pengguna.
- Kompleksitas: sedang. Dependensi: kontrak penyimpanan draft/lifecycle saat navigasi; jangan mengadopsi last-write-wins.
- Verifikasi: dua writer pada fixture, draft bertahan sesudah409/reload, current revision diambil kembali, tidak ada force overwrite. Dicatat sebagai pekerjaan selanjutnya; perubahan pilihan level pada task ini tidak menyentuh jalur save.

## Batas audit

Tidak melakukan pelatihan, inference, bootstrap baru, perubahan threshold/split, pengujian fisik, atau telaah sistematis semua literatur. Bukti historis A/B dibaca melalui sumber/registry dan representasi aplikasi secara sampling; semua hasil akustik tidak direplikasi. Fakta pembimbing/novelty yang hanya didukung narasi retrospektif tetap perlu konfirmasi primer. Tidak ada sertifikasi WCAG penuh, pentest same-user, atau pengujian daya tahan jangka panjang.
