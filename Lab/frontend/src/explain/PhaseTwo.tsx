import { DataTable, Details, Notice, State, num, pct, useResource } from "../common";
import Plot from "../Plot";
import { PhaseTwoCase } from "./PhaseTwoCase";

const downloads = ["RESEARCH_FINDINGS.md", "MECHANISM_EVIDENCE_MATRIX.md", "PHASE2_RESEARCH_PROTOCOL.yaml", "PHOTOMETRIC_CONTROL_DESIGN.md", "PHOTOMETRIC_CONTROL_RESULTS.csv", "PATCH_SCORE_DECOMPOSITION.csv", "PATCH_MAXIMUM_RELOCATION.csv", "PATCH_DISTRIBUTION_ANALYSIS.csv", "THRESHOLD_STABILITY_RESULTS.csv", "STATISTICAL_ANALYSIS.md", "DATASET_DEPENDENCE_REPORT.md", "CONFIRMATION_READINESS_REPORT.md", "NEXT_PHASE_RECOMMENDATION.md", "REPRODUCIBILITY_GUIDE.md", "VALIDATION_REPORT.md", "EVIDENCE_MANIFEST.md", "MECHANISM_HYPOTHESES.md"];
const fmtRows = (rows, keys) => rows.map((r) => ({...r, ...Object.fromEntries(keys.map((k) => [k, typeof r[k] === "number" ? num(r[k], 5) : r[k]]))}));

function Provenance() {
  const resource = useResource("/phase2/provenance");
  return <State data={resource.data} error={resource.error}>{resource.data && <>
    <p>{resource.data.phase1_snapshot_files} Phase 1 files checked against the preserved snapshot. New controls share the historical frozen model, bank, batching and uint8/PIL path.</p>
    <pre className="data">{resource.data.protocol}</pre>
    <pre className="data">{JSON.stringify({environment: resource.data.environment, validation: resource.data.validation, photometric_bridge: resource.data.photometric_bridge}, null, 2)}</pre>
    <DataTable rows={Object.entries(resource.data.source_hashes).map(([source, sha256]) => ({source, sha256}))} />
  </>}</State>;
}

export function PhaseTwo({ params, change }) {
  const summary = useResource("/phase2/summary");
  const d = summary.data;
  const requested = params.get("condition") ?? "brightness_0.60";
  const condition = d?.conditions?.some((r) => r.condition_id === requested) ? requested : "brightness_0.60";
  const detail = useResource("/phase2/condition/" + encodeURIComponent(condition));
  const all = detail.data?.rows ?? [];
  const label = params.get("class") ?? "";
  const outcome = params.get("transition") ?? "";
  const rows = all.filter((r) => (!label || String(r.numeric_label) === label) && (!outcome || r.transition === outcome));
  const chosenCases = (d?.cases ?? []).filter((r) => r.condition_id === condition);
  const selected = chosenCases.find((r) => r.case_id === params.get("case")) ?? chosenCases.find((r) => r.transition === "new_false_positive") ?? chosenCases[0];
  const current = d?.conditions?.find((r) => r.condition_id === condition);
  const reference = d?.conditions?.find((r) => r.condition_id === "reference_1.00");
  const target = d?.conditions?.find((r) => r.condition_id === d?.controls?.[condition]);
  const curve = d?.curves?.find((r) => r.condition_id === condition);
  const baselineCurve = d?.curves?.find((r) => r.condition_id === "reference_1.00");
  const sweep = (d?.threshold_sweep ?? []).filter((r) => r.condition_id === condition);
  const range = all.length ? [Math.floor(Math.min(...all.map((r) => Math.min(r.original_score, r.shifted_score)))*20)/20, Math.ceil(Math.max(...all.map((r) => Math.max(r.original_score, r.shifted_score)))*20)/20] : [1, 6];
  return <section className="phase2-evidence" aria-labelledby="phase2-heading">
    <h2 id="phase2-heading">Phase 2: investigate the mechanism</h2>
    <State data={d} error={summary.error}>{d && !d.available && <Notice>{d.reason}</Notice>}{d?.available && <>
      <Notice><strong>Validated exploratory release: {d.version}</strong><p>{d.validation.historical_pairs.toLocaleString()} historical pairs reused; {d.validation.new_control_pairs.toLocaleString()} new control pairs measured. All {d.validation.total_pairs.toLocaleString()} score decompositions have zero residual. The source threshold remains {num(d.threshold, 10)}.</p></Notice>
      <Details title="Scope, alternatives and interpretation limits">{d.limitations.map((text) => <p key={text}>{text}</p>)}</Details>
      <label className="p2-condition">Phase 2 condition<select aria-label="Phase 2 condition" value={condition} onChange={(e) => change({condition: e.target.value, case: null})}>{d.conditions.map((r) => <option key={r.condition_id} value={r.condition_id}>{r.condition_id}{d.controls[r.condition_id] ? " (diagnostic control)" : " (historical)"}</option>)}</select></label>
      {target && <Notice>Diagnostic stimulus compared with <strong>{target.condition_id}</strong>. Parameters use pixels only. The controls change several statistics; matching a mean does not isolate physical exposure or clipping causality. See the fixed control design and matching residuals below.</Notice>}
      <h3>Ranking and frozen-threshold decisions</h3>
      <p>Metrics below use all 89 normal and 781 defective images. The paired-table filters do not alter these population denominators. Category {current?.category}: descriptive protocol bounds; {current?.trivial_D ? "D also applies: this condition rejects every image. FNR 0 is trivial, not evidence of robustness." : "no all-positive/all-negative flag."}</p>
      <DataTable rows={[reference, ...(target && target !== reference ? [target] : []), current].filter((r,i,a) => r && a.findIndex((v) => v?.condition_id === r.condition_id) === i).map((r) => ({condition: r.condition_id, AUROC: num(r.auroc, 6), AP: num(r.average_precision, 6), FPR: pct(r.fpr), FNR: pct(r.fnr), balanced_accuracy: pct(r.balanced_accuracy), TN: r.tn, FP: r.fp, FN: r.fn, TP: r.tp}))} />
      <div className="p2-pair">
        <Plot height={315} data={[baselineCurve,curve].filter(Boolean).map((r,i) => ({type: "scatter", mode: "lines", name: i === 0 ? "Reference" : condition, x: r.roc_fpr, y: r.roc_tpr}))} layout={{title: "ROC: ranking independent of tau", xaxis: {title: "False positive rate", range: [0,1]}, yaxis: {title: "True positive rate", range: [0,1]}, legend: {orientation: "h", y: 1.15}}} />
        <Plot height={315} data={[baselineCurve,curve].filter(Boolean).map((r,i) => ({type: "scatter", mode: "lines", name: i === 0 ? "Reference" : condition, x: r.pr_recall, y: r.pr_precision}))} layout={{title: "Precision-recall: 781/870 defective", xaxis: {title: "Recall", range: [0,1]}, yaxis: {title: "Precision", range: [0,1]}, legend: {orientation: "h", y: 1.15}}} />
      </div>
      <Details title="Paired uncertainty and source calibration">
        <p>2,000 stratified paired image resamples; pointwise exploratory 95% intervals, conditional on one bank/split and unresolved capture dependence. Differences use the listed baseline. These intervals are not equivalence tests.</p>
        <DataTable rows={fmtRows(d.intervals.filter((r) => r.condition_id === condition), ["observed_delta","ci95_low","ci95_high"])} columns={["baseline","metric","observed_delta","ci95_low","ci95_high","resamples"]} />
        <p>The preserved source validation bootstrap interval for tau is [{d.calibration.threshold_bootstrap95_rounded_input.join(", ")}], based on five-decimal scores and image-IID resampling. This does not cover domain shift. FPR at those endpoints: {pct(current?.fpr_at_source_tau_low)} and {pct(current?.fpr_at_source_tau_high)}. No threshold is selected here.</p>
        <DataTable rows={fmtRows(d.class_effects.filter((r) => r.condition_id === condition), ["median_score_delta","median_score_delta_ci_low","median_score_delta_ci_high","median_A","median_B_delta","relocation_rate"])} columns={["baseline","numeric_label","n","subset","median_score_delta","median_score_delta_ci_low","median_score_delta_ci_high","median_A","median_B_delta","relocation_rate"]} />
      </Details>
      <h3>Paired scores and threshold crossings</h3>
      <div className="toolbar">
        <label>Ground truth<select aria-label="Phase 2 ground truth" value={label} onChange={(e) => change({class: e.target.value})}><option value="">Both classes</option><option value="0">Normal</option><option value="1">Defective</option></select></label>
        <label>Prediction transition<select aria-label="Phase 2 transition" value={outcome} onChange={(e) => change({transition: e.target.value})}><option value="">All transitions</option>{["stable_correct","stable_incorrect","new_false_positive","new_false_negative","corrected_error"].map((v) => <option key={v} value={v}>{v.replaceAll("_", " ")}</option>)}</select></label>
        <button onClick={() => change({class: null, transition: null})}>Reset paired filters</button>
      </div>
      <State data={detail.data} error={detail.error}>{detail.data && <>
        <p className="p2-row-count"><strong>{rows.length} paired images</strong> match these filters. Histograms count these images, with common absolute bins for original and shifted scores.</p>
        <Plot height={340} data={[0,1].filter((v) => !label || String(v) === label).flatMap((v) => ["original_score","shifted_score"].map((key,i) => ({type: "histogram", name: `${v === 0 ? "Normal" : "Defective"} ${i === 0 ? "reference" : "shifted"}`, x: rows.filter((r) => r.numeric_label === v).map((r) => r[key]), xbins: {start: range[0],end: range[1]+.05,size:.05}, opacity: i === 0 ? .3 : .7, marker: {color: v === 0 ? "#276b92" : "#a13d37"}})))} layout={{title: "Class scores relative to frozen tau", barmode: "overlay", xaxis: {title: "Maximum nearest-bank distance", range}, yaxis: {title: "Image count"}, shapes: [{type:"line", x0:d.threshold,x1:d.threshold,y0:0,y1:1,yref:"paper",line:{color:"#37352f",dash:"dash"}}], legend:{orientation:"h",y:1.25}, margin:{l:60,r:25,t:80,b:60}}} />
        <DataTable max={25} rows={fmtRows(rows,["original_score","shifted_score","signed_score_change","source_margin","shifted_margin","old_peak_change_A","selection_increment_B","patch_l2_mean"])} columns={["image_id","numeric_label","transition","original_score","shifted_score","signed_score_change","shifted_margin","old_peak_change_A","selection_increment_B","selection_needed_for_new_FP","patch_l2_mean"]} />
      </>}</State>
      <Details title="Retrospective threshold sensitivity, no selected cutoff"><p>These fixed curves use already-inspected test labels only for diagnosis. They do not optimize, select, deploy or save a threshold. The dashed line is the unchanged source tau.</p><Plot data={["fpr","fnr","balanced_accuracy"].map((metric) => ({type:"scatter",mode:"lines",name:metric,x:sweep.map((r) => r.threshold),y:sweep.map((r) => r[metric])}))} layout={{title:"Diagnostic threshold curves",xaxis:{title:"Hypothetical threshold"},yaxis:{title:"Proportion",range:[0,1]},shapes:[{type:"line",x0:d.threshold,x1:d.threshold,y0:0,y1:1,yref:"paper",line:{color:"#37352f",dash:"dash"}}],legend:{orientation:"h",y:1.15}}} /></Details>
      <h3>Inspect a measured image pair</h3>
      <p>Panels use deterministic class middle/largest B and new-error selections. They illustrate mechanisms; their frequencies do not estimate prevalence. This selector is independent of the paired-table filters.</p>
      <label className="p2-condition">Phase 2 case<select aria-label="Phase 2 case" value={selected?.case_id ?? ""} onChange={(e) => change({case:e.target.value})}>{chosenCases.map((r) => <option key={r.case_id} value={r.case_id}>{r.numeric_label === 0 ? "Normal" : "Defective"}: {r.image_id} ({r.transition.replaceAll("_", " ")})</option>)}</select></label>
      {selected ? <PhaseTwoCase key={selected.case_id} caseId={selected.case_id} /> : <Notice>No measured case is registered for this condition.</Notice>}
      <Details title="Class pathway, relocation and photometric measurements">
        <p>Each row summarizes the same source-image class. Median A plus median B need not equal the median total change. Image information proxies do not establish defect visibility.</p>
        <DataTable rows={fmtRows(d.patch_summary.filter((r) => r.condition_id === condition), ["relocation_rate","robust_relocation_eps001","median_A","median_B","median_score_delta","median_top10_overlap"])} />
        <DataTable rows={fmtRows(d.photometry.filter((r) => r.condition_id === condition), ["model_luma_mean","model_luma_std","hard_clip_high","hard_clip_low","newly_saturated_high","gradient_ratio","local_std_ratio","ssim","raw_mean_residual","model_mean_residual","model_std_residual"])} />
        <DataTable rows={fmtRows(d.pathway_summary.filter((r) => r.condition_id === condition), ["median_layer2_relative_frobenius","median_layer3_relative_frobenius","median_patch_l2_mean","median_patch_mean_delta","median_signed_score_change"])} />
        <DataTable rows={fmtRows(d.pathway_associations.filter((r) => r.condition_id === condition), ["spearman_rho","p","holm_p"])} columns={["numeric_label","n","predictor","outcome","spearman_rho","p","holm_p"]} />
        <p>Spearman associations are exploratory within condition/class. Holm families span 21 conditions per class/predictor/outcome; constant vectors have unavailable correlations. A and B share an algebraic identity with the score. Associations do not identify causation.</p>
        {target && <DataTable rows={fmtRows(d.matching_residuals.filter((r) => r.condition_id === condition), ["max_abs_raw_mean_residual","median_model_mean_residual","max_abs_model_mean_residual","median_model_std_residual","max_abs_model_std_residual"])} />}
      </Details>
      <h3>Mechanism evidence matrix</h3>
      {d.matrix.map((r) => <Details key={r.hypothesis} title={`${r.hypothesis}: ${r.status}`}><p><strong>Supporting evidence:</strong> {r.support}</p><p><strong>Counterevidence:</strong> {r.counter}</p><p><strong>Alternatives:</strong> {r.alternatives}</p><p><strong>Limits:</strong> {r.limits}</p></Details>)}
      <Details title="Dependence and independent-confirmation readiness">
        <p>Both candidate graphs reproduce exactly. No EXIF entries were found in 1,300 primary images. File IDs and candidate components are not physical part IDs. No untouched independent casting holdout is established.</p>
        <DataTable rows={d.dependence.summary} />
        <DataTable rows={fmtRows(d.candidate_sensitivity.filter((r) => r.condition_id === condition), ["auroc","fpr","fnr","balanced_accuracy"])} />
        <DataTable rows={fmtRows(d.cluster_fpr.filter((r) => r.condition_id === condition), ["fpr_delta","ci95_low","ci95_high"])} />
        <p>Exclusion and heuristic cluster resampling do not create a holdout. Confirmation requires verified component/session grouping and uninspected disjoint components; no new dataset was acquired.</p>
      </Details>
      <Details title="Frozen protocol, environment and source hashes"><Provenance /></Details>
      <h3>Reports and full numerical evidence</h3>
      <ul>{downloads.map((name) => <li key={name}><a href={`/api/phase2/file/${name}`}>{name}</a></li>)}</ul>
    </>}</State>
  </section>;
}
