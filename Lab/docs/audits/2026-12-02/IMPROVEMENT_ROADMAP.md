# Roadmap perbaikan

2 Desember 2026, Asia/Taipei. Rencana dibuat setelah audit awal. Status nyata ada di IMPLEMENTATION_REPORT.md, bukan diasumsikan selesai dari daftar ini.

| Urutan | Temuan | Pekerjaan | Manfaat / penerima | Biaya dan dependensi | Kriteria verifikasi |
|---|---|---|---|---|---|
| 1 | AUD02–05 | Deep link Results/Review, empty state, wrap tabs | Mahasiswa dapat menuju konteks benar dan belajar di ponsel | Kecil; router existing; jaga presentation return | query/reload/Back dan mobile main overflow |
| 1a | AUD17 | Ikat resource response ke identitas request | Cegah crash dan response lama pada tab baru | Kecil-sedang; hook bersama | unit test setiap render/late response; route dan tab transitions |
| 2 | AUD06 | API read-only uncertainty + konteks baseline | Interpretasi FPR lebih jujur | Kecil-sedang; sumber optional, missing state wajib | cocok JSON primer, assumption/denominator terlihat |
| 3 | AUD10 | Kurva empiris lengkap, label/step yang sesuai | Hindari salah baca visual sebagai metrik exact | Sedang; fixture ties/single-class | full threshold points, metric artifacts unchanged |
| 4 | AUD01/08/13 | Panduan Indonesia enam langkah + BabI–V | Jalur belajar/bimbingan/menulis bagi peneliti utama | Sedang; URL/source existing; tanpa schema baru | semua link diklik, sumber tepat, tidak ada angka eksperimen manual |
| 5 | AUD07 | Journey relationships dan source links | Jelaskan keputusan lintas fase | Sedang; root mapping pasti | A/B/D/E preview benar; unknown tidak dibuat link |
| 6 | AUD14 | Catat exception integritas before/after | Kejujuran laporan dan perlindungan riset | Kecil; manifest asli tetap | set discrepancy sama; no new protected changes |
| Berikutnya | AUD09 | Rancang source-generation refresh atomik dan stale banner | Menjaga hasil saat sumber bertambah/berubah | Besar; perlu desain/approval karena kontrak import/snapshot | same-count mutation + partial-read/rollback fixtures |
| Berikutnya | AUD11/15 | Domain renderers, typing, split route terukur | Membaca setup/result/limits lebih nyaman dan maintainable | Sedang-besar; lakukan per halaman | data lengkap dan source refs retained; regression tests |
| Berikutnya | AUD19 | Retained draft dan conflict recovery editor teori | Lindungi tulisan pengguna ketika409 | Sedang; software fixture dan lifecycle draft | draft bertahan/revision terbaru/retry eksplisit |
| Berikutnya | AUD18 | Formatter tabel percentage points | Hilangkan noise float tanpa mengubah bukti | Kecil; renderer domain | small p-values tidak dibulatkan global |
| Keputusan manusia | AUD12 | Sepakati scope, kontribusi S1 dan kebutuhan bukti tambahan | Keabsahan klaim akhir | Tidak dapat diputuskan software; pedoman kampus/pembimbing | decision record eksplisit; protocol baru bila diperlukan |
| Ditunda | AUD16 | Graph, notes/progress kedua, readiness score | Belum terbukti lebih berguna dari solusi sederhana | Maintenance tinggi; gunakan Pages/Meetings existing | ukur kebutuhan nyata dahulu |

Semua perubahan implementasi saat ini dibatasi perbaikan reversible dalam Lab yang telah diizinkan pengguna. Tidak mengubah database schema, sumber riset, model, split, konfigurasi, verdict reviewer, dokumen pengguna, atau approval ilmiah. Untuk cache redesign atau eksperimen baru, siapkan proposal terpisah dan minta approval sesuai batas pengguna.

Strategi konten: tautkan ID konsep/eksperimen dan path sumber, ambil angka dari API/artefak, beri label sintesis, jangan membuat tabel angka kedua di frontend. Panduan ditulis sebagai satu module yang mudah diperbarui. Source-check browser akan mengungkap link rusak; perubahan semantik sumber tetap memerlukan review manusia.
