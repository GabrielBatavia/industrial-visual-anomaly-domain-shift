# Protokol Opsional Terisolasi: Perbandingan Berpasangan PaDiM-style vs. Simplified PatchCore (d=550)

**ID Eksperimen:** `OPTIONAL_PADIM_COMPARISON_v1`  
**Versi:** `v1.0` (21 Desember 2026)  
**Status:** Jalur opsional terpisah — **TIDAK** mengubah naskah `v2.1`, `PROPOSAL_SKRIPSI_v1.docx`, `EXP001`–`EXP006`, maupun riwayat Git.  
**Label Evaluasi Wajib:** *"Evaluasi Diagnostik-Eksploratori Lintas Metode (Jalur Opsional) pada Previously Exposed Test Set (n=870)"*  
**Otorisasi:** Persetujuan eksplisit pengguna ("Lanjut aja") untuk Step 2 Opsi #2 sesuai cetak biru `C:\Users\GabrielBatavia\OpenBot\Shared\RENCANA_OPSIONAL_OPSI2_PADIM_2026-12-20.md`.

## 1. Spesifikasi Terkunci (Dibekukan Sebelum Penskoran Uji)
- **Backbone & Ekstraksi:** `wide_resnet50_2` (`Wide_ResNet50_2_Weights.IMAGENET1K_V1`), beku, `eval()`, `layer2+layer3` (`1.536-d`), grid `32x32` (`P=1.024`), `AvgPool` identik `FlexPatchCore006`, agregasi skor citra `max` antarpatch mentah.
- **Prapemrosesan:** `M0` identik `EXP006` (`uint8 -> float32/255 -> apply_illumination_shift -> round(clip*255).astype(uint8) -> PIL RGB -> Resize(256,256,BILINEAR) -> ToTensor -> ImageNet Normalize`).
- **Seleksi 550 Kanal Identik:** `torch.Generator(device='cpu').manual_seed(42)` -> `torch.randperm(1536, generator=gen)[:550]` (urutan identik untuk kedua metode pada seluruh basis dan kondisi).
- **Metode 1 (`padim_d550`):** Gaussian per lokasi `q in {0..1023}`, kovarians sampel `C_q` (float64), regularisasi ridge `lambda_q = max(1e-6, 0.01 * tr(C_q) / d)`, faktorisasi Cholesky `L_q L_q^T = C_q + lambda_q I`, skor `s_q = ||L_q^{-1}(z_q - mu_q)||_2`.
- **Metode 2 (`pc_d550`):** Coreset `K=5.000` dipilih dari embedding `550-d` dengan proyeksi JL `128-d` (CPU generator `seed=42`, minimax greedy `EXP006`), skor `s_q = min_{m in M} ||z_q - m||_2`.
- **Dua Basis Berpasangan:**
  - Primer: `basis_350` (`train_350`, 350 normal resmi).
  - Replikasi internal: `basis_330` (`train_base_330`, 330 normal dari `EXP006_SPLIT_MANIFEST.json`).
- **Kalibrasi & Evaluasi:** `val_calib_holdout` (`n=60` normal) dan `Previously Exposed Test Set` (`n=870`: `89` normal, `781` defek) pada kondisi identik `C6 = [reference_1.00, brightness_0.60, brightness_1.10, brightness_1.25, brightness_1.40, contrast_1.30]`.
- **Kebijakan Ambang (float64):** `T_conf_target_p5/p10`, `T_conf_ref_frozen_p5/p10`, `T_conf_joint_C6_p5/p10` (`k=58/55` untuk `n=60`), plus diagnostik `ROC_diag_oracle_fpr5/fpr10` (`strict_oracle_fnr_at_fpr`) dan uji kelayakan NP `C6` (`np_interval_feasibility`).
- **Inferensi Berpasangan:** Cluster bootstrap `R=2.000`, `seed=42` pada graf `broad` (`group_membership.csv`) untuk dua endpoint primer: (1) DiD FPR di `b0.60` pada `T_conf_ref_frozen_p5` dan `Delta AUROC`; (2) `ROC_diag_oracle_fpr5` FNR di `b1.40`.
