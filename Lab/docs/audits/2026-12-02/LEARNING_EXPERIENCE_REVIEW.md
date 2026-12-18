# Review pengalaman belajar

2 Desember 2026, Asia/Taipei.

Lab kuat sebagai evidence workbench. Ia belum cukup membimbing mahasiswa dari pertanyaan ke penjelasan mandiri. Banyaknya dokumen, 29 teori dan 25 Q&A adalah bahan; urutan membaca dan cara menilai batas jawaban masih harus dirakit sendiri.

| Kebutuhan mahasiswa | Keadaan awal yang diamati | Perbaikan bernilai |
|---|---|---|
| Mulai dari mana | Overview judul/metrik, sidebar20 destinasi | Satu pintu panduan dan enam langkah dengan tujuan |
| Mengapa riset berubah arah | Journey12 milestone, evidence dalam JSON, relasi tidak semua terlihat | Pertahankan fase gagal/ditinggalkan; tampilkan metode, keputusan, relasi, sumber |
| Menjelaskan model tanpa hafalan | Level conceptual/math/implementation tersedia, default semua accordion tertutup | Tautan konsep relevan; tingkat penjelasan dapat dibagikan via URL |
| Menjelaskan dataset | Explorer/split/candidate graph lengkap, perlu memilih detail sendiri | Pertanyaan train vs validation vs test dan batas physical identity |
| Menafsirkan hasil | Visual ranking/decision baik, tetapi konteks baseline uncertainty sulit ditemukan | Denominator dan interval dekat hasil; pertanyaan apa yang hasil tidak buktikan |
| Membedakan eksperimen berhasil/gagal | Protocol dan metric summary tersedia, label status bukan kriteria ilmiah | Baca EXP001→AUDIT002→EXP002→EXP003, akui null/failure sebagai bukti |
| Menyiapkan bimbingan | Presentasi/meeting/Q&A sudah tersedia, Q&A tidak punya deep link tab | Latihan menjawab sebelum membuka reviewer answer, lalu tunjuk bukti dan unknown |
| Menulis skripsi | Tidak ada peta BabI–V | Daftar bahan yang ada dan kekurangan per bab, provisional |
| Revisi cepat di ponsel | Mayoritas layout cukup, Review tab melampaui main | Wrap tab dan ukur scroll main, bukan hanya document |
| Memahami pencarian nol hasil | Beberapa list tampak kosong tanpa penjelasan | Jumlah hasil dan reset eksplisit |

## Desain perbaikan yang dipilih

Reading this as: panduan belajar riset S1 untuk peneliti utama, mengikuti canvas dokumen dan aksen biru Lab. ENERGY1 / RHYTHM2 / MOTION1, sesuai docs/DESIGN.md.

Alternatif1 (dipilih): panduan terkurasi tipis di atas konten existing, dengan tautan tepat dan perbaikan bug navigasi. Biaya rendah-sedang, bermanfaat langsung untuk pengguna, tidak perlu skema database atau salinan eksperimen.

Alternatif2: memindah semua halaman menjadi textbook dan mengganti navigasi. Biaya tinggi, risiko menghilangkan kegunaan monitoring/editor, belum ada alasan untuk rewrite.

Alternatif3: knowledge graph dan readiness score. Hubungan dapat divisualisasi tetapi biaya authoring/maintenance tinggi; skor tanpa rubrik dapat menyesatkan. Tunda sampai ada bukti kebutuhan penggunaan.

Panduan memakai enam langkah: scope/sejarah; data/split; model tiga level; desain eksperimen; interpretasi hasil; latihan bimbingan dan penulisan. Setiap langkah mempunyai tujuan, penjelasan Indonesia, tautan konten existing, sumber primer lokal, dan satu pertanyaan cek pemahaman. Native details menyembunyikan petunjuk jawaban sampai diperlukan; tidak ada nilai kelulusan palsu. Bagian bab memakai daftar per bab dengan ketersediaan dan kekurangan, bukan badge selesai.

Keputusan visual: lebar prosa dibatasi untuk studi panjang; daftar berurutan mencerminkan dependency belajar; warna biru hanya penanda link/aksi; font Inter mempertahankan konsistensi; native links/details bekerja dengan keyboard; tidak menambah gambar dekoratif atau animasi. Konten Indonesia memakai lang=id, sementara nama route dan sumber asli dipertahankan.

## Kriteria keberhasilan yang dapat diuji

Pengguna dapat membuka satu panduan dari Overview, menuju baseline tertentu lewat URL, melihat source file sebenarnya, membaca rentang ketidakpastian, membuka Q&A sidang, dan menemukan kekurangan BabI–V. Browser dapat menguji rute/akses/konteks, tetapi peningkatan pemahaman nyata membutuhkan sesi penggunaan mahasiswa. Tidak mengklaim learning outcome telah diukur.
