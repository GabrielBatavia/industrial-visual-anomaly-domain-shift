// @vitest-environment jsdom
import React from "react";
import { afterEach, describe, expect, it } from "vitest";
import { cleanup, render, screen } from "@testing-library/react";
import { flows } from "../content";
import { pipelineNodes } from "../pipelineData";
import { flowStages, stageKinds } from "./ScientificInspector";
import { methodologyStageMap } from "./MethodologyFlow";
import { bound, CodeExcerpt, Provenance } from "./Visuals";
import { evidencePreviewRoute } from "./MiniEvidencePreview";
afterEach(cleanup);

describe("Scientific inspector coverage and evidence display", () => {
  it("previews baseline, associations and review from their own evidence scopes", () => {
    expect(evidencePreviewRoute("baseline", "brightness_0.60")).toBe(
      "/explain/conditions/reference_1.00",
    );
    expect(evidencePreviewRoute("association", "brightness_0.60")).toBe(
      "/results/exp002",
    );
    expect(evidencePreviewRoute("review", "brightness_0.60")).toBe("/review");
    expect(evidencePreviewRoute("decision", "brightness_0.60")).toBe(
      "/explain/conditions/brightness_0.60",
    );
  });
  it("maps every scientific flow and methodology node to an inspector", () => {
    for (const [name, flow] of Object.entries(flows)) {
      expect(flowStages[name]).toHaveLength(flow.steps.length);
      flowStages[name].forEach((stage) =>
        expect(stageKinds[stage]).toBeTruthy(),
      );
    }
    pipelineNodes.forEach((node) => expect(stageKinds[node.id]).toBeTruthy());
    expect(Object.keys(methodologyStageMap)).toHaveLength(6);
    Object.values(methodologyStageMap).forEach((stage) =>
      expect(stageKinds[stage]).toBeTruthy(),
    );
  });
  it("clamps malformed sample-location controls without replacing missing defaults with zero", () => {
    expect(bound(null, 255, 128)).toBe(128);
    expect(bound("1024", 1023)).toBe(1023);
    expect(bound("-3", 1023)).toBe(0);
    expect(bound("1.9", 1023)).toBe(1);
    expect(bound("nan", 255, 128)).toBe(128);
  });
  it("keeps the five provenance categories explicit", () => {
    render(
      <>
        {["recorded", "recomputed", "derived", "conceptual", "unavailable"].map(
          (kind: any) => (
            <Provenance key={kind} kind={kind} />
          ),
        )}
      </>,
    );
    for (const text of [
      "Recorded experimental artifact",
      "Recomputed from verified implementation",
      "Mathematically derived",
      "Conceptual illustration",
      "Unavailable or not implemented",
    ])
      expect(screen.getByText(text)).toBeTruthy();
  });
  it("highlights source text while keeping markup inert and line numbers accurate", () => {
    const { container } = render(
      <CodeExcerpt
        code={'def f():\n    return "<script>alert(1)</script>"'}
        line={42}
      />,
    );
    expect(container.querySelector("script")).toBeNull();
    expect(container.textContent).toContain("<script>alert(1)</script>");
    expect(container.querySelectorAll(".sci-line-number")[1].textContent).toBe(
      "43",
    );
    expect(container.querySelector(".sci-keyword").textContent).toBe("def");
  });
});
