import { Link } from "react-router-dom";
import { useEffect, useState } from "react";
import { flows } from "./content";
import { EvidenceLabel, SourceLink } from "./shared";
import { PipelineDiagram } from "./PipelineDiagram";
import {
  FlowScientificInspector,
  flowStages,
} from "./science/ScientificInspector";
import { MiniEvidencePreview } from "./science/MiniEvidencePreview";

export function Flows({ params, change }) {
  const [hover, setHover] = useState<number | null>(null);
  const flowId = Object.hasOwn(flows, params.get("flow") ?? "")
    ? params.get("flow")
    : "patchcore";
  const flow = flows[flowId];
  const index = Math.trunc(
    Math.min(
      Math.max(Number(params.get("step")) || 0, 0),
      flow.steps.length - 1,
    ),
  );
  const step = flow.steps[index];
  const diagram =
    flowId === "patchcore" &&
    (params.get("view") === "diagram" ||
      (params.get("view") !== "notes" && !params.has("step")));
  useEffect(() => {
    const close = (e) => {
      if (e.key === "Escape") setHover(null);
    };
    document.addEventListener("keydown", close);
    return () => document.removeEventListener("keydown", close);
  }, []);
  return (
    <section aria-label="Method flow explainer">
      <EvidenceLabel kind="conceptual" />
      <h2>{flow.title}</h2>
      <p className="lead">{flow.question}</p>
      <label>
        Method flow
        <select
          aria-label="Method flow"
          value={flowId}
          onChange={(e) => {
            setHover(null);
            change({ flow: e.target.value, step: "0", view: "notes" });
          }}
        >
          {Object.entries(flows).map(([id, f]) => (
            <option key={id} value={id}>
              {f.title}
            </option>
          ))}
        </select>
      </label>
      {flowId === "patchcore" && (
        <div className="toolbar" aria-label="Method explanation format">
          <button
            aria-pressed={diagram}
            onClick={() => {
              setHover(null);
              change({ view: "diagram" });
            }}
          >
            Interactive pipeline
          </button>
          <button
            aria-pressed={!diagram}
            onClick={() => change({ view: "notes" })}
          >
            Step-by-step notes
          </button>
        </div>
      )}
      {diagram ? (
        <PipelineDiagram params={params} change={change} />
      ) : (
        <>
          <div className="sci-flow-stages" onMouseLeave={() => setHover(null)}>
            <ol className="ex-flow" aria-label="Pipeline stages">
              {flow.steps.map((s, i) => (
                <li key={s.title}>
                  <button
                    aria-current={i === index ? "step" : undefined}
                    aria-controls="ex-step-detail"
                    aria-describedby={
                      hover === i ? "flow-evidence-preview" : undefined
                    }
                    onMouseEnter={() => setHover(i)}
                    onFocus={() => setHover(i)}
                    onBlur={() => setHover(null)}
                    onClick={() => {
                      setHover(null);
                      change({ step: String(i) });
                    }}
                  >
                    <span>{i + 1}</span>
                    {s.title}
                  </button>
                  {i < flow.steps.length - 1 && (
                    <span className="ex-arrow" aria-hidden="true">
                      →
                    </span>
                  )}
                </li>
              ))}
            </ol>
            {hover != null && (
              <div
                className="sci-flow-preview"
                id="flow-evidence-preview"
                role="tooltip"
              >
                <strong>{flow.steps[hover].title}</strong>
                <MiniEvidencePreview
                  stage={flowStages[flowId][hover]}
                  params={params}
                />
              </div>
            )}
          </div>
          <article
            id="ex-step-detail"
            className="ex-step-detail"
            aria-live="polite"
          >
            <p className="eyebrow">
              Step {index + 1} of {flow.steps.length} · Documented
              implementation; read-only inspection
            </p>
            <h3>{step.title}</h3>
            <div className="ex-io">
              <div>
                <small>Input</small>
                <strong>{step.input}</strong>
              </div>
              <span aria-hidden="true">→</span>
              <div>
                <small>Output</small>
                <strong>{step.output}</strong>
              </div>
            </div>
            <h4>What happens</h4>
            <p>{step.action}</p>
            <h4>Why this matters</h4>
            <p>{step.why}</p>
            <p className="notice">{step.limit}</p>
            {step.location && (
              <p>
                <code>{step.location}</code>
              </p>
            )}
            <SourceLink path={step.source} />
            <FlowScientificInspector
              flow={flowId}
              index={index}
              params={params}
              change={change}
            />
          </article>
          <div className="toolbar">
            <button
              disabled={index === 0}
              onClick={() => change({ step: String(index - 1) })}
            >
              Previous stage
            </button>
            <button
              disabled={index === flow.steps.length - 1}
              onClick={() => change({ step: String(index + 1) })}
            >
              Next stage
            </button>
          </div>
        </>
      )}
      <div className="toolbar">
        <Link
          to={`/explain?${new URLSearchParams({ section: "transform", image: params.get("image") || "casting_512x512_ok_front_cast_ok_0_5728", family: (params.get("condition") || "brightness_0.60").startsWith("reference_") ? "brightness" : (params.get("condition") || "brightness_0.60").split("_")[0], parameter: (params.get("condition") || "brightness_0.60").split("_")[1] })}`}
        >
          Explore pixel transformations
        </Link>
        <Link
          to={`/explain?${new URLSearchParams({ section: "results", image: params.get("image") || "casting_512x512_ok_front_cast_ok_0_5728", condition: params.get("condition") || "brightness_0.60" })}`}
        >
          Follow scores to decisions
        </Link>
      </div>
    </section>
  );
}
