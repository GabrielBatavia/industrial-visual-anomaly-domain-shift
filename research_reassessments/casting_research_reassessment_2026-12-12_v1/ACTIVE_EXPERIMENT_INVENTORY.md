# Inventaris eksperimen casting

12 Desember 2026, Asia/Taipei.

ID folder tidak selalu sama dengan ID ilmiah: folder004 adalah EXP003. Tidak ada completed EXP004 mitigation yang ditemukan dalam inventaris aktif. Review bukan eksperimen model. Semua field dataset/model/bank/variables/metrics/evidence/status/repeat disediakan dalam active_experiments.json. VERIFIED terbatas pada pemeriksaan yang disebut; tidak ada klaim CONFIRMATORY untuk rangkaian test historis.

| ID | Tujuan / pertanyaan | Variabel dan hasil | Status dan pengulangan |
|---|---|---|---|
| EXP001 | Baseline normal-only: Apakah pipeline membedakan normal/defect pada split historis? | Input/labels test; satu konfigurasi; AUROC0.997338; TN79 FP10 FN6 TP775 | EXPLORATORY; VERIFIED saved-score metrics; Tidak, untuk studi deskriptif; multi-run baru hanya bila menaksir variasi fitting |
| REPRO_A_B | Reproduksi checkpoint dan refit: Apakah skor/bank dapat direproduksi dengan konfigurasi sama? | Load/refit path; Audit lama melaporkan bank identik dan zero prediction flips | REPORTED BUT NOT REPRODUCED inference/refit; source artifacts inspected; Tidak untuk reassessment; jangan refit otomatis |
| AUDIT002 | Audit data/implementasi/calibration/visualisasi: Adakah kebocoran terdeteksi atau ketidaksesuaian laporan? | Hash/pHash candidates dan audit bookkeeping; 772 candidates, bukan772 confirmed leaks; model simplified | VERIFIED bounded data recheck; visual classifications reported; Tidak perlu inference; pembuktian physical identity masih unavailable |
| EXP002 | Asosiasi statistik citra dan skor: Bagaimana brightness/contrast berbeda menurut kelas dan berkaitan dengan skor? | Photometric descriptors; bukan random causal intervention; Asosiasi deskriptif; mask foreground tidak valid sebagai isolasi objek | EXPLORATORY; INVALID FOR A SPECIFIC CLAIM: foreground causality; Tidak perlu mengulang untuk kontribusi primer; buang klaim mask valid |
| EXP003 | Stress test digital berpasangan: Apakah ranking dan keputusan threshold merespons operator secara sama? | Brightness/gamma/contrast;15 unique conditions; 13,050 rows; ranking vs threshold diverge | EXPLORATORY; VERIFIED saved metrics/identity sets; Tidak untuk deskripsi; perlu data baru hanya untuk independent confirmation |
| REVIEW001 | Review dan recomputation: Klaim mana sesuai evidence? | Independent analytical checks; Keterbatasan metadata, calibration dan teori dicatat | Supporting review; independent findings not ground truth by title; Tidak; gunakan source/code untuk pemeriksaan baru |
| PHASE1 | Frozen-model full-feature analysis: Bagaimana L2/cosine/layer/NN drift berkaitan dengan perubahan skor? | 15 historical stimuli; layer outputs; Stored grid maxima match rounded scores within4.9997e-7; zero flips | EXPLORATORY; VERIFIED stored-grid consistency; inference not rerun; Tidak untuk descriptive study |
| PHASE2 | Kontrol fotometrik dan patch analysis: Apakah hard clipping diperlukan? Bagaimana moving maximum terkait FP? | 6 new fixed stimuli; selection A+B; graph sensitivity; 29 dark new FP without hard clipping; selection required19/29 under old-location diagnostic | EXPLORATORY; VERIFIED bounded algebra; controls stored not inferred anew; Tidak wajib; kontrol lanjutan hanya untuk klaim kausal tertentu |

[casting_product_anomaly_detection/experiments/001_patchcore_baseline](/F:/SkripsiIndo/casting_product_anomaly_detection/experiments/001_patchcore_baseline)

[casting_product_anomaly_detection/experiments/002_baseline_reproduction](/F:/SkripsiIndo/casting_product_anomaly_detection/experiments/002_baseline_reproduction)

[casting_product_anomaly_detection/outputs/audit002](/F:/SkripsiIndo/casting_product_anomaly_detection/outputs/audit002)

[casting_product_anomaly_detection/experiments/003_photometric_bias_analysis](/F:/SkripsiIndo/casting_product_anomaly_detection/experiments/003_photometric_bias_analysis)

[casting_product_anomaly_detection/experiments/004_illumination_shift_stress_test](/F:/SkripsiIndo/casting_product_anomaly_detection/experiments/004_illumination_shift_stress_test)

[casting_product_anomaly_detection/independent_review](/F:/SkripsiIndo/casting_product_anomaly_detection/independent_review)

[Lab/research_continuation/phase1_2026-12-07_v1](/F:/SkripsiIndo/Lab/research_continuation/phase1_2026-12-07_v1)

[Lab/research_continuation/phase2_2026-12-07_v1](/F:/SkripsiIndo/Lab/research_continuation/phase2_2026-12-07_v1)
