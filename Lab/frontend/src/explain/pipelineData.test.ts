import { describe, expect, it } from "vitest";
import {
  outcome,
  participates,
  pipelineNodes,
  savedDecision,
} from "./pipelineData";

describe("Pipeline evidence roles", () => {
  it("never routes a test photograph through fit or calibration", () => {
    const active = pipelineNodes.filter((n) => participates(n, "test"));
    expect(active.map((n) => n.id)).toContain("distance");
    expect(
      active.some((n) => n.role === "train" || n.role === "validation"),
    ).toBe(false);
    expect(
      participates(
        pipelineNodes.find((n) => n.id === "bank"),
        "train",
      ),
    ).toBe(true);
  });
  it("uses recorded predictions even when rounded score comparison would differ", () => {
    const inspector = {
      image: { split: "test", ground_truth_class: "normal" },
      condition_prediction: {
        condition_id: "brightness_0.60",
        shifted_score: 2.367706,
        fixed_threshold: 2.367706,
        shifted_pred: 0,
        original_pred: 0,
      },
    };
    const saved = savedDecision(inspector, "brightness_0.60");
    expect(saved.prediction).toBe(0);
    expect(outcome("normal", saved.prediction)).toBe("TN");
    expect(savedDecision(inspector, "gamma_0.70")).toBeNull();
  });
  it("does not assign test predictions to training or calibration images", () => {
    for (const split of ["train", "validation"])
      expect(
        savedDecision(
          { image: { split, exp001_predicted_label: 1 } },
          "reference_1.00",
        ),
      ).toBeNull();
  });
  it("falls back only to actual baseline predictions for original pixels", () => {
    const inspector = {
      image: { split: "test", exp001_score: 2.5, exp001_predicted_label: 1 },
    };
    expect(savedDecision(inspector, "reference_1.00").source).toMatch(
      /\/predictions.csv$/,
    );
    expect(savedDecision(inspector, "gamma_0.70")).toBeNull();
    expect(outcome("normal", 1)).toBe("FP");
    expect(outcome("defective", 0)).toBe("FN");
  });
});
