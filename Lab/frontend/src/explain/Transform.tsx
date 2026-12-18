import { useEffect, useState } from "react";
import { Link } from "react-router-dom";
import Plot from "../Plot";
import { DataTable, Notice, pct, State, useResource } from "../common";
import { EvidenceLabel, InterpretationPanel, SourceLink } from "./shared";

const descriptions = {
  brightness: {
    formula: "T(x) = clip(a × x, 0, 1)",
    effect:
      "Multiplication changes pixel intensity uniformly before clipping. Values above 1 are clipped; this can alter both average intensity and contrast. A brighter image does not necessarily have a larger or smaller anomaly score.",
  },
  gamma: {
    formula: "T(x) = x^γ, for x in [0,1]",
    effect:
      "This convention uses γ below 1 to brighten intermediate intensities and γ above 1 to darken them. Zero and one remain fixed. This nonlinear mapping changes intensity relationships; it is not the inverse-gamma convention used in some tools.",
  },
  contrast: {
    formula: "T(x) = clip(μ + c × (x − μ), 0, 1)",
    effect:
      "Contrast pivots around the original full image's mean μ. Factors above 1 expand deviations, factors below 1 compress them. Clipping and uint8 rounding can change the resulting mean; this is not foreground-only normalization.",
  },
};

export function Transform({ params, change }) {
  const family = Object.hasOwn(descriptions, params.get("family") ?? "")
    ? params.get("family")
    : "brightness";
  const value = Number(
    params.get("parameter") ?? (family === "gamma" ? 0.7 : 0.6),
  );
  const parameter = Number.isFinite(value)
    ? Math.min(2, Math.max(0.2, value))
    : 1;
  const image =
    params.get("image") || "casting_512x512_ok_front_cast_ok_0_5728";
  const [search, setSearch] = useState("");
  const images = useResource(
    "/dataset/images?split=test&page_size=30&q=" + encodeURIComponent(search),
  );
  const request = `/explain/transform?image_id=${encodeURIComponent(image)}&family=${family}&parameter=${parameter}`;
  const [debounced, setDebounced] = useState(request);
  useEffect(() => {
    const timer = setTimeout(() => setDebounced(request), 180);
    return () => clearTimeout(timer);
  }, [request]);
  const resource = useResource(debounced);
  const d = request === debounced ? resource.data : null;
  const info = descriptions[family];
  return (
    <section aria-label="Photometric transformation explainer">
      <EvidenceLabel kind="reconstructed" />
      <h2>What changes in the pixels?</h2>
      <p>
        Adjust a digital transform on an actual research image. No model is run.
      </p>
      <div className="toolbar">
        <label>
          Find a test image
          <input
            value={search}
            onChange={(e) => setSearch(e.target.value)}
            placeholder="Image ID or filename"
          />
        </label>
        <label>
          Source image
          <select
            value={image}
            onChange={(e) => change({ image: e.target.value })}
          >
            {!images.data?.items.some((i) => i.image_id === image) && (
              <option value={image}>{image}</option>
            )}
            {images.data?.items.map((i) => (
              <option key={i.image_id} value={i.image_id}>
                {i.original_filename} · {i.ground_truth_class}
              </option>
            ))}
          </select>
        </label>
        <label>
          Transformation family
          <select
            value={family}
            onChange={(e) => change({ family: e.target.value, parameter: "1" })}
          >
            {Object.keys(descriptions).map((f) => (
              <option key={f}>{f}</option>
            ))}
          </select>
        </label>
      </div>
      {images.error && <Notice>{images.error}</Notice>}
      {images.data && (
        <small>
          {images.data.total} matching test images. The selector shows the first
          30; narrow the search to locate any test image.
        </small>
      )}
      <div className="ex-slider">
        <label>
          Transformation parameter: <output>{parameter.toFixed(2)}</output>
          <input
            aria-label="Transformation parameter"
            type="range"
            min=".2"
            max="2"
            step=".05"
            value={parameter}
            onChange={(e) => change({ parameter: e.target.value })}
          />
        </label>
        <button onClick={() => change({ parameter: "1" })}>
          Reset to identity
        </button>
      </div>
      <p>
        <code>{info.formula}</code>
      </p>
      <p>{info.effect}</p>
      <State data={d} error={request === debounced ? resource.error : ""}>
        {d && (
          <>
            <div className="ex-preview-pair">
              <figure>
                <img
                  src={d.original_preview}
                  width="256"
                  height="256"
                  alt="Original source image resized with PIL Bilinear"
                />
                <figcaption>
                  Original source · display resized to 256 × 256
                </figcaption>
              </figure>
              <figure>
                <img
                  src={d.transformed_preview}
                  width="256"
                  height="256"
                  alt={`${family} ${parameter.toFixed(2)} reconstructed preview`}
                />
                <figcaption>
                  {family} {parameter.toFixed(2)} · reconstructed 256 × 256
                  model-input preview
                </figcaption>
              </figure>
            </div>
            <p className="muted">{d.provenance}</p>
            {d.matching_saved_condition ? (
              <Notice>
                A saved experiment condition matches these settings:{" "}
                <Link
                  to={`/explain?section=results&condition=${d.matching_saved_condition}`}
                >
                  {d.matching_saved_condition}
                </Link>
                . Its recorded predictions can be read separately; this preview
                does not recompute or validate those scores.
              </Notice>
            ) : (
              <Notice>
                No saved condition matches this setting. No anomaly score,
                prediction or heatmap is available for this reconstructed
                setting.
              </Notice>
            )}
            <div className="ex-chart-pair">
              <Plot
                data={[
                  {
                    x: d.mapping.input,
                    y: d.mapping.input,
                    name: "Identity",
                    mode: "lines",
                    line: { dash: "dot", color: "#66645f" },
                  },
                  {
                    x: d.mapping.input,
                    y: d.mapping.output,
                    name: family,
                    mode: "lines",
                    line: { color: "#276b92" },
                  },
                ]}
                layout={{
                  title: "Pixel mapping before uint8 rounding",
                  xaxis: {
                    title: { text: "Input intensity [0,1]" },
                    range: [0, 1],
                  },
                  yaxis: {
                    title: { text: "Output intensity [0,1]" },
                    range: [0, 1],
                  },
                }}
                height={300}
              />
              <Plot
                data={[
                  {
                    x: Array.from({ length: 256 }, (_, i) => i),
                    y: d.original.histogram,
                    name: "Original",
                    type: "bar",
                    opacity: 0.75,
                  },
                  {
                    x: Array.from({ length: 256 }, (_, i) => i),
                    y: d.transformed.histogram,
                    name: "Transformed",
                    type: "bar",
                    opacity: 0.75,
                  },
                ]}
                layout={{
                  title: "Full-resolution intensity counts",
                  barmode: "overlay",
                  xaxis: { title: { text: "Mean RGB intensity [0,255]" } },
                  yaxis: { title: { text: "Pixels" } },
                }}
                height={300}
              />
            </div>
            <DataTable
              rows={[
                {
                  view: "Original",
                  mean: d.original.mean.toFixed(3),
                  standard_deviation: d.original.std.toFixed(3),
                  pixels: d.original.histogram.reduce((a, b) => a + b, 0),
                },
                {
                  view: "Transformed (quantized)",
                  mean: d.transformed.mean.toFixed(3),
                  standard_deviation: d.transformed.std.toFixed(3),
                  pixels: d.transformed.histogram.reduce((a, b) => a + b, 0),
                },
              ]}
            />
            <p>
              Contrast center μ = {d.contrast_center_01.toFixed(5)}. Statistics
              use the {d.source_shape[1]} × {d.source_shape[0]} image before the
              display/model resize. Primary images have identical RGB channels.
            </p>
            <div className="ex-summary">
              <span>
                Strict low clipping:{" "}
                <strong>{pct(d.clipped_low_fraction)}</strong>
              </span>
              <span>
                Strict high clipping:{" "}
                <strong>{pct(d.clipped_high_fraction)}</strong>
              </span>
              <span>
                Quantized at 0:{" "}
                <strong>{pct(d.quantized_zero_fraction)}</strong>
              </span>
              <span>
                Quantized at 255:{" "}
                <strong>{pct(d.quantized_255_fraction)}</strong>
              </span>
            </div>
            <InterpretationPanel
              limits={
                <p>
                  A pixel histogram cannot establish which features drive the
                  detector. Digital clipping, mean, contrast and quantization
                  change together; do not label clipping as the isolated cause
                  of a saved performance change. This does not establish
                  physical lighting robustness.
                </p>
              }
            >
              <p>
                Strict clipping counts values outside [0,1] before clipping.
                Values already at an endpoint, or rounded to it, can be
                saturated without strict clipping. Compare the curve,
                full-resolution histogram and pixel statistics, then consult
                saved scores if a matching condition exists.
              </p>
            </InterpretationPanel>
            <details>
              <summary>Mapping values and histogram table</summary>
              <DataTable
                rows={d.mapping.input.map((x, i) => ({
                  input: x.toFixed(4),
                  output: d.mapping.output[i].toFixed(4),
                  intensity_bin: i,
                  original_pixels: d.original.histogram[i],
                  transformed_pixels: d.transformed.histogram[i],
                }))}
              />
            </details>
            <p>
              <SourceLink
                path="scripts/run_exp003_illumination_shift.py"
                label="Read the original transformation implementation"
              />{" "}
              ·{" "}
              <SourceLink
                path={d.source_path}
                label="Read registered image metadata"
              />
            </p>
            <small>
              Source SHA-256: <code>{d.source_sha256}</code>
            </small>
          </>
        )}
      </State>
    </section>
  );
}
