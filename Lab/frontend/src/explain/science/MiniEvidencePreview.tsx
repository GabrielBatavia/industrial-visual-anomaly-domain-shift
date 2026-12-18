import { useResource, num } from "../../common";
import { EXAMPLE_IMAGE, pipelineNodes } from "../pipelineData";
import { stageKinds } from "./ScientificInspector";
import { Bars, Provenance, Raster } from "./Visuals";

export function evidencePreviewRoute(kind: string, condition: string) {
  if (kind === "association") return "/results/exp002";
  if (kind === "review") return "/review";
  if (kind === "baseline") return "/explain/conditions/reference_1.00";
  if (["decision", "robustness"].includes(kind))
    return "/explain/conditions/" + encodeURIComponent(condition);
  return null;
}

export function MiniEvidencePreview({ stage, params, inspector = null }) {
  return inspector ? (
    <MiniWithImage stage={stage} params={params} inspector={inspector} />
  ) : (
    <SampleRolePreview stage={stage} params={params} />
  );
}
function SampleRolePreview({ stage, params }) {
  const imageId = params.get("image") || EXAMPLE_IMAGE;
  const { data, error } = useResource(
    "/dataset/images/" + encodeURIComponent(imageId),
  );
  if (error) return <p>Sample metadata unavailable: {error}</p>;
  return data ? (
    <MiniWithImage stage={stage} params={params} inspector={{ image: data }} />
  ) : (
    <p role="status">Loading registered sample role…</p>
  );
}
function MiniWithImage({ stage, params, inspector }) {
  const kind = stageKinds[stage] || "review",
    image = inspector?.image;
  const imageId = image?.image_id ?? params.get("image") ?? EXAMPLE_IMAGE;
  const condition =
    image?.split && image.split !== "test"
      ? "reference_1.00"
      : (inspector?.selected_condition?.condition_id ??
        params.get("condition") ??
        "brightness_0.60");
  const role = pipelineNodes.find((n) => n.id === stage)?.role;
  const mismatch =
    image &&
    role &&
    image.split !== role &&
    !["memory", "calibration"].includes(kind);
  const parts = condition.split("_"),
    family = parts[0] === "reference" ? "brightness" : parts[0],
    parameter = parts[1] ?? "1";
  const path = mismatch
    ? `/dataset/images?split=${role}&page_size=3`
    : (evidencePreviewRoute(kind, condition) ??
      (kind === "features"
        ? `/explorer/features?image_id=${encodeURIComponent(imageId)}&condition=${encodeURIComponent(condition)}&count=1`
        : kind === "descriptors"
          ? `/explorer/patch?image_id=${encodeURIComponent(imageId)}&condition=${encodeURIComponent(condition)}&index=0`
          : ["neighbors", "score", "map"].includes(kind)
            ? `/explorer/maps?image_id=${encodeURIComponent(imageId)}&condition=${encodeURIComponent(condition)}&grid_only=true`
            : kind === "memory"
              ? "/explorer/memory"
              : kind === "calibration"
                ? "/explorer/calibration"
                : [
                      "decision",
                      "baseline",
                      "association",
                      "robustness",
                      "review",
                    ].includes(kind)
                  ? `/explain/conditions/${encodeURIComponent(condition)}`
                  : `/explain/transform?image_id=${encodeURIComponent(imageId)}&family=${family}&parameter=${parameter}`));
  const { data, error } = useResource(path);
  return (
    <div className="sci-mini">
      {error ? (
        <>
          <Provenance kind="unavailable" />
          <p>
            No intermediate artifact for this sample/condition. Pin the stage to
            select a real extracted trace.
          </p>
        </>
      ) : !data ? (
        <p role="status">Loading actual stage evidence…</p>
      ) : mismatch ? (
        <>
          <Provenance kind="recorded" />
          <div className="sci-thumbs">
            {data.items.map((i) => (
              <img
                key={i.image_id}
                src={i.image_url}
                alt={`${role} example ${i.original_filename}`}
                width="60"
                height="60"
              />
            ))}
          </div>
          <p>
            Actual {role} examples. The selected {image.split} image does not
            enter this branch.
          </p>
        </>
      ) : kind === "features" ? (
        <>
          <Provenance kind="recomputed" />
          <Raster
            values={data.tiles[0].shifted}
            scale={data.tiles[0].shared_scale}
            title={`Actual ${data.layer} channel 0`}
          />
          <p>Tensor {data.shape.join(" × ")} · shared original/shift scale.</p>
        </>
      ) : kind === "descriptors" ? (
        <>
          <Provenance kind="recomputed" />
          <Raster
            values={[data.shifted.vector_slice]}
            scale={[
              Math.min(...data.shifted.vector_slice),
              Math.max(...data.shifted.vector_slice),
            ]}
            title="Actual descriptor slice, patch 0"
          />
          <p>
            1,024 × 1,536 descriptor matrix. Pool aligned feature neighborhoods;
            values are not pixels.
          </p>
        </>
      ) : ["neighbors", "score", "map"].includes(kind) ? (
        <>
          <Provenance kind={data.category} />
          <Raster
            values={data.shifted.raw}
            scale={data.scale}
            title="Actual raw 32 × 32 distance grid"
          />
          <p>
            Max raw L2 {num(data.raw_max, 6)} at index {data.max_index};
            smoothing is separate.
          </p>
        </>
      ) : kind === "memory" ? (
        <>
          <Provenance kind="recorded" />
          <Raster
            values={data.matrix}
            scale={[
              Math.min(...data.matrix.flat()),
              Math.max(...data.matrix.flat()),
            ]}
            title="Actual memory rows and feature columns"
          />
          <p>
            {data.memory.shape.join(" × ")} · {data.memory.dtype}; coreset
            descriptors from train normals.
          </p>
        </>
      ) : kind === "calibration" ? (
        <>
          <Provenance kind="recorded" />
          <Bars
            values={data.rows.map((r) => r.anomaly_score)}
            title="Actual sorted validation scores"
            threshold={data.official_threshold}
          />
          <p>
            80 normal calibration scores; frozen P95{" "}
            {num(data.official_threshold, 6)}.
          </p>
        </>
      ) : kind === "association" ? (
        <AssociationMini data={data} />
      ) : kind === "review" ? (
        <>
          <Provenance kind="recorded" />
          <div className="sci-mini-metrics">
            <span>
              Findings<strong>{data.findings.length}</strong>
            </span>
            <span>
              Claims<strong>{data.claims.length}</strong>
            </span>
            <span>
              Insights<strong>{data.insights.length}</strong>
            </span>
          </div>
          <p>
            {data.findings[0]
              ? `${data.findings[0].finding_id}: ${data.findings[0].title}`
              : "No imported review finding is available."}
          </p>
          <small>
            Original independent findings; pin to inspect verdicts, sources and
            limitations.
          </small>
        </>
      ) : kind === "decision" ? (
        <DecisionMini data={data} imageId={imageId} stage={stage} />
      ) : ["baseline", "robustness"].includes(kind) ? (
        <>
          <Provenance kind="recorded" />
          <div className="sci-mini-metrics">
            <span>
              AUROC <strong>{num(data.ranking.condition_auroc, 5)}</strong>
            </span>
            <span>
              FP / normals{" "}
              <strong>
                {data.shifted.fp} / {data.shifted.normal_count}
              </strong>
            </span>
            <span>
              FN / defective{" "}
              <strong>
                {data.shifted.fn} / {data.shifted.defective_count}
              </strong>
            </span>
          </div>
          <small>
            {kind === "baseline"
              ? "Original/reference test outputs"
              : condition}
          </small>
          <p>
            Ranking and frozen-threshold decisions are different questions. Pin
            for source-linked research evidence.
          </p>
        </>
      ) : (
        <>
          <Provenance kind={kind === "dataset" ? "recorded" : "recomputed"} />
          <img
            src={
              kind === "dataset"
                ? `/api/dataset/images/${encodeURIComponent(imageId)}/file`
                : data.transformed_preview
            }
            alt={
              kind === "dataset"
                ? "Actual registered source photograph"
                : `Actual-image ${condition} model-input reconstruction`
            }
            width="112"
            height="112"
          />
          <p>
            {kind === "dataset"
              ? "Actual registered source photograph · unchanged"
              : "256 × 256 RGB before ImageNet normalization"}
            . Input source {data.source_shape[1]} × {data.source_shape[0]}.
          </p>
          <small>
            3 × 256 × 256 normalized tensor; click for pixel arithmetic and
            provenance.
          </small>
        </>
      )}
      <small>Click or Enter pins the detailed scientific inspector.</small>
    </div>
  );
}

function AssociationMini({ data }) {
  const rows = data.image_photometrics.filter(
    (r) =>
      r.split === "test" &&
      r.ground_truth_class === "normal" &&
      r.exp001_score != null,
  );
  if (!rows.length)
    return <p>No recorded normal-test photometric points are available.</p>;
  const xs = rows.map((r) => r.mean_intensity),
    ys = rows.map((r) => r.exp001_score),
    loX = Math.min(...xs),
    loY = Math.min(...ys),
    spanX = Math.max(...xs) - loX || 1,
    spanY = Math.max(...ys) - loY || 1;
  return (
    <>
      <Provenance kind="derived" />
      <svg
        viewBox="0 0 260 120"
        role="img"
        aria-label="Actual EXP002 normal-test intensity versus baseline score"
      >
        <path d="M20 10V100H250" stroke="#85837e" fill="none" />
        {rows.map((r) => (
          <circle
            key={r.image_id}
            cx={20 + ((r.mean_intensity - loX) / spanX) * 220}
            cy={100 - ((r.exp001_score - loY) / spanY) * 85}
            r="2"
            fill="#276b92"
          />
        ))}
      </svg>
      <p>
        {rows.length} actual normal test images: mean intensity versus original
        anomaly score. Source: recorded EXP002 image statistics.
      </p>
      <small>
        Within-class association does not establish illumination causation.
      </small>
    </>
  );
}
function DecisionMini({ data, imageId, stage }) {
  const row = data.predictions.find((r) => r.image_id === imageId);
  if (!row)
    return (
      <>
        <Provenance kind="unavailable" />
        <p>No saved held-out decision for this selected sample.</p>
      </>
    );
  const alternative =
    (stage === "normal" && row.shifted_prediction === 1) ||
    (stage === "defective" && row.shifted_prediction === 0);
  return (
    <>
      <Provenance kind="recorded" />
      <div className="sci-mini-metrics">
        <span>
          Score<strong>{num(row.shifted_score, 6)}</strong>
        </span>
        <span>
          Threshold<strong>{num(data.recorded_threshold, 6)}</strong>
        </span>
      </div>
      <p>
        Maximum raw distance → frozen threshold comparison → saved{" "}
        {row.shifted_prediction ? "defective" : "normal"} prediction.{" "}
        {row.original_outcome} → {row.shifted_outcome}.
      </p>
      <small>
        {alternative ? "This image follows the other decision branch. " : ""}
        Recorded labels remain separate from ground truth and rounded score
        arithmetic.
      </small>
    </>
  );
}
