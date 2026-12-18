import { Link } from "react-router-dom";
import {
  DataTable,
  Details,
  Fields,
  Notice,
  State,
  pct,
  num,
  useResource,
} from "../common";
import Plot from "../Plot";

export function PhaseOne({ params, change }) {
  const summary = useResource("/phase1/summary");
  const d = summary.data;
  const requested = params.get("condition") ?? "brightness_0.60";
  const condition = d?.conditions?.some((r) => r.condition_id === requested)
    ? requested
    : "brightness_0.60";
  const detail = useResource(
    "/phase1/condition/" + encodeURIComponent(condition),
  );
  const provenance = useResource("/phase1/provenance");
  const label = params.get("class") ?? "";
  const outcome = params.get("transition") ?? "";
  const rows = (detail.data?.rows ?? []).filter(
    (r) =>
      (!label || String(r.numeric_label) === label) &&
      (!outcome || r.transition === outcome),
  );
  const cases = (d?.cases ?? []).filter((r) => r.condition_id === condition);
  const selected =
    cases.find((r) => r.case_id === params.get("case")) ??
    cases.find((r) => r.transition === "new_false_positive") ??
    cases[0];
  const source = d?.conditions?.find((r) => r.condition_id === condition);
  return (
    <section className="phase1-evidence" aria-labelledby="phase1-heading">
      <h2 id="phase1-heading">Phase 1: measured feature drift</h2>
      <State data={d} error={summary.error}>
        {d && !d.available && <Notice>{d.reason}</Notice>}
        {d?.available && (
          <>
            <Notice>
              <strong>Validated exploratory release: {d.version}</strong>
              <p>
                {d.validation.images} source images × {d.validation.conditions}{" "}
                unique conditions. Saved scores are reused; new feature
                measurements reproduce them with maximum error{" "}
                {num(d.validation.score_error_max, 9)} and no label changes. No
                training or mitigation was performed.
              </p>
            </Notice>
            <Details title="Scientific scope and interpretation limits">
              {d.limitations.map((x) => (
                <p key={x}>{x}</p>
              ))}
            </Details>
            <h3>Ranking and fixed-threshold robustness</h3>
            <p>
              Historical parameters are not severity matched across families.
              Rates use the same 89 normal and 781 defective source images; the
              source threshold remains fixed.
            </p>
            <div className="columns">
              {["brightness", "gamma", "contrast"].map((family) => (
                <Plot
                  key={family}
                  data={["auroc", "fpr", "fnr"].map((metric) => {
                    const selected = d.conditions
                      .filter(
                        (r) => r.family === family || r.family === "reference",
                      )
                      .sort((a, b) => a.param - b.param);
                    return {
                      name: metric.toUpperCase(),
                      x: selected.map((r) => r.param),
                      y: selected.map((r) => r[metric]),
                      mode: "lines+markers",
                    };
                  })}
                  layout={{
                    title: family + ": ranking and decisions",
                    xaxis: { title: { text: "Historical parameter" } },
                    yaxis: {
                      title: { text: "Proportion (0–1)" },
                      range: [0, 1.02],
                    },
                  }}
                />
              ))}
            </div>
            <DataTable
              rows={d.conditions.map((r) => ({
                condition: r.condition_id,
                auroc: num(r.auroc, 6),
                fpr: pct(r.fpr),
                fnr: pct(r.fnr),
                fp: r.fp,
                fn: r.fn,
              }))}
            />
            <label>
              Historical condition
              <select
                aria-label="Phase 1 condition"
                value={condition}
                onChange={(e) =>
                  change({ condition: e.target.value, case: null })
                }
              >
                {d.conditions.map((r) => (
                  <option key={r.condition_id}>{r.condition_id}</option>
                ))}
              </select>
            </label>
            {source && (
              <p>
                Selected condition: <strong>{condition}</strong>; AUROC{" "}
                {num(source.auroc, 6)}, FPR {pct(source.fpr)}, FNR{" "}
                {pct(source.fnr)}. Source τ = {num(d.threshold, 10)}.
              </p>
            )}
            <State data={detail.data} error={detail.error}>
              {detail.data && (
                <>
                  <h3>Shared PCA: image-mean feature proxies</h3>
                  <p>
                    {d.pca.basis}. {d.pca.proxy}. Variance ratios in the
                    training bank:{" "}
                    {d.pca.explained_variance_ratio
                      .map((v) => pct(v))
                      .join(", ")}
                    . These plots do not define anomaly scores or measure defect
                    localization.
                  </p>
                  <Plot
                    data={[0, 1].flatMap((classId) =>
                      [false, true]
                        .filter(
                          (shifted) =>
                            condition !== "reference_1.00" || !shifted,
                        )
                        .map((shifted) => {
                          const g = detail.data.rows.filter(
                            (r) => r.numeric_label === classId,
                          );
                          return {
                            name:
                              (classId ? "Defective" : "Normal") +
                              (shifted ? " shifted" : " clean"),
                            type: "scatter",
                            mode: "markers",
                            x: g.map((r) => r[shifted ? "pca1" : "clean_pca1"]),
                            y: g.map((r) => r[shifted ? "pca2" : "clean_pca2"]),
                            text: g.map((r) => r.image_id),
                            marker: {
                              size: 5,
                              opacity: shifted ? 0.7 : 0.3,
                              symbol: shifted ? "x" : "circle",
                              color: classId ? "#a13d37" : "#276b92",
                            },
                            hovertemplate:
                              "%{text}<br>PC1 %{x:.5f}, PC2 %{y:.5f}<extra>%{fullData.name}</extra>",
                          };
                        }),
                    )}
                    layout={{
                      title: "One normal-bank basis for every condition",
                      xaxis: {
                        title: { text: "PC1" },
                        range: d.pca_extent.pca1,
                      },
                      yaxis: {
                        title: { text: "PC2" },
                        range: d.pca_extent.pca2,
                      },
                    }}
                  />
                  <h3>Aligned-patch and layer sensitivity</h3>
                  <p>
                    Each row is a class median of per-image measurements. Final
                    patch L2/cosine use all 1,024 aligned 1,536-D descriptors.
                    Native layer shifts use their own grids; normalized
                    Frobenius shifts support within-layer comparisons. Cosine
                    has small float32 identity residuals.
                  </p>
                  <DataTable
                    rows={d.feature_summary
                      .filter((r) => r.condition_id === condition)
                      .map((r) => ({
                        class: r.class_subset,
                        n: r.n,
                        mean_patch_l2: num(r.patch_l2_mean_median, 6),
                        p95_patch_l2: num(r.patch_l2_p95_median, 6),
                        cosine_distance: num(r.patch_cosine_mean_median, 7),
                        relative_layer2: num(
                          r.layer2_relative_frobenius_median,
                          6,
                        ),
                        relative_layer3: num(
                          r.layer3_relative_frobenius_median,
                          6,
                        ),
                        mean_abs_nn_change: num(r.nn_abs_change_mean_median, 6),
                      }))}
                  />
                  <h3>Paired raw score distributions</h3>
                  <Plot
                    data={[0, 1].flatMap((classId) =>
                      [false, true].map((shifted) => ({
                        name:
                          (classId ? "Defective" : "Normal") +
                          (shifted ? " shifted" : " clean"),
                        type: "histogram",
                        x: detail.data.rows
                          .filter((r) => r.numeric_label === classId)
                          .map(
                            (r) =>
                              r[shifted ? "shifted_score" : "original_score"],
                          ),
                        xbins: {
                          start: d.score_extent[0],
                          end: d.score_extent[1],
                          size: (d.score_extent[1] - d.score_extent[0]) / 40,
                        },
                        opacity: shifted ? 0.6 : 0.25,
                        marker: { color: classId ? "#a13d37" : "#276b92" },
                      })),
                    )}
                    layout={{
                      title:
                        "Saved feature-distance scores, shared bins across conditions",
                      barmode: "overlay",
                      xaxis: {
                        title: { text: "Raw image anomaly score" },
                        range: d.score_extent,
                      },
                      yaxis: { title: { text: "Images" } },
                      shapes: [
                        {
                          type: "line",
                          x0: d.threshold,
                          x1: d.threshold,
                          y0: 0,
                          y1: 1,
                          yref: "paper",
                          line: { dash: "dash", color: "#37352f" },
                        },
                      ],
                    }}
                  />
                  <Details title="Paired uncertainty and drift-score associations">
                    <p>
                      Observed condition-minus-reference changes with 2,000
                      stratified paired resamples. Pointwise intervals assume
                      image sampling; candidate sensitivity does not establish
                      physical independence. Spearman associations are within
                      class/condition, not causal mechanisms.
                    </p>
                    <DataTable
                      rows={d.intervals
                        .filter((r) => r.condition_id === condition)
                        .map((r) => ({
                          metric: r.metric,
                          observed_delta: num(r.observed_delta, 6),
                          ci95_low: num(r.ci95_low, 6),
                          ci95_high: num(r.ci95_high, 6),
                        }))}
                    />
                    <DataTable
                      rows={d.associations
                        .filter((r) => r.condition_id === condition)
                        .map((r) => ({
                          class: r.class_subset,
                          n: r.n,
                          spearman: num(r.spearman_drift_abs_score_delta, 5),
                          holm_p: r.holm_p_28_associations,
                        }))}
                    />
                  </Details>
                  <h3>Paired failure explorer</h3>
                  <div className="toolbar">
                    <label>
                      Ground truth
                      <select
                        value={label}
                        onChange={(e) =>
                          change({ class: e.target.value || null })
                        }
                      >
                        <option value="">Both classes</option>
                        <option value="0">Normal</option>
                        <option value="1">Defective</option>
                      </select>
                    </label>
                    <label>
                      Prediction transition
                      <select
                        value={outcome}
                        onChange={(e) =>
                          change({ transition: e.target.value || null })
                        }
                      >
                        <option value="">All transitions</option>
                        {[
                          "stable_correct",
                          "stable_incorrect",
                          "new_false_positive",
                          "new_false_negative",
                          "corrected_error",
                        ].map((x) => (
                          <option key={x} value={x}>
                            {x.replaceAll("_", " ")}
                          </option>
                        ))}
                      </select>
                    </label>
                  </div>
                  <p role="status">
                    {rows.length} paired images. Sorted by largest absolute
                    score change.
                  </p>
                  <DataTable
                    max={50}
                    rows={[...rows]
                      .sort((a, b) => b.abs_score_change - a.abs_score_change)
                      .map((r) => ({
                        image: (
                          <Link
                            to={
                              "/inspector?image=" +
                              encodeURIComponent(r.image_id) +
                              "&condition=" +
                              encodeURIComponent(condition)
                            }
                          >
                            {r.image_id}
                          </Link>
                        ),
                        truth: r.numeric_label,
                        clean_score: num(r.original_score, 6),
                        shifted_score: num(r.shifted_score, 6),
                        predictions: r.original_pred + " → " + r.shifted_pred,
                        transition: r.transition,
                        mean_patch_l2: num(r.patch_l2_mean, 6),
                      }))}
                  />
                </>
              )}
            </State>
            <h3>Protocol-selected case gallery</h3>
            {cases.length ? (
              <>
                <label>
                  Measured case
                  <select
                    aria-label="Phase 1 case"
                    value={selected.case_id}
                    onChange={(e) => change({ case: e.target.value })}
                  >
                    {cases.map((r) => (
                      <option key={r.case_id} value={r.case_id}>
                        {r.case_id}: {r.transition} · {r.image_id}
                      </option>
                    ))}
                  </select>
                </label>
                <p>
                  {selected.selection_reason.replaceAll("_", " ")}. These
                  examples are not a prevalence estimate. Panels show raw
                  distance maps on the fixed validation display scale, without
                  pixel ground truth.
                </p>
                <img
                  className="phase1-case"
                  src={"/api/phase1/case/" + selected.case_id}
                  width="1440"
                  height="456"
                  alt={
                    selected.image_id +
                    ", " +
                    selected.condition_id +
                    ", " +
                    selected.transition +
                    ": original and transformed images, raw scores and nearest-distance maps"
                  }
                />
                <a
                  className="phase1-panel-link"
                  href={"/api/phase1/case/" + selected.case_id}
                  target="_blank"
                  rel="noreferrer"
                >
                  Open the measured panel at full resolution
                </a>
              </>
            ) : (
              <p className="empty">
                No shifted case panel for the reference condition. Select a
                recorded perturbation to inspect actual failures and stable
                examples.
              </p>
            )}
            <Details title="Frozen protocol, environment and provenance">
              <State data={provenance.data} error={provenance.error}>
                {provenance.data && (
                  <>
                    <pre className="data">{provenance.data.protocol}</pre>
                    <Fields
                      record={provenance.data.environment}
                      keys={Object.keys(provenance.data.environment)}
                    />
                    <DataTable
                      rows={Object.entries(provenance.data.source_hashes).map(
                        ([path, hash]) => ({
                          source: (
                            <Link
                              to={
                                "/archives?root=casting_active&path=" +
                                encodeURIComponent(path)
                              }
                            >
                              {path}
                            </Link>
                          ),
                          sha256: hash,
                        }),
                      )}
                    />
                  </>
                )}
              </State>
            </Details>
            <h3>Reports and reproducible result tables</h3>
            <ul>
              {[
                "RESEARCH_FINDINGS.md",
                "STATISTICAL_ANALYSIS.md",
                "EXPERIMENT_PROTOCOL.yaml",
                "BASELINE_VERIFICATION.md",
                "DATASET_PROTOCOL_VALIDATION.md",
                "BASELINE_RESULTS.csv",
                "DOMAIN_SHIFT_RESULTS.csv",
                "FEATURE_DRIFT_RESULTS.csv",
                "PAIRED_FAILURE_ANALYSIS.csv",
                "REPRODUCIBILITY_GUIDE.md",
                "NEXT_PHASE_RECOMMENDATION.md",
              ].map((file) => (
                <li key={file}>
                  <a href={"/api/phase1/file/" + file}>{file}</a>
                </li>
              ))}
            </ul>
          </>
        )}
      </State>
    </section>
  );
}
