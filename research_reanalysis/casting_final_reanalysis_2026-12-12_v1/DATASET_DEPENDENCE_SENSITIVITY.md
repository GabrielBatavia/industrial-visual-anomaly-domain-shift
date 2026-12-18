# Sensitivitas terhadap dependensi kandidat

12 Desember 2026, Asia/Taipei. Retrospective exploratory reanalysis; no new inference.

| graph | edges | components | nontrivial | singletons | largest | mixed_label_groups | cross_split_groups | test_groups | train_test_edges | cross_split_edges |
|---|---|---|---|---|---|---|---|---|---|---|
| broad | 772 | 807 | 190 | 617 | 19 | 12 | 74 | 688 | 148 | 310 |
| strong | 63 | 1242 | 48 | 1194 | 4 | 0 | 28 | 861 | 15 | 33 |

| scenario | n_normal | n_defective | candidate_groups | delta_fpr | fpr_ci_low | fpr_ci_high | delta_auroc | auroc_ci_low | auroc_ci_high | invalid_draws |
|---|---|---|---|---|---|---|---|---|---|---|
| S0_full_image | 89 | 781 | 870 | 0.325843 | 0.224719 | 0.426966 | -0.00110777 | -0.00345279 | 0.000920744 | 0 |
| S1_strong_group | 89 | 781 | 861 | 0.325843 | 0.227848 | 0.428571 | -0.00110777 | -0.00345444 | 0.000899943 | 0 |
| S2_broad_group | 89 | 781 | 688 | 0.325843 | 0.220779 | 0.43299 | -0.00110777 | -0.00352326 | 0.000994079 | 0 |
| S3a_strong_exclusion_image | 74 | 781 | 847 | 0.297297 | 0.202703 | 0.405405 | -0.00091705 | -0.00346057 | 0.00136692 | 0 |
| S3b_broad_exclusion_image | 25 | 746 | 630 | 0.32 | 0.16 | 0.52 | 0.00155496 | -0.00128686 | 0.00536193 | 0 |
| S4a_strong_exclusion_group | 74 | 781 | 847 | 0.297297 | 0.196721 | 0.407895 | -0.00091705 | -0.003502 | 0.00127723 | 0 |
| S4b_broad_exclusion_group | 25 | 746 | 630 | 0.32 | 0.148148 | 0.5 | 0.00155496 | -0.00126711 | 0.00568654 | 0 |

pHash source=bilinear32,DCT64-bit,median AC,threshold distance<=4. Dataset_manifest saved pHashes discreen ulang844350 pairs dan menghasilkan772. PHashes/pixels langsung sudah diperiksa pada reassessment12Des; hash source/data dijaga sekarang. Strong=63 exact saved manual classifications; broad=semua772 reviewed edges. Tidak ada similarity threshold yang disetel berdasarkan performa.

Graph dibuat pada1300 IDs lengkap; connected components mencakup singleton dan transitive chaining. Summary memuat mixed-label dan split-spanning groups. Secondary MAE256,SSIM,rotation SSIM,backbone cosine berada pada near_duplicate_review.csv; nilai tersebut bukan serial IDs. Mixed-label groups tetap utuh saat cluster sampling, bukan dibelah secara naive menurut kelas.

S0 image bootstrap full. S1/S2 whole strong/broad component bootstrap full. S3a/S3b mengecualikan test yang komponennya connected ke train, lalu image bootstrap. S4a/S4b cluster bootstrap setelah eksklusi. Sampling G clusters dengan replacement mempertahankan pairing; semua test images di cluster memperoleh multiplicity sama, kelas dapat bervariasi. Estimand rate dihitung sebagai ratio total gambar, bukan mean tiap-cluster rates. Variasi denominator dan degeneracy dilaporkan. Group proxy bukan physical sampling truth.

Eksklusi strong menghapus15 normal; broad menghapus64 normal+35 defective. Broad retention25 normal membuat estimasi kurang presisi. Semua delta FPR observed tetap positif; lihat interval per skenario sebelum menafsir besarnya. Broad graph dapat menyatukan produk berbeda, dan robustness terhadap graph tidak membuktikan bebas dependensi tersembunyi. Exclusion bukan clean retrain atau untouched holdout. Tidak ada practical margin industri yang dibuat.

![Groups](figures/13_group_sizes.png)
![Cross split](figures/14_cross_split_candidates.png)
![Effects](figures/15_scenario_effect_stability.png)
![Retention](figures/16_sample_retention.png)
