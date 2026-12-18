export type Prediction = {
  image_id: string;
  label: number;
  original_score: number;
  shifted_score: number;
  original_prediction: number;
  shifted_prediction: number;
  original_outcome: string;
  shifted_outcome: string;
};
export function counts(rows: Prediction[], shifted: boolean) {
  const c = { tn: 0, fp: 0, fn: 0, tp: 0 };
  for (const r of rows) {
    const predicted = shifted ? r.shifted_prediction : r.original_prediction;
    c[r.label ? (predicted ? "tp" : "fn") : predicted ? "fp" : "tn"]++;
  }
  const normal = c.tn + c.fp,
    defective = c.fn + c.tp;
  return {
    ...c,
    normal_count: normal,
    defective_count: defective,
    fpr: normal ? c.fp / normal : null,
    fnr: defective ? c.fn / defective : null,
    balanced_accuracy:
      normal && defective ? (c.tn / normal + c.tp / defective) / 2 : null,
  };
}
export function rethreshold(base, threshold: number | null) {
  if (threshold === null) return base;
  const rows: Prediction[] = base.predictions.map((r: Prediction) => {
    const original_prediction = Number(r.original_score >= threshold),
      shifted_prediction = Number(r.shifted_score >= threshold);
    return {
      ...r,
      original_prediction,
      shifted_prediction,
      original_outcome: r.label
        ? original_prediction
          ? "TP"
          : "FN"
        : original_prediction
          ? "FP"
          : "TN",
      shifted_outcome: r.label
        ? shifted_prediction
          ? "TP"
          : "FN"
        : shifted_prediction
          ? "FP"
          : "TN",
    };
  });
  return {
    ...base,
    evidence_type: "exploratory_rethresholding",
    selected_threshold: threshold,
    original: counts(rows, false),
    shifted: counts(rows, true),
    predictions: rows,
  };
}
