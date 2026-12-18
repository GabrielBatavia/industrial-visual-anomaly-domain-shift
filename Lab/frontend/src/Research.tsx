import { useContext, useState, useEffect } from "react";
import { Link, useSearchParams } from "react-router-dom";
import katex from "katex";
import { EvidenceContext, ConditionChart, ScientificBlock } from "./Scientific";
import {
  api,
  DataTable,
  Details,
  Fields,
  Notice,
  State,
  useResource,
  pct,
  num,
} from "./common";
import Plot from "./Plot";
import { ExperimentProposals } from "./Proposals";
import { referenceHref, SourceLink } from "./EvidenceLinks";
import { MethodologyFlow } from "./explain/science/MethodologyFlow";

export function Overview() {
  const { data: d, error } = useResource("/overview");
  return (
    <State data={d} error={error}>
      {d && (
        <>
          <p className="eyebrow">Phase E · Casting impeller research</p>
          <h1>Research overview</h1>
          <p className="lead">{d.working_title}</p>
          <Notice>{d.research_question}</Notice>
          <section
            className="study-entry"
            lang="id"
            aria-label="Mulai belajar penelitian"
          >
            <h2>Mulai dari pertanyaan, lalu telusuri buktinya</h2>
            <p>
              Pelajari alasan pemilihan topik, data, model, eksperimen, dan
              batas kesimpulan sebelum menyiapkan bimbingan atau menulis
              skripsi.
            </p>
            <Link to="/study">Buka panduan memahami penelitian</Link>
          </section>
          <div className="overview-evidence">
            <div>
              <h2>Baseline evidence</h2>
              <div className="metric-row">
                <ScientificBlock
                  block={{
                    type: "metric_card",
                    experimentId: "EXP001",
                    metricKey: "auroc",
                    label: "Image AUROC",
                  }}
                />
                <ScientificBlock
                  block={{
                    type: "metric_card",
                    experimentId: "EXP001",
                    metricKey: "false_positive_rate",
                    label: "Fixed-threshold FPR",
                  }}
                />
              </div>
              <Link to="/results">Examine ranking and decision stability</Link>
            </div>
            <div>
              <h2>Current focus</h2>
              <p>{d.current_focus}</p>
              <p className="status-label">EXP004 is unauthorized</p>
              <Link to="/decisions">Review pending research decisions</Link>
            </div>
          </div>
          <h2>Scientific limits to carry into meetings</h2>
          <ul>
            {d.outstanding_limitations.map((v, i) => (
              <li key={i}>{v}</li>
            ))}
          </ul>
          <h2>Photometric stress test</h2>
          <DataTable
            rows={d.exp003_key_conditions}
            columns={[
              "condition_id",
              "auroc",
              "fpr",
              "fnr",
              "tn",
              "fp",
              "fn",
              "tp",
            ]}
          />
          <p className="muted">
            Metrics in the table are proportions. Source: EXP003
            condition_metrics.csv. 89 normal / 781 defective.
          </p>
          <div className="columns">
            <section>
              <h2>Recent research pages</h2>
              {d.recent_pages.map((p) => (
                <p key={p.id}>
                  <Link to={`/pages/${p.id}`}>{p.title}</Link>
                  <small>
                    {p.updated_by} · revision {p.current_revision}
                  </small>
                </p>
              ))}
            </section>
            <section>
              <h2>Recent activity</h2>
              {d.recent_activity.map((a) => (
                <p key={a.id}>
                  {a.summary}
                  <small>{new Date(a.occurred_at).toLocaleString()}</small>
                </p>
              ))}
            </section>
          </div>
        </>
      )}
    </State>
  );
}

export function Journey() {
  const { data, error } = useResource("/journey");
  const sources = useResource("/settings");
  return (
    <>
      <h1>Research journey</h1>
      <p className="lead">
        The documented path from acoustic domain shift to casting image
        diagnostics.
      </p>
      <Notice>
        These milestones are reconstructed from historical artifacts. They are
        not captured live sessions.
      </Notice>
      <State data={data} error={error}>
        {data?.stages.map((s) => (
          <article className="journey-stage" key={s.id}>
            <div className="phase-mark">{s.phase_code}</div>
            <div>
              <small>{s.period_label}</small>
              <h2>{s.title}</h2>
              <p>{s.objective}</p>
              <Details title="Evidence, decisions and remaining limits">
                <Fields
                  record={s}
                  keys={[
                    "scientific_question",
                    "methods_investigated",
                    "work_performed",
                    "key_results",
                    "problems_encountered",
                    "decisions_made",
                    "decision_reasons",
                    "remaining_limitations",
                    "related_documents",
                    "status",
                  ]}
                />
                <h3>Open supporting sources</h3>
                <ul className="source-links">
                  {s.supporting_evidence.map((path: string) => {
                    const to = referenceHref(
                      path,
                      sources.data?.approved_roots ?? [],
                      s.phase_code === "Phase E" ? "casting_active" : undefined,
                    );
                    return (
                      <li key={path}>
                        {to ? (
                          <Link to={to}>{path}</Link>
                        ) : (
                          <span>
                            {path}
                            <small>
                              Reference retained; no unambiguous approved viewer
                              root.
                            </small>
                          </span>
                        )}
                      </li>
                    );
                  })}
                </ul>
                {s.related_experiments.length > 0 && (
                  <>
                    <h3>Related experiments</h3>
                    <ul>
                      {s.related_experiments.map((id: string) => (
                        <li key={id}>
                          {id.startsWith("HIST_") ? (
                            <span>
                              {id} (historical benchmark; see Experiments)
                            </span>
                          ) : (
                            <Link
                              to={"/experiments?q=" + encodeURIComponent(id)}
                            >
                              {id}
                            </Link>
                          )}
                        </li>
                      ))}
                    </ul>
                  </>
                )}
              </Details>
            </div>
          </article>
        ))}
      </State>
    </>
  );
}

export function Dataset() {
  const [params, setParams] = useSearchParams();
  const [compared, setCompared] = useState<string[]>([]);
  const summary = useResource("/dataset/summary");
  const query = new URLSearchParams(params);
  query.set("page_size", "24");
  const resource = useResource("/dataset/images?" + query.toString());
  const d = resource.data;
  const change = (key, value) => {
    const next = new URLSearchParams(params);
    value ? next.set(key, value) : next.delete(key);
    if (key !== "page") next.delete("page");
    setParams(next);
  };
  return (
    <>
      <h1>Dataset explorer</h1>
      <p className="lead">
        Casting product images, metadata and integrity evidence.
      </p>
      {summary.data && (
        <>
          <div className="summary-strip">
            {summary.data.collections.map((c) => (
              <span key={c.id}>
                <strong>{c.name}</strong> {c.image_count.toLocaleString()}{" "}
                images · {c.included_in_protocol ? "Included" : "Excluded"}
              </span>
            ))}
          </div>
          <p className="muted">
            CC BY-NC-ND 4.0. Gallery covers the primary casting_512x512
            protocol. Excluded collection is preserved as historical evidence.
          </p>
          <Details title="Split composition and integrity investigation">
            <DataTable rows={summary.data.split_counts} />
            <Similarity />
            <DataTable rows={summary.data.candidate_graph_summary} />
            <DataTable rows={summary.data.leakage_sensitivity} />
            <ul>
              {summary.data.limitations.map((l, i) => (
                <li key={i}>{l}</li>
              ))}
            </ul>
          </Details>
        </>
      )}
      <div className="toolbar">
        <label>
          Image or filename
          <input
            value={params.get("q") ?? ""}
            onChange={(e) => change("q", e.target.value)}
          />
        </label>
        {[
          ["split", ["train", "validation", "test"]],
          ["ground_truth_class", ["normal", "defective"]],
          ["outcome", ["TN", "FP", "FN", "TP"]],
          [
            "sort_by",
            [
              "image_id",
              "mean_intensity",
              "std_intensity",
              "exp001_score",
              "rejection_count_11",
            ],
          ],
        ].map(([key, opts]: any) => (
          <label key={key}>
            {key.replaceAll("_", " ")}
            <select
              aria-label={key.replaceAll("_", " ")}
              value={params.get(key) ?? ""}
              onChange={(e) => change(key, e.target.value)}
            >
              <option value="">All / default</option>
              {opts.map((o) => (
                <option key={o}>{o}</option>
              ))}
            </select>
          </label>
        ))}
        <label>
          Minimum intensity
          <input
            type="number"
            min="0"
            max="255"
            value={params.get("min_brightness") ?? ""}
            onChange={(e) => change("min_brightness", e.target.value)}
          />
        </label>
        <label>
          Maximum intensity
          <input
            type="number"
            min="0"
            max="255"
            value={params.get("max_brightness") ?? ""}
            onChange={(e) => change("max_brightness", e.target.value)}
          />
        </label>
        {[
          ["min_contrast", "Minimum contrast (intensity SD)"],
          ["max_contrast", "Maximum contrast (intensity SD)"],
        ].map(([key, title]) => (
          <label key={key}>
            {title}
            <input
              type="number"
              min="0"
              max="128"
              step="any"
              value={params.get(key) ?? ""}
              onChange={(e) => change(key, e.target.value)}
            />
          </label>
        ))}
      </div>
      {compared.length > 0 && (
        <div className="comparison">
          <h2>Image comparison</h2>
          <button onClick={() => setCompared([])}>Clear selection</button>
          <div className="mini-gallery">
            {compared.map((id) => (
              <figure key={id}>
                <img
                  width="192"
                  height="192"
                  src={`/api/dataset/images/${id}/file`}
                  alt={id}
                />
                <figcaption>
                  {id}
                  <br />
                  <Link to={`/inspector?image=${id}`}>Inspect</Link>
                </figcaption>
              </figure>
            ))}
          </div>
        </div>
      )}
      <State data={d} error={resource.error}>
        {d && (
          <>
            <div className="toolbar">
              <p>
                {d.total} matching images · page {d.page} of {d.total_pages}
              </p>
              <button
                disabled={d.page === 1}
                onClick={() => change("page", String(d.page - 1))}
              >
                Previous page
              </button>
              <button
                disabled={d.page >= d.total_pages}
                onClick={() => change("page", String(d.page + 1))}
              >
                Next page
              </button>
            </div>
            <div className="gallery">
              {d.items.map((i) => (
                <article key={i.image_id}>
                  <Link to={`/inspector?image=${i.image_id}`}>
                    <img
                      src={i.image_url}
                      alt={i.original_filename}
                      width="256"
                      height="256"
                      loading="lazy"
                    />
                  </Link>
                  <div>
                    <Link to={`/inspector?image=${i.image_id}`}>
                      {i.original_filename}
                    </Link>
                    <small>
                      {i.ground_truth_class} · {i.split} ·{" "}
                      {i.exp001_outcome ?? "No test prediction"}
                    </small>
                    <label className="inline-label">
                      <input
                        type="checkbox"
                        checked={compared.includes(i.image_id)}
                        disabled={
                          !compared.includes(i.image_id) && compared.length >= 4
                        }
                        onChange={(e) =>
                          setCompared(
                            e.target.checked
                              ? [...compared, i.image_id]
                              : compared.filter((id) => id !== i.image_id),
                          )
                        }
                      />{" "}
                      Compare image
                    </label>
                  </div>
                </article>
              ))}
            </div>
          </>
        )}
      </State>
    </>
  );
}
function Similarity() {
  const { data, error } = useResource("/dataset/similarity?page_size=100");
  return (
    <State data={data} error={error}>
      <h3>Similarity candidates, not confirmed physical identity</h3>
      <CandidateGraph />
      <DataTable
        rows={data?.items ?? data?.pairs ?? []}
        columns={[
          "pair_id",
          "image_id_1",
          "image_id_2",
          "classification",
          "is_train_test",
          "phash_hamming_dist",
          "best_rot_ssim",
        ]}
      />
    </State>
  );
}
function CandidateGraph() {
  const [threshold, setThreshold] = useState("0.99"),
    [group, setGroup] = useState(0);
  const { data, error } = useResource(
    "/dataset/candidate-graph?min_ssim=" + threshold,
  );
  const component =
    data?.components[Math.min(group, (data?.components.length ?? 1) - 1)];
  const nodes = component?.nodes ?? [];
  const coordinates = Object.fromEntries(
    nodes.map((id, i) => [
      id,
      [
        Math.cos((2 * Math.PI * i) / nodes.length),
        Math.sin((2 * Math.PI * i) / nodes.length),
      ],
    ]),
  );
  const edges = component?.edges ?? [];
  return (
    <>
      <div className="toolbar">
        <label>
          Minimum recorded rotation SSIM
          <select
            aria-label="Minimum recorded rotation SSIM"
            value={threshold}
            onChange={(e) => {
              setThreshold(e.target.value);
              setGroup(0);
            }}
          >
            {["0.90", "0.95", "0.98", "0.99", "0.995"].map((t) => (
              <option key={t}>{t}</option>
            ))}
          </select>
        </label>
        {component && (
          <label>
            Candidate component
            <select
              aria-label="Candidate component"
              value={group}
              onChange={(e) => setGroup(Number(e.target.value))}
            >
              {data.components.map((c, i) => (
                <option key={i} value={i}>
                  Component {i + 1} · {c.nodes.length} images · {c.edges.length}{" "}
                  edges
                </option>
              ))}
            </select>
          </label>
        )}
      </div>
      {error ? (
        <Notice>{error}</Notice>
      ) : component ? (
        <>
          <Plot
            data={[
              {
                x: edges.flatMap((e) => [
                  coordinates[e.image_id_1][0],
                  coordinates[e.image_id_2][0],
                  null,
                ]),
                y: edges.flatMap((e) => [
                  coordinates[e.image_id_1][1],
                  coordinates[e.image_id_2][1],
                  null,
                ]),
                type: "scatter",
                mode: "lines",
                line: { color: "#a7a9a3", width: 1 },
                hoverinfo: "skip",
                showlegend: false,
              },
              {
                x: nodes.map((n) => coordinates[n][0]),
                y: nodes.map((n) => coordinates[n][1]),
                text: nodes,
                type: "scatter",
                mode: "markers",
                marker: { size: 10, color: "#276b92" },
                hovertemplate: "%{text}<extra>Candidate image</extra>",
                showlegend: false,
              },
            ]}
            layout={{
              title: "Source-backed similarity candidate graph",
              xaxis: { visible: false },
              yaxis: { visible: false, scaleanchor: "x" },
            }}
          />
          <p className="muted">
            {data.candidate_edge_count} source edges meet this SSIM filter.
            Edges show heuristic similarity; layout positions have no scientific
            meaning. Connected candidates do not establish physical identity.
          </p>
          <div className="mini-gallery">
            {nodes.slice(0, 12).map((id) => (
              <Link key={id} to={"/inspector?image=" + id}>
                <img
                  src={"/api/dataset/images/" + id + "/file"}
                  width="96"
                  height="96"
                  alt={id}
                  loading="lazy"
                />
              </Link>
            ))}
          </div>
        </>
      ) : (
        <p>No candidate component meets this filter.</p>
      )}
    </>
  );
}

export function Results() {
  const [params, setParams] = useSearchParams();
  const requestedTab = params.get("tab") ?? "exp003";
  const tab = ["exp001", "exp002", "exp003"].includes(requestedTab)
    ? requestedTab
    : "exp003";
  const { data, error } = useResource("/results/" + tab);
  const requestedCondition = params.get("condition") ?? "brightness_0.60";
  const condition = data?.conditions?.some(
    (c) => c.condition_id === requestedCondition,
  )
    ? requestedCondition
    : "brightness_0.60";
  const change = (key: string, value: string) => {
    const next = new URLSearchParams(params);
    next.set(key, value);
    setParams(next);
  };
  return (
    <>
      <h1>Results explorer</h1>
      <p>
        <Link
          to={
            tab === "exp001"
              ? "/explain?section=flow&flow=protocol"
              : tab === "exp002"
                ? "/explain?section=compare"
                : "/explain?section=results&condition=" +
                  encodeURIComponent(condition)
          }
        >
          {tab === "exp001"
            ? "Explain the baseline protocol and its metrics"
            : tab === "exp002"
              ? "Explain association versus paired robustness analysis"
              : "Explain this result: ranking, threshold crossings and decision stability"}
        </Link>
      </p>
      <p className="lead">
        Ranking, score changes and fixed-threshold decisions answer different
        questions.
      </p>
      <div className="tabs">
        {["exp001", "exp002", "exp003"].map((t) => (
          <button
            aria-pressed={tab === t}
            key={t}
            onClick={() => change("tab", t)}
          >
            {t.toUpperCase()}
          </button>
        ))}
      </div>
      <State data={data} error={error}>
        {data && (
          <>
            {tab === "exp003" ? (
              <>
                <ConditionChart conditions={data.conditions} />
                <h2>Condition evidence</h2>
                <label>
                  Condition
                  <select
                    value={condition}
                    onChange={(e) => change("condition", e.target.value)}
                  >
                    {data.conditions.map((c) => (
                      <option key={c.condition_id}>{c.condition_id}</option>
                    ))}
                  </select>
                </label>
                <ConditionDetail id={condition} />
                <h2>Statistical evidence and confidence intervals</h2>
                <DeltaIntervals
                  conditions={data.conditions}
                  rows={data.tables.confidence_intervals ?? []}
                />
                <Details title="Individual image vulnerability">
                  <PredictionTable rows={data.individual_vulnerability} />
                </Details>
                {Object.entries(data.tables).map(([key, rows]: any) => (
                  <Details key={key} title={key.replaceAll("_", " ")}>
                    <DataTable rows={rows} />
                  </Details>
                ))}
                <Notice>
                  {data.scientific_disclosures.map((s, i) => (
                    <p key={i}>{s}</p>
                  ))}
                </Notice>
              </>
            ) : tab === "exp001" ? (
              <>
                <BaselineUncertainty data={data} />
                <Fields
                  record={data.metrics}
                  keys={Object.keys(data.metrics)}
                />
                <Notice>
                  Saved metrics.json uses rounded values. Independent review
                  recomputation is shown separately; the threshold must be
                  traced to its source precision.
                </Notice>
                <Details title="Independent recomputation">
                  <Fields
                    record={data.independent_metrics ?? {}}
                    keys={Object.keys(data.independent_metrics ?? {})}
                  />
                </Details>
                <div className="columns">
                  <Plot
                    data={[
                      {
                        x: data.curves.roc?.fpr,
                        y: data.curves.roc?.tpr,
                        type: "scatter",
                        mode: "lines",
                      },
                    ]}
                    layout={{
                      title: "Baseline ROC",
                      xaxis: {
                        title: { text: "False positive rate (proportion)" },
                      },
                      yaxis: {
                        title: { text: "True positive rate (proportion)" },
                      },
                    }}
                  />
                  <Plot
                    data={[
                      {
                        x: data.curves.pr?.recall,
                        y: data.curves.pr?.precision,
                        type: "scatter",
                        mode: "lines",
                        line: { shape: "vh" },
                      },
                    ]}
                    layout={{
                      title: "Baseline precision and recall",
                      xaxis: { title: { text: "Recall (proportion)" } },
                      yaxis: { title: { text: "Precision (proportion)" } },
                    }}
                  />
                </div>
                <p className="muted" lang="id">
                  Kurva memakai seluruh distinct threshold dari skor tersimpan;
                  ties digabung. Garis ROC menghubungkan titik empiris. PR
                  memakai langkah precision per kenaikan recall. Average
                  Precision (AP) dari artefak bukan luas trapezoidal kurva PR.
                  Sumber:{" "}
                  <SourceLink path="experiments/001_patchcore_baseline/predictions.csv">
                    predictions.csv EXP001
                  </SourceLink>
                  .
                </p>
                <Plot
                  data={Object.entries(data.score_distributions).map(
                    ([name, x]) => ({
                      name,
                      x,
                      type: "histogram",
                      opacity: 0.6,
                    }),
                  )}
                  layout={{
                    title: "Validation and test anomaly scores",
                    barmode: "overlay",
                    xaxis: {
                      title: { text: "Euclidean feature-distance image score" },
                    },
                    yaxis: { title: { text: "Images" } },
                  }}
                />
                <Details title="Validation threshold calibration">
                  <Fields
                    record={data.threshold ?? {}}
                    keys={Object.keys(data.threshold ?? {})}
                  />
                  <DataTable rows={data.validation_scores} />
                </Details>
                <h2>Misclassified images</h2>
                <PredictionTable rows={data.misclassified} />
              </>
            ) : (
              <>
                <Notice>{data.foreground_correction_note}</Notice>
                <Plot
                  data={["normal", "defective"].map((name) => ({
                    name,
                    x: data.image_photometrics
                      .filter((i) => i.ground_truth_class === name)
                      .map((i) => i.mean_intensity),
                    type: "histogram",
                    opacity: 0.6,
                  }))}
                  layout={{
                    title: "Class-wise mean intensity",
                    barmode: "overlay",
                    xaxis: { title: { text: "Mean intensity (0–255)" } },
                    yaxis: { title: { text: "Images" } },
                  }}
                />
                {Object.entries(data.tables).map(([key, rows]: any) => (
                  <Details key={key} title={key.replaceAll("_", " ")}>
                    <DataTable rows={rows} />
                  </Details>
                ))}
              </>
            )}
          </>
        )}
      </State>
    </>
  );
}
function BaselineUncertainty({ data }) {
  const interval = data.uncertainty?.fpr_wilson95;
  const validInterval =
    Array.isArray(interval) &&
    interval.length === 2 &&
    interval.every(
      (v) => typeof v === "number" && Number.isFinite(v) && v >= 0 && v <= 1,
    ) &&
    interval[0] <= interval[1];
  const counts = data.metrics.confusion_matrix;
  return (
    <section
      lang="id"
      className="baseline-context"
      aria-labelledby="baseline-context-title"
    >
      <h2 id="baseline-context-title">
        Baca false alarms bersama ketidakpastiannya
      </h2>
      <p>
        {counts ? (
          <>
            Baseline menolak{" "}
            <strong>
              {counts.false_positives} dari{" "}
              {counts.false_positives + counts.true_negatives} gambar normal
              test
            </strong>{" "}
            (FPR {pct(data.metrics.false_positive_rate)}).
          </>
        ) : (
          "Confusion counts tidak tersedia."
        )}{" "}
        Threshold berasal dari {data.threshold.validation_samples_count} gambar
        normal validation; P95 bukan jaminan FPR 5% pada data baru.
      </p>
      {validInterval ? (
        <>
          <p>
            Wilson 95% interval FPR yang tersimpan:{" "}
            <strong>
              {pct(interval[0])} sampai {pct(interval[1])}
            </strong>
            .
          </p>
          <p>
            <strong>Asumsi sumber:</strong>{" "}
            {data.uncertainty.assumptions ??
              "Tidak tercatat; interpretasi interval perlu diperiksa."}
          </p>
          <p>
            Interval ini tidak menyelesaikan ketergantungan komponen fisik atau
            membuktikan satu penyebab perubahan FPR.
          </p>
        </>
      ) : (
        <p role="status">
          Interval ketidakpastian tersimpan tidak tersedia atau tidak valid.
          Tidak ada nilai pengganti yang dihitung.
        </p>
      )}
      <p>
        <SourceLink
          path={
            data.uncertainty_source ??
            "independent_review/evidence/uncertainty.json"
          }
        >
          Periksa uncertainty.json reviewer dan semua asumsinya
        </SourceLink>
      </p>
    </section>
  );
}
function ConditionDetail({ id }: { id: string }) {
  const [flipped, setFlipped] = useState(false);
  const { data, error } = useResource(
    `/results/exp003/condition/${id}?flipped_only=${flipped}`,
  );
  return (
    <State data={data} error={error}>
      {data && (
        <>
          <div className="metric-row">
            {["auroc", "fpr", "fnr", "balanced_accuracy"].map((m) => (
              <div className="metric-block" key={m}>
                <span>{m.replaceAll("_", " ")}</span>
                <strong>{pct(data.condition[m])}</strong>
              </div>
            ))}
          </div>
          <ScientificBlock
            block={{
              type: "confusion_matrix",
              experimentId: "EXP003",
              conditionId: id,
            }}
          />
          <label className="inline-label">
            <input
              type="checkbox"
              checked={flipped}
              onChange={(e) => setFlipped(e.target.checked)}
            />{" "}
            Show changed predictions only
          </label>
          <ConditionDistributions data={data} />
          <PredictionTable rows={data.predictions} />
        </>
      )}
    </State>
  );
}
function PredictionTable({ rows }: { rows: any[] }) {
  return (
    <DataTable
      rows={rows.map((r) => ({
        ...r,
        image_id: (
          <Link
            to={`/inspector?image=${r.image_id}&condition=${r.condition_id ?? "reference_1.00"}`}
          >
            {r.image_id}
          </Link>
        ),
      }))}
      columns={
        rows[0]?.shifted_score !== undefined
          ? [
              "image_id",
              "ground_truth_class",
              "original_score",
              "shifted_score",
              "prediction_flipped",
              "abs_score_change",
            ]
          : ["image_id", "ground_truth_class", "exp001_score", "exp001_outcome"]
      }
    />
  );
}

export function Inspector() {
  const [params, setParams] = useSearchParams();
  const images = useResource("/dataset/images?page_size=1&split=test");
  const evidence = useContext(EvidenceContext);
  const image = params.get("image") ?? images.data?.items[0]?.image_id;
  const condition = params.get("condition") ?? "reference_1.00";
  const { data, error } = useResource(
    `/inspector/images/${image ?? "loading"}?condition_id=${condition}`,
  );
  const [zoom, setZoom] = useState(1);
  const [overlay, setOverlay] = useState(false);
  return (
    <>
      <h1>Image inspector</h1>
      {image && (
        <p>
          <Link
            to={`/explain?section=transform&image=${encodeURIComponent(image)}&family=${data?.selected_condition?.family === "gamma" ? "gamma" : data?.selected_condition?.family === "contrast" ? "contrast" : "brightness"}&parameter=${data?.selected_condition?.param ?? 1}`}
          >
            Explain the photometric transformation on this image
          </Link>
        </p>
      )}
      <div className="toolbar">
        <label>
          Image ID
          <input
            value={image ?? ""}
            onChange={(e) => setParams({ image: e.target.value, condition })}
          />
        </label>
        <label>
          Condition
          <select
            value={condition}
            onChange={(e) => setParams({ image, condition: e.target.value })}
          >
            {evidence?.exp003_conditions?.map((c) => (
              <option key={c.condition_id}>{c.condition_id}</option>
            ))}
          </select>
        </label>
        <label>
          Image zoom
          <input
            type="range"
            min="1"
            max="3"
            step=".25"
            value={zoom}
            onChange={(e) => setZoom(Number(e.target.value))}
          />
        </label>
      </div>
      <State data={data} error={image ? error : ""}>
        {data && (
          <>
            <p>
              {data.image.original_filename} · {data.image.ground_truth_class} ·{" "}
              {data.image.split}
            </p>
            <div className="image-comparison">
              {[
                [data.original_image_url, "Original 512 × 512"],
                [data.model_input_preview_url, "Reconstructed 256 × 256 input"],
                [
                  data.transformed_preview_url,
                  "Reconstructed photometric preview",
                ],
              ].map(([src, label]) => (
                <figure key={label}>
                  <div className="zoom-frame">
                    <img
                      src={src}
                      alt={label}
                      width="256"
                      height="256"
                      style={{ transform: `scale(${zoom})` }}
                    />
                  </div>
                  <figcaption>{label}</figcaption>
                </figure>
              ))}
            </div>
            <Notice>{data.transformed_preview_note}</Notice>
            <Fields
              record={data.condition_prediction ?? {}}
              keys={[
                "original_score",
                "shifted_score",
                "signed_score_change",
                "fixed_threshold",
                "original_pred",
                "shifted_pred",
                "prediction_flipped",
              ]}
            />
            {data.stored_map.available ? (
              <>
                <Notice>{data.stored_map.localization_disclaimer}</Notice>
                <label className="inline-label">
                  <input
                    type="checkbox"
                    checked={overlay}
                    onChange={(e) => setOverlay(e.target.checked)}
                  />{" "}
                  Overlay saved maps on reconstructed model-input previews
                </label>
                <div className="columns">
                  {[
                    "raw_patch_orig",
                    "raw_patch_shifted",
                    "smoothed_orig",
                    "smoothed_shifted",
                  ].map((key) => (
                    <Plot
                      key={key}
                      data={[
                        {
                          z: data.stored_map[key],
                          type: "heatmap",
                          zmin: 1.17,
                          zmax: 3.79,
                          colorscale: "Viridis",
                          opacity: overlay ? 0.6 : 1,
                          colorbar: { title: { text: "Distance" } },
                        },
                      ]}
                      layout={{
                        title: key.replaceAll("_", " "),
                        yaxis: { autorange: "reversed", scaleanchor: "x" },
                        xaxis: { constrain: "domain" },
                        images: overlay
                          ? [
                              {
                                source: key.endsWith("orig")
                                  ? data.model_input_preview_url
                                  : data.transformed_preview_url,
                                xref: "paper",
                                yref: "paper",
                                x: 0,
                                y: 1,
                                sizex: 1,
                                sizey: 1,
                                sizing: "stretch",
                                layer: "below",
                              },
                            ]
                          : [],
                      }}
                    />
                  ))}
                </div>
              </>
            ) : (
              <Notice>{data.stored_map.reason}</Notice>
            )}
            <Details title="Image metadata and photometric statistics">
              <Fields record={data.image} keys={Object.keys(data.image)} />
            </Details>
            <Details title="All saved predictions">
              <DataTable rows={data.all_condition_predictions} />
            </Details>
            <Details title="Related similarity candidates">
              <DataTable rows={data.near_duplicate_pairs} />
            </Details>
          </>
        )}
      </State>
    </>
  );
}
function DeltaIntervals({ conditions, rows }) {
  const [metric, setMetric] = useState("fpr"),
    [family, setFamily] = useState("brightness");
  const baseline = conditions.find((c) => c.is_reference);
  const key =
    metric === "balanced_accuracy" ? "delta_balanced_acc" : "delta_" + metric;
  const selected = conditions
    .filter((c) => c.family === family)
    .sort((a, b) => a.param - b.param)
    .map((c) => {
      const ci = rows.find(
        (r) => r.condition_id === c.condition_id && r.metric === key,
      );
      const observed = (c[metric] - baseline[metric]) * 100;
      return {
        ...c,
        observed,
        low: ci ? Number(ci.ci95_low) * 100 : null,
        high: ci ? Number(ci.ci95_high) * 100 : null,
      };
    });
  return (
    <>
      <div className="toolbar">
        <label>
          Interval metric
          <select
            aria-label="Interval metric"
            value={metric}
            onChange={(e) => setMetric(e.target.value)}
          >
            {["auroc", "fpr", "fnr", "balanced_accuracy"].map((m) => (
              <option key={m}>{m}</option>
            ))}
          </select>
        </label>
        <label>
          Interval family
          <select
            aria-label="Interval family"
            value={family}
            onChange={(e) => setFamily(e.target.value)}
          >
            {["brightness", "gamma", "contrast"].map((f) => (
              <option key={f}>{f}</option>
            ))}
          </select>
        </label>
      </div>
      <Plot
        data={[
          {
            x: selected.map((c) => c.param),
            y: selected.map((c) => c.observed),
            text: selected.map((c) => c.condition_id),
            mode: "lines+markers",
            error_y: {
              type: "data",
              symmetric: false,
              array: selected.map((c) =>
                c.high == null ? 0 : Math.max(0, c.high - c.observed),
              ),
              arrayminus: selected.map((c) =>
                c.low == null ? 0 : Math.max(0, c.observed - c.low),
              ),
              visible: true,
            },
          },
        ]}
        layout={{
          title:
            "Observed change from reference with saved paired 95% intervals",
          xaxis: { title: { text: "Transformation parameter" } },
          yaxis: { title: { text: "Change (percentage points)" } },
        }}
      />
      <Notice>
        Markers use observed condition-minus-reference differences. Saved
        intervals use paired bootstrap resampling of the same images. The
        original CSV's point_estimate stores bootstrap means, so it is not
        substituted for the observed marker. These exploratory intervals do not
        establish physical lighting causation.
      </Notice>
      <DataTable
        rows={selected.map((c) => ({
          condition: c.condition_id,
          observed_delta_pp: c.observed,
          ci95_low_pp: c.low,
          ci95_high_pp: c.high,
        }))}
      />
    </>
  );
}

export function Review() {
  const [params, setParams] = useSearchParams();
  const { data, error, reload } = useResource("/review");
  const tabs = [
    "findings",
    "proposed_findings",
    "claims",
    "proposed_claims",
    "insights",
    "questions",
    "responses",
  ];
  const id = params.get("record");
  const inferredTab = data?.proposed_findings?.some((r) => r.finding_id === id)
    ? "proposed_findings"
    : data?.proposed_claims?.some((r) => r.claim_id === id)
      ? "proposed_claims"
      : data?.claims?.some((r) => r.claim_id === id)
        ? "claims"
        : "findings";
  const tab = tabs.includes(params.get("tab") ?? "")
    ? params.get("tab")!
    : inferredTab;
  const severity = params.get("severity") ?? "";
  const q = params.get("q") ?? id ?? "";
  const rows = (data?.[tab] ?? []).filter(
    (r) =>
      (!severity || r.severity === severity) &&
      JSON.stringify(r).toLowerCase().includes(q.toLowerCase()),
  );
  function change(key: string, value: string) {
    const next = new URLSearchParams(params);
    next.delete("record");
    next.set("tab", tab);
    value ? next.set(key, value) : next.delete(key);
    if (key === "tab") {
      next.delete("q");
      next.delete("severity");
    }
    setParams(next, { replace: key !== "tab" });
  }
  const [message, setMessage] = useState("");
  async function respond(id) {
    const text = window.prompt(
      "Researcher response (the original reviewer verdict remains unchanged)",
    );
    if (!text) return;
    try {
      await api(`/review/findings/${id}/responses`, "POST", {
        response_text: text,
        proposed_resolution_status: "in_progress",
      });
      setMessage("Response recorded.");
      reload();
    } catch (e) {
      setMessage(e.message);
    }
  }
  return (
    <>
      <h1>Independent scientific review</h1>
      <p className="lead">
        Original reviewer judgments remain immutable. Researcher responses are
        separate records.
      </p>
      <div className="tabs">
        {tabs.map((t) => (
          <button
            key={t}
            aria-pressed={tab === t}
            onClick={() => change("tab", t)}
          >
            {t}
          </button>
        ))}
      </div>
      <div className="toolbar">
        <label>
          Search review
          <input value={q} onChange={(e) => change("q", e.target.value)} />
        </label>
        <label>
          Severity
          <select
            value={severity}
            onChange={(e) => change("severity", e.target.value)}
          >
            <option value="">All severities</option>
            {[
              "MAJOR",
              "MODERATE",
              "MINOR",
              "INFORMATIONAL",
              "POSITIVE FINDING",
            ].map((s) => (
              <option key={s}>{s}</option>
            ))}
          </select>
        </label>
      </div>
      {message && <p role="status">{message}</p>}
      <State data={data} error={error}>
        <p className="muted" role="status">
          {rows.length} matching records
        </p>
        {rows.length === 0 && (
          <p className="empty">
            No matching review records.{" "}
            <button onClick={() => setParams({ tab }, { replace: true })}>
              Reset review filters
            </button>
          </p>
        )}
        {rows.map((r, i) => (
          <Details
            key={i}
            title={
              <>
                {r.finding_id ?? r.claim_id ?? r.insight_id ?? r.qa_id}{" "}
                {r.severity && (
                  <span className="status-label">{r.severity}</span>
                )}{" "}
                {r.title ??
                  r.original_claim ??
                  r.statement ??
                  r.question ??
                  r.response_text}
              </>
            }
          >
            <Fields
              record={r}
              keys={Object.keys(r).filter((k) => k !== "title")}
            />
            {["findings", "proposed_findings"].includes(tab) && (
              <button onClick={() => respond(r.finding_id)}>
                Add researcher response
              </button>
            )}
          </Details>
        ))}
      </State>
    </>
  );
}

export function Knowledge({ kind }: { kind: string }) {
  const [params, setParams] = useSearchParams();
  const endpoints = {
    theory: ["/theory", "concepts"],
    methodology: ["/methodology", "stages"],
    literature: ["/literature", "entries"],
    experiments: ["/experiments", "experiments"],
  };
  const [path, key] = endpoints[kind];
  const { data, error, reload } = useResource(path);
  const [editStatus, setEditStatus] = useState("");
  const [q, setQ] = useState("");
  useEffect(() => {
    setQ(params.get("q") ?? "");
  }, [params.get("q")]);
  const requestedLevel = params.get("level") ?? "level1_conceptual";
  const level = [
    "level1_conceptual",
    "level2_mathematical",
    "level3_implementation",
  ].includes(requestedLevel)
    ? requestedLevel
    : "level1_conceptual";
  const rows = (data?.[key] ?? []).filter((r) =>
    JSON.stringify(r).toLowerCase().includes(q.toLowerCase()),
  );
  return (
    <>
      <h1>{kind[0].toUpperCase() + kind.slice(1)}</h1>
      {["theory", "methodology", "experiments"].includes(kind) && (
        <p>
          <Link
            to={
              kind === "experiments"
                ? "/explain?section=flow&flow=research"
                : kind === "methodology"
                  ? "/explain?section=flow&flow=patchcore"
                  : "/explain?section=compare"
            }
          >
            Explore the methods step by step
          </Link>
        </p>
      )}
      {kind === "experiments" && <ExperimentProposals />}
      <div className="toolbar">
        <label>
          Search {kind}
          <input value={q} onChange={(e) => setQ(e.target.value)} />
        </label>
        {kind === "theory" && (
          <label>
            Explanation level
            <select
              value={level}
              onChange={(e) => {
                const next = new URLSearchParams(params);
                next.set("level", e.target.value);
                next.set("q", q);
                setParams(next);
              }}
            >
              <option value="level1_conceptual">Conceptual</option>
              <option value="level2_mathematical">Mathematical</option>
              <option value="level3_implementation">
                Actual implementation
              </option>
            </select>
          </label>
        )}
      </div>
      <State data={data} error={error}>
        {editStatus && <p role="status">{editStatus}</p>}
        <p className="muted" role="status">
          {rows.length} matching records
        </p>
        {rows.length === 0 && (
          <p className="empty">
            No matching {kind} records.{" "}
            <button
              onClick={() => {
                setQ("");
                const next = new URLSearchParams(params);
                next.delete("q");
                setParams(next, { replace: true });
              }}
            >
              Reset {kind} search
            </button>
          </p>
        )}
        {kind === "methodology" && data && (
          <MethodologyFlow
            stages={rows}
            params={params}
            setParams={setParams}
          />
        )}
        {rows.map((r) => (
          <Details
            id={kind === "methodology" ? "method-stage-" + r.id : undefined}
            key={r.id ?? r.experiment_id}
            title={
              <>
                {r.experiment_id ?? r.stage_order ?? ""} {r.title}
              </>
            }
            open={kind === "methodology"}
          >
            {kind === "theory" ? (
              <>
                <p>{r[level]}</p>
                <button
                  onClick={async () => {
                    const value = window.prompt(
                      "Edit this explanation. Original scientific evidence remains unchanged.",
                      r[level],
                    );
                    if (value === null) return;
                    try {
                      await api("/theory/" + r.id, "PATCH", {
                        expected_revision: r.current_revision,
                        [level]: value,
                      });
                      reload();
                      setEditStatus("Explanation saved as a new revision.");
                    } catch (e) {
                      setEditStatus(e.message);
                    }
                  }}
                >
                  Edit selected explanation
                </button>
                {level === "level2_mathematical" &&
                  r.equations?.map((eq, i) => (
                    <Equation
                      key={i}
                      value={
                        typeof eq === "string"
                          ? eq
                          : (eq.latex ?? JSON.stringify(eq))
                      }
                    />
                  ))}
                <Fields
                  record={r}
                  keys={["code_references", "limitations_note"]}
                />
                <div className="toolbar">
                  {r.code_references?.map((ref, i) => (
                    <Link
                      key={i}
                      to={
                        "/archives?root=" +
                        encodeURIComponent(ref.root_id ?? "casting_active") +
                        "&path=" +
                        encodeURIComponent(ref.path)
                      }
                    >
                      Read source: {ref.path}
                    </Link>
                  ))}
                </div>
              </>
            ) : (
              <Fields
                record={r}
                keys={Object.keys(r).filter(
                  (k) => !["id", "title"].includes(k),
                )}
              />
            )}
          </Details>
        ))}
        {kind === "methodology" && data && (
          <>
            <h2>Original, official and local PatchCore</h2>
            <DataTable rows={data.patchcore_comparison} />
          </>
        )}
        {kind === "experiments" && data && (
          <>
            <h2>Historical benchmarks</h2>
            <DataTable rows={data.historical_benchmarks} />
          </>
        )}
      </State>
    </>
  );
}
function Equation({ value }: { value: string }) {
  let rendered = "";
  try {
    rendered = katex.renderToString(value, {
      throwOnError: false,
      trust: false,
    });
  } catch {
    return <code>{value}</code>;
  }
  return (
    <div className="equation" dangerouslySetInnerHTML={{ __html: rendered }} />
  );
}

function ConditionDistributions({ data }) {
  return (
    <div className="columns">
      <Plot
        data={[
          {
            x: data.normal_shifted_scores,
            type: "histogram",
            name: "Normal",
            opacity: 0.6,
          },
          {
            x: data.defective_shifted_scores,
            type: "histogram",
            name: "Defective",
            opacity: 0.6,
          },
        ]}
        layout={{
          title: "Measured shifted anomaly scores",
          barmode: "overlay",
          xaxis: { title: { text: "Feature-distance image score" } },
          yaxis: { title: { text: "Images" } },
        }}
      />
      <Plot
        data={[
          {
            x: data.predictions.map((p) => p.original_score),
            y: data.predictions.map((p) => p.shifted_score),
            type: "scatter",
            mode: "markers",
            text: data.predictions.map((p) => p.image_id),
            marker: { size: 4, opacity: 0.5 },
          },
        ]}
        layout={{
          title: "Paired original and shifted scores",
          xaxis: { title: { text: "Original image score" } },
          yaxis: { title: { text: "Shifted image score" } },
        }}
      />
    </div>
  );
}
