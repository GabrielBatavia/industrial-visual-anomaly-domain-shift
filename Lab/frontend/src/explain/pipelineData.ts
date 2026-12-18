import { flows, type Step } from "./content";

export const EXAMPLE_IMAGE = "casting_512x512_ok_front_cast_ok_0_5728";
export const GRAPH_WIDTH = 1370;
export const GRAPH_HEIGHT = 800;
export type ImageRole = "train" | "validation" | "test";
export type PipelineNode = Step & {
  id: string;
  x: number;
  y: number;
  subtitle: string;
  role?: ImageRole;
  preview: "original" | "input" | "map" | "none";
};
const model = "src/models/patchcore.py";
const threshold = "experiments/001_patchcore_baseline/threshold.json";
const scores =
  "experiments/004_illumination_shift_stress_test/per_image_predictions.csv";
const p = flows.patchcore.steps;
function node(
  id: string,
  x: number,
  y: number,
  title: string,
  subtitle: string,
  step: Omit<Step, "title">,
  role?: ImageRole,
  preview: PipelineNode["preview"] = "input",
): PipelineNode {
  return { ...step, id, x, y, title, subtitle, role, preview };
}
export const pipelineNodes: PipelineNode[] = [
  node(
    "dataset",
    20,
    265,
    "Source dataset",
    "Registered source pixels",
    {
      input: "Primary casting_512x512 collection",
      output: "Recorded image IDs, labels and split assignments",
      action:
        "Decode the actual registered JPEG. The chosen photograph keeps its original identity through the diagram; the source file stays unchanged.",
      why: "Traceability connects the displayed image with saved scores, rather than using a stock illustration.",
      limit:
        "The secondary casting_data collection is excluded from this protocol. Dataset labels are ground truth, not model predictions.",
      source: "data/splits/split_config.json",
    },
    undefined,
    "original",
  ),
  node(
    "split",
    220,
    265,
    "Keep split roles",
    "Fit / calibrate / evaluate",
    {
      ...flows.protocol.steps[0],
      limit:
        "The three branches describe different image sets. A selected test image never enters the memory-bank fit or threshold calibration.",
    },
    undefined,
    "original",
  ),
  node(
    "train",
    390,
    35,
    "Train normals",
    "Memory reference only",
    {
      ...p[0],
      input: "Training-normal images only",
      output: p[0].output,
      action:
        "Apply the recorded baseline preprocessing to training-normal images: PIL Bilinear resize, tensor conversion and ImageNet normalization. No photometric stress is applied to the fit branch.",
    },
    "train",
  ),
  node(
    "train_features",
    580,
    35,
    "Training descriptors",
    "Frozen backbone + pooling",
    {
      ...p[2],
      input: p[1].output,
      action: `${p[1].action} ${p[2].action}`,
      limit:
        "Original experiments did not save every intermediate tensor. Separately extracted, verified traces now expose actual features where available; the input photograph is not an activation map.",
    },
    "train",
  ),
  node(
    "bank",
    770,
    35,
    "Normal memory bank",
    "5,000 × 1,536 retained",
    p[3],
    "train",
    "none",
  ),
  node(
    "validation",
    390,
    190,
    "Validation normals",
    "Same frozen detector",
    {
      ...flows.protocol.steps[2],
      input: "Validation-normal images, preprocessed as in EXP001",
      output: "One saved maximum patch-distance score per validation image",
      action:
        "Extract descriptors with the same frozen backbone and compare them with the training-normal memory bank. Take the maximum raw patch distance for each image.",
    },
    "validation",
  ),
  node(
    "validation_scores",
    580,
    190,
    "Validation scores",
    "Saved calibration inputs",
    {
      ...flows.protocol.steps[2],
      output: "80 saved normal validation scores",
      action:
        "Read the recorded validation_scores.csv values. Their upper tail determines the recorded P95 decision threshold.",
      source: "experiments/001_patchcore_baseline/validation_scores.csv",
    },
    "validation",
    "none",
  ),
  node(
    "threshold",
    770,
    190,
    "Freeze P95 threshold",
    "No test-label tuning",
    flows.protocol.steps[2],
    "validation",
    "none",
  ),
  node(
    "test",
    390,
    350,
    "Test images",
    "Normal + defective",
    {
      ...flows.protocol.steps[3],
      input: "Original held-out test image",
      output: "Original or photometrically shifted query pixels",
      action:
        "Use the recorded test identity. EXP001 evaluates original pixels; EXP003 applies a saved photometric condition to the same image with the detector frozen.",
    },
    "test",
    "original",
  ),
  node(
    "transform",
    580,
    350,
    "Photometric condition",
    "EXP003 or identity",
    flows.stress.steps[1],
    "test",
  ),
  node(
    "resize",
    770,
    350,
    "Prepare model input",
    "Resize + normalize",
    p[0],
    "test",
  ),
  node(
    "backbone",
    960,
    350,
    "Extract features",
    "layer2 + layer3",
    p[1],
    "test",
  ),
  node(
    "descriptors",
    1150,
    350,
    "Align + aggregate",
    "1,024 × 1,536 descriptors",
    p[2],
    "test",
  ),
  node(
    "distance",
    1150,
    510,
    "Patch distances",
    "Exact nearest-neighbor L2",
    p[4],
    "test",
  ),
  node(
    "score",
    960,
    510,
    "Image anomaly score",
    "Maximum raw distance",
    {
      ...p[5],
      output: "One continuous image anomaly score",
      action:
        "Take the maximum of the unsmoothed 32 × 32 nearest-neighbor distance grid. This is the score saved in the prediction CSV, before visualization smoothing.",
      limit:
        "The score is not a probability. CSV values have recorded decimal precision; no distance calculation is executed here.",
      source: scores,
    },
    "test",
  ),
  node(
    "decision",
    770,
    510,
    "Score ≥ threshold?",
    "Frozen decision rule",
    {
      ...p[5],
      input: "Saved score and frozen validation P95 threshold",
      action:
        "The recorded detector predicts defective when the raw maximum distance is at least the threshold. This viewer displays the original saved prediction label, without rethresholding rounded values.",
      limit:
        "A model decision is distinct from ground truth. A normal image may be predicted defective (false positive).",
      source: scores,
    },
    "test",
  ),
  node(
    "normal",
    560,
    470,
    "Predicted normal",
    "No: below threshold",
    {
      ...p[5],
      input: "Score below the frozen threshold",
      output: "Predicted label 0 (normal)",
      action:
        "Read the saved normal prediction. It is a true negative for a ground-truth normal image and a false negative for a ground-truth defective image.",
      why: "A low score means resemblance to the fitted normal reference; it does not prove the physical part is defect-free.",
      source: scores,
    },
    "test",
  ),
  node(
    "defective",
    560,
    610,
    "Predicted defective",
    "Yes: at/above threshold",
    {
      ...p[5],
      input: "Score at or above the frozen threshold",
      output: "Predicted label 1 (defective)",
      action:
        "Read the saved defective prediction. It is a true positive for a ground-truth defective image and a false positive for a ground-truth normal image.",
      why: "Distance from the normal reference can reflect a defect or sensitivity to changed image appearance.",
      source: scores,
    },
    "test",
  ),
  node(
    "map",
    1150,
    680,
    "Visualize distances",
    "Separate from scoring",
    {
      ...p[4],
      input: "Saved raw 32 × 32 distance grid",
      output: "Upsampled and Gaussian-smoothed 256 × 256 visualization",
      action:
        "The historical pipeline upsamples raw distances with bilinear interpolation and smooths them (sigma 4). Where a diagnostic case was saved, open its original panel and raw-map provenance.",
      why: "The visualization helps inspect spatial responses; its smoothed maximum is not the decision score.",
      limit:
        "Only selected diagnostic cases have stored raw maps. These are uncalibrated feature-distance responses, not feature activations, pixel probabilities or validated defect localization.",
      source: model,
    },
    "test",
    "map",
  ),
];

export const pipelineEdges = [
  { d: "M180 305H220" },
  { d: "M350 305H370V75H390" },
  { d: "M350 305H370V230H390" },
  { d: "M350 305H370V390H390" },
  { d: "M550 75H580" },
  { d: "M740 75H770" },
  { d: "M550 230H580" },
  { d: "M740 230H770" },
  { d: "M550 390H580" },
  { d: "M740 390H770" },
  { d: "M930 390H960" },
  { d: "M1120 390H1150" },
  { d: "M1230 430V510" },
  { d: "M1150 550H1120" },
  { d: "M960 550H930" },
  { d: "M770 550H745V510H720" },
  { d: "M770 550H745V650H720" },
  { d: "M1230 590V680" },
  { d: "M930 75H1330V550H1310", dependency: true },
  { d: "M770 75H755V145H660V190", dependency: true },
  { d: "M930 230H940V475H850V510", dependency: true },
];
export function participates(node: PipelineNode, split?: string) {
  return !node.role || node.role === split;
}
export function savedDecision(inspector: any, condition: string) {
  if (!inspector || inspector.image.split !== "test") return null;
  const row = inspector.condition_prediction;
  if (row?.condition_id === condition)
    return {
      score: row.shifted_score,
      prediction: row.shifted_pred,
      originalScore: row.original_score,
      originalPrediction: row.original_pred,
      threshold: row.fixed_threshold,
      source: scores,
    };
  if (
    condition === "reference_1.00" &&
    inspector.image.exp001_predicted_label != null
  )
    return {
      score: inspector.image.exp001_score,
      prediction: inspector.image.exp001_predicted_label,
      originalScore: null,
      originalPrediction: null,
      threshold: null,
      source: "experiments/001_patchcore_baseline/predictions.csv",
    };
  return null;
}
export function outcome(label: string, prediction: number) {
  return label === "normal"
    ? prediction
      ? "FP"
      : "TN"
    : prediction
      ? "TP"
      : "FN";
}
export { threshold as thresholdSource };
