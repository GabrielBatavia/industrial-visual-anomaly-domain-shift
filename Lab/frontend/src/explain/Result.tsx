import { Link } from "react-router-dom";
import Plot from "../Plot";
import { DataTable, Notice, pct, State, useResource } from "../common";
import { EvidenceLabel, InterpretationPanel, SourceLink } from "./shared";
import { Prediction, rethreshold } from "./decisions";

export function Result({ params, change }) {
  const condition = params.get("condition") || "brightness_0.60";
  const all = useResource("/results/exp003");
  const resource = useResource(
    "/explain/conditions/" + encodeURIComponent(condition),
  );
  const explore = params.has("threshold");
  const threshold = explore ? Number(params.get("threshold")) : null;
  const invalid =
    explore &&
    (!Number.isFinite(threshold) || threshold < 0 || threshold > 1000000);
  return (
    <section aria-label="Scientific result explainer">
      <h2>Ranking is not a fixed-threshold decision</h2>
      <p>
        Follow the same image IDs from original scores to shifted scores and
        their recorded decisions.
      </p>
      <label>
        Saved condition
        <select
          value={condition}
          onChange={(e) =>
            change({
              condition: e.target.value,
              transition: null,
              threshold: null,
            })
          }
        >
          {!all.data?.conditions.some((c) => c.condition_id === condition) && (
            <option>{condition}</option>
          )}
          {all.data?.conditions.map((c) => (
            <option key={c.condition_id}>{c.condition_id}</option>
          ))}
        </select>
      </label>
      {all.error && <Notice>{all.error}</Notice>}
      {invalid ? (
        <Notice>
          Threshold must be a finite nonnegative score no greater than
          1,000,000.{" "}
          <button onClick={() => change({ threshold: null })}>
            Restore recorded decisions
          </button>
        </Notice>
      ) : (
        <State data={resource.data} error={resource.error}>
          {resource.data && (
            <ResultEvidence
              base={resource.data}
              threshold={threshold}
              change={change}
              params={params}
            />
          )}
        </State>
      )}
    </section>
  );
}

function ResultEvidence({ base, threshold, change, params }) {
  const d = rethreshold(base, threshold);
  const exploratory = threshold !== null;
  const classId = params.get("class") === "defective" ? 1 : 0;
  const rows: Prediction[] = d.predictions.filter((r) => r.label === classId);
  const names = classId ? ["FN", "TP"] : ["TN", "FP"];
  const transitions = names.flatMap((from) =>
    names.map((to) => ({
      from,
      to,
      count: rows.filter(
        (r) => r.original_outcome === from && r.shifted_outcome === to,
      ).length,
    })),
  );
  const selected = params.get("transition") || "all";
  const visible = rows.filter(
    (r) =>
      selected === "all" ||
      selected === r.original_outcome + "-" + r.shifted_outcome,
  );
  const allVulnerability = params.get("vscope") === "all";
  const vulnerability = base.vulnerable_normals.map((r) => ({
    image_id: r.image_id,
    rejections: allVulnerability
      ? r.rejected_conditions
      : r.rejected_noncollapse,
    conditions: allVulnerability
      ? r.condition_count
      : r.noncollapse_condition_count,
  }));
  const fpChange = d.shifted.fp - d.original.fp;
  const minScore = Math.min(
    ...d.predictions.map((r) => Math.min(r.original_score, r.shifted_score)),
    0,
  );
  const maxScore =
    Math.ceil(
      Math.max(
        ...d.predictions.map((r) =>
          Math.max(r.original_score, r.shifted_score),
        ),
      ) * 100,
    ) / 100;
  const normal = base.predictions.filter((r) => r.label === 0),
    defective = base.predictions.filter((r) => r.label === 1);
  const normalScores = normal.flatMap((r) => [
    r.original_score,
    r.shifted_score,
  ]);
  const normalLow = Math.floor(Math.min(...normalScores) * 100) / 100 - 0.01;
  const normalHigh = Math.ceil(Math.max(...normalScores) * 100) / 100 + 0.01;
  const summary = [
    { view: "Original", ...d.original },
    { view: d.condition.condition_id, ...d.shifted },
  ].map((r) => ({
    ...r,
    fpr: pct(r.fpr),
    fnr: pct(r.fnr),
    balanced_accuracy: pct(r.balanced_accuracy),
  }));
  return (
    <>
      <EvidenceLabel kind={exploratory ? "exploratory" : "measured"} />
      <p className="muted">
        Source: saved EXP003 predictions. {d.shifted.normal_count} normal /{" "}
        {d.shifted.defective_count} defective images.{" "}
        {exploratory
          ? "Labels below are recalculated from six-decimal saved CSV scores, not new inference or calibration."
          : "Decisions use recorded labels, preserving their original precision."}
      </p>
      <div className="ex-summary" aria-live="polite">
        <span>
          Source AUROC <strong>{pct(d.ranking.condition_auroc)}</strong>
        </span>
        <span>
          FPR <strong>{pct(d.shifted.fpr)}</strong>
        </span>
        <span>
          FNR <strong>{pct(d.shifted.fnr)}</strong>
        </span>
        <span>
          Threshold <strong>{d.selected_threshold.toFixed(6)}</strong>
        </span>
      </div>
      <details className="ex-threshold" open={exploratory}>
        <summary>Explore how the decision threshold changes counts</summary>
        <label className="inline-label">
          <input
            type="checkbox"
            checked={exploratory}
            onChange={(e) =>
              change({
                threshold: e.target.checked
                  ? String(base.recorded_threshold)
                  : null,
                transition: null,
              })
            }
          />
          Use exploratory threshold (saved scores only)
        </label>
        {exploratory && (
          <>
            <div className="ex-slider">
              <label>
                Exploratory threshold
                <input
                  aria-label="Exploratory threshold"
                  type="range"
                  min={minScore}
                  max={Math.max(maxScore, d.selected_threshold)}
                  step=".000001"
                  value={d.selected_threshold}
                  onChange={(e) => change({ threshold: e.target.value })}
                />
              </label>
              <label>
                Threshold score
                <input
                  type="number"
                  min="0"
                  max="1000000"
                  step=".000001"
                  value={d.selected_threshold}
                  onChange={(e) => {
                    if (e.target.value !== "")
                      change({ threshold: e.target.value });
                  }}
                />
              </label>
            </div>
            <button
              onClick={() => change({ threshold: null, transition: null })}
            >
              Restore recorded decisions
            </button>
            <p className="notice">
              Exploratory counts may differ near the original threshold because
              saved scores are rounded. Both original and shifted images use
              your selected threshold. No value is written back. Do not choose a
              thesis threshold by tuning on this inspected test set.
            </p>
          </>
        )}
      </details>
      <InterpretationPanel
        limits={
          <p>
            These repeated synthetic conditions do not isolate clipping,
            acquisition bias or a physical defect mechanism. Results are
            exploratory on the already-inspected test set. FPR has only{" "}
            {d.shifted.normal_count} normal observations; do not interpret a
            percentage as a guaranteed future rate.
          </p>
        }
      >
        <p>
          AUROC asks how well defective scores rank above normal scores across
          thresholds. Its recorded value is {pct(d.ranking.condition_auroc)}{" "}
          (reference {pct(d.ranking.reference_auroc)}). Moving one decision
          threshold does not change that source ranking statistic.
        </p>
        {d.ranking.condition_auroc < d.ranking.reference_auroc - 0.05 && (
          <p>
            <strong>Ranking also deteriorates in this condition.</strong> The
            AUROC is more than five percentage points below reference; this
            cannot be summarized as only a fixed-threshold transfer problem.
          </p>
        )}
        <p>
          At {d.selected_threshold.toFixed(6)}, {d.shifted.fp} of{" "}
          {d.shifted.normal_count} normal images are rejected, versus{" "}
          {d.original.fp} originally ({fpChange >= 0 ? "+" : ""}
          {fpChange}). FPR changes by{" "}
          {((d.shifted.fpr - d.original.fpr) * 100).toFixed(2)} percentage
          points. A shared score shift can cross a fixed threshold while much of
          the between-class ordering remains intact.
        </p>
        {d.shifted.fp === d.shifted.normal_count && d.shifted.fn === 0 && (
          <p>
            <strong>All-positive collapse:</strong> every image is rejected.
            Zero FNR here accompanies 100% FPR and 50% balanced accuracy; it is
            not a useful inspection success.
          </p>
        )}
        {d.shifted.fp === 0 && d.shifted.tp === 0 && (
          <p>
            <strong>All-negative collapse:</strong> every image is accepted.
            Zero FPR here accompanies 100% FNR and 50% balanced accuracy;
            eliminating false alarms this way does not provide useful defect
            detection.
          </p>
        )}
        {exploratory && (
          <p>
            The AUROC above is still the recorded source value. This view
            changes labels from saved scores only; it does not produce a new
            AUROC estimate or a newly validated operating point.
          </p>
        )}
      </InterpretationPanel>
      <h3>Where does the threshold intersect the score distributions?</h3>
      <div className="ex-chart-pair">
        <Plot
          data={[
            {
              x: normal.map((r) => r.original_score),
              name: "Original normal",
              type: "histogram",
              histnorm: "probability",
              opacity: 0.75,
              xbins: {
                start: normalLow,
                end: normalHigh,
                size: (normalHigh - normalLow) / 40,
              },
            },
            {
              x: normal.map((r) => r.shifted_score),
              name: "Shifted normal",
              type: "histogram",
              histnorm: "probability",
              opacity: 0.75,
              xbins: {
                start: normalLow,
                end: normalHigh,
                size: (normalHigh - normalLow) / 40,
              },
            },
          ]}
          layout={{
            title: "Normal score distributions",
            barmode: "overlay",
            xaxis: {
              title: { text: "Feature-distance image score" },
              range: [normalLow, normalHigh],
            },
            yaxis: { title: { text: "Fraction within normal class" } },
            shapes: [
              {
                type: "line",
                x0: d.selected_threshold,
                x1: d.selected_threshold,
                y0: 0,
                y1: 1,
                yref: "paper",
                line: { color: "#37352f", dash: "dash" },
              },
            ],
          }}
          height={330}
        />
        <Plot
          data={[
            {
              x: normal.map((r) => r.shifted_score),
              name: "Normal",
              type: "histogram",
              histnorm: "probability",
              opacity: 0.75,
              xbins: { start: 0, end: maxScore, size: maxScore / 40 },
            },
            {
              x: defective.map((r) => r.shifted_score),
              name: "Defective",
              type: "histogram",
              histnorm: "probability",
              opacity: 0.75,
              xbins: { start: 0, end: maxScore, size: maxScore / 40 },
            },
          ]}
          layout={{
            title: "Shifted class distributions",
            barmode: "overlay",
            xaxis: {
              title: { text: "Shifted feature-distance score" },
              range: [0, maxScore],
            },
            yaxis: { title: { text: "Fraction within each class" } },
            shapes: [
              {
                type: "line",
                x0: d.selected_threshold,
                x1: d.selected_threshold,
                y0: 0,
                y1: 1,
                yref: "paper",
                line: { color: "#37352f", dash: "dash" },
              },
            ],
          }}
          height={330}
        />
      </div>
      <p>
        Bars are normalized within each class/distribution to avoid the 89/781
        imbalance hiding the normal tail. Each dashed line is the selected
        threshold; scores at or above it are rejected. Bin boundaries are shared
        across overlays.
      </p>
      <p className="muted">
        Score bins and axis ranges stay fixed when you move the threshold: the
        scores themselves have not changed. A threshold outside a panel's score
        range is off-panel; the count table still includes every image.
      </p>
      <DataTable
        rows={summary}
        columns={[
          "view",
          "tn",
          "fp",
          "fn",
          "tp",
          "normal_count",
          "defective_count",
          "fpr",
          "fnr",
          "balanced_accuracy",
        ]}
      />
      <h3>Which images cross the threshold?</h3>
      <div className="toolbar">
        <label>
          Transition class
          <select
            value={classId ? "defective" : "normal"}
            onChange={(e) =>
              change({ class: e.target.value, transition: null })
            }
          >
            <option value="normal">Normal</option>
            <option value="defective">Defective</option>
          </select>
        </label>
        <button onClick={() => change({ transition: null })}>
          Show all {rows.length} images
        </button>
      </div>
      <Plot
        data={[
          {
            type: "sankey",
            orientation: "h",
            node: {
              label: [
                "Original " + names[0],
                "Original " + names[1],
                "Shifted " + names[0],
                "Shifted " + names[1],
              ],
              pad: 18,
              thickness: 18,
              color: ["#276b92", "#8b5046", "#276b92", "#8b5046"],
            },
            link: {
              source: transitions.map((t) => names.indexOf(t.from)),
              target: transitions.map((t) => 2 + names.indexOf(t.to)),
              value: transitions.map((t) => t.count),
              color: "rgba(39,107,146,0.30)",
            },
          },
        ]}
        layout={{
          title: `Prediction transitions · ${rows.length} ${classId ? "defective" : "normal"} images`,
        }}
        height={280}
      />
      <p>
        Band width is the number of image IDs, not a causal pathway. TN/FP refer
        to normal images; FN/TP refer to defective images. Use the buttons below
        to inspect the exact IDs in each band.
      </p>
      <div className="toolbar">
        {transitions.map((t) => (
          <button
            key={t.from + t.to}
            aria-pressed={selected === t.from + "-" + t.to}
            onClick={() => change({ transition: t.from + "-" + t.to })}
          >
            {t.from} → {t.to}: {t.count}
          </button>
        ))}
      </div>
      <Plot
        data={[
          {
            x: rows.map((r) => r.original_score),
            y: rows.map((r) => r.shifted_score),
            text: rows.map((r) => r.image_id),
            type: "scatter",
            mode: "markers",
            name: classId ? "Defective" : "Normal",
            marker: { size: 5, color: "#276b92" },
            hovertemplate:
              "%{text}<br>Original %{x:.6f}<br>Shifted %{y:.6f}<extra></extra>",
          },
        ]}
        layout={{
          title: "Paired original and shifted scores",
          xaxis: { title: { text: "Original score" }, range: [0, maxScore] },
          yaxis: { title: { text: "Shifted score" }, range: [0, maxScore] },
          shapes: [
            {
              type: "line",
              xref: "paper",
              x0: 0,
              x1: 1,
              y0: d.selected_threshold,
              y1: d.selected_threshold,
              line: { color: "#37352f", dash: "dash" },
            },
            {
              type: "line",
              yref: "paper",
              y0: 0,
              y1: 1,
              x0: d.selected_threshold,
              x1: d.selected_threshold,
              line: { color: "#37352f", dash: "dash" },
            },
          ],
        }}
        height={330}
      />
      <p role="status">
        {visible.length} image IDs in the selected transition.
      </p>
      {visible.length ? (
        <DataTable
          rows={visible.map((r) => ({
            ...r,
            image_id: (
              <Link
                to={`/inspector?image=${r.image_id}&condition=${d.condition.condition_id}`}
              >
                {r.image_id}
              </Link>
            ),
          }))}
          columns={[
            "image_id",
            "original_score",
            "shifted_score",
            "original_outcome",
            "shifted_outcome",
          ]}
        />
      ) : (
        <Notice>
          No image IDs follow this transition at the selected operating point.
        </Notice>
      )}
      <details>
        <summary>Vulnerable normal images: choose the condition scope</summary>
        <EvidenceLabel kind="measured" />
        <label>
          Vulnerability scope
          <select
            aria-label="Vulnerability scope"
            value={allVulnerability ? "all" : "noncollapse"}
            onChange={(e) => change({ vscope: e.target.value })}
          >
            <option value="noncollapse">
              Shifted conditions excluding all-positive collapse
            </option>
            <option value="all">
              All saved conditions, including reference and collapse
            </option>
          </select>
        </label>
        <p>
          These counts use recorded predictions across{" "}
          {vulnerability[0]?.conditions ?? 0} conditions in the selected
          descriptive scope. They do not change with the exploratory threshold
          above and do not measure independent physical parts.{" "}
          {vulnerability.filter((r) => r.rejections > 0).length} of{" "}
          {base.vulnerable_normals.length} normal IDs were rejected at least
          once.
        </p>
        <p>
          Three saved conditions reject every image. Including them means every
          normal ID is rejected at least three times, which obscures differences
          between images. The narrower view excludes those all-positive
          conditions and the shared reference, leaving 11 shifted conditions.
          This is a descriptive subset, not a new robustness score or
          independent confirmation.
        </p>
        <DataTable
          rows={vulnerability.map((r) => ({
            ...r,
            image_id: (
              <Link
                to={`/inspector?image=${r.image_id}&condition=${d.condition.condition_id}`}
              >
                {r.image_id}
              </Link>
            ),
          }))}
        />
      </details>
      <div className="toolbar">
        <Link to={`/results?tab=exp003&condition=${d.condition.condition_id}`}>
          Read full condition evidence and saved intervals
        </Link>
        <Link to="/review">Read scientific review limits</Link>
        <SourceLink
          path={d.source_path}
          label="Read saved per-image predictions"
        />
      </div>
    </>
  );
}
