import { useEffect, useState } from "react";
import { FlowScientificInspector } from "./ScientificInspector";
import { MiniEvidencePreview } from "./MiniEvidencePreview";

export const methodologyStageMap = {
  meth_01_acquisition_split: "split",
  meth_02_preprocessing: "transform",
  meth_03_feature_construction: "backbone",
  meth_04_coreset: "bank",
  meth_05_scoring_calibration: "threshold",
  meth_06_statistical_evaluation: "robustness",
};
const operations = {
  meth_01_acquisition_split: ["split"],
  meth_02_preprocessing: ["transform", "resize"],
  meth_03_feature_construction: ["backbone", "descriptors"],
  meth_04_coreset: ["bank"],
  meth_05_scoring_calibration: [
    "threshold",
    "distance",
    "score",
    "map",
    "decision",
  ],
  meth_06_statistical_evaluation: [
    "robustness",
    "baseline",
    "association",
    "review",
  ],
};
export function MethodologyFlow({ stages, params, setParams }) {
  const [hover, setHover] = useState<string | null>(null);
  const selected =
    stages.find((r) => r.id === params.get("methodstage")) ?? stages[0];
  const change = (values) => {
    const next = new URLSearchParams(params);
    Object.entries(values).forEach(([k, v]) => next.set(k, String(v)));
    setParams(next, { replace: true });
  };
  useEffect(() => {
    const close = (e) => {
      if (e.key === "Escape") setHover(null);
    };
    document.addEventListener("keydown", close);
    return () => document.removeEventListener("keydown", close);
  }, []);
  if (!selected) return null;
  const choices = operations[selected.id] ?? [methodologyStageMap[selected.id]];
  const operation = choices.includes(params.get("methodpart"))
    ? params.get("methodpart")
    : choices[0];
  return (
    <section
      className="sci-inspector"
      aria-label="Evidence-grounded methodology flow"
    >
      <div className="sci-flow-stages" onMouseLeave={() => setHover(null)}>
        <nav className="pipeline" aria-label="Methodology stages">
          {stages.map((r) => (
            <button
              key={r.id}
              aria-pressed={r.id === selected.id}
              aria-controls="methodology-science-detail"
              onMouseEnter={() => setHover(r.id)}
              onFocus={() => setHover(r.id)}
              onBlur={() => setHover(null)}
              onClick={() => {
                setHover(null);
                change({ methodstage: r.id });
              }}
            >
              {r.stage_order}. {r.title}
            </button>
          ))}
        </nav>
        {hover && (
          <div className="sci-flow-preview" role="tooltip">
            <MiniEvidencePreview
              stage={methodologyStageMap[hover]}
              params={params}
            />
          </div>
        )}
      </div>
      <article id="methodology-science-detail">
        <h3>{selected.title}</h3>
        <p>
          The source documentation remains below. This inspector opens the
          corresponding recorded or separately extracted evidence.
        </p>
        <label>
          Methodology operation
          <select
            aria-label="Methodology operation"
            value={operation}
            onChange={(e) => change({ methodpart: e.target.value })}
          >
            {choices.map((c) => (
              <option key={c} value={c}>
                {c}
              </option>
            ))}
          </select>
        </label>
        <FlowScientificInspector
          flow="patchcore"
          index={0}
          stage={operation}
          params={params}
          change={change}
        />
      </article>
    </section>
  );
}
