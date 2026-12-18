import { useState } from "react";
import { Link } from "react-router-dom";
import { State, num, pct, DataTable, useResource } from "../../common";
import { SourceLink } from "../shared";
import { outcome } from "../pipelineData";
import { NeighborProjection, SharedHistogram } from "./FeatureComparison";
import {
  Bars,
  Histogram,
  PairedAxis,
  Provenance,
  Raster,
  bound,
} from "./Visuals";

export function NeighborInspector({ image, condition, params, change }) {
  const index = bound(params.get("patch"), 1023),
    offset = bound(params.get("dim"), 1535);
  const { data, error } = useResource(
    `/explorer/patch?${new URLSearchParams({ image_id: image.image_id, condition, index: String(index), offset: String(offset) })}`,
  );
  return (
    <section className="sci-panel">
      <Provenance kind="recomputed" />
      <h4>Exact nearest-normal descriptor search</h4>
      <p>
        For each query q ∈ R¹⁵³⁶, d(q) = minᵢ √Σⱼ(qⱼ − mᵢⱼ)². The original
        implementation uses float32 torch.cdist with Euclidean L2, not squared
        L2 or projected-space distance.
      </p>
      <State data={data} error={error}>
        {data && (
          <>
            <p>
              Selected patch {index}: original nearest row{" "}
              {data.original.neighbors[0].index}, selected-condition nearest row{" "}
              {data.shifted.neighbors[0].index}.{" "}
              {data.original.neighbors[0].index ===
              data.shifted.neighbors[0].index
                ? "The nearest reference row is unchanged."
                : "The nearest reference row changed."}
            </p>
            <NeighborProjection
              original={data.original}
              shifted={data.shifted}
            />
            <div className="sci-two">
              {["original", "shifted"].map((side) => (
                <div key={side}>
                  <h4>
                    {side === "original"
                      ? "Original condition"
                      : "Selected condition"}
                  </h4>
                  <div className="sci-table">
                    <table>
                      <thead>
                        <tr>
                          <th>Rank</th>
                          <th>Memory row</th>
                          <th>Actual torch L2</th>
                          <th>Float64 arithmetic check</th>
                        </tr>
                      </thead>
                      <tbody>
                        {data[side].neighbors.map((n, i) => (
                          <tr key={i}>
                            <td>{i + 1}</td>
                            <td>
                              <button
                                onClick={() =>
                                  change({
                                    memrow: String(n.index),
                                    node: "bank",
                                  })
                                }
                              >
                                Row {n.index}
                              </button>
                            </td>
                            <td>{num(n.distance, 8)}</td>
                            <td>{num(n.direct_float64_l2_check, 8)}</td>
                          </tr>
                        ))}
                      </tbody>
                    </table>
                  </div>
                  <p>
                    Patch distance: {num(data[side].raw_distance, 8)}.
                    Projection coordinates for this query: (
                    {data[side].projection.map((v) => num(v, 4)).join(", ")}).
                    These are descriptive coordinates, not distances used for
                    scoring.
                  </p>
                </div>
              ))}
            </div>
            <details>
              <summary>
                Inspect a numerical slice of query and nearest memory vector
              </summary>
              <div className="sci-table">
                <table>
                  <thead>
                    <tr>
                      <th>Feature</th>
                      <th>Original query</th>
                      <th>Selected query</th>
                      <th>Selected nearest memory</th>
                      <th>Squared component difference</th>
                    </tr>
                  </thead>
                  <tbody>
                    {data.dimensions.map((dim, i) => (
                      <tr key={dim}>
                        <td>{dim}</td>
                        <td>{num(data.original.vector_slice[i], 7)}</td>
                        <td>{num(data.shifted.vector_slice[i], 7)}</td>
                        <td>
                          {num(data.shifted.neighbors[0].vector_slice[i], 7)}
                        </td>
                        <td>
                          {num(
                            (data.shifted.vector_slice[i] -
                              data.shifted.neighbors[0].vector_slice[i]) **
                              2,
                            9,
                          )}
                        </td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
              <p>
                This is a {data.dimensions.length}-component slice; summing only
                this slice does not give the full 1,536-dimensional distance.
                The float64 check may differ slightly from torch.cdist's float32
                accumulation; it does not select a new neighbor.
              </p>
            </details>
            <p className="notice">
              {data.limitation} Tied nearest distances may have more than one
              valid row index.
            </p>
          </>
        )}
      </State>
    </section>
  );
}

export function MapScoreInspector({
  image,
  inspector,
  condition,
  params,
  change,
  fullMap = false,
  pixels,
}) {
  const { data, error } = useResource(
    `/explorer/maps?${new URLSearchParams({ image_id: image.image_id, condition, grid_only: String(!fullMap) })}`,
  );
  const patch = bound(params.get("patch"), 1023),
    mode = ["raw", "upsampled", "smoothed"].includes(params.get("mapmode"))
      ? params.get("mapmode")
      : "raw";
  const [opacity, setOpacity] = useState(0.55);
  const difference =
    fullMap && data?.shifted[mode] && data?.original[mode]
      ? data.shifted[mode].map((row, i) =>
          row.map((v, j) => v - data.original[mode][i][j]),
        )
      : null;
  const differenceLimit = difference
    ? Math.max(...difference.flat().map(Math.abs), 1e-12)
    : 1;
  return (
    <section
      className="sci-panel"
      aria-label="Interactive patch distances and maps"
    >
      <h4>
        {fullMap
          ? "Inspect actual spatial distance responses"
          : "From 1,024 patch distances to one image score"}
      </h4>
      {fullMap && (
        <div className="toolbar">
          <label>
            Map representation
            <select
              aria-label="Map representation"
              value={mode}
              onChange={(e) => change({ mapmode: e.target.value })}
            >
              <option value="raw">Raw 32 × 32 patch distances</option>
              <option value="upsampled">Bilinear upsampled 256 × 256</option>
              <option value="smoothed">Gaussian-smoothed 256 × 256</option>
            </select>
          </label>
          <label>
            Overlay opacity
            <input
              aria-label="Overlay opacity"
              type="range"
              min="0"
              max="1"
              step=".05"
              value={opacity}
              onChange={(e) => setOpacity(Number(e.target.value))}
            />
          </label>
        </div>
      )}
      <State data={data} error={error}>
        {data && (
          <>
            <Provenance kind={data.category} />
            <p>
              Raw maximum: <strong>{num(data.raw_max, 8)}</strong> at patch{" "}
              {data.max_index}; smoothed maximum: {num(data.smoothed_max, 8)}.
              The image score is the raw maximum. Smoothing never replaces this
              scoring rule.
            </p>
            <button onClick={() => change({ patch: String(data.max_index) })}>
              Select maximum-distance patch
            </button>
            <div className="sci-two">
              {["original", "shifted"].map((side) => {
                const values = data[side][fullMap ? mode : "raw"];
                return values ? (
                  <Raster
                    key={side}
                    values={values}
                    scale={data.scale}
                    title={`${side === "original" ? "Original" : "Selected condition"} · ${fullMap ? mode : "raw"} · fixed validation scale`}
                    patch={patch}
                    onPatch={(i) => change({ patch: String(i) })}
                  />
                ) : (
                  <p key={side} className="notice">
                    The unsmoothed upsampled array was not saved in this
                    historical diagnostic case. Raw and smoothed arrays are
                    available; no substitute map is invented.
                  </p>
                );
              })}
            </div>
            {fullMap && data.shifted[mode] && (
              <>
                <div className="sci-two">
                  <figure className="sci-overlay">
                    <div>
                      <img
                        src={
                          pixels?.transformed_preview ??
                          inspector.transformed_preview_url
                        }
                        alt="Selected-condition RGB image under actual distance overlay"
                        width="256"
                        height="256"
                      />
                      <div className="sci-overlay-map">
                        <Raster
                          values={data.shifted[mode]}
                          scale={data.scale}
                          title="Actual selected distance overlay"
                          opacity={opacity}
                          patch={patch}
                          onPatch={(i) => change({ patch: String(i) })}
                        />
                      </div>
                    </div>
                    <figcaption>
                      Overlay opacity {pct(opacity)}. Fixed scale [
                      {data.scale.join(", ")}]; values outside that range clip
                      for display, never for scoring.
                    </figcaption>
                  </figure>
                  <Raster
                    values={difference}
                    scale={[-differenceLimit, differenceLimit]}
                    difference
                    title="Selected minus original distance · symmetric scale"
                    patch={patch}
                    onPatch={(i) => change({ patch: String(i) })}
                  />
                </div>
              </>
            )}
            <Bars
              values={data.shifted.raw.flat()}
              selected={patch}
              onSelect={(i) => change({ patch: String(i) })}
              title="All 1,024 actual raw patch distances; x = row-major index, y = L2 distance"
              threshold={data.threshold}
            />
            <SharedHistogram
              original={data.original.raw.flat()}
              shifted={data.shifted.raw.flat()}
              title="Original versus selected patch-distance distributions"
            />
            <p>
              Highest distances:{" "}
              {data.top_indices.map((i) => (
                <button
                  key={i}
                  aria-pressed={i === patch}
                  onClick={() => change({ patch: String(i) })}
                >
                  {i}: {num(data.shifted.raw[Math.floor(i / 32)][i % 32], 5)}
                </button>
              ))}
            </p>
            <p>{data.limitation}</p>
            {data.entry.comparison && (
              <p>
                Recorded image score:{" "}
                {num(data.entry.comparison.recorded_score, 6)}; this artifact's
                recomputed score:{" "}
                {num(data.entry.comparison.recomputed_score, 8)}. Recorded CSV
                scores retain their source precision.
              </p>
            )}
            {fullMap && inspector.stored_map.available && (
              <div className="pipeline-map" aria-label="Stored map evidence">
                <Provenance kind="recorded" />
                <h4>Original saved diagnostic panel</h4>
                <img
                  src={`/api/artifacts/image?root_id=casting_active&path=${encodeURIComponent(inspector.stored_map.panel_relative_path)}`}
                  alt="Original saved EXP003 diagnostic panel"
                  width="1400"
                  height="700"
                />
                <SourceLink
                  path={inspector.stored_map.npz_relative_path}
                  label="Read stored raw-map provenance"
                />
              </div>
            )}
          </>
        )}
      </State>
      {error && (
        <button
          onClick={() =>
            change({
              image: "casting_512x512_ok_front_cast_ok_0_5728",
              condition: "brightness_0.60",
              node: "map",
            })
          }
        >
          Show an actual saved map case
        </button>
      )}
    </section>
  );
}

export function DecisionInspector({ inspector, condition, catalog }) {
  const image = inspector.image,
    row = inspector.condition_prediction;
  if (image.split !== "test")
    return (
      <p className="notice">
        This {image.split} sample has no held-out test outcome. Calibration and
        training traces are not test-performance evidence.
      </p>
    );
  if (!row)
    return (
      <p className="notice">
        No recorded paired prediction exists for this selected condition.
      </p>
    );
  const threshold = catalog?.frozen_threshold ?? row.fixed_threshold,
    originalOutcome = outcome(image.ground_truth_class, row.original_pred),
    shiftedOutcome = outcome(image.ground_truth_class, row.shifted_pred);
  return (
    <section className="sci-panel">
      <Provenance kind="recorded" />
      <h4>Saved outcome for this image</h4>
      <div className="sci-facts">
        <span>
          Ground truth <strong>{image.ground_truth_class}</strong>
        </span>
        <span>
          Saved prediction{" "}
          <strong>
            {row.shifted_pred ? "Defective" : "Normal"} · {shiftedOutcome}
          </strong>
        </span>
        <span>
          Saved score <strong>{num(row.shifted_score, 6)}</strong>
        </span>
        <span>
          Frozen threshold <strong>{num(threshold, 9)}</strong>
        </span>
      </div>
      <PairedAxis
        original={row.original_score}
        shifted={row.shifted_score}
        threshold={threshold}
        title="Paired saved scores relative to the unchanged threshold"
      />
      <p>
        {originalOutcome} → {shiftedOutcome}. Paired original score:{" "}
        {num(row.original_score, 6)} · original prediction:{" "}
        {row.original_pred ? "defective" : "normal"}. Selected score minus
        threshold: {num(row.shifted_score - threshold, 9)} (margin from rounded
        saved score).{" "}
        {row.original_pred !== row.shifted_pred
          ? "The saved prediction changed under this condition."
          : "The saved prediction did not change under this condition."}
      </p>
      <p>
        Recorded labels remain authoritative. Floating-point recomputation near
        a threshold can change a label even when the numerical score difference
        is small; extraction comparisons are disclosed separately. A prediction
        is not ground truth and a score is not a probability.
      </p>
      <SourceLink
        path="experiments/004_illumination_shift_stress_test/per_image_predictions.csv"
        label="Read saved prediction source"
      />
    </section>
  );
}

export function EvaluationInspector({ condition, variant = "robustness" }) {
  const evidenceCondition =
    variant === "baseline" ? "reference_1.00" : condition;
  const baseline = useResource("/results/exp001"),
    paired = useResource(
      "/explain/conditions/" + encodeURIComponent(evidenceCondition),
    );
  const [chart, setChart] = useState("roc");
  return (
    <section className="sci-panel">
      <Provenance kind="recorded" />
      <h4>From predictions to research evidence</h4>
      <p>
        EXP001 establishes baseline discrimination; EXP002 examines
        observational associations; EXP003 compares paired digital shifts with
        the detector and threshold frozen. These answer distinct questions.
      </p>
      <State data={paired.data} error={paired.error}>
        {paired.data && (
          <>
            <div className="sci-facts">
              <span>
                Recorded condition AUROC
                <strong>{num(paired.data.ranking.condition_auroc, 5)}</strong>
              </span>
              <span>
                Fixed-threshold FPR
                <strong>
                  {pct(paired.data.shifted.fpr)} ({paired.data.shifted.fp}/
                  {paired.data.shifted.normal_count})
                </strong>
              </span>
              <span>
                Fixed-threshold FNR
                <strong>
                  {pct(paired.data.shifted.fnr)} ({paired.data.shifted.fn}/
                  {paired.data.shifted.defective_count})
                </strong>
              </span>
            </div>
            <div className="sci-table">
              <table>
                <thead>
                  <tr>
                    <th>{evidenceCondition}</th>
                    <th>Predicted normal</th>
                    <th>Predicted defective</th>
                  </tr>
                </thead>
                <tbody>
                  <tr>
                    <th>Actual normal</th>
                    <td>TN {paired.data.shifted.tn}</td>
                    <td>FP {paired.data.shifted.fp}</td>
                  </tr>
                  <tr>
                    <th>Actual defective</th>
                    <td>FN {paired.data.shifted.fn}</td>
                    <td>TP {paired.data.shifted.tp}</td>
                  </tr>
                </tbody>
              </table>
            </div>
            <p>
              AUROC measures relative ranking. FPR/FNR depend on a decision
              threshold. Both classes can move above a frozen threshold while
              their ordering stays good.
            </p>
            <Link
              to={`/explain?section=results&condition=${evidenceCondition}`}
            >
              Inspect distributions, transitions and ranking versus decisions
            </Link>
          </>
        )}
      </State>
      <details open={variant === "baseline"}>
        <summary>Baseline ROC / precision-recall and score evidence</summary>
        <label>
          Baseline curve
          <select
            aria-label="Baseline curve"
            value={chart}
            onChange={(e) => setChart(e.target.value)}
          >
            <option value="roc">ROC curve</option>
            <option value="pr">Precision-recall curve</option>
          </select>
        </label>
        <State data={baseline.data} error={baseline.error}>
          {baseline.data && (
            <>
              <Curve
                values={
                  chart === "roc"
                    ? baseline.data.curves.roc
                    : baseline.data.curves.pr
                }
                kind={chart}
              />
              <p>
                Curves derived from saved rounded baseline scores. Saved class
                denominators: 89 normal and 781 defective; threshold is not
                chosen from these test labels.
              </p>
              <div className="sci-two">
                <Histogram
                  values={baseline.data.score_distributions.test_normal}
                  title="Saved baseline normal scores"
                />
                <Histogram
                  values={baseline.data.score_distributions.test_defective}
                  title="Saved baseline defective scores"
                />
              </div>
              <Link to="/results?experiment=exp001">
                Read baseline metrics and saved uncertainty
              </Link>
            </>
          )}
        </State>
      </details>
      <details>
        <summary>
          Recorded statistical evidence and interpretation limits
        </summary>
        <SavedAnalysis
          experiment={variant === "association" ? "exp002" : "exp003"}
        />
      </details>
      <p>
        Historical test-set reuse makes later analysis exploratory. Confidence
        intervals and paired tests describe the stored analysis, not independent
        physical-lighting validation. EXP004 is not implemented or launched by
        this interface.
      </p>
      <Link to="/review">
        Read independent scientific review and limitations
      </Link>
    </section>
  );
}
function Curve({ values, kind }) {
  if (!values) return <p>Curve unavailable in the source response.</p>;
  const xs = kind === "roc" ? values.fpr : values.recall,
    ys = kind === "roc" ? values.tpr : values.precision;
  return (
    <figure>
      <svg
        viewBox="0 0 650 280"
        role="img"
        aria-label={
          kind === "roc"
            ? "Baseline ROC from saved scores"
            : "Baseline precision-recall from saved scores"
        }
      >
        <path d="M40 10V245H625" fill="none" stroke="#85837e" />
        <path
          d={xs
            .map(
              (x, i) => `${i ? "L" : "M"}${40 + 580 * x} ${245 - 230 * ys[i]}`,
            )
            .join(" ")}
          fill="none"
          stroke="#276b92"
          strokeWidth="2"
        />
        <text x="40" y="274">
          {kind === "roc"
            ? "False-positive rate [0,1]; y: true-positive rate [0,1]"
            : "Recall [0,1]; y: precision [0,1]"}
        </text>
      </svg>
    </figure>
  );
}
export function SavedAnalysis({ experiment }) {
  const { data, error } = useResource("/results/" + experiment);
  const [table, setTable] = useState("");
  const tables = data?.tables ?? {},
    names = Object.keys(tables),
    selected = Object.hasOwn(tables, table)
      ? table
      : (names.find((n) => /paired|mcnemar|correl|bootstrap/i.test(n)) ??
        names[0]);
  const [page, setPage] = useState(0),
    rows = tables[selected] ?? [];
  return (
    <State data={data} error={error}>
      {data && (
        <>
          <label>
            Saved analysis table
            <select
              aria-label="Saved analysis table"
              value={selected ?? ""}
              onChange={(e) => {
                setTable(e.target.value);
                setPage(0);
              }}
            >
              {names.map((n) => (
                <option key={n} value={n}>
                  {n}
                </option>
              ))}
            </select>
          </label>
          <p>
            {rows.length} source rows.{" "}
            {data.foreground_correction_note ??
              "Read table-specific denominators, multiplicity adjustments and confidence interval definitions before interpreting a result."}
          </p>
          {data.scientific_disclosures?.length > 0 && (
            <details>
              <summary>Recorded scientific disclosures</summary>
              {data.scientific_disclosures.map((note) => (
                <p key={note}>{note}</p>
              ))}
            </details>
          )}
          {rows.length ? (
            <>
              <DataTable rows={rows.slice(page * 15, page * 15 + 15)} />
              <div className="toolbar">
                <button disabled={!page} onClick={() => setPage(page - 1)}>
                  Previous analysis rows
                </button>
                <button
                  disabled={(page + 1) * 15 >= rows.length}
                  onClick={() => setPage(page + 1)}
                >
                  Next analysis rows
                </button>
              </div>
            </>
          ) : (
            <p>No rows were imported for this saved table.</p>
          )}
          <Link to={`/results?experiment=${experiment}`}>
            Open complete Results Explorer
          </Link>
        </>
      )}
    </State>
  );
}
