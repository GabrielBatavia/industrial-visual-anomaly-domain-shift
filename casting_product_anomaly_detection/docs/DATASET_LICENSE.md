# KLARIFIKASI ADITIF LISENSI & KEBIJAKAN EKSPOR (27 DESEMBER 2026)

> **Status Dokumen:** Klarifikasi aditif bertanggal ini **menggantikan (*supersedes*)** keterangan lisensi `CC BY-NC 4.0` dan klausul *fair academic use* pada dokumen awal di bawahnya. Otorisasi: `KEPUTUSAN_DOSPEM_CHALLENGE_V2_5_2026-12-27.md` (Butir `P1-6`), selaras dengan `RESEARCH_DECISION_LOG_02.md` (Keputusan Lanjutan 3) dan naskah skripsi `v2.4`/`v2.5`. Salinan *backup* berkas asli sebelum klarifikasi (SHA-256 `45F2E21ABD807E7AE453D4681C6C32DA6697DD6D658520F5F56855B71B483500`) tersimpan di arsip kerja `researcherP`.

1. **Lisensi Resmi Terverifikasi dari Arsip Kaggle API v2 (`CC BY-NC-ND 4.0`):**
   - Keterangan `CC BY-NC 4.0` beserta klaim hak *"Adapt"* pada riwayat dokumen awal di bawah **telah digantikan (*superseded*)** oleh bukti *snapshot* resmi Kaggle API (`outputs/audit002/kaggle_metadata_evidence.json`, `source: kagglesdk DatasetApiService.GetDataset`, `queried_utc: 2026-11-30T14:32:13.016608+00:00`, dataset `id: 487456`, `ref: ravirajsinh45/real-life-industrial-dataset-of-casting-product`, `current_version_number: 2`).
   - Lisensi yang tercatat pada versi dataset yang digunakan dalam penelitian ini adalah **Creative Commons Attribution-NonCommercial-NoDerivatives 4.0 International (`CC BY-NC-ND 4.0`)** ([https://creativecommons.org/licenses/by-nc-nd/4.0/](https://creativecommons.org/licenses/by-nc-nd/4.0/)).
2. **Pencabutan Klausul *Fair Academic Use* Otomatis & Kebijakan Ekspor Aktif:**
   - Klausul pada riwayat dokumen awal (baris 36 teks asli) yang menyiratkan bahwa panel citra resolusi rendah otomatis aman dimasukkan/didistribusikan berdasar *fair academic use* **dicabut** karena tidak didukung verifikasi pengecualian hukum terpisah. Resolusi gambar yang rendah tidak cukup untuk menyimpulkan izin distribusi adaptasi/turunan di bawah `CC BY-NC-ND 4.0`.
   - **Kebijakan aktif proyek:** (a) seluruh berkas citra mentah (`data/raw/`) dan arsip terkompresi (`data/archives/`) ditahan secara ketat di lingkungan lokal dan tidak diunggah ke repositori publik; (b) dokumentasi, presentasi, dan seluruh figur analitik (`EXP006` `4/4` figur) hanya menggunakan **grafik metrik abstrak tanpa citra mentah, citra tergeser, *crop*, maupun *overlay***; dan (c) setiap rencana penyebaran publik contoh citra asli atau artefak turunan wajib memperoleh konfirmasi hak hukum terpisah terlebih dahulu.

---

## Riwayat Dokumen Awal — Digantikan oleh Klarifikasi di Atas *(Read-Only Archive)*

# DATASET LICENSE AND USAGE COMPLIANCE
**Dataset Name:** Casting Product Image Data for Quality Inspection  
**Author / Licensor:** Ravirajsinh Dabhi  
**Official License:** Creative Commons Attribution-NonCommercial 4.0 International (CC BY-NC 4.0)  
*(Note: Certain academic mirrors and legacy documentation cite CC BY-NC-ND 4.0; we adopt the strictest interpretation to ensure flawless compliance)*  
**License URL:** [https://creativecommons.org/licenses/by-nc/4.0/](https://creativecommons.org/licenses/by-nc/4.0/)

---

## 1. Terms of the License

Under the CC BY-NC 4.0 terms, users are free to:
1. **Share:** Copy and redistribute the material in any medium or format.
2. **Adapt:** Remix, transform, and build upon the material for non-commercial purposes.

Under the following mandatory conditions:
- **Attribution (BY):** You must give appropriate credit to the author (Ravirajsinh Dabhi), provide a link to the license, and indicate if changes were made. You may do so in any reasonable manner, but not in any way that suggests the licensor endorses you or your use.
- **NonCommercial (NC):** You may not use the material for commercial purposes.
- **No Additional Restrictions:** You may not apply legal terms or technological measures that legally restrict others from doing anything the license permits.

---

## 2. Academic Research and Thesis Compliance

This project is conducted as an academic undergraduate thesis (*Skripsi S1*) at an Indonesian higher education institution:
- **Nature of Use:** Non-commercial, scholarly research and educational evaluation of computer vision anomaly detection models.
- **Commercial Intent:** Absolutely zero commercial exploitation, licensing, or monetization.
- **Derived Artifacts:** All model weights, feature banks, manifests, and statistical evaluation tables developed in this project reflect academic experimental results derived from the research workflow.
- **Attribution:** The original author, Ravirajsinh Dabhi, and the official Kaggle source repository are prominently cited in all project manifests, documentation, research logs, and the forthcoming academic thesis manuscript.

---

## 3. Redistribution and Publishing Policy

1. **No External Redistribution of Raw Images:** The raw dataset images (`data/raw/`) and compressed archives (`data/archives/`) will remain strictly local within the research environment (`F:\SkripsiIndo\casting_product_anomaly_detection`). They will not be pushed to public Git repositories.
2. **Artifact Versioning:** Only code, configurations, evaluation manifests, and representative thesis figures (low-resolution visual inspection panels complying with fair academic use) will be included in research documentation.
3. **Reproducibility Guarantee:** Any third-party researcher seeking to reproduce this study will be instructed to acquire the raw dataset directly from the official Kaggle repository using the provided automated provenance script (`scripts/download_dataset.py`).
