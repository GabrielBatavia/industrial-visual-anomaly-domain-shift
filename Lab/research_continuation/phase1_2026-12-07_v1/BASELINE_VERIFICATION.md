# Baseline implementation verification

Classification: **modified PatchCore-style feature nearest-neighbor detector**, retaining the project's established name **Simplified PatchCore**. It is not a faithful reproduction of all operations in the paper or official code. Neither its name nor its implementation is silently replaced.

| Component | Actual local implementation and code evidence | Implication |
|---|---|---|
| Backbone | src/models/patchcore.py __init__: wide_resnet50_2, IMAGENET1K_V1, eval, requires_grad=False | Target bank fitting is normal-only; historical ImageNet pretraining was supervised |
| Layers | extract_patch_features: layer2 (512 channels,32×32), layer3 (1,024 channels,16×16) for input256 | Both are mid-level convolutional feature maps, not image classification logits |
| Preprocessing | src/dataset/dataset.py; EXP003 ShiftedTestDataset: PIL RGB resize256 bilinear, no center crop, ImageNet normalization | Preserve original numerical ordering; do not mix float-resize and uint8/PIL paths |
| Aggregation | layer3 bilinear alignment to32×32, channel concatenation then AvgPool2d(3,stride1,padding1), default count_include_pad=True | Local concat/pool differs materially from official unfold/MeanMapper/Aggregator feature construction |
| Descriptors | 1,024 aligned patches ×1,536 dimensions per image | A spatial mean is only a visualization proxy; drift is measured per corresponding patch before pooling over observations |
| Bank | fit_memory_bank:350 normal training images →358,400 descriptors | No defective target images fitted; no new bank built here |
| Coreset | _minimax_greedy_coreset: Gaussian projection128, seeded greedy farthest-first selection, fixed target_capacity5,000 | Effective ratio≈1.395%, not nominal10%; greedy is not an exact global optimum. Full-dimensional selected vectors retained for inference |
| Nearest neighbor | predict and EXP003 score_batch_fast: exact torch.cdist(p=2), minimum over frozen bank | Euclidean L2, not squared FAISS L2. No density-reweighting b=9. Numerical scales cannot be substituted |
| Image score | Maximum over1,024 nearest-bank patch distances | A single spatial extreme can move score; global mean descriptor is not the decision statistic |
| Decision | score≥frozen source P95 threshold; recorded labels preserved | P95 of80 validation normals does not guarantee5% unseen FPR; saved CSV precision and exact provenance differ |
| Maps | Raw32×32 distances, bilinear upsampling, Gaussian sigma4; shared validation range[1.17,3.79] | Neither a probability map nor pixel accuracy. New gallery raw-grid panels are explicitly labeled, with no pixel GT |
| Loader | Historical checkpoint stores metadata/bank, not full backbone weights; original load_checkpoint uses unrestricted load and does not reconstruct hooks | Continuation uses weights_only=True and verifies actual bank bytes plus separately cached backbone file; no checkpoint format change |
| Numerical context | EXP003 batch32, full flatten before cdist chunks2048; baseline predict batch16/chunks1024 | New extraction preserves EXP003 test context. Prior teaching extraction documented near-threshold flips when context changed |

Primary methodological references accessed 7 December 2026: [Roth et al., method and appendix](https://arxiv.org/html/2106.08265v2), [author implementation](https://github.com/amazon-science/patchcore-inspection/blob/main/src/patchcore/patchcore.py). The paper includes local aggregation, coreset memory and reweighted scoring. The current official implementation uses its own patchification/alignment/aggregation and scorer path; paper and code should not be treated as identical. The local protected snapshots independent_review/literature/patchcore_official.py, patchcore_common.py and patchcore_sampler.py preserve prior comparison evidence. Current online code is supplementary, not a pinned replacement dependency.

## Identity and clean baseline

Checkpoint SHA-256:78bd69899967330ea24dce9366a858022adeb7439f51430cf1a0499a3f7f9a8c. Bank tensor-byte SHA-256:aeeb755bbfa1df5c5ef187525588a9a41e85eee836735f35e4430a95c881cc31. V1 cached weights SHA-256:95faca4d11227dddf8633dbb5ff6c8a9003c1aa5b8945c73834b8007b10950b8. Exact threshold:2.3677060484886168. These are separate identities, not a claim that the historical checkpoint stored every dependency.

BASELINE_RESULTS.csv distinguishes independently recomputed metrics from the five-decimal EXP001 CSV and six-decimal EXP003 reference. Their recorded labels match. Quantitative curve/metric rounding discrepancies remain source-specific; no historical result is overwritten or condition-normalized. Raw reused per-image values and labels are preserved in artifacts/SAVED_PER_IMAGE_SCORES.csv and remain traceable to the protected CSV.
