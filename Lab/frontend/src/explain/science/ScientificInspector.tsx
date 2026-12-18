import { Link } from "react-router-dom";
import { useState } from "react";
import { State, num, useResource } from "../../common";
import { SourceLink } from "../shared";
import { EXAMPLE_IMAGE, pipelineNodes } from "../pipelineData";
import { CodeExcerpt, Provenance, bound } from "./Visuals";
import {
  CalibrationInspector,
  DatasetInspector,
  PixelInspector,
} from "./DataInspectors";
import {
  DescriptorInspector,
  FeatureInspector,
  MemoryInspector,
} from "./TensorInspectors";
import {
  DecisionInspector,
  EvaluationInspector,
  MapScoreInspector,
  NeighborInspector,
} from "./ScoreInspectors";
import "./science.css";
import { AssociationInspector, ReviewInspector } from "./AnalysisInspectors";

export const stageKinds = {
  dataset: "dataset",
  split: "dataset",
  train: "preprocess",
  train_features: "descriptors",
  bank: "memory",
  validation: "calibration",
  validation_scores: "calibration",
  threshold: "calibration",
  test: "dataset",
  transform: "transform",
  resize: "preprocess",
  backbone: "features",
  descriptors: "descriptors",
  distance: "neighbors",
  score: "score",
  decision: "decision",
  normal: "decision",
  defective: "decision",
  map: "map",
  baseline: "baseline",
  association: "association",
  robustness: "robustness",
  review: "review",
};
const sourceKeys = {
  dataset: "preprocess",
  preprocess: "preprocess",
  transform: "transform",
  features: "backbone",
  descriptors: "model",
  memory: "memory",
  calibration: "calibration",
  neighbors: "stress_score",
  score: "score",
  map: "maps",
  decision: "score",
  baseline: "score",
  association: "association",
  robustness: "statistics",
  review: "review",
};
export const flowStages = {
  patchcore: [
    "resize",
    "backbone",
    "descriptors",
    "bank",
    "distance",
    "decision",
  ],
  protocol: ["split", "bank", "threshold", "baseline"],
  stress: ["decision", "transform", "backbone", "robustness"],
  research: ["baseline", "review", "association", "robustness", "review"],
};

export function FlowScientificInspector({
  flow,
  index,
  params,
  change,
  stage = null,
}) {
  const imageId = params.get("image") || EXAMPLE_IMAGE,
    condition = params.get("condition") || "brightness_0.60";
  const { data, error } = useResource(
    `/inspector/images/${encodeURIComponent(imageId)}?condition_id=${encodeURIComponent(condition)}`,
  );
  return (
    <State data={data} error={error}>
      {data && (
        <InspectorResources
          inspector={data}
          stage={stage ?? flowStages[flow][index]}
          params={params}
          change={change}
        />
      )}
    </State>
  );
}
function InspectorResources({ inspector, stage, params, change }) {
  const condition =
    inspector.image.split === "test"
      ? inspector.selected_condition.condition_id
      : "reference_1.00";
  const meta =
    condition === "reference_1.00"
      ? { family: "brightness", param: 1 }
      : inspector.selected_condition;
  const pixels = useResource(
    `/explain/transform?${new URLSearchParams({ image_id: inspector.image.image_id, family: meta.family, parameter: String(meta.param), pixel_x: String(bound(params.get("px"), 255, 128)), pixel_y: String(bound(params.get("py"), 255, 128)) })}`,
  );
  const catalog = useResource("/explorer/catalog");
  return (
    <>
      <div className="sci-inspector toolbar">
        <label>
          Inspector sample
          <select
            aria-label="Inspector sample"
            value={inspector.image.image_id}
            onChange={(e) => {
              const t = catalog.data?.traces.find(
                (t) => t.image_id === e.target.value,
              );
              change({
                image: e.target.value,
                condition: t?.split === "test" ? condition : "reference_1.00",
              });
            }}
          >
            <option value={inspector.image.image_id}>
              {inspector.image.original_filename} · {inspector.image.split} ·{" "}
              {inspector.image.ground_truth_class}
            </option>
            {catalog.data?.traces
              .filter(
                (t, i, all) =>
                  t.image_id !== inspector.image.image_id &&
                  all.findIndex((v) => v.image_id === t.image_id) === i,
              )
              .map((t) => (
                <option key={t.image_id} value={t.image_id}>
                  {t.image_id} · {t.split} · {t.ground_truth}
                </option>
              ))}
          </select>
        </label>
        <label>
          Inspector saved condition
          <select
            aria-label="Inspector saved condition"
            value={condition}
            disabled={inspector.image.split !== "test"}
            onChange={(e) => change({ condition: e.target.value })}
          >
            {(inspector.image.split === "test"
              ? inspector.all_condition_predictions
              : [{ condition_id: "reference_1.00" }]
            ).map((c) => (
              <option key={c.condition_id} value={c.condition_id}>
                {c.condition_id}
              </option>
            ))}
          </select>
        </label>
      </div>
      <ScientificInspector
        inspector={inspector}
        stage={stage}
        params={params}
        change={change}
        pixels={pixels.data}
        pixelError={pixels.error}
        catalog={catalog.data}
        catalogError={catalog.error}
      />
    </>
  );
}

export function ScientificInspector({
  inspector,
  stage,
  params,
  change,
  pixels,
  pixelError,
  catalog,
  catalogError = "",
}) {
  const kind = stageKinds[stage] || "review",
    image = inspector.image;
  const condition =
    image.split === "test"
      ? inspector.selected_condition.condition_id
      : "reference_1.00";
  const role = pipelineNodes.find((n) => n.id === stage)?.role;
  const applicable =
    !role || role === image.split || ["memory", "calibration"].includes(kind);
  const entry = catalog?.traces.find(
    (t) => t.image_id === image.image_id && t.condition_id === condition,
  );
  const patch = bound(params.get("patch"), 1023);
  const [validationOpen, setValidationOpen] = useState(false);
  const featureKind = ["features", "descriptors", "neighbors"].includes(kind);
  const props = {
    inspector,
    image,
    condition,
    params,
    change,
    pixels,
    catalog,
  };
  return (
    <div className="sci-inspector" aria-label="Scientific stage inspector">
      <p className="sci-scope">
        Our simplified PatchCore implementation · EXP001 detector / EXP003
        digital stress conditions.{" "}
        <Link to="/explain?section=compare">
          Compare paper, official repository and local method
        </Link>
        .
      </p>
      {catalogError && (
        <p role="alert" className="notice">
          Extraction provenance could not be verified: {catalogError}
        </p>
      )}
      {applicable &&
        ["features", "descriptors", "neighbors", "score", "map"].includes(
          kind,
        ) && (
          <div className="sci-trace-controls">
            <strong>Synchronized spatial location</strong>
            <label>
              Patch index
              <input
                aria-label="Patch index"
                type="number"
                min="0"
                max="1023"
                value={patch}
                onChange={(e) =>
                  change({ patch: String(bound(e.target.value, 1023)) })
                }
              />
            </label>
            <label>
              Patch location
              <input
                aria-label="Patch location"
                type="range"
                min="0"
                max="1023"
                value={patch}
                onChange={(e) => change({ patch: e.target.value })}
              />
            </label>
            <span>
              row {Math.floor(patch / 32)}, column {patch % 32} (zero-based)
            </span>
            {pixels && (
              <svg
                viewBox="0 0 256 256"
                role="img"
                aria-label="Selected feature location on the actual input; approximate receptive-field mapping"
              >
                <image
                  href={pixels.transformed_preview}
                  width="256"
                  height="256"
                />
                <rect
                  x={(patch % 32) * 8}
                  y={Math.floor(patch / 32) * 8}
                  width="8"
                  height="8"
                  fill="none"
                  stroke="#fff"
                  strokeWidth="2"
                />
                <rect
                  x={(patch % 32) * 8}
                  y={Math.floor(patch / 32) * 8}
                  width="8"
                  height="8"
                  fill="none"
                  stroke="#276b92"
                  strokeWidth="1"
                />
              </svg>
            )}
            <small>
              Spatial indexing overlay; not a defect mask. The same patch
              remains selected across stages and conditions.
            </small>
          </div>
        )}
      {!applicable ? (
        <>
          <p className="notice">
            This selected {image.split} image does not enter the {role} branch.
            Choose an actual sample from that branch to inspect its
            intermediates.
          </p>
          <DatasetInspector image={image} pixels={null} />
        </>
      ) : (
        <>
          {featureKind && !entry && (
            <UnavailableTrace
              catalog={catalog}
              params={params}
              change={change}
              role={role}
            />
          )}
          {kind === "dataset" && <DatasetInspector {...props} />}
          {["transform", "preprocess"].includes(kind) && (
            <PixelInspector {...props} error={pixelError} mode={kind} />
          )}
          {kind === "features" && entry && <FeatureInspector {...props} />}
          {kind === "descriptors" && entry && (
            <>
              <DescriptorInspector {...props} />
              <details>
                <summary>
                  Inspect the backbone tensors behind this descriptor
                </summary>
                <FeatureInspector {...props} />
              </details>
            </>
          )}
          {kind === "memory" && <MemoryInspector {...props} />}
          {kind === "calibration" && (
            <>
              <CalibrationInspector {...props} />
              {image.split === "validation" && entry && (
                <details
                  onToggle={(event) =>
                    setValidationOpen(event.currentTarget.open)
                  }
                >
                  <summary>
                    Inspect this validation image's actual detector responses
                  </summary>
                  {validationOpen && (
                    <>
                      <label>
                        Validation patch index
                        <input
                          aria-label="Validation patch index"
                          type="number"
                          min="0"
                          max="1023"
                          value={patch}
                          onChange={(e) =>
                            change({
                              patch: String(bound(e.target.value, 1023)),
                            })
                          }
                        />
                      </label>
                      <MapScoreInspector {...props} fullMap />
                      <FeatureInspector {...props} />
                    </>
                  )}
                </details>
              )}
            </>
          )}
          {kind === "neighbors" && entry && <NeighborInspector {...props} />}
          {["score", "map"].includes(kind) && (
            <MapScoreInspector {...props} fullMap={kind === "map"} />
          )}
          {kind === "decision" && <DecisionInspector {...props} />}
          {["baseline", "robustness"].includes(kind) && (
            <EvaluationInspector {...props} variant={kind} />
          )}
          {kind === "association" && <AssociationInspector {...props} />}
          {kind === "review" && <ReviewInspector />}
        </>
      )}
      {entry && (
        <details className="sci-comparison">
          <summary>
            Recorded versus recomputed trace: numerical verification
          </summary>
          <Provenance kind="recomputed" />
          <p>
            Recorded score: {num(entry.comparison.recorded_score, 9)};
            recomputed score: {num(entry.comparison.recomputed_score, 9)};
            absolute difference: {num(entry.comparison.absolute_error, 10)}.{" "}
            {entry.comparison.recorded_prediction != null &&
              `Recorded prediction ${entry.comparison.recorded_prediction}; recomputed prediction ${entry.comparison.recomputed_prediction}; match: ${entry.comparison.prediction_matches}.`}
          </p>
          {(entry.comparison.within_tolerance === false ||
            entry.comparison.prediction_matches === false) && (
            <p role="alert">
              Recomputation differs beyond its declared comparison or changes a
              recorded label. Keep official outputs unchanged; these
              intermediates are not an identical replay.
            </p>
          )}
          <p>
            {entry.batch_context?.reason} Actual batch size:{" "}
            {entry.batch_context?.size}; sample position:{" "}
            {entry.batch_context?.sample_index}. The original single-sample
            diagnostic exposed a near-threshold flip; matching the recorded test
            batch context resolved it. Full validation is documented with the
            extraction artifacts.
          </p>
        </details>
      )}
      <EvidenceInspector
        kind={kind}
        stage={stage}
        image={image}
        condition={condition}
        entry={entry}
        catalog={catalog}
      />
      <div className="toolbar">
        <Link
          to={`/inspector?image=${encodeURIComponent(image.image_id)}&condition=${encodeURIComponent(condition)}`}
        >
          Inspect this image and its evidence
        </Link>
        <Link to="/dataset">Dataset Explorer</Link>
      </div>
    </div>
  );
}
function UnavailableTrace({ catalog, params, change, role }) {
  const traces = catalog?.traces.filter((t) => !role || t.split === role) ?? [];
  return (
    <aside className="sci-missing-trace">
      <Provenance kind="unavailable" />
      <p>
        Feature tensors/descriptors were not extracted for this exact image and
        condition. No activations or neighbors are invented and no model runs
        when browsing. Select a real generated trace below; other registered
        images retain their recorded scores and any historical maps.
      </p>
      {traces.length > 0 && (
        <label>
          Available intermediate trace
          <select
            aria-label="Available intermediate trace"
            value=""
            onChange={(e) => {
              const t = traces.find(
                (t) => `${t.image_id}|${t.condition_id}` === e.target.value,
              );
              if (t) change({ image: t.image_id, condition: t.condition_id });
            }}
          >
            <option value="" disabled>
              Choose actual extracted evidence
            </option>
            {traces.map((t) => (
              <option
                key={t.filename}
                value={`${t.image_id}|${t.condition_id}`}
              >
                {t.image_id} · {t.condition_id}
              </option>
            ))}
          </select>
        </label>
      )}
      <p>
        The separate CLI supports bounded sample extraction with source hashes
        and frozen configuration; it is never launched through the website.
      </p>
    </aside>
  );
}
function EvidenceInspector({ kind, stage, image, condition, entry, catalog }) {
  const { data, error } = useResource("/explorer/source/" + sourceKeys[kind]);
  const analysisArtifacts = {
    association:
      "experiments/003_photometric_bias_analysis/EXP002_REPORT_ID.md",
    review: "independent_review/reports/THESIS_READINESS_ASSESSMENT_ID.md",
    baseline: "experiments/001_patchcore_baseline/metrics.json",
    robustness:
      "experiments/004_illumination_shift_stress_test/condition_metrics.csv",
    decision:
      "experiments/004_illumination_shift_stress_test/per_image_predictions.csv",
  };
  const artifact =
    analysisArtifacts[kind] ??
    (kind === "memory"
      ? catalog?.checkpoint
      : kind === "calibration"
        ? "experiments/001_patchcore_baseline/validation_scores.csv"
        : entry &&
            ["features", "descriptors", "neighbors", "score", "map"].includes(
              kind,
            )
          ? `Lab/runtime/visualizations/explorer/${catalog.generation}/${entry.filename}`
          : image.relative_path);
  return (
    <details className="sci-evidence">
      <summary>Evidence and implementation inspector</summary>
      <State data={data} error={error}>
        {data && (
          <>
            <dl className="sci-evidence-fields">
              <div>
                <dt>Node / implementation</dt>
                <dd>
                  {stage} · {data.path} · {data.function}
                  {data.language === "python" ? "()" : ""}
                </dd>
              </div>
              <div>
                <dt>Configuration / operation</dt>
                <dd>{data.config_key}</dd>
              </div>
              <div>
                <dt>Experiment identity</dt>
                <dd>
                  {kind === "association"
                    ? "EXP002 photometric bias analysis"
                    : kind === "review"
                      ? "Independent review of EXP001–EXP003"
                      : condition === "reference_1.00"
                        ? "EXP001 frozen baseline / EXP003 reference path"
                        : "EXP003 frozen-detector photometric stress test"}
                </dd>
              </div>
              <div>
                <dt>Sample / role / condition</dt>
                <dd>
                  {image.image_id} · {image.split} · {condition}
                </dd>
              </div>
              <div>
                <dt>Relevant artifact</dt>
                <dd>{artifact ?? "Unavailable"}</dd>
              </div>
              <div>
                <dt>Frozen detector</dt>
                <dd>
                  {catalog?.checkpoint ??
                    "EXP001 checkpoint identity unavailable"}
                </dd>
              </div>
              <div>
                <dt>Checkpoint SHA-256</dt>
                <dd>{catalog?.checkpoint_sha256 ?? "Unavailable"}</dd>
              </div>
              <div>
                <dt>Source image SHA-256</dt>
                <dd>{image.sha256}</dd>
              </div>
              <div>
                <dt>Implementation SHA-256</dt>
                <dd>{data.sha256}</dd>
              </div>
              <div>
                <dt>Evidence type</dt>
                <dd>
                  {[
                    "features",
                    "descriptors",
                    "neighbors",
                    "score",
                    "map",
                  ].includes(kind)
                    ? entry
                      ? "Recomputed from verified implementation; official outputs remain separate"
                      : "No generated intermediates for this selection; any historical maps are labeled recorded"
                    : kind === "calibration"
                      ? "Recorded calibration inputs; mathematically derived sandbox"
                      : kind === "memory"
                        ? "Recorded checkpoint values; PCA is mathematically derived"
                        : "Recorded sources or explicitly labeled mathematical reconstruction"}
                </dd>
              </div>
            </dl>
            <SourceLink
              path={data.path}
              label={`Read ${data.function} in its source file`}
            />
            {data.language === "python" ? (
              <CodeExcerpt code={data.code} line={data.start_line} />
            ) : (
              <pre className="sci-code">
                <code>{data.code}</code>
              </pre>
            )}
          </>
        )}
      </State>
      <p>
        Original paper, official repository, this local implementation and
        proposed future work are distinct. Every color rendering or 2D
        projection is an interpretation of values with its own scale, not
        additional scientific evidence.
      </p>
      {catalog?.available && (
        <details>
          <summary>Generation procedure, configuration and environment</summary>
          <pre className="data">
            {JSON.stringify(
              {
                generation: catalog.generation,
                created_utc: catalog.created_utc,
                procedure: catalog.procedure,
                weights: catalog.weights,
                environment: catalog.environment,
                config: catalog.config,
                source_hashes: catalog.source_hashes,
              },
              null,
              2,
            )}
          </pre>
        </details>
      )}
    </details>
  );
}
