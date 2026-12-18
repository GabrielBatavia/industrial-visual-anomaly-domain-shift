import { useRef } from "react";
import { State, num, useResource } from "../common";
import { EvidenceLabel, SourceLink } from "./shared";
import {
  EXAMPLE_IMAGE,
  participates,
  pipelineNodes,
  savedDecision,
} from "./pipelineData";
import { PipelineCanvas } from "./PipelineCanvas";
import { PipelineImagePicker } from "./PipelineImagePicker";
import { ScientificInspector } from "./science/ScientificInspector";
import { MiniEvidencePreview } from "./science/MiniEvidencePreview";
import { bound } from "./science/Visuals";
import "./pipeline.css";

export function PipelineDiagram({ params, change }) {
  const chooser = useRef<HTMLDetailsElement>(null);
  const imageId = params.get("image") || EXAMPLE_IMAGE;
  const requestedCondition = params.get("condition") || "brightness_0.60";
  const inspector = useResource(
    `/inspector/images/${encodeURIComponent(imageId)}?condition_id=${encodeURIComponent(requestedCondition)}`,
  );
  return (
    <div className="ex-pipeline">
      <p>
        Follow one actual dataset image through the applicable stages. Inspect
        recorded results, verified intermediate tensors and the implementation
        that connects them.
      </p>
      <details className="pipeline-choose" ref={chooser}>
        <summary>Choose an image from the actual dataset</summary>
        <PipelineImagePicker
          selected={imageId}
          onSelect={(image) => {
            change({
              image: image.image_id,
              condition:
                image.split === "test" ? requestedCondition : "reference_1.00",
              node:
                image.split === "train"
                  ? "train"
                  : image.split === "validation"
                    ? "validation"
                    : "test",
            });
            if (chooser.current) chooser.current.open = false;
          }}
        />
      </details>
      <State data={inspector.data} error={inspector.error}>
        {inspector.data && (
          <PipelineEvidence
            inspector={inspector.data}
            params={params}
            change={change}
          />
        )}
      </State>
      {inspector.error && (
        <button
          onClick={() =>
            change({
              image: EXAMPLE_IMAGE,
              condition: "brightness_0.60",
              node: "dataset",
            })
          }
        >
          Restore saved example
        </button>
      )}
    </div>
  );
}

function PipelineEvidence({ inspector, params, change }) {
  const image = inspector.image,
    condition =
      image.split === "test"
        ? inspector.selected_condition.condition_id
        : "reference_1.00";
  const summary = useResource("/dataset/summary"),
    catalog = useResource("/explorer/catalog");
  const conditionMeta =
    image.split === "test"
      ? inspector.all_condition_predictions
      : [{ condition_id: "reference_1.00", family: "reference", param: 1 }];
  const meta =
    condition === "reference_1.00"
      ? { family: "brightness", param: 1 }
      : inspector.selected_condition;
  const pixels = useResource(
    `/explain/transform?${new URLSearchParams({ image_id: image.image_id, family: meta.family, parameter: String(meta.param), pixel_x: String(bound(params.get("px"), 255, 128)), pixel_y: String(bound(params.get("py"), 255, 128)) })}`,
  );
  const selected =
    pipelineNodes.find((n) => n.id === params.get("node")) || pipelineNodes[0];
  const decision = savedDecision(inspector, condition);
  const counts = (split) =>
    summary.data
      ? summary.data.split_counts
          .filter((r) => r.split === split)
          .reduce((sum, r) => sum + r.count, 0)
      : null;
  const traceChoices =
    catalog.data?.traces.filter((t) => t.split === image.split) ?? [];
  return (
    <>
      <div className="pipeline-selection">
        <img
          src={inspector.original_image_url}
          alt={`Original dataset image ${image.original_filename}`}
          width="80"
          height="80"
        />
        <div>
          <strong>{image.original_filename}</strong>
          <p>
            {image.split} split · ground truth:{" "}
            <b>{image.ground_truth_class}</b>
          </p>
          <small>{image.image_id}</small>
        </div>
        <label>
          Saved pipeline condition
          <select
            aria-label="Saved pipeline condition"
            value={condition}
            disabled={image.split !== "test"}
            onChange={(e) => change({ condition: e.target.value })}
          >
            {conditionMeta.map((c) => (
              <option key={c.condition_id} value={c.condition_id}>
                {c.condition_id === "reference_1.00"
                  ? "Original pixels · reference_1.00"
                  : `${c.family} ${Number(c.param).toFixed(2)} · EXP003`}
              </option>
            ))}
          </select>
        </label>
      </div>
      <p className="pipeline-counts">
        Recorded protocol: {num(counts("train"))} training normals ·{" "}
        {num(counts("validation"))} validation normals · {num(counts("test"))}{" "}
        test images.{" "}
        {image.split !== "test"
          ? "Photometric stress conditions apply to test images only; this branch uses original pixels."
          : "Saved test condition; memory bank and threshold remain fixed."}
      </p>
      {traceChoices.length > 0 && (
        <label className="sci-quick-trace">
          Follow a verified intermediate trace
          <select
            aria-label="Follow a verified intermediate trace"
            value={
              traceChoices.some(
                (t) =>
                  t.image_id === image.image_id && t.condition_id === condition,
              )
                ? `${image.image_id}|${condition}`
                : ""
            }
            onChange={(e) => {
              const t = traceChoices.find(
                (t) => `${t.image_id}|${t.condition_id}` === e.target.value,
              );
              if (t) change({ image: t.image_id, condition: t.condition_id });
            }}
          >
            <option value="" disabled>
              Choose actual extracted tensors
            </option>
            {traceChoices.map((t) => (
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
      <PipelineCanvas
        selected={selected.id}
        split={image.split}
        prediction={decision?.prediction}
        onSelect={(node) => change({ node })}
        preview={(node) => (
          <MiniEvidencePreview
            stage={node.id}
            params={params}
            inspector={inspector}
          />
        )}
      />
      <article
        id="pipeline-detail"
        className="pipeline-detail"
        aria-live="polite"
        aria-atomic="false"
      >
        <EvidenceLabel kind="conceptual" />
        <h3>{selected.title}</h3>
        {!participates(selected, image.split) && (
          <p className="notice">
            The selected {image.split} image does not enter this {selected.role}{" "}
            branch. The branch describes the separate {selected.role} set; this
            selected image is not used as its input.
          </p>
        )}
        <div className="ex-io">
          <div>
            <small>Input</small>
            <strong>{selected.input}</strong>
          </div>
          <span aria-hidden="true">→</span>
          <div>
            <small>Output</small>
            <strong>{selected.output}</strong>
          </div>
        </div>
        <h4>What happens</h4>
        <p>{selected.action}</p>
        <h4>Why this matters</h4>
        <p>{selected.why}</p>
        <p className="notice">{selected.limit}</p>
        <SourceLink path={selected.source} />
        {((selected.id === "normal" && decision?.prediction === 1) ||
          (selected.id === "defective" && decision?.prediction === 0)) && (
          <p className="notice">
            This is the alternative decision branch. The selected image's saved
            prediction follows the other branch.
          </p>
        )}
        <ScientificInspector
          inspector={inspector}
          stage={selected.id}
          params={params}
          change={change}
          pixels={pixels.data}
          pixelError={pixels.error}
          catalog={catalog.data}
          catalogError={catalog.error}
        />
      </article>
    </>
  );
}
