import { useSearchParams } from "react-router-dom";
import { Flows } from "./explain/Flows";
import { Transform } from "./explain/Transform";
import { Result } from "./explain/Result";
import { Comparison } from "./explain/Comparison";
import { EvidenceLabel } from "./explain/shared";
import "./explain/explain.css";
import { PhaseOne } from "./explain/PhaseOne";
import { PhaseTwo } from "./explain/PhaseTwo";

const sections = {
  flow: "Method flows",
  transform: "Photometric transformations",
  results: "Explain a result",
  compare: "Compare methods",
  phase1: "Phase 1 feature drift",
  phase2: "Phase 2 mechanisms",
};
export function Explain() {
  const [params, setParams] = useSearchParams();
  const section = Object.hasOwn(sections, params.get("section") ?? "")
    ? params.get("section")
    : "flow";
  function change(values: Record<string, string | null>) {
    const next = new URLSearchParams(params);
    for (const [key, value] of Object.entries(values)) {
      if (value === null) next.delete(key);
      else next.set(key, value);
    }
    setParams(next, { replace: true });
  }
  const Component = {
    flow: Flows,
    transform: Transform,
    results: Result,
    compare: Comparison,
    phase1: PhaseOne,
    phase2: PhaseTwo,
  }[section];
  return (
    <div className="explain">
      <p className="eyebrow">Understand the evidence</p>
      <h1>Explain the research</h1>
      <p className="lead">
        Trace pixels to features, scores to decisions, and observations to
        defensible conclusions.
      </p>
      <details className="ex-legend">
        <summary>How to read the evidence labels</summary>
        <p>
          <EvidenceLabel kind="conceptual" /> Method diagrams and educational
          comparisons; no newly computed features.
        </p>
        <p>
          <EvidenceLabel kind="reconstructed" /> Deterministic pixels/statistics
          generated for explanation, not a new detector run.
        </p>
        <p>
          <EvidenceLabel kind="measured" /> Views derived from actual saved
          experiment records.
        </p>
        <p>
          <EvidenceLabel kind="exploratory" /> Alternative decisions calculated
          from rounded saved scores, never written back or presented as a
          validated calibration.
        </p>
      </details>
      <nav className="ex-section-nav" aria-label="Explainability sections">
        {Object.entries(sections).map(([id, title]) => (
          <button
            key={id}
            aria-current={id === section ? "page" : undefined}
            onClick={() => change({ section: id })}
          >
            {title}
          </button>
        ))}
      </nav>
      <Component key={section} params={params} change={change} />
    </div>
  );
}
