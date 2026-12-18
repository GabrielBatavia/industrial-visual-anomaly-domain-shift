import { describe, it, expect } from "vitest";
import { counts, rethreshold, Prediction } from "./decisions";
import { flows, facets } from "./content";
describe("Explainability semantics", () => {
  const rows: Prediction[] = [
    {
      image_id: "software-test-normal",
      label: 0,
      original_score: 2,
      shifted_score: 3,
      original_prediction: 0,
      shifted_prediction: 1,
      original_outcome: "TN",
      shifted_outcome: "FP",
    },
    {
      image_id: "software-test-defective",
      label: 1,
      original_score: 4,
      shifted_score: 5,
      original_prediction: 1,
      shifted_prediction: 1,
      original_outcome: "TP",
      shifted_outcome: "TP",
    },
  ];
  const base = {
    predictions: rows,
    ranking: { condition_auroc: 1 },
    vulnerable_normals: [],
    original: counts(rows, false),
    shifted: counts(rows, true),
  };
  it("preserves recorded labels and does not mutate source data", () => {
    expect(rethreshold(base, null)).toBe(base);
    const scenario = rethreshold(base, 4.5);
    expect(scenario.shifted.fp).toBe(0);
    expect(scenario.original.fn).toBe(1);
    expect(scenario.ranking).toEqual(base.ranking);
    expect(base.predictions).toEqual(rows);
    expect(base.shifted.fp).toBe(1);
  });
  it("uses at-or-above threshold and keeps class denominators distinct", () => {
    const d = rethreshold(base, 3);
    expect(d.shifted.fp).toBe(1);
    expect(d.shifted.normal_count).toBe(1);
    expect(d.shifted.defective_count).toBe(1);
    expect(d.shifted.fpr).toBe(1);
    expect(d.shifted.fnr).toBe(0);
  });
  it("does not invent a rate when a class is absent", () => {
    expect(counts(rows.slice(0, 1), true).fnr).toBe(null);
    expect(counts([], true).fpr).toBe(null);
  });
  it("all four flows expose input, output, rationale, limits and actual source references", () => {
    expect(Object.keys(flows)).toHaveLength(4);
    for (const f of Object.values(flows))
      for (const s of f.steps)
        for (const key of [
          "input",
          "output",
          "action",
          "why",
          "limit",
          "source",
        ])
          expect(s[key].length).toBeGreaterThan(5);
    expect(facets.find((f) => f.id === "scoring").official).toContain(
      "squared",
    );
  });
});
