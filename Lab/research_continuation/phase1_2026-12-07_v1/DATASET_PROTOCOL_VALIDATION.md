# Dataset and protocol validation

The preparation stage independently verifies every primary image file against the original manifest SHA-256 (1,300 checked), primary collection membership, unique IDs, split coverage and disjointness, normal-only train/validation, finite scores, all15×870 image-condition keys, unchanged labels and consistency of saved predictions with their saved score/threshold precision.

Original dataset has two collections. Only casting_512x512 (519 normal,781 defective) participates. The other, augmented/excluded collection is not merged into the protocol. The local acquisition/version/license records are preserved under data/manifests and outputs/audit002/kaggle_metadata_evidence.json. Private local visualizations do not authorize redistribution of dataset derivatives.

| Check | Result and qualification |
|---|---|
| Original split | Seed42; train350 normal, validation80 normal, test89 normal+781 defective; unchanged manifests |
| File integrity | All1,300 match manifest SHA-256; this run checks files, not metallurgical identity |
| Exact duplicates | Primary manifest has zero duplicate file/pixel hashes and zero cross-split IDs; validate_dataset.py independently redecodes all 1,300 images and matches their decoded-pixel hashes |
| Near duplicates | All 1,300 pHashes independently recomputed; exhaustive screening of 844,350 primary image pairs at Hamming distance <=4 reproduces all 772 saved candidate pairs. Strong/broad interpretations remain source-review evidence; fifteen strong train-connected normal test candidates are not validated physical IDs |
| Dependence sensitivity | Report metrics excluding those15 as sensitivity, not replacement split; normal strong-component cluster bootstrap is explicitly heuristic |
| Condition pairing | Exactly15 unique conditions,13,050 rows,870 identical IDs and labels in each; reference counted once |
| Model/bank | Same frozen V1 backbone and original bank hash; no fitting or adaptation |
| Calibration | Exact frozen source tau;80 normal validation images only. Never tune using test labels or independently normalize condition scores |
| Preprocessing | Historical float32 transform then clipping/rounding to uint8, PIL resize, ToTensor, ImageNet normalization; original AST-isolated definitions reused |
| Test history | EXP001 test already inspected and informed EXP002/EXP003 questions; continuation remains exploratory |
| Severity | The existing grid is frozen, but parameter distances across families do not encode matched visual severity |
| Visible defect information | Actual examples and clipping fractions can reveal saturation; no expert labels/control isolate information loss or assign defect visibility objectively |

Candidate graph extraction and all analysis identities are recorded in artifacts/input_manifest.json. The detailed historical limitations in REVIEW001 remain outstanding unless explicitly addressed by new evidence. Grouping sensitivity does not make image-IID intervals physically valid, and arbitrary candidate components are not substituted for serial IDs.

Source class annotations are carried forward unchanged. This is not proof that every severe transformed image still contains enough visible defect evidence for a human or model: clipping can erase information. Actual panels and clipping fractions support inspection, while expert visibility ratings and isolated mechanism controls remain unavailable.
