import { Link } from "react-router-dom";
import { SourceLink } from "./EvidenceLinks";

const steps = [
  {
    id: "scope",
    title: "Tentukan masalah dan batas penelitian",
    goal: "Jelaskan apa yang sedang diteliti, mengapa arahnya berubah, dan apa yang belum menjadi kesimpulan.",
    explanation:
      "Fokus casting saat ini adalah hubungan antara ranking skor dan keputusan pada threshold tetap ketika gambar yang sama diberi perturbasi digital. Riwayat MIMII dan pilot MVTec menjelaskan perjalanan pemilihan masalah; hasil lintas dataset tersebut tidak menjadi perbandingan performa yang setara.",
    links: [
      ["/journey", "Baca perjalanan dan alasan keputusan"],
      ["/pages/page_working_thesis_brief", "Baca working thesis brief"],
      ["/decisions", "Periksa keputusan yang masih diusulkan"],
    ],
    source: "docs/RESEARCH_DECISION_LOG_02.md",
    sourceLabel: "Decision log lanjutan: koreksi scope dan status eksploratori",
    question:
      "Mengapa penelitian casting ini tidak langsung membuktikan ketahanan terhadap perubahan lampu pabrik?",
    hint: "Bedakan transformasi intensitas pada JPEG dari perubahan akuisisi fisik, bayangan, kamera, dan lingkungan. Jelaskan alasan penyempitan scope dari dokumen sejarah, lalu sebutkan bagian yang masih membutuhkan konfirmasi pembimbing.",
  },
  {
    id: "data",
    title: "Ikuti peran train, validation, dan test",
    goal: "Tunjukkan data yang membentuk memory bank, data yang menetapkan threshold, dan data yang hanya dievaluasi.",
    explanation:
      "Normal-only berarti contoh cacat tidak dipakai untuk membentuk memory bank lokal atau mengkalibrasi threshold. Backbone tetap berasal dari supervised pretraining ImageNet. Pemisahan ID gambar dan tidak ditemukannya exact duplicates belum membuktikan bahwa setiap gambar berasal dari komponen fisik yang berbeda.",
    links: [
      ["/dataset", "Periksa komposisi split dan kandidat kemiripan"],
      [
        "/theory?q=theory_normal_only",
        "Pelajari normal-only dan peran pretraining",
      ],
    ],
    source: "data/splits/split_verification.json",
    sourceLabel: "Verifikasi split tersimpan",
    question:
      "Apa bedanya tidak ada exact-duplicate leakage dengan komponen fisik yang independen?",
    hint: "Hash dapat menguji kesamaan file/piksel. Foto berbeda dari satu komponen dapat memiliki hash berbeda. Kandidat repeated capture adalah sinyal untuk ditinjau, bukan label identitas yang sudah terverifikasi. Split historis tidak boleh diubah diam-diam.",
  },
  {
    id: "model",
    title: "Jelaskan model dari intuisi sampai kode",
    goal: "Hubungkan patch feature, memory bank, nearest neighbor, image score, dan threshold dalam satu penjelasan.",
    explanation:
      "Setiap patch dibandingkan dengan referensi fitur normal yang paling dekat. Patch paling berbeda menentukan image score; threshold mengubah skor itu menjadi keputusan. Implementasi lokal disebut Simplified PatchCore karena feature construction dan scoring memiliki perbedaan material dari paper dan kode resmi.",
    links: [
      [
        "/theory?q=theory_simplified_patchcore&level=level1_conceptual",
        "Level 1: pahami intuisi model",
      ],
      [
        "/theory?q=theory_nn_scoring_heatmaps&level=level2_mathematical",
        "Level 2: baca rumus skor",
      ],
      [
        "/theory?q=theory_simplified_patchcore&level=level3_implementation",
        "Level 3: cocokkan implementasi",
      ],
      ["/methodology", "Ikuti pipeline dan perbandingan paper/kode/lokal"],
    ],
    source: "src/models/patchcore.py",
    sourceLabel:
      "Kode aktual feature extraction, coreset, dan predict (read only)",
    question:
      "Mengapa heatmap berwarna merah bukan probabilitas cacat atau bukti akurasi segmentasi?",
    hint: "Heatmap menampilkan jarak fitur yang diinterpolasi dan dihaluskan. Skala bersama membantu perbandingan visual, tetapi bukan kalibrasi probabilitas. Dataset aktif tidak menyediakan ground-truth pixel masks untuk mengukur lokalisasi.",
  },
  {
    id: "experiments",
    title: "Hubungkan setiap eksperimen dengan pertanyaannya",
    goal: "Pisahkan baseline, verifikasi reproduksi, diagnosis fotometrik, dan paired stress test.",
    explanation:
      "EXP001 membentuk baseline; AUDIT002 memeriksa implementasi dan reproduksi; EXP002 menyelidiki asosiasi fotometrik; EXP003 mengubah brightness, gamma, dan contrast pada gambar test yang sama. Model dan threshold dibekukan. Keluarga transformasi tidak memiliki tingkat keparahan yang disetarakan, sehingga tidak dapat dirangking sebagai metode paling aman secara umum.",
    links: [
      ["/experiments", "Baca protocol, konfigurasi, dan keterbatasan"],
      ["/theory?q=theory_paired", "Pahami paired design"],
      ["/results?tab=exp002", "Baca diagnosis EXP002"],
      [
        "/results?tab=exp003&condition=reference_1.00",
        "Mulai EXP003 dari reference",
      ],
    ],
    source:
      "experiments/004_illumination_shift_stress_test/protocol_manifest.json",
    sourceLabel: "Protocol manifest EXP003 (folder 004_ adalah EXP003)",
    question:
      "Apa unit pengamatan independen ketika satu gambar diuji pada banyak kondisi?",
    hint: "Pengukuran antar kondisi tetap berpasangan menurut image ID. Jumlah baris image-condition bukan jumlah komponen atau lingkungan independen. Ketergantungan physical capture juga belum terselesaikan. Test historis yang sudah membentuk pertanyaan EXP002–003 bersifat eksploratori.",
  },
  {
    id: "interpretation",
    title: "Baca hasil sebagai bukti dengan batas",
    goal: "Jelaskan perbedaan ranking, false alarms, missed defects, dan ketidakpastian.",
    explanation:
      "AUROC merangkum ranking lintas threshold. False positive rate (FPR) menghitung bagian gambar normal yang ditolak pada satu threshold; false negative rate (FNR) menghitung bagian gambar cacat yang diterima. Ranking baik dapat berdampingan dengan FPR tinggi. Jika semua gambar ditolak, FNR nol harus dibaca bersama FPR, bukan sebagai keberhasilan detector.",
    links: [
      [
        "/results?tab=exp001",
        "Baca baseline, denominator, dan interval ketidakpastian",
      ],
      [
        "/results?tab=exp003&condition=brightness_0.60",
        "Bandingkan ranking dan keputusan saat gambar digelapkan",
      ],
      [
        "/results?tab=exp003&condition=brightness_1.40",
        "Periksa kondisi kegagalan pada brightness tinggi",
      ],
      ["/theory?q=theory_bootstrap", "Pahami asumsi confidence interval"],
    ],
    source: "independent_review/evidence/uncertainty.json",
    sourceLabel:
      "Interval dan asumsi dari reviewer, tanpa perhitungan eksperimen baru",
    question:
      "Mengapa threshold P95 pada validation tidak menjamin FPR 5% pada data baru?",
    hint: "P95 adalah kuantil empiris dari sampel kalibrasi terbatas. Sampling, estimasi kuantil, perbedaan distribusi, dan ketergantungan capture dapat memengaruhi data berikutnya. Interval tersimpan bersyarat pada asumsi yang tertulis; ia tidak membuktikan satu penyebab kegagalan tertentu.",
  },
  {
    id: "defense",
    title: "Latih penjelasan dan siapkan bahan tulisan",
    goal: "Jawab dengan kata-kata sendiri, tunjukkan bukti, dan nyatakan pertanyaan yang belum bisa dijawab.",
    explanation:
      "Sebelum membuka jawaban reviewer, coba jelaskan masalah, metode, satu hasil, satu batas klaim, dan satu keputusan yang diperlukan. Kontribusi yang didukung saat ini adalah reproduksi internal dan karakterisasi empiris pada kasus yang dibatasi. Kecukupan untuk skripsi dan judul final tetap memerlukan penilaian pembimbing.",
    links: [
      [
        "/review?tab=questions",
        "Latihan 25 pertanyaan sidang yang sudah tersedia",
      ],
      ["/review?tab=claims", "Periksa dukungan dan koreksi setiap klaim"],
      [
        "/literature",
        "Cocokkan protokol literatur sebelum membandingkan angka",
      ],
      ["/presentations", "Susun presentasi dari bukti"],
      ["/meetings", "Catat pertanyaan terbuka untuk pembimbing"],
    ],
    source: "independent_review/reports/THESIS_READINESS_ASSESSMENT_ID.md",
    sourceLabel:
      "Penilaian kesiapan: kemajuan awal, proposal, dan kesimpulan akhir berbeda",
    question:
      "Apa kontribusi yang bisa dipertahankan tanpa mengklaim algoritma baru atau generalisasi pabrik?",
    hint: "Tunjukkan characterization ranking dan fixed-threshold decisions pada protocol lokal yang dapat ditelusuri, berikut failure cases dan keterbatasannya. Nilai empiris tidak menetapkan novelty universal. EXP004 masih usulan yang tidak diotorisasi; halaman ini tidak memberi approval penelitian.",
  },
] as const;

const chapters = [
  {
    title: "Bab I · Pendahuluan",
    available:
      "Working question, alasan penyempitan scope, dan perjalanan penelitian.",
    gap: "Judul, tujuan akhir, rumusan gap dan kecukupan kontribusi perlu disepakati pembimbing. Jangan menjanjikan peningkatan model yang belum diuji.",
    to: "/pages/page_working_thesis_brief",
    label: "Baca rumusan kerja",
  },
  {
    title: "Bab II · Literatur dan landasan teori",
    available:
      "Register literatur, tiga level konsep, dan perbandingan paper/kode resmi/implementasi lokal.",
    gap: "Baca sumber primer dan catat dataset, split, threshold, serta metrik tiap pembanding. Keberadaan register bukan bukti literature review sistematis atau novelty pertama.",
    to: "/literature",
    label: "Periksa register literatur",
  },
  {
    title: "Bab III · Metodologi",
    available:
      "Split, pipeline, konfigurasi, calibration policy, dan paired stress protocol.",
    gap: "Jelaskan alasan praktis split, asumsi independensi, preprocessing, dan keterbatasan provenance. Bedakan protocol yang dieksekusi dari usulan mitigasi.",
    to: "/methodology",
    label: "Telusuri pipeline dan sumber",
  },
  {
    title: "Bab IV · Hasil dan pembahasan",
    available:
      "Saved metrics, prediksi berpasangan, interval, review corrections, dan map yang tersimpan.",
    gap: "Bahas denominator dan ketidakpastian. Asosiasi fotometrik belum membuktikan sebab clipping atau acquisition bias; heatmap belum memvalidasi segmentasi.",
    to: "/results?tab=exp001",
    label: "Mulai pembahasan dari baseline",
  },
  {
    title: "Bab V · Kesimpulan dan saran",
    available:
      "Batas empiris ranking/threshold dan daftar pertanyaan yang belum terselesaikan.",
    gap: "Kesimpulan akhir belum ditetapkan oleh panduan ini. Physical robustness, superiority lintas protokol, dan efektivitas EXP004 belum terbukti.",
    to: "/review?tab=claims",
    label: "Periksa batas klaim sebelum menyimpulkan",
  },
] as const;

export function Study() {
  return (
    <article className="study-guide" lang="id">
      <p className="eyebrow">Belajar, bimbingan, dan penulisan skripsi</p>
      <h1>Panduan memahami penelitian</h1>
      <p>
        <Link to="/explain">
          Interactive scientific explainers (English): methods, transformations
          and result interpretation
        </Link>
      </p>
      <p className="lead">
        Ikuti pertanyaan penelitian sampai bukti dan batas kesimpulannya. Mulai
        dari langkah pertama, atau pilih bagian yang perlu direvisi sebelum
        bimbingan.
      </p>
      <p className="muted">
        Panduan ini adalah sintesis pembelajaran berbasis sumber, bukan hasil
        eksperimen baru atau keputusan akademik. Angka dan verdict tetap dibaca
        dari halaman bukti.
      </p>
      <nav aria-label="Urutan belajar" className="study-index">
        <ol>
          {steps.map((s) => (
            <li key={s.id}>
              <a href={"#" + s.id}>{s.title}</a>
            </li>
          ))}
        </ol>
        <a href="#chapters">Peta bahan Bab I–V dan kekurangannya</a>
      </nav>
      {steps.map((s, i) => (
        <section
          key={s.id}
          id={s.id}
          className="study-step"
          aria-labelledby={s.id + "-title"}
        >
          <p className="eyebrow">
            Langkah {i + 1} dari {steps.length}
          </p>
          <h2 id={s.id + "-title"}>{s.title}</h2>
          <p>
            <strong>Tujuan belajar:</strong> {s.goal}
          </p>
          <p>{s.explanation}</p>
          <ul className="study-links">
            {s.links.map(([to, label]) => (
              <li key={to}>
                <Link to={to}>{label}</Link>
              </li>
            ))}
          </ul>
          <p className="study-source">
            <strong>Sumber untuk diperiksa:</strong>{" "}
            <SourceLink path={s.source}>{s.sourceLabel}</SourceLink>
          </p>
          <div className="study-question">
            <h3>Cek pemahaman</h3>
            <p>{s.question}</p>
            <details>
              <summary>Buka petunjuk setelah mencoba menjawab</summary>
              <p>{s.hint}</p>
            </details>
          </div>
          {i < steps.length - 1 && (
            <p>
              <a href={"#" + steps[i + 1].id}>
                Lanjut ke langkah {i + 2}: {steps[i + 1].title}
              </a>
            </p>
          )}
        </section>
      ))}
      <section id="chapters" aria-labelledby="chapters-title">
        <h2 id="chapters-title">Dari bukti ke bab skripsi</h2>
        <p>
          Struktur Bab I–V ini provisional. Sesuaikan dengan pedoman kampus;
          daftar bahan tersedia tidak berarti bab sudah lengkap atau disetujui.
        </p>
        {chapters.map((c) => (
          <section className="chapter-guide" key={c.title}>
            <h3>{c.title}</h3>
            <p>
              <strong>Bahan tersedia:</strong> {c.available}
            </p>
            <p>
              <strong>Masih perlu dikerjakan:</strong> {c.gap}
            </p>
            <Link to={c.to}>{c.label}</Link>
          </section>
        ))}
        <p>
          <SourceLink path="independent_review/reports/RESEARCH_GAP_REVIEW_ID.md">
            Baca penilaian literatur dan kontribusi
          </SourceLink>
        </p>
        <p>
          <Link to="/pages">
            Gunakan research pages untuk catatan dan draft tulisan
          </Link>
        </p>
      </section>
    </article>
  );
}
