# Matriks klaim dan bukti

12 Desember 2026, Asia/Taipei.

Status mengetahui/menduga/belum terbukti/dibantah mengikuti baris di bawah. Klaim terverifikasi menyebut lingkup, bukan seluruh eksperimen.

| Klaim | Bukti | Status verifikasi | Batas | Interpretasi defensibel | Sisa kerja |
|---|---|---|---|---|---|
| Baseline ranking tinggi | recomputed_metrics.csv; EXP001 predictions | VERIFIED saved scores | Satu split, bukan population estimate | Ranking tinggi pada sampel historis | Cantumkan FPR dan denominator |
| AUROC stabil tidak menjamin fixed-threshold stability | Brightness.60 AUC.996231 FPR39/89 | VERIFIED | Tidak equivalence test dan fenomena umum sudah dikenal | Ranking/decision empirically diverge | Jangan mengklaim hukum baru |
| 1.300 files dan772 pairs | dataset_verification.json | VERIFIED file/pixel/phash recomputation | Tidak physical identities | No detected exact duplicates; candidates exist | Ledger jika ingin claim component independence |
| Tidak ada leakage sama sekali | Split hashes dan candidates | NOT ESTABLISHED | Repeated components belum diketahui | No exact duplicate leakage detected | Hapus guaranteed zero leakage |
| Hard clipping perlu bagi semua FP inflation | Dark.60 newFP29 dan hard clip0 | CONTRADICTED for observed digital stimuli | Tidak menyimpulkan semua jenis clipping tidak relevan | Clipping not necessary here | Tidak perlu kontrol baru untuk falsifikasi terbatas |
| A+B menjelaskan mekanisme fisik | stored_grid_verification.json | INVALID FOR A SPECIFIC CLAIM | Algebraic coupling; stimuli covary | Extreme selection computational contribution | Gunakan computational diagnostic wording |
| Feature/layer drift terkait skor | Phase1 FEATURE_DRIFT_RESULTS; DRIFT_SCORE_ASSOCIATIONS | EXPLORATORY association | Tidak intervention feature causal, PCA lossy | Respons internal terukur | Tidak perlu inferensi baru untuk bounded description |
| Robust top-k memperbaiki pipeline | Phase2 NEXT_PHASE_RECOMMENDATION | INCONCLUSIVE / not tested | Tidak validation/holdout efficacy | Hipotesis intervensi | Protokol baru jika kelak disetujui |
| Physical illumination robustness | Digital-only EXP003/Phase2 | NOT ESTABLISHED | No acquisition intervention | Digital stress response | Butuh akuisisi fisik hanya jika klaim diperluas |
| Foreground terisolasi / localization valid | EXP002 statistics; independent technical/method review | INVALID FOR A SPECIFIC CLAIM | Mask memasukkan latar; tidak ground truth cacat | High-intensity subset diagnostic | Jangan jadikan foreground/localization contribution |
| Official PatchCore behavior terwakili | Local model source vs official code | NOT ESTABLISHED | Operator deskriptor dan skala berbeda | Simplified PatchCore case study | Reference comparator conditional on broader RQ |
| Ada untouched confirmation dalam dataset primer | Exposure history dan split | NOT ESTABLISHED | Seluruh primer audited; test inspected | Existing continuation exploratory | Resplit bukan konfirmasi baru |
| MVTec ANOVA melemahkan active casting | Root corrected scope | INVALID FOR A SPECIFIC CLAIM | Tidak ada dependency eksperimen yang relevan | Historical local track excluded | Jangan pakai temuan itu untuk casting verdict |

Source paths lengkap terdapat di ACTIVE_EXPERIMENT_INVENTORY.md, VERIFIED_FINDINGS.md dan source_inventory.json; tidak ada inference baru. Angka per claim berasal dari source tables atau output verifikasi yang disebut.
