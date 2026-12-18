import { DataTable, Details, State, num, pct, useResource } from "../common";
import Plot from "../Plot";

export function PhaseTwoCase({ caseId }) {
  const resource = useResource("/phase2/case/" + encodeURIComponent(caseId));
  const c = resource.data;
  const d = c?.decomposition;
  const range = c ? [Math.min(...c.raw_reference.flat(), ...c.raw_shifted.flat()), Math.max(...c.raw_reference.flat(), ...c.raw_shifted.flat())] : [0, 1];
  const mapLayout = (title: string) => ({title, xaxis: { title: "Feature-grid column", range: [-.5, 31.5] }, yaxis: { title: "Feature-grid row", range: [31.5, -.5], scaleanchor: "x" }, showlegend: false, margin: { l: 55, r: 65, t: 50, b: 60 }});
  const markers = c ? [
    { type: "scatter", mode: "markers", x: [c.p0 % 32], y: [Math.floor(c.p0 / 32)], name: "p0: reference maximum", marker: {symbol: "circle", size: 13, color: "white", line: {color: "black", width: 2}}, hovertemplate: "p0: (%{y}, %{x})<extra></extra>" },
    { type: "scatter", mode: "markers", x: [c.p1 % 32], y: [Math.floor(c.p1 / 32)], name: "p1: shifted maximum", marker: {symbol: "diamond", size: 10, color: "black", line: {color: "white", width: 2}}, hovertemplate: "p1: (%{y}, %{x})<extra></extra>" },
  ] : [];
  return <State data={c} error={resource.error}>{c && <article className="p2-case" aria-label="Measured image-pair evidence">
    <p><strong>{c.image_id}</strong><br />{c.numeric_label === 0 ? "Normal" : "Defective"}; {c.transition.replaceAll("_", " ")}. Selection: {c.selection_reason}.</p>
    <a href={`/api/phase2/case/${c.case_id}/image`} target="_blank" rel="noreferrer" className="p2-panel-link">Open actual model-input pair</a>
    <img className="p2-image" src={`/api/phase2/case/${c.case_id}/image`} width="528" height="286" alt={`Actual reference and ${c.condition_id} resized RGB inputs for ${c.image_id}`} />
    {c.target_condition && <Details title="Same-image control versus historical target">
      <p>Both stimuli use {c.image_id}. Left: {c.target_condition}; right: {c.condition_id}. This comparison uses actual resized uint8/PIL inputs, frozen-model distances and the same source tau. No correction is applied to either score.</p>
      <img className="p2-comparison" src={`/api/phase2/case/${c.case_id}/comparison`} width="528" height="286" alt={`Same-image ${c.target_condition} versus ${c.condition_id} diagnostic control`} />
      <DataTable rows={[
        {measurement:"Maximum score",historical_target:num(c.target_decomposition.shifted_score,7),control:num(d.shifted_score,7)},
        {measurement:"Margin from source tau",historical_target:num(c.target_decomposition.shifted_margin,7),control:num(d.shifted_margin,7)},
        {measurement:"Selection increment B from reference",historical_target:num(c.target_decomposition.selection_increment_B,7),control:num(d.selection_increment_B,7)},
        ...["raw_rgb_mean","model_luma_mean","model_luma_std","hard_clip_high","newly_saturated_high","gradient_ratio","local_std_ratio","ssim"].map((key) => ({measurement:key.replaceAll("_"," "),historical_target:num(c.target_photometry[key],6),control:num(c.photometry[key],6)})),
      ]} />
      <Plot height={300} data={[[c.target_condition,c.raw_target,"#a13d37"],[c.condition_id,c.raw_shifted,"#276b92"]].map(([name,z,color]) => ({type:"histogram",name,x:(z as number[][]).flat(),xbins:{start:Math.min(...c.raw_target.flat(),...c.raw_shifted.flat()),end:Math.max(...c.raw_target.flat(),...c.raw_shifted.flat())+.025,size:.025},opacity:.6,marker:{color}}))} layout={{title:"Target/control patch distances, common bins",barmode:"overlay",xaxis:{title:"Nearest-bank L2 distance"},yaxis:{title:"Patch count"},legend:{orientation:"h",y:1.2},margin:{l:60,r:25,t:75,b:60}}} />
      <p>Matched mean residuals are measured, while contrast, local structure and tone shape can still differ. The smooth boundary changes both tails. Full-image measurements include background; no defect visibility or object-only ROI is established.</p>
    </Details>}
    <h4>Raw nearest-distance maps</h4>
    <p>White circle: p0 ({Math.floor(c.p0 / 32)}, {c.p0 % 32}). Black diamond: p1 ({Math.floor(c.p1 / 32)}, {c.p1 % 32}). Both maps share absolute distance bounds [{num(range[0], 4)}, {num(range[1], 4)}]. When p0 equals p1 the markers overlap. These feature-grid locations do not validate physical defects.</p>
    <div className="p2-pair">
      {[["Reference", c.raw_reference], [c.condition_id, c.raw_shifted]].map(([title, z]) => <Plot key={String(title)} height={370} data={[{type: "heatmap", z, zmin: range[0], zmax: range[1], colorscale: "Cividis", colorbar: {title: {text: "L2"}, thickness: 12}, hovertemplate: "row %{y}, col %{x}<br>L2 %{z:.6f}<extra></extra>"}, ...markers]} layout={mapLayout(String(title))} />)}
    </div>
    <h4>Exact score-change decomposition</h4>
    <p><code>Δs = A + B</code>. A changes the distance at p0; B selects the new maximum instead of retaining p0. B is nonnegative. This identity does not identify a physical cause.</p>
    <div className="p2-pair">
      <Plot height={290} data={[{type: "bar", x: ["A: old peak", "B: selection", "Total Δs"], y: [d.old_peak_change_A, d.selection_increment_B, d.signed_score_change], marker: {color: ["#276b92", "#a13d37", "#66645f"]}, hovertemplate: "%{x}: %{y:.6f}<extra></extra>"}]} layout={{title: "Paired absolute score contributions", yaxis: {title: "Distance change"}, xaxis: {automargin: true}}} />
      <DataTable rows={[
        {quantity: "d0(p0): reference maximum", value: num(d.original_score, 7)},
        {quantity: "d1(p0): shifted distance at old peak", value: num(d.d1_p0, 7)},
        {quantity: "d0(p1): reference distance at new peak", value: num(d.d0_p1, 7)},
        {quantity: "d1(p1): shifted maximum", value: num(d.shifted_score, 7)},
        {quantity: "A", value: num(d.old_peak_change_A, 7)},
        {quantity: "B", value: num(d.selection_increment_B, 7)},
        {quantity: "Δs − A − B", value: num(d.decomposition_residual, 12)},
        {quantity: "Selection needed for this new FP", value: d.selection_needed_for_new_FP ? "Yes, at p0 the score stays below tau" : "No"},
      ]} />
    </div>
    <Plot height={300} data={[["Reference", c.raw_reference, "#276b92"], ["Shifted", c.raw_shifted, "#a13d37"]].map(([name,z,color]) => ({type: "histogram", name, x: (z as number[][]).flat(), xbins: {start: range[0], end: range[1]+.025, size: .025}, opacity: .6, marker: {color}, hovertemplate: "%{x:.3f}<br>%{y} patches<extra>%{fullData.name}</extra>"}))} layout={{title: "All 1,024 patch distances, common bins", barmode: "overlay", xaxis: {title: "Nearest-bank L2 distance"}, yaxis: {title: "Patch count"}, legend: {orientation: "h", y: 1.15}}} />
    <h4>Photometric information proxies</h4>
    <DataTable rows={[
      {measurement: "Hard clipping: low / high RGB channel fractions", value: `${pct(c.photometry.hard_clip_low)} / ${pct(c.photometry.hard_clip_high)}`},
      {measurement: "New uint8 endpoints: low / high channel fractions", value: `${pct(c.photometry.newly_saturated_low)} / ${pct(c.photometry.newly_saturated_high)}`},
      {measurement: "Actual model-input luma mean / std", value: `${num(c.photometry.model_luma_mean)} / ${num(c.photometry.model_luma_std)}`},
      {measurement: "Local std / gradient ratios versus reference", value: `${num(c.photometry.local_std_ratio)} / ${num(c.photometry.gradient_ratio)}`},
      {measurement: "Actual-input luma SSIM", value: num(c.photometry.ssim)},
      {measurement: "Matched-target raw mean residual", value: num(c.photometry.raw_mean_residual, 8)},
      {measurement: "Post-PIL mean / std residual", value: c.photometry.matched_target ? `${num(c.photometry.model_mean_residual, 8)} / ${num(c.photometry.model_std_residual, 8)}` : "Historical condition; no matched target"},
    ]} />
    <div className="p2-pair">
      <Plot height={330} data={[{type: "heatmap", z: c.new_high_saturation_tiles, zmin: 0, zmax: 1, colorscale: "Greys", reversescale: true, colorbar: {thickness: 12}, hovertemplate: "tile (%{y}, %{x})<br>fraction %{z:.4f}<extra></extra>"}]} layout={mapLayout("New high-saturation image tiles")} />
      <Plot height={330} data={[{type: "heatmap", z: c.gradient_loss_tiles, zmin: 0, colorscale: "Cividis", colorbar: {thickness: 12}, hovertemplate: "tile (%{y}, %{x})<br>gradient drop %{z:.6f}<extra></extra>"}]} layout={mapLayout("Positive gradient-loss image tiles")} />
    </div>
    <p className="muted">Image tiles average 8×8 resized pixels. Saturation uses a BOX-resized any-channel mask; gradient loss uses the positive Sobel-magnitude decrease. These tiles are distinct from CNN receptive fields. Neither map establishes defect disappearance or localization accuracy.</p>
  </article>}</State>;
}
