import { useState } from "react";
import { Link } from "react-router-dom";
import { State, num, useResource } from "../../common";
import { SourceLink } from "../shared";
import { Provenance } from "./Visuals";
import { SavedAnalysis } from "./ScoreInspectors";

export function AssociationInspector({ image, change }) {
  const { data, error } = useResource("/results/exp002");
  const [label, setLabel] = useState("normal"),
    [metric, setMetric] = useState("mean_intensity");
  const rows =
    data?.image_photometrics.filter(
      (r) =>
        r.split === "test" &&
        r.ground_truth_class === label &&
        r.exp001_score != null,
    ) ?? [];
  const xs = rows.map((r) => r[metric]),
    ys = rows.map((r) => r.exp001_score),
    loX = Math.min(...xs),
    hiX = Math.max(...xs),
    loY = Math.min(...ys),
    hiY = Math.max(...ys);
  return (
    <section className="sci-panel">
      <Provenance kind="recorded" />
      <h4>EXP002: within-class photometric associations</h4>
      <div className="toolbar">
        <label>
          Association class
          <select
            aria-label="Association class"
            value={label}
            onChange={(e) => setLabel(e.target.value)}
          >
            <option value="normal">Normal test images</option>
            <option value="defective">Defective test images</option>
          </select>
        </label>
        <label>
          Photometric variable
          <select
            aria-label="Photometric variable"
            value={metric}
            onChange={(e) => setMetric(e.target.value)}
          >
            <option value="mean_intensity">
              Whole-image mean intensity (0–255)
            </option>
            <option value="std_intensity">
              Whole-image intensity SD (0–255)
            </option>
          </select>
        </label>
      </div>
      <State data={data} error={error}>
        {data && (
          <>
            <figure>
              <svg
                viewBox="0 0 650 300"
                role="img"
                aria-label={`Saved EXP002 ${label} photometrics versus baseline anomaly scores`}
              >
                <path d="M40 15V250H625" fill="none" stroke="#85837e" />
                {rows.map((r) => (
                  <circle
                    key={r.image_id}
                    cx={40 + ((r[metric] - loX) / (hiX - loX || 1)) * 580}
                    cy={250 - ((r.exp001_score - loY) / (hiY - loY || 1)) * 230}
                    r={r.image_id === image.image_id ? 5 : 3}
                    fill={r.image_id === image.image_id ? "#943128" : "#276b92"}
                    onClick={() =>
                      change({ image: r.image_id, condition: "reference_1.00" })
                    }
                  >
                    <title>
                      {r.original_filename}: {metric}={r[metric]}, baseline
                      score={r.exp001_score}
                    </title>
                  </circle>
                ))}
                <text x="40" y="277">
                  {metric}: {num(loX, 3)} to {num(hiX, 3)}; y score:{" "}
                  {num(loY, 4)} to {num(hiY, 4)}
                </text>
              </svg>
              <figcaption>
                {rows.length} actual {label} test IDs; click a point to follow
                that source image. The graph is reconstructed from saved image
                statistics and scores.
              </figcaption>
            </figure>
            <p>
              Within-class views reduce the visual confounding of class
              composition. An observed correlation does not establish physical
              illumination causation or an acquisition-batch effect.
            </p>
            <p className="notice">{data.foreground_correction_note}</p>
          </>
        )}
      </State>
      <details open>
        <summary>Saved correlations, tests and intervals</summary>
        <SavedAnalysis experiment="exp002" />
      </details>
      <SourceLink path="experiments/003_photometric_bias_analysis/EXP002_REPORT_ID.md" />
    </section>
  );
}
export function ReviewInspector() {
  const { data, error } = useResource("/review");
  const [finding, setFinding] = useState("");
  const selected =
    data?.findings.find((f) => f.finding_id === finding) ?? data?.findings[0];
  return (
    <section className="sci-panel">
      <Provenance kind="recorded" />
      <h4>Inspect independent findings and evidence boundaries</h4>
      <State data={data} error={error}>
        {data && (
          <>
            <p>
              {data.findings.length} imported findings, {data.claims.length}{" "}
              reviewed claims and {data.insights.length} documented insights.
              Imported verdicts remain separate from researcher responses or
              proposed future work.
            </p>
            <label>
              Recorded review finding
              <select
                aria-label="Recorded review finding"
                value={selected?.finding_id ?? ""}
                onChange={(e) => setFinding(e.target.value)}
              >
                {data.findings.map((f) => (
                  <option key={f.finding_id} value={f.finding_id}>
                    {f.finding_id}: {f.title}
                  </option>
                ))}
              </select>
            </label>
            {selected && (
              <>
                <h4>{selected.title}</h4>
                <p>
                  {selected.severity} · {selected.issue_status} · confidence{" "}
                  {selected.confidence} · affected experiments:{" "}
                  {typeof selected.affected_experiments === "string"
                    ? selected.affected_experiments
                    : JSON.stringify(selected.affected_experiments)}
                </p>
                <p>{selected.scientific_consequences}</p>
                <pre className="data">
                  {typeof selected.evidence === "string"
                    ? selected.evidence
                    : JSON.stringify(selected.evidence, null, 2)}
                </pre>
                <p>
                  Recorded source: <code>{selected.source_path}</code>{" "}
                  {selected.source_line && `line ${selected.source_line}`}.
                </p>
                <p>{selected.recommended_corrective_action}</p>
              </>
            )}
            <Link to="/review">Open complete Scientific Review</Link>
          </>
        )}
      </State>
      <p>
        Review is not authorization for a new experiment. EXP004 and future
        mitigation proposals remain outside this visualization workflow.
      </p>
      <SourceLink path="independent_review/reports/THESIS_READINESS_ASSESSMENT_ID.md" />
    </section>
  );
}
