# Audit batas workspace

12 Desember 2026, Asia/Taipei. Reviewer: Codex.

Governance mengikuti keputusan peneliti dalam lampiran 12 Desember, bukan rekomendasi reviewer terdahulu. Registri root memuat path absolut yang diperiksa. Container docs/experiments/Lab tidak diberi satu status historis menyeluruh. Dokumen lama dipertahankan dan README awal disalin sebelum penggantian.

Repository .git berada pada root; banyak perubahan Lab sudah ada sebelum tugas ini. Tidak ada staging/commit. Nested AGENTS hanya ditemukan di Lab. Batas write-only-inside-Lab berlaku untuk implementasi aplikasi; permintaan sekarang secara eksplisit mengizinkan dokumentasi governance root dan notice arsip. Persyaratan read-only untuk hasil ilmiah tetap berlaku.

Lab frontend/src/Research.tsx menampilkan Phase E casting pada Overview dan label historis pada Journey; PRODUCT_SPECIFICATION juga menyebut MVTec Phase D historis. Karena label sudah benar, source UI tidak diubah. Pemeriksaan ini berupa inspeksi source, bukan browser QA baru.

Sumber: [Lab/frontend/src/Research.tsx](/F:/SkripsiIndo/Lab/frontend/src/Research.tsx), [Lab/docs/PRODUCT_SPECIFICATION.md](/F:/SkripsiIndo/Lab/docs/PRODUCT_SPECIFICATION.md), [Lab/AGENTS.md](/F:/SkripsiIndo/Lab/AGENTS.md). Dependensi Lab pada historical roots untuk viewer/hash tidak membuat track tersebut aktif. Unresolved title dan standar novelty kampus dicatat di scope, tidak ditebak. Ringkasan casting lama yang masih overclaim dirujuk melalui status root dan review baru; laporan historis tidak ditulis ulang.
