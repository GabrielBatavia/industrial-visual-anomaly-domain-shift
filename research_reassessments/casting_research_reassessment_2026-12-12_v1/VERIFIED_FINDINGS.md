# Temuan dan arti verifikasinya

12 Desember 2026, Asia/Taipei.

## Bukti yang diperiksa ulang sekarang

dataset_verification.json:1.300 source files/pixel hashes/pHashes cocok,0 exact duplicate hashes;844.350 pasangan menghasilkan772 candidate pairs yang cocok dengan saved candidate set. Split IDs tidak overlap. Ini bukan pengujian independensi fisik.

recomputed_metrics.csv berisi hitung ulang seluruh15 kondisi dari prediksi tersimpan. Semua kondisi memakai870 ID yang sama dan satu threshold tersimpan2.367706. Tau full precision dalam config2.3677060484886168; pembulatan CSV tidak memberi mismatch label pada pemeriksaan ini. Kalibrasi memakai80 normal, tidak menggunakan label test untuk tau asli. Memastikan bank yang sama secara historis bergantung pada protokol/provenance; hash bank sekarang cocok dengan digest yang dicatat Phase2, bukan observasi langsung setiap eksekusi lama.

| Kondisi | AUROC | FP/TN | TP/FN | Balanced accuracy |
|---|---:|---|---|---:|
| Reference |0.997338|10/79|775/6|0.939979|
| Brightness0.60 |0.996231|39/50|779/2|0.779618|
| Brightness1.40 |0.425355|89/0|781/0|0.500000|
| Contrast1.30 |0.867988|89/0|781/0|0.500000|

P95 dari validation adalah kebijakan keputusan, bukan jaminan5% FPR populasi.10/89 baseline tidak cukup untuk menyatakan domain shift fisik. AP/precision/accuracy merefleksikan proporsi defect89,77%, bukan prevalensi produksi. Semua-positif menghasilkan recall100% tetapi specificity0%.

## Phase1

Sumber [Lab/research_continuation/phase1_2026-12-07_v1/analysis.py](/F:/SkripsiIndo/Lab/research_continuation/phase1_2026-12-07_v1/analysis.py), [Lab/research_continuation/phase1_2026-12-07_v1/FEATURE_DRIFT_RESULTS.csv](/F:/SkripsiIndo/Lab/research_continuation/phase1_2026-12-07_v1/FEATURE_DRIFT_RESULTS.csv), [Lab/research_continuation/phase1_2026-12-07_v1/artifacts/FEATURE_DRIFT_SUMMARY.csv](/F:/SkripsiIndo/Lab/research_continuation/phase1_2026-12-07_v1/artifacts/FEATURE_DRIFT_SUMMARY.csv), [Lab/research_continuation/phase1_2026-12-07_v1/artifacts/validation.json](/F:/SkripsiIndo/Lab/research_continuation/phase1_2026-12-07_v1/artifacts/validation.json). Full-dimensional L2 dan cosine dihitung per patch1536D; layer-relative Frobenius dan perubahan NN merupakan pengukuran computational. PCA memakai basis normal-bank yang sama antar-kondisi, sehingga display dapat dibandingkan, tetapi tidak mempertahankan seluruh informasi scoring. Cosine reference mempunyai residual floating-point kecil, bukan perubahan biologis/semantik.

Review ini memuat kembali stored float32 raw_distances berukuran15×870×32×32, menghitung maksimum setiap grid, dan mencocokkannya dengan source CSV: error maksimum4.9996948226e-7 dan zero prediction mismatches. Itu memverifikasi13.050 stored score identities. Inferensi13.050 pasangan adalah pekerjaan Phase1 yang dilaporkan dan tidak diulang sekarang. Feature drift mentah penuh tidak diekstrak ulang. Panel80 kasus/paired uncertainty didokumentasikan Phase1; seleksi panel bukan sampel representatif populasi dan tidak seluruhnya diperiksa visual ulang.

## Phase2

Kontrol lengkap dan formula terdapat pada [Lab/research_continuation/phase2_2026-12-07_v1/PHASE2_RESEARCH_PROTOCOL.yaml](/F:/SkripsiIndo/Lab/research_continuation/phase2_2026-12-07_v1/PHASE2_RESEARCH_PROTOCOL.yaml) dan [Lab/research_continuation/phase2_2026-12-07_v1/common.py](/F:/SkripsiIndo/Lab/research_continuation/phase2_2026-12-07_v1/common.py). Enam kontrol: smooth boundary pada1.4I, headroom lift dengan mean matching, smooth gain dengan32 bisections mean matching, smooth contrast1.3, floor quantization brightness1.4, dan reference floor. Smooth boundary: x<.2→.2exp((x−.2)/.2); x>.8→1−.2exp(−(x−.8)/.2); selain itu x. Seluruhnya kemudian quantized keuint8, PIL bilinear256, ImageNet normalize.

Operator historis: brightness alphaI clipped pada alpha=.60,.75,.90,1.10,1.25,1.40; gamma I^g pada g=.70,.85,1.15,1.40; contrast mu+beta(I−mu) clipped pada beta=.70,.85,1.15,1.30; reference1 satu kali. Inputfloat32 RGB/255, clipping lalu round*255, resize. Tidak ada geometri yang berubah secara sengaja, tetapi clipping/quantization dapat menghapus texture/defect. Gamma mengubah tone dan bukan exposure fisik; parameter antar-family tidak matched severity. Ini controlled digital photometric perturbation atau simulated shift, bukan pengukuran lampu pabrik.

Dekomposisi menggunakan p0=argmax grid asli, A=d1(p0)−s0, B=max(d1)−d1(p0)>=0, sehingga delta score=A+B. Hitung ulang empat kondisi dari grid lama memberi residual0. Selection old-location diagnostic diperlukan untuk19/29 dark new FP,29/34 brightness1.10,18/79 brightness1.40,54/79 contrast1.30. Ini kontribusi aljabar maksimum, bukan causal mediation. p0 membutuhkan reference gambar yang sama dan bukan detector target-only yang deployable.

Photometry tabel melaporkan hard clip0 pada brightness.60 yang memberi29 new FP; hasil tersebut memfalsifikasi 'hard clipping diperlukan untuk semua FP inflation pada grid ini'. Ia tidak memfalsifikasi kontribusi clipping pada severe brightness. Alternatif: representasi sensitif gain, pergeseran distribusi distance, moving maximum, margin threshold kecil. Kontrol smooth/mean-matched juga mengubah contrast dan tone; tidak mengidentifikasi clipping fisik terisolasi.

Sumber: [casting_product_anomaly_detection/experiments/004_illumination_shift_stress_test/config.yaml](/F:/SkripsiIndo/casting_product_anomaly_detection/experiments/004_illumination_shift_stress_test/config.yaml), [Lab/research_continuation/phase2_2026-12-07_v1/artifacts/photometry.csv](/F:/SkripsiIndo/Lab/research_continuation/phase2_2026-12-07_v1/artifacts/photometry.csv), [Lab/research_continuation/phase2_2026-12-07_v1/PATCH_SCORE_DECOMPOSITION.csv](/F:/SkripsiIndo/Lab/research_continuation/phase2_2026-12-07_v1/PATCH_SCORE_DECOMPOSITION.csv). Batas verifikasi kontrol tambahan tersedia dalam additional_verification.json.
