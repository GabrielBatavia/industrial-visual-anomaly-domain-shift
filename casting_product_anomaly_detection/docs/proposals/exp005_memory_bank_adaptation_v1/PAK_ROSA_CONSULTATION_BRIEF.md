# BRIEF KONSULTASI BIMBINGAN — PAK ROSA

> **STATUS DOKUMEN:** **`DRAFT PROPOSAL — BELUM DIEKSEKUSI (Menunggu Arahan Pak Rosa & Otorisasi Peneliti)`**  
> **Lingkup Aktif:** Deteksi Anomali Visual Produk Cor (`casting_512x512`, *Simplified PatchCore* beku)  
> **Tujuan Pertemuan:** Meminta keputusan apakah rangkaian eksperimen dicukupkan pada **`EXP001`–`EXP004`** (siap fokus penuh penulisan Bab I–V) atau perlu menambah **`EXP005`** (*Limited-Normal-Sample Memory Bank Adaptation*).

---

## 1. Ringkasan Bukti yang Sudah Selesai & Teraudit (`EXP001`–`EXP004`)

Seluruh eksperimen memakai dataset tunggal resmi `casting_512x512` (1.300 citra: `train` 350 normal, `val` 80 normal, `test` 870 = 89 normal + 781 defek; CC BY-NC-ND 4.0) dengan metode *Simplified PatchCore* (`wide_resnet50_2` beku, `layer2+layer3`, $K=5.000$, 1-NN $L_2$). Evaluasi uji berlabel **diagnostik-eksploratori pada *previously exposed test set***.

| Tahap | Fokus Penelitian | Temuan Utama Teraudit | Status Verifikasi |
| :--- | :--- | :--- | :--- |
| **`EXP001` + Repro + `AUDIT002`** | Baseline normal-only | Pada kondisi bersih (`reference_1.00`): AUROC **0.9973**, FPR **11.24%**, FNR **0.77%**, $\tau_{\text{p95}} = 2.3677$. | Selesai & Imutabel |
| **`EXP002` + `EXP003` + Reanalisis (12 Des 2026)** | Karakterisasi kerapuhan fotometrik (15 kondisi digital) | Pergeseran pencahayaan memicu lonjakan FPR asimetris: (a) non-saturasi `brightness_0.60` $\Delta\text{FPR} = +32.58\text{ pp}$ (CI 95% $[22.47, 42.70]\text{ pp}$) walau AUROC tetap $0.9962$; (b) saturasi *highlight* `brightness_1.25/1.40` meruntuhkan AUROC ke $0.4932 / 0.4254$ (FPR $100\%$). | Selesai (`READY FOR THESIS DRAFTING` studi deskriptif) |
| **`EXP004` (18 Des 2026)** | Mitigasi pra-pemrosesan (`M1–M3`), Ablation (`layer`, `K`, `b=9`), & Latensi/VRAM (`N=1..10`) | • **Mitigasi (15 kond):** `M1` (*global z-score*) turunkan FPR rata-rata **$38.13\% \to 24.42\%$**, AUROC **$0.9055 \to 0.9390$**, FPR bersih **$11.24\% \to 2.25\%$** (FNR $1.15\%$); namun **masih gagal pada saturasi tinggi** (`brightness_1.25` FPR $97.75\%$, `1.40` $100\%$, `contrast_1.30` $93.26\%$). `M2` gagal di gelap (153 fallback di `b=0.60`); `M3` (CLAHE) merusak tekstur (AUROC $0.8700$, FNR $1.57\%$).<br>• **Ablation (9 kond):** `layer3` tunggal paling tahan pergeseran (`B4: M1+layer3+K5000` FPR rata-rata **$24.09\%$**, AUROC **0.9558**, referensi FPR $1.12\%$, FNR $1.79\%$); *density reweighting* `b=9` tidak memperbaiki FPR pasca-kalibrasi ulang $\tau$.<br>• **Latensi/VRAM (tahap-2 PatchCore RoI terisolasi; bukan akurasi YOLO):** `N=10` batched `K=5000`: `M0` **325.84 ms** ($30.69\text{ RoI/s}$, speedup $1.22\times$), `M1` **435.00 ms**; puncak VRAM **716.74 / 932.0 MiB** (aman di RTX 3050 6GB). | **Audit Independen: `PASS WITH NOTES`** *(0/875 file historis berubah, 100/100 SHA-256 cocok; 5 catatan minor dokumentasi teks, seluruh tabel CSV/NPZ valid)* |

---

## 2. Pertanyaan Inti untuk Keputusan Pak Rosa

> **Apakah rangkaian `EXP001`–`EXP004` yang sudah selesai dan teraudit ini sudah cukup kuat untuk lingkup Skripsi S1 (dengan adaptasi *memory bank* 5/10/20 citra normal dicantumkan sebagai *Future Work* di Bab V), ATAU apakah Bapak menyarankan agar `EXP005` dieksekusi terlebih dahulu sebelum finalisasi Bab IV?**

| Pilihan | Cakupan Eksperimen di Skripsi | Kelebihan | Konsekuensi |
| :--- | :--- | :--- | :--- |
| **Opsi A — Cukup `EXP001`–`EXP004` *(Jalur Aman & Fokus Penulisan)*** | `EXP001`–`EXP004` menjadi inti Bab IV; rancangan `EXP005` masuk **Bab V (*Future Work*)**. | Bukti sudah 100% tuntas & teraudit (`PASS WITH NOTES`); mencakup karakterisasi masalah, mitigasi, ablation arsitektur, dan profil latensi/VRAM; jadwal penulisan tidak mundur. | Kegagalan mitigasi di kondisi saturasi tinggi (`brightness_1.25/1.40`, `contrast_1.30`) dijawab secara diagnostik, belum diuji mekanisme adaptasi bank memori. |
| **Opsi B — Tambah `EXP005` *(Adaptasi Memory Bank 5/10/20 Citra)*** | `EXP001`–`EXP005` masuk Bab IV (protokol terisolasi baru di `experiments/006_exp005_...`). | Menguji langsung apakah adaptasi *memory bank* tanpa *retraining* CNN mampu mengatasi kegagalan `M1` pada saturasi tinggi, serta mengukur trade-off FPR vs FNR dan *forgetting*. | Tambahan waktu komputasi (~2–3 jam GPU) + audit QA + revisi naskah (~1–2 hari kerja); tetap bersifat simulasi fotometrik sintetis pada test set terekspos. |

---

## 3. Ringkasan Desain `EXP005` (Sudah Siap Eksekusi Jika Disetujui) & Risiko Jujur

- **Ide Utama:** Memperkaya *memory bank* PatchCore beku dengan sedikit sampel normal ($n \in \{5, 10, 20\}$ citra normal kondisi pencahayaan baru) **tanpa melatih ulang bobot CNN**, membandingkan strategi penambahan anchor (`AD1: K=5512/6024/7048`) vs kompresi anggaran tetap (`AD2: K=5000`) pada 5 kondisi kunci (`brightness_0.60, 1.10, 1.25, 1.40`, `contrast_1.30`).
- **Anti-Leakage Keras:** Sampel $5/10/20$ citra normal diambil ketat dari `train.csv` (dengan uji sensitivitas *disjoint* `validation.csv` 20/60), **0 citra** dari `test.csv`.
- **Evaluasi Ganda Wajib:** Setiap bank adaptasi diuji serentak pada **kondisi target** DAN **`reference_1.00`** (mengukur FPR, **FNR**, AUROC, BA, ukuran bank, latensi, dan VRAM).

**Tiga Risiko / *Trade-off* Penting yang Perlu Dipertimbangkan:**
1. **Risiko Kenaikan FNR (*Over-Permissive Bank*) pada Saturasi Tinggi:** Pada `brightness_1.25/1.40`, piksel terang sudah terpotong (*highlight clipping*) sehingga informasi cacat ikut hilang. Menambah anchor normal jenuh berisiko membuat produk cacat ikut lolos deteksi (FPR turun, tetapi **FNR melonjak**). Protokol `EXP005` sudah memasang *guardrail* otomatis (`FNR > 5%` atau $\Delta\text{FNR} > +2\text{ pp}$ signifikan Holm ditandai *unsafe trade-off*).
2. **Risiko *Forgetting* pada Referensi (`reference_1.00`):** Pada strategi anggaran tetap `K=5000`, sebagian anchor kondisi bersih tergeser sehingga performa pada kondisi normal bersih bisa menurun.
3. **Batas Validitas Eksternal:** Tetap merupakan **simulasi adaptasi fotometrik digital** pada *previously exposed test set* ($n=870$), bukan akuisisi lampu/kamera pabrik fisik baru.

---

## 4. Catatan Keputusan Bimbingan (Diisi Saat Pertemuan)

- **Keputusan `EXP005`:** `[ ]` Opsi A (Cukup `EXP001`–`EXP004`, `EXP005` masuk *Future Work*)  /  `[ ]` Opsi B (Eksekusi `EXP005` sesuai protokol terlampir)
- **Konfirmasi Administratif (Item *Unresolved* di `RESEARCH_SCOPE.md`):**
  - Persetujuan redaksi final **Judul Skripsi**: ___________________________________________
  - Persetujuan final **Rumusan Masalah (RQ)**: ___________________________________________
- **Catatan Tambahan Pak Rosa:** _________________________________________________________
