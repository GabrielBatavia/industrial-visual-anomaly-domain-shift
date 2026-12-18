export type Step = {
  title: string;
  input: string;
  output: string;
  action: string;
  why: string;
  limit: string;
  source: string;
  location?: string;
};
const model = "src/models/patchcore.py";
const stress = "scripts/run_exp003_illumination_shift.py";
export const flows: Record<
  string,
  { title: string; question: string; steps: Step[] }
> = {
  patchcore: {
    title: "Simplified PatchCore",
    question: "How does an image become a distance score and a decision?",
    steps: [
      {
        title: "Prepare the image",
        input: "512 × 512 source JPEG",
        output: "3 × 256 × 256 normalized model input",
        action:
          "Resize with PIL Bilinear, convert to tensor and apply ImageNet channel normalization. There is no center crop in the local baseline.",
        why: "Preprocessing defines the values seen by the frozen backbone. Changing resize or operator order changes the comparison.",
        limit: "The image preview is not a computed neural feature map.",
        source: "src/dataset/dataset.py",
        location: "dataset preprocessing",
      },
      {
        title: "Extract frozen features",
        input: "Normalized model input",
        output: "layer2: 512 × 32 × 32; layer3: 1,024 × 16 × 16",
        action:
          "WideResNet50-2 uses pretrained ImageNet-1K V1 weights in eval mode. Hooks retain layer2 and layer3 features.",
        why: "The representation comes from pretraining; local fitting does not update backbone weights.",
        limit:
          "Normal-only describes target-data fitting, not an absence of supervised pretraining.",
        source: model,
        location: "__init__, extract_patch_features",
      },
      {
        title: "Align and aggregate",
        input: "Two spatial feature grids",
        output: "1,024 patch descriptors, each 1,536-dimensional",
        action:
          "Bilinearly upsample layer3 to 32 × 32, concatenate channels, then apply 3 × 3 AvgPool2d with stride 1 and padding 1.",
        why: "Each descriptor combines multiscale context. Grid cells are feature locations, not validated physical defect regions.",
        limit:
          "This differs from the official repository's per-layer patchification and adaptive pooling.",
        source: model,
        location: "extract_patch_features",
      },
      {
        title: "Build normal memory (fit branch)",
        input: "350 training-normal images × 1,024 descriptors",
        output: "5,000 retained 1,536-dimensional descriptors",
        action:
          "Collect 358,400 descriptors. A 128-dimensional random projection supports greedy coreset selection; retained descriptors remain in the original feature dimension.",
        why: "A compact reference set represents observed normal appearance. Capacity 5,000 overrides the nominal ratio of 0.1 (effective ratio about 1.395%).",
        limit:
          "This stage describes the saved fit. Lab does not rerun it; test/defective images do not build the bank.",
        source: model,
        location: "fit_memory_bank",
      },
      {
        title: "Compare with memory (evaluation branch)",
        input: "Query patch descriptors + frozen memory",
        output: "32 × 32 patch-distance grid",
        action:
          "Compute exact nearest-neighbor Euclidean L2 distances using chunked torch.cdist(p=2). Each query patch takes its closest stored descriptor.",
        why: "Large distances mean deviation from the learned normal reference, rather than a calibrated probability of a physical defect.",
        limit:
          "No feature extraction or nearest-neighbor search is executed by this explainer.",
        source: model,
        location: "predict",
      },
      {
        title: "Score, then decide",
        input: "Patch-distance grid + validation threshold",
        output: "Maximum patch distance → predicted normal or defective",
        action:
          "The image score is the maximum unsmoothed patch distance. Compare it with the frozen validation P95 threshold. Separately upsample/smooth maps for visualization.",
        why: "Ranking uses continuous scores; an operational decision also needs a threshold. A smoothed map maximum is not the image-score definition.",
        limit:
          "No paper-style density reweighting is applied locally. Heatmaps are not probabilities or validated localization.",
        source: model,
        location: "predict",
      },
    ],
  },
  protocol: {
    title: "Normal-only protocol",
    question:
      "Which data can fit the model, choose the threshold, and evaluate performance?",
    steps: [
      {
        title: "Fix identities and splits",
        input: "1,300 primary images",
        output: "350 train / 80 validation / 870 test",
        action:
          "Keep the recorded split and image IDs fixed. The test set contains 89 normal and 781 defective images.",
        why: "Separating roles prevents choosing a favorable model/threshold using evaluation labels.",
        limit:
          "No exact duplicates detected is weaker than physical independence; strong similarity candidates remain.",
        source: "data/splits/split_config.json",
      },
      {
        title: "Fit only on training normals",
        input: "350 normal images",
        output: "Frozen memory bank",
        action:
          "Use training-normal descriptors for the memory reference, with pretrained backbone weights fixed.",
        why: "This is one-class/reference modeling, not supervised fitting on normal-versus-defective target labels.",
        limit:
          "Pretrained ImageNet weights still carry supervised representation learning.",
        source: model,
      },
      {
        title: "Calibrate on validation normals",
        input: "80 validation-normal scores",
        output: "Saved 95th-percentile threshold",
        action:
          "Use the documented linear-interpolation P95 procedure. Do not select this threshold from the 870 test labels.",
        why: "A nominal 5% validation tail is a design choice; it is not a guarantee of 5% future false alarms.",
        limit:
          "Only 80 calibration samples and 89 test normals imply appreciable uncertainty.",
        source: "experiments/001_patchcore_baseline/threshold.json",
      },
      {
        title: "Evaluate once, interpret honestly",
        input: "Frozen model + threshold + 870 test images",
        output: "Saved ranking metrics and confusion counts",
        action:
          "Evaluate normal and defective test images. Preserve saved results and report class denominators.",
        why: "High AUROC and low false-negative rate answer different questions from false-positive burden.",
        limit:
          "Repeated later inspection of this test set makes EXP002/EXP003 exploratory, not a fresh confirmation.",
        source:
          "independent_review/reports/INDEPENDENT_SCIENTIFIC_REVIEW_ID.md",
      },
    ],
  },
  stress: {
    title: "EXP003 stress test",
    question:
      "What changes, and what stays fixed, in a paired photometric test?",
    steps: [
      {
        title: "Freeze the reference",
        input: "EXP001 bank, preprocessing, threshold and test IDs",
        output: "One reference condition",
        action:
          "Retain the saved model and threshold; verify the reference path reproduces the intended baseline preprocessing.",
        why: "A paired comparison needs the same source image and detector on both sides.",
        limit:
          "Lab reads the saved outputs; it does not rerun reference inference.",
        source: stress,
      },
      {
        title: "Transform original pixels",
        input: "Decoded 512 × 512 pixels normalized to [0,1]",
        output: "Brightness, gamma or mean-centered contrast pixels",
        action:
          "Apply one recorded family/parameter to float32 values before clipping, rounding to uint8 and PIL Bilinear model resize.",
        why: "The operator order matters. Contrast pivots around that source image's mean, while gamma is nonlinear.",
        limit:
          "Digital transforms are not measured physical lighting conditions, and families are not severity matched.",
        source: stress,
        location:
          "apply_illumination_shift, ShiftedTestDataset / FastShiftedDataset",
      },
      {
        title: "Use the same detector",
        input: "870 images per condition",
        output: "15 unique conditions × 870 = 13,050 saved rows",
        action:
          "Use the frozen memory bank and decision threshold for all conditions. Parameter 1.00 is one shared reference, not three independent evaluations.",
        why: "Changes describe sensitivity to input perturbation rather than refitting to each transformed distribution.",
        limit:
          "These are repeated conditions on 870 IDs, not 13,050 independent industrial parts.",
        source:
          "experiments/004_illumination_shift_stress_test/per_image_predictions.csv",
      },
      {
        title: "Compare paired outcomes",
        input: "Original/shifted scores and predictions for the same ID",
        output:
          "Score deltas, threshold crossings, AUROC, FPR/FNR and saved intervals",
        action:
          "Separate class ranking from fixed-threshold decision transfer. Use saved paired statistics with their reported precision and interpretation limits.",
        why: "Both classes can shift above a fixed threshold even when their relative ranking remains good.",
        limit:
          "A transform bundles intensity, contrast, clipping and quantization effects. It does not isolate a single causal mechanism.",
        source:
          "independent_review/reports/INDEPENDENT_SCIENTIFIC_REVIEW_ID.md",
      },
    ],
  },
  research: {
    title: "Research progression",
    question: "Why are EXP001, EXP002 and EXP003 different investigations?",
    steps: [
      {
        title: "EXP001: establish a baseline",
        input: "Normal-only fit/calibration and held-out test roles",
        output: "Saved detector, threshold, scores and baseline metrics",
        action:
          "Ask whether this frozen detector separates classes on the original historical test split.",
        why: "Establishes the reference behavior that later investigations compare against.",
        limit:
          "Strong baseline discrimination does not establish robustness to a changed image distribution.",
        source: "experiments/001_patchcore_baseline/metrics.json",
      },
      {
        title: "AUDIT002: examine integrity",
        input: "Baseline artifacts and dataset evidence",
        output: "Reproduction/provenance, similarity and visualization review",
        action:
          "Inspect reproduction and preprocessing, candidate overlap, heatmap scaling and implementation identity.",
        why: "Trustworthy comparisons depend on knowing what actually ran and what data it used.",
        limit:
          "Candidate similarity is not physical object identity; source evidence and later reviewer corrections remain distinct.",
        source: "outputs/audit002/AUDIT002_FINAL_REPORT_ID.md",
      },
      {
        title: "EXP002: observe associations",
        input: "Saved image statistics and anomaly scores",
        output: "Class-wise/within-class photometric associations",
        action:
          "Ask whether intensity/contrast differ across classes and correlate with scores.",
        why: "Suggests questions for a controlled paired digital perturbation test.",
        limit:
          "Association is not acquisition-batch causation. The high-intensity pixel subset is not a validated foreground mask.",
        source: "experiments/003_photometric_bias_analysis/EXP002_REPORT_ID.md",
      },
      {
        title: "EXP003: perturb the same images",
        input: "Frozen detector and identical source IDs",
        output: "Paired score and decision changes",
        action:
          "Change one defined synthetic transformation family/parameter while preserving detector and threshold.",
        why: "Tests ranking and decision stability across these specified digital conditions.",
        limit:
          "The already-inspected test set remains exploratory; do not call this physical factory-lighting generalization.",
        source:
          "experiments/004_illumination_shift_stress_test/condition_metrics.csv",
      },
      {
        title: "Review before any next experiment",
        input: "Measurements, implementation and primary literature",
        output: "Corrected claims and explicit human decisions",
        action:
          "Use the independent findings to separate supported observations from causal hypotheses and future work.",
        why: "A successful run is not scientific verification or authorization for a mitigation experiment.",
        limit: "EXP004 remains unauthorized. This interface launches nothing.",
        source: "independent_review/reports/THESIS_READINESS_ASSESSMENT_ID.md",
      },
    ],
  },
};

export const facets = [
  {
    id: "representation",
    title: "Representation",
    question:
      "Are the local patch descriptors constructed exactly like the official method?",
    paper:
      "The paper defines locally aggregated, multiscale pretrained patch features.",
    official:
      "The repository patchifies each layer with unfold, aligns patch grids, and applies MeanMapper/Aggregator adaptive_avg_pool1d to form embeddings.",
    local:
      "The local path first bilinearly upsamples layer3, concatenates layer2+layer3, then applies AvgPool2d. It retains 1,536-dimensional descriptors.",
    meaning:
      "Related memory-based ideas do not make the feature construction identical. Report this implementation as Simplified PatchCore.",
    source: model,
  },
  {
    id: "memory",
    title: "Memory and coreset",
    question: "Does coreset_ratio=0.1 mean 10% was actually retained here?",
    paper:
      "A representative coreset reduces the normal patch memory while aiming to cover its feature distribution.",
    official:
      "The selected sampler and sampling percentage determine the retained reference. Embedding dimensions and sampler are configuration choices.",
    local:
      "target_capacity=5,000 overrides the ratio: 5,000 of 358,400 descriptors, about 1.395%. The 128-dimensional projection supports selection, not the final distance space.",
    meaning:
      "Distinguish configured defaults from the effective recorded bank. No coreset selection is executed in this view.",
    source: model,
  },
  {
    id: "scoring",
    title: "Distance and image score",
    question:
      "Do paper, official code and local scores have the same numerical meaning?",
    paper:
      "The paper describes a nearest-patch image score with a neighborhood-based density reweighting term.",
    official:
      "The inspected default path uses FAISS IndexFlatL2 squared distances, nearest-neighbor aggregation and a max patch image score. It does not implement the paper's density reweighting in that default path.",
    local:
      "torch.cdist(p=2) supplies Euclidean L2 distances; the maximum nearest-patch distance is the image score, without density reweighting.",
    meaning:
      "Squared and unsquared distance are not numerically interchangeable thresholds. Do not claim the official default performs the paper's reweighting or reuse its score scale.",
    source: model,
  },
  {
    id: "decisions",
    title: "Decision and localization",
    question: "Is an image decision the same as a bright smoothed pixel?",
    paper:
      "The paper discusses both image detection and segmentation evaluation. A method's benchmarking protocol is not the local calibration rule.",
    official:
      "The repository constructs resized/smoothed segmentation maps separately from image scores. Threshold/evaluation behavior depends on the configured evaluation path.",
    local:
      "A P95 threshold from 80 validation normals is applied to the maximum raw patch distance. Display maps are resized/smoothed using a saved scale, not calibrated pixel probabilities.",
    meaning:
      "A smoothed map maximum can be below the image threshold while the unsmoothed image score exceeds it. Pixel defect localization is not validated by the image-label benchmark.",
    source: model,
  },
];
