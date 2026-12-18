# Dataset dependence

Independently reconstructed undirected components from reviewed pairs, including all 1,300 primary IDs as possible singleton nodes. Test-only saved membership partitions, component sizes and train-connectivity reproduce exactly. This checks graph bookkeeping; Phase 1 already independently reproduced all 772 pHash candidates by exhaustive comparisons.

| graph | edges | components | nontrivial_components | largest_component | cross_split_components | cross_split_edges | train_test_edges | cross_label_edges | train_connected_test | train_connected_normal_test | normal_test_groups |
|---|---|---|---|---|---|---|---|---|---|---|---|
| all_phash_candidates | 772 | 807 | 190 | 19 | 74 | 310 | 148 | 50 | 99 | 64 | 75 |
| strong_candidates | 63 | 1242 | 48 | 4 | 28 | 33 | 15 | 0 | 15 | 15 | 87 |


The broad graph includes 50 cross-label edges; similar geometry can connect distinct components, so a transitive similarity component is not automatically a component identity. The strong graph uses the existing review's exact classification, not a new threshold selected from detector performance. Candidate labels are preserved. Broad exclusion leaves 25 normal and 746 defective test images; strong exclusion leaves 74 normal and 781 defective. The small broad normal denominator makes its sensitivity estimate especially uncertain.

| condition_id | graph | removed | n_normal | n_defective | auroc | fpr | fnr | balanced_accuracy |
|---|---|---|---|---|---|---|---|---|
| reference_1.00 | strong_candidates | 15 | 74 | 781 | 0.997093 | 0.135135 | 0.00768246 | 0.928591 |
| reference_1.00 | all_phash_candidates | 99 | 25 | 746 | 0.995174 | 0.16 | 0.00670241 | 0.916649 |
| brightness_0.60 | strong_candidates | 15 | 74 | 781 | 0.996176 | 0.432432 | 0.00256082 | 0.782503 |
| brightness_0.60 | all_phash_candidates | 99 | 25 | 746 | 0.996729 | 0.48 | 0.00268097 | 0.75866 |
| brightness_1.10 | strong_candidates | 15 | 74 | 781 | 0.876423 | 0.459459 | 0.00640205 | 0.767069 |
| brightness_1.10 | all_phash_candidates | 99 | 25 | 746 | 0.823271 | 0.52 | 0.00536193 | 0.737319 |
| brightness_1.40 | strong_candidates | 15 | 74 | 781 | 0.457937 | 1 | 0 | 0.5 |
| brightness_1.40 | all_phash_candidates | 99 | 25 | 746 | 0.501769 | 1 | 0 | 0.5 |
| contrast_1.30 | strong_candidates | 15 | 74 | 781 | 0.861716 | 1 | 0 | 0.5 |
| contrast_1.30 | all_phash_candidates | 99 | 25 | 746 | 0.792225 | 1 | 0 | 0.5 |


Inspection of all 1,300 primary JPEGs finds 0 with EXIF entries. The manifest records file names, hashes, labels, image measurements and split-related IDs, but no serial, acquisition-session, exposure or physical-component identity. JPEG/JFIF information is not a part ID. Filename numeric tokens are not promoted to serial numbers. Missing embedded metadata does not prove that a source-side capture ledger never existed.

Old DATASET_SOURCE.md makes stronger claims about a stable overhead LED, staging surface and uncompressed originals. Those statements are not established by the available acquisition evidence; the independent review explicitly disputes them. Preserve the old document as history and do not use it as verified camera metadata. The download manifest establishes Kaggle version 2 archive/file provenance, not component independence.

The available augmented casting_data collection is excluded historical material, not a new independent domain. Other local MVTec experiments concern other object categories and do not establish a casting holdout. The [ORAIL dataset README](https://github.com/orail-inha/Casting-impeller-dataset), checked 7 December 2026, links its annotated data to the same Kaggle source; independence is not established and no dataset was downloaded or merged. This is a review of identified project sources, not an exhaustive inventory of every disk/account.
