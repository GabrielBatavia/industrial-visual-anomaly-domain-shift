# Generated visualization artifact inventory

2 December 2026 (Asia/Taipei). Generated assets are isolated teaching/inspection evidence, not replacements for official experiment outputs.

Current generation: `20261202T103127980341Z`. Read `runtime/visualizations/explorer/current.json` to find the active generation; `manifest.json` is its hashed provenance receipt.

Stored traces: 14 over 5 actual images. Original context batches required 416 sample-forwards; only the selected 14 traces were exported. Training/validation use reference pixels only; three test IDs have reference, brightness 0.60, gamma 0.70 and contrast 1.30.

## Per-sample tensor archives

| Actual sample | Split / ground truth | Condition | Archive bytes | Recorded score | Recomputed score | Absolute error |
| --- | --- | --- | ---: | ---: | ---: | ---: |
| `casting_512x512_ok_front_cast_ok_0_5728` | test / normal | reference_1.00 | 8,672,735 | 2.292655 | 2.292655230 | 2.296e-07 |
| `casting_512x512_ok_front_cast_ok_0_5728` | test / normal | brightness_0.60 | 8,620,835 | 2.39947 | 2.399469852 | 1.476e-07 |
| `casting_512x512_ok_front_cast_ok_0_5728` | test / normal | gamma_0.70 | 8,676,163 | 2.34845 | 2.348449945 | 5.455e-08 |
| `casting_512x512_ok_front_cast_ok_0_5728` | test / normal | contrast_1.30 | 8,661,355 | 2.73614 | 2.736140251 | 2.512e-07 |
| `casting_512x512_ok_front_cast_ok_0_1018` | train / normal | reference_1.00 | 8,709,628 | Unavailable | 2.329548120 | Not applicable |
| `casting_512x512_ok_front_cast_ok_0_1082` | validation / normal | reference_1.00 | 8,692,024 | 2.22305 | 2.223051310 | 1.310e-06 |
| `casting_512x512_def_front_cast_def_0_0` | test / defective | reference_1.00 | 8,670,167 | 3.11598 | 3.115979671 | 3.285e-07 |
| `casting_512x512_def_front_cast_def_0_0` | test / defective | brightness_0.60 | 8,666,770 | 3.138577 | 3.138576508 | 4.924e-07 |
| `casting_512x512_def_front_cast_def_0_0` | test / defective | gamma_0.70 | 8,680,175 | 3.161837 | 3.161837101 | 1.010e-07 |
| `casting_512x512_def_front_cast_def_0_0` | test / defective | contrast_1.30 | 8,610,670 | 3.301826 | 3.301826477 | 4.771e-07 |
| `casting_512x512_def_front_cast_def_0_1567` | test / defective | reference_1.00 | 8,522,140 | 2.367642 | 2.367642403 | 4.026e-07 |
| `casting_512x512_def_front_cast_def_0_1567` | test / defective | brightness_0.60 | 8,502,823 | 2.499843 | 2.499843121 | 1.206e-07 |
| `casting_512x512_def_front_cast_def_0_1567` | test / defective | gamma_0.70 | 8,529,517 | 2.383339 | 2.383338690 | 3.102e-07 |
| `casting_512x512_def_front_cast_def_0_1567` | test / defective | contrast_1.30 | 8,492,082 | 3.047938 | 3.047938347 | 3.469e-07 |

Each NPZ stores float32 normalized input, layer2/layer3/aligned-layer3 tensors, 1,024×1,536 descriptors, top-five neighbor rows/distances, raw 32×32 distances and upsampled/smoothed 256×256 maps. Every entry records source SHA-256, artifact SHA-256, dimensions, condition, role, batch membership/chunk size, score comparison and timings.

## Shared artifacts

| File | Purpose | Bytes | SHA-256 |
| --- | --- | ---: | --- |
| `memory.npy` | Exact saved 5,000×1,536 checkpoint memory values | 30,720,128 | `d4297aceb572ddca4add5e6582c5395c5b4308a379ffe5f6ecdf02fad1d102a7` |
| `projection.npz` | Actual randomized PCA axes, mean, coordinates and variance ratios; descriptive only | 54,934 | `b454d756dfc6996a7202ecbbc9315b857f236c65621461d1d23f173144de7b85` |

Generation total (including manifest): 151,538,817 bytes. Cached original pretrained weights are separately copied under `runtime/visualizations/torch/hub/checkpoints/wide_resnet50_2-95faca4d.pth`; SHA-256 `95faca4d11227dddf8633dbb5ff6c8a9003c1aa5b8945c73834b8007b10950b8`.

The original EXP001 checkpoint contains memory and metadata, not an independently trained backbone. The extractor reuses original cached ImageNet-1K V1 weights and the original PatchCore class. Checkpoint SHA-256: `78bd69899967330ea24dce9366a858022adeb7439f51430cf1a0499a3f7f9a8c`. Memory tensor byte SHA-256: `aeeb755bbfa1df5c5ef187525588a9a41e85eee836735f35e4430a95c881cc31`.

## Source/provenance mapping

| Original source | SHA-256 at extraction |
| --- | --- |
| `src/models/patchcore.py` | `ec77a7be4fa5a1a17f1eec391e2e3d24a825374e680c0ec9d42a352d27ccbde2` |
| `scripts/run_exp003_illumination_shift.py` | `1699b3124fb09c9388d71a1141a9b9321b287279f15a8ad9a682b3324e6a1885` |
| `src/dataset/dataset.py` | `28cb0eec3c78644d390273e3070652120c5caeab88e1ddc3e64f3bafa1752c44` |
| `scripts/run_baseline_experiment.py` | `4a4d625da1cf8c9d27cb5f1e3529c9746dcec8464464b240790de321acba9751` |
| `experiments/001_patchcore_baseline/config.yaml` | `0ec2ae0a9dac506656df4c164816267420fa6305f0a28452c12abf648cf4b2e8` |
| `experiments/001_patchcore_baseline/checkpoints/patchcore_model.pt` | `78bd69899967330ea24dce9366a858022adeb7439f51430cf1a0499a3f7f9a8c` |
| `data/splits/split_config.json` | `55a33dac4a417f94de34d872a1ca3b2bd6d60d71c7df5e1447d53448478eadc9` |
| `data/splits/split_verification.json` | `5c18346c663f098015509237e54b9e1b1e8aeefeb3563becac3fd8bb6ebf7831` |
| `experiments/004_illumination_shift_stress_test/checkpoint_provenance.json` | `e542f8010fc401e9cb1962f99ba411dc51bf1e4accff6d163fe3c48d10b27c87` |
| `data/splits/train.csv` | `cbd6cad2d52f8961b3d720bf959370e0b07f63c22df8f0bb374672d13282b99a` |
| `data/splits/validation.csv` | `8ede6c3a02c94edb4fc5261273cc527f622cf5f3655c4ab05625bb14e903a12b` |
| `data/splits/test.csv` | `a6b44e752bbf9187f68705c8649e274a3836bf2f167165fa573ddde99ec11b2f` |

Extractor SHA-256: `d471ced54b7b03aebc0052aaccc7f850c684fdfe753ca2c2b5d1cc0732d00576`. Full configuration, environment, weights, seed, exact frozen threshold, heatmap scale and procedure are in the immutable generation manifest. Source excerpts are exposed through the explicit `/api/explorer/source/{key}` registry.

## Diagnostic history and limitations

| Generation | Status |
| --- | --- |
| `20261202T100349096948Z` | Retained single-sample numerical discrepancy diagnostic |
| `20261202T100709828827Z` | Superseded verified batch-context diagnostic |
| `20261202T103002238699Z` | Aborted/incomplete extraction; no active pointer, never served |
| `20261202T103127980341Z` | Active verified generation |

The single-sample diagnostic changed a near-threshold recorded FN into a recomputed TP. Preserving original batch/order, chunk geometry and flatten-before-slice memory layout resolved the discrepancy. The first attempt at baseline-context capture rejected a mismatched distance layout and never published its partial generation. Official artifacts were not changed.

Feature tensors are selective: arbitrary unextracted image/condition combinations remain unavailable. Historical raw NPZ maps are still readable where present. Coreset-to-source-image/patch indices were never saved, so no authoritative source-image ownership is invented. PCA is not the scoring space. Maps are distance responses, with no pixel-level segmentation ground truth. Near-zero float32 torch.cdist can exhibit cancellation (the verifier reports a training distance of about 0.008735 where float64 arithmetic gives zero); source values are retained, not silently corrected.
