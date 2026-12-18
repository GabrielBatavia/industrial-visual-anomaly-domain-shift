import { useState } from "react";
import { Link } from "react-router-dom";
import { State, num, pct, useResource } from "../../common";
import { SourceLink } from "../shared";
import { Bars, Histogram, Provenance, bound } from "./Visuals";

export function SplitThumbnails({ split }) {
  const { data, error } = useResource(
    `/dataset/images?split=${split}&page_size=3`,
  );
  return (
    <div className="sci-split">
      <h4>
        {split === "train"
          ? "FIT"
          : split === "validation"
            ? "CALIBRATE"
            : "EVALUATE"}{" "}
        · {split}
      </h4>
      <State data={data} error={error}>
        {data && (
          <>
            <p>{data.total} registered images</p>
            <div className="sci-thumbs">
              {data.items.map((i) => (
                <Link
                  key={i.image_id}
                  to={`/explain?section=flow&flow=patchcore&view=diagram&image=${i.image_id}&condition=reference_1.00&node=${split === "train" ? "train" : split === "validation" ? "validation" : "test"}`}
                >
                  <img
                    src={i.image_url}
                    alt={`${i.original_filename}, ${i.ground_truth_class}`}
                    width="70"
                    height="70"
                  />
                  <small>{i.ground_truth_class}</small>
                </Link>
              ))}
            </div>
          </>
        )}
      </State>
    </div>
  );
}
export function DatasetInspector({ image, pixels }) {
  const { data, error } = useResource("/dataset/summary");
  return (
    <section className="sci-panel">
      <Provenance kind="recorded" />
      <h4>Actual collection and role boundaries</h4>
      <p>
        Selected source: <code>{image.relative_path}</code> ·{" "}
        {pixels?.source_shape?.[1] ?? image.width ?? "…"} ×{" "}
        {pixels?.source_shape?.[0] ?? image.height ?? "…"} pixels. Ground truth:{" "}
        {image.ground_truth_class}; role: {image.split}.
      </p>
      <State data={data} error={error}>
        {data && (
          <>
            <div className="sci-table">
              <table>
                <thead>
                  <tr>
                    <th>Recorded split</th>
                    <th>Ground-truth class</th>
                    <th>Images</th>
                    <th>Permitted use of labels</th>
                  </tr>
                </thead>
                <tbody>
                  {data.split_counts.map((r, i) => (
                    <tr key={i}>
                      <td>{r.split}</td>
                      <td>{r.ground_truth_class}</td>
                      <td>{r.count}</td>
                      <td>
                        {r.split === "train"
                          ? "Normal reference construction only"
                          : r.split === "validation"
                            ? "Normal-only threshold calibration"
                            : "Evaluation and error interpretation; never fitting/calibration"}
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
            <div className="sci-three">
              {["train", "validation", "test"].map((split) => (
                <SplitThumbnails key={split} split={split} />
              ))}
            </div>
            <details>
              <summary>Included and excluded dataset subsets</summary>
              <pre className="data">
                {JSON.stringify(data.collections, null, 2)}
              </pre>
              <p>
                The primary casting_512x512 collection is the protocol source.
                The secondary casting_data collection is excluded; no secondary
                images are substituted into this trace.
              </p>
            </details>
            <details>
              <summary>Overlap, similarity and acquisition limits</summary>
              {data.limitations.map((l) => (
                <p key={l}>{l}</p>
              ))}
              <pre className="data">
                {JSON.stringify(data.similarity_counts, null, 2)}
              </pre>
              <SourceLink
                path="data/splits/split_verification.json"
                label="Read saved split verification"
              />
              <br />
              <SourceLink
                path="outputs/audit002/dataset_integrity_verification.json"
                label="Read saved integrity audit"
              />
            </details>
          </>
        )}
      </State>
      {pixels && (
        <Bars
          values={pixels.original.histogram}
          title="Actual source histogram: x index = intensity 0–255; y = pixel count"
        />
      )}
    </section>
  );
}

export function PixelInspector({
  pixels,
  error,
  image,
  condition,
  params,
  change,
  mode = "transform",
}) {
  const [reveal, setReveal] = useState(50);
  return (
    <section className="sci-panel">
      <Provenance kind="recomputed" />
      <h4>
        {mode === "preprocess"
          ? "Decode, resize and normalize"
          : "How this digital condition changes the image"}
      </h4>
      <State data={pixels} error={error}>
        {pixels && (
          <>
            <p>
              {condition} ·{" "}
              {pixels.family === "brightness"
                ? "T(x) = clip(a·x, 0, 1)"
                : pixels.family === "gamma"
                  ? "T(x) = x^γ; γ < 1 brightens"
                  : "T(x) = clip(μ + c·(x − μ), 0, 1)"}
              . Transform full-resolution float32 pixels, then clip/round uint8
              before PIL Bilinear resize. These are synthetic digital
              perturbations, not measured physical lighting changes.
            </p>
            <div className="sci-image-comparison">
              <figure>
                <img
                  src={pixels.original_preview}
                  alt={`Original input ${image.original_filename}`}
                  width="256"
                  height="256"
                />
                <figcaption>Original RGB preview</figcaption>
              </figure>
              <figure>
                <div className="sci-reveal">
                  <img
                    src={pixels.transformed_preview}
                    alt={`Transformed ${condition} RGB input`}
                    width="256"
                    height="256"
                  />
                  <img
                    style={{ clipPath: `inset(0 ${100 - reveal}% 0 0)` }}
                    src={pixels.original_preview}
                    alt="Original portion of comparison"
                    width="256"
                    height="256"
                  />
                  <span style={{ left: `${reveal}%` }} />
                </div>
                <figcaption>
                  Original left / selected condition right
                </figcaption>
              </figure>
              <figure>
                <img
                  src={pixels.difference_preview}
                  alt="Absolute RGB pixel difference, not an anomaly heatmap"
                  width="256"
                  height="256"
                />
                <figcaption>
                  Absolute 8-bit RGB difference; mean{" "}
                  {num(pixels.difference_mean_absolute_8bit, 3)}. No anomaly
                  inference.
                </figcaption>
              </figure>
            </div>
            <label>
              Reveal original pixels
              <input
                aria-label="Reveal original pixels"
                type="range"
                min="0"
                max="100"
                value={reveal}
                onChange={(e) => setReveal(Number(e.target.value))}
              />
            </label>
            <div className="sci-two">
              <figure>
                <svg
                  viewBox="0 0 300 180"
                  role="img"
                  aria-label="Actual photometric transfer function"
                >
                  <path
                    d={`M30 10V150H280 M30 150L280 10`}
                    fill="none"
                    stroke="#85837e"
                    strokeDasharray="3 3"
                  />
                  <path
                    d={pixels.mapping.input
                      .map(
                        (x, i) =>
                          `${i ? "L" : "M"}${30 + x * 250} ${150 - pixels.mapping.output[i] * 140}`,
                      )
                      .join(" ")}
                    fill="none"
                    stroke="#276b92"
                    strokeWidth="2"
                  />
                  <text x="30" y="174">
                    Input intensity [0,1]
                  </text>
                  <text x="32" y="20">
                    Output intensity [0,1]
                  </text>
                </svg>
                <figcaption>
                  Actual operator convention; identity is dashed
                </figcaption>
              </figure>
              <figure>
                <svg
                  viewBox="0 0 300 180"
                  role="img"
                  aria-label="Original and transformed full-resolution intensity histograms"
                >
                  {["original", "transformed"].map((side, j) => {
                    const max = Math.max(
                      ...pixels.original.histogram,
                      ...pixels.transformed.histogram,
                    );
                    return (
                      <path
                        key={side}
                        d={pixels[side].histogram
                          .map(
                            (n, i) =>
                              `${i ? "L" : "M"}${30 + (i / 255) * 250} ${150 - (n / max) * 140}`,
                          )
                          .join(" ")}
                        fill="none"
                        stroke={j ? "#78602d" : "#276b92"}
                        strokeWidth="1.5"
                      />
                    );
                  })}
                  <path d="M30 10V150H280" fill="none" stroke="#85837e" />
                  <text x="30" y="174">
                    Intensity 0 to 255; pixel count
                  </text>
                </svg>
                <figcaption>
                  Full-resolution histograms: blue original, brown transformed.
                  Both total {pixels.source_shape[0] * pixels.source_shape[1]}{" "}
                  pixels.
                </figcaption>
              </figure>
            </div>
            <p>
              Strict clipping: {pct(pixels.clipped_low_fraction)} below zero,{" "}
              {pct(pixels.clipped_high_fraction)} above one. Quantized
              saturation: {pct(pixels.quantized_zero_fraction)} at zero;{" "}
              {pct(pixels.quantized_255_fraction)} at 255.
            </p>
            <details open={mode === "preprocess"}>
              <summary>
                Preprocessing dimensions, dtype and exact pixel arithmetic
              </summary>
              <ol>
                {pixels.preprocessing.sequence.map((s) => (
                  <li key={s}>{s}</li>
                ))}
              </ol>
              <p>
                {pixels.preprocessing.source_shape.join(" × ")} HWC uint8 → 256
                × 256 × 3 RGB → {pixels.preprocessing.tensor_shape.join(" × ")}{" "}
                CHW float32. Unit range:{" "}
                {pixels.preprocessing.unit_range
                  .map((n) => num(n, 5))
                  .join(" to ")}
                ; normalized range:{" "}
                {pixels.preprocessing.normalized_range
                  .map((n) => num(n, 5))
                  .join(" to ")}
                .
              </p>
              <div className="toolbar">
                <label>
                  Model-input pixel x
                  <input
                    type="number"
                    min="0"
                    max="255"
                    value={bound(params.get("px"), 255, 128)}
                    onChange={(e) =>
                      change({ px: String(bound(e.target.value, 255)) })
                    }
                  />
                </label>
                <label>
                  Model-input pixel y
                  <input
                    type="number"
                    min="0"
                    max="255"
                    value={bound(params.get("py"), 255, 128)}
                    onChange={(e) =>
                      change({ py: String(bound(e.target.value, 255)) })
                    }
                  />
                </label>
              </div>
              <div className="sci-table">
                <table>
                  <thead>
                    <tr>
                      <th>Channel</th>
                      <th>RGB byte</th>
                      <th>Byte / 255</th>
                      <th>Mean</th>
                      <th>Std</th>
                      <th>(x − mean) / std</th>
                    </tr>
                  </thead>
                  <tbody>
                    {["R", "G", "B"].map((c, i) => (
                      <tr key={c}>
                        <td>{c}</td>
                        <td>{pixels.preprocessing.pixel.rgb[i]}</td>
                        <td>{num(pixels.preprocessing.pixel.unit[i], 6)}</td>
                        <td>{num(pixels.preprocessing.mean[i], 3)}</td>
                        <td>{num(pixels.preprocessing.std[i], 3)}</td>
                        <td>
                          {num(pixels.preprocessing.pixel.normalized[i], 6)}
                        </td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
              <p>{pixels.preprocessing.limitation}</p>
              <p>
                Normalization applies fixed channel statistics; it does not undo
                arbitrary illumination transformations or guarantee invariant
                CNN features.
              </p>
            </details>
          </>
        )}
      </State>
    </section>
  );
}

export function CalibrationInspector({ params, change, image }) {
  const requested = Number(params.get("percentile") ?? 95),
    percentile = Number.isFinite(requested)
      ? Math.max(0, Math.min(100, requested))
      : 95;
  const { data, error } = useResource(
    "/explorer/calibration?percentile=" + percentile,
  );
  const chart = params.get("calchart") || "sorted";
  return (
    <section className="sci-panel">
      <Provenance kind="derived" />
      <h4>Recorded validation scores and percentile calculation</h4>
      <div className="toolbar">
        <label>
          Calibration chart
          <select
            aria-label="Calibration chart"
            value={chart}
            onChange={(e) => change({ calchart: e.target.value })}
          >
            <option value="sorted">Sorted scores</option>
            <option value="histogram">Histogram</option>
            <option value="ecdf">Empirical CDF</option>
            <option value="box">Boxplot</option>
          </select>
        </label>
        <label>
          Sandbox percentile
          <input
            aria-label="Sandbox percentile"
            type="range"
            min="0"
            max="100"
            step=".1"
            value={percentile}
            onChange={(e) => change({ percentile: e.target.value })}
          />
        </label>
        <output>{percentile}%</output>
        <button onClick={() => change({ percentile: "95" })}>
          Restore official P95 view
        </button>
      </div>
      <State data={data} error={error}>
        {data && (
          <>
            <p>
              <strong>
                Official frozen threshold: {num(data.official_threshold, 9)}
              </strong>{" "}
              · {data.count} validation normals · {data.official_above_or_equal}
              /{data.count} scores at/above it (
              {pct(data.official_false_positive_fraction)} validation
              false-positive proportion using saved CSV values).
            </p>
            {data.rows.some((r) => r.image_id === image.image_id) && (
              <p>
                This image’s saved validation score:{" "}
                {num(
                  data.rows.find((r) => r.image_id === image.image_id)
                    .anomaly_score,
                  6,
                )}
                . Sorted position{" "}
                {data.rows.findIndex((r) => r.image_id === image.image_id) + 1}{" "}
                of {data.count}. No test outcome is assigned here.
              </p>
            )}
            <p className="notice">
              Educational sandbox: P{percentile} of rounded CSV scores ={" "}
              {num(data.sandbox_threshold, 9)}; {data.sandbox_above_or_equal}{" "}
              at/above. The official threshold remains unchanged.
            </p>
            {chart === "histogram" ? (
              <Histogram
                values={data.rows.map((r) => r.anomaly_score)}
                title="Actual validation-normal anomaly scores"
                threshold={data.official_threshold}
              />
            ) : chart === "ecdf" ? (
              <figure>
                <svg
                  viewBox="0 0 650 220"
                  role="img"
                  aria-label="Empirical CDF of 80 saved calibration scores"
                >
                  <path d="M40 15V180H620" fill="none" stroke="#85837e" />
                  {data.rows.map((r, i) => {
                    const min = data.rows[0].anomaly_score,
                      span = data.rows.at(-1).anomaly_score - min;
                    return (
                      <circle
                        key={r.image_id}
                        cx={40 + ((r.anomaly_score - min) / span) * 570}
                        cy={180 - ((i + 1) / data.count) * 165}
                        r="3"
                        fill={
                          image.image_id === r.image_id ? "#943128" : "#276b92"
                        }
                        onClick={() =>
                          change({
                            image: r.image_id,
                            condition: "reference_1.00",
                          })
                        }
                      >
                        <title>
                          {r.image_id}: score {r.anomaly_score}, F(x)=
                          {(i + 1) / data.count}
                        </title>
                      </circle>
                    );
                  })}
                  <text x="40" y="210">
                    Anomaly score; each point's y = cumulative proportion
                  </text>
                </svg>
              </figure>
            ) : chart === "box" ? (
              <ValidationBox rows={data.rows} />
            ) : (
              <Bars
                values={data.rows.map((r) => r.anomaly_score)}
                selected={data.rows.findIndex(
                  (r) => r.image_id === image.image_id,
                )}
                title="Saved calibration scores in ascending order"
                threshold={data.official_threshold}
                onSelect={(i) =>
                  change({
                    image: data.rows[i].image_id,
                    condition: "reference_1.00",
                  })
                }
              />
            )}
            <label>
              Inspect a validation sample
              <select
                aria-label="Inspect a validation sample"
                value={
                  data.rows.some((r) => r.image_id === image.image_id)
                    ? image.image_id
                    : ""
                }
                onChange={(e) =>
                  change({ image: e.target.value, condition: "reference_1.00" })
                }
              >
                <option value="" disabled>
                  Choose a saved validation score
                </option>
                {data.rows.map((r) => (
                  <option key={r.image_id} value={r.image_id}>
                    {r.original_filename} · {r.anomaly_score}
                  </option>
                ))}
              </select>
            </label>
            <p>
              Linear interpolation: h = (n − 1)·p ={" "}
              {num(data.quantile.zero_based_rank, 4)}. Between zero-based ranks{" "}
              {data.quantile.lower_index} ({data.quantile.lower_score}) and{" "}
              {data.quantile.upper_index} ({data.quantile.upper_score}), use
              weight {num(data.quantile.weight, 4)}.
            </p>
            <p>{data.limitation}</p>
            <p>
              A nominal 5% calibration tail is not a 5% held-out false-positive
              guarantee: sampling uncertainty, changed input distributions and
              score transfer all matter. Test labels never choose this
              threshold.
            </p>
            <SourceLink path={data.source} />
            <br />
            <SourceLink path={data.threshold_source} />
          </>
        )}
      </State>
    </section>
  );
}
function ValidationBox({ rows }) {
  const values = rows.map((r) => r.anomaly_score),
    quantile = (p) => {
      const h = (values.length - 1) * p,
        lo = Math.floor(h);
      return values[lo] + (values[Math.ceil(h)] - values[lo]) * (h - lo);
    };
  const points = [
      values[0],
      quantile(0.25),
      quantile(0.5),
      quantile(0.75),
      values.at(-1),
    ],
    x = (v) => 40 + ((v - points[0]) / (points[4] - points[0])) * 560;
  return (
    <figure>
      <svg
        viewBox="0 0 650 150"
        role="img"
        aria-label="Actual validation score boxplot with min/max whiskers"
      >
        <line
          x1={x(points[0])}
          x2={x(points[4])}
          y1="65"
          y2="65"
          stroke="#66645f"
        />
        <rect
          x={x(points[1])}
          y="40"
          width={x(points[3]) - x(points[1])}
          height="50"
          fill="#edf3f6"
          stroke="#276b92"
        />
        <line
          x1={x(points[2])}
          x2={x(points[2])}
          y1="40"
          y2="90"
          stroke="#943128"
        />
        {points.map((v, i) => (
          <text key={i} x={x(v)} y={i % 2 ? 115 : 135} textAnchor="middle">
            {num(v, 4)}
          </text>
        ))}
      </svg>
      <figcaption>
        Min, Q1, median, Q3, max; whiskers are actual min/max, not a 1.5×IQR
        outlier rule.
      </figcaption>
    </figure>
  );
}
