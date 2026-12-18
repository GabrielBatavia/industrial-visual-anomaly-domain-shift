import { useState } from 'react';
import { Link } from 'react-router-dom';
import { DataTable, Details, Notice, State, num, pct, useResource } from './common';
import Plot from './Plot';

const url=(name:string)=>'/api/reanalysis/artifact/'+name;
const report=(name:string,label:string)=> <a href={url(name)}>{label}</a>;

function PairedInspector({condition}:{condition:string}) {
  const {data,error}=useResource('/reanalysis/pairs/'+condition);
  const [label,setLabel]=useState('all'),[event,setEvent]=useState('all');
  const rows=(data?.rows??[]).filter(r=>(label==='all'||String(r.label)===label)&&(event==='all'||r.transition===event));
  return <State data={data} error={error}>{data&&<>
    <div className="toolbar">
      <label>Ground truth<select aria-label="Reanalysis ground truth" value={label} onChange={e=>setLabel(e.target.value)}><option value="all">Both classes</option><option value="0">Normal</option><option value="1">Defective</option></select></label>
      <label>Paired transition<select aria-label="Reanalysis transition" value={event} onChange={e=>setEvent(e.target.value)}>{['all','stable_correct','stable_incorrect','new_false_positive','new_false_negative','recovered_error'].map(x=><option key={x} value={x}>{x.replaceAll('_',' ')}</option>)}</select></label>
      <button onClick={()=>{setLabel('all');setEvent('all');}}>Reset paired filters</button>
    </div>
    <p className="reanalysis-count">{rows.length} of 870 matched image pairs. Decisions use original tau {num(data.threshold,10)}.</p>
    <DataTable rows={rows.map(r=>({...r,original_score:num(r.original_score,8),shifted_score:num(r.shifted_score,8),score_difference:num(r.score_difference,8),image:<Link to={'/inspector?image='+encodeURIComponent(r.image_id)}>Inspect existing image</Link>}))} columns={['image_id','label','original_score','shifted_score','score_difference','original_pred','shifted_pred','transition','image']} max={20}/>
    <p><Link to={'/explain?section=phase2&condition='+encodeURIComponent(condition)}>Open existing Phase 2 case panels</Link>. Panels illustrate selected cases, not prevalence. No outputs are regenerated.</p>
  </>}</State>;
}

export function Reanalysis(){
  const {data:d,error}=useResource('/reanalysis/summary');
  const [condition,setCondition]=useState('brightness_0.60'),[index,setIndex]=useState<number|null>(null);
  const selected=d?.threshold_curves.filter(r=>r.condition_id===condition)??[];
  const original=d?.threshold_curves.filter(r=>r.condition_id==='reference_1.00')??[];
  const canonical=selected.findIndex(r=>Math.abs(r.threshold-d.threshold)<1e-12);
  const ix=Math.min(index??Math.max(canonical,0),Math.max(0,selected.length-1));
  const current=selected[ix],base=original[ix];
  const display=(rows)=>rows.map(r=>({...r,auroc:num(r.auroc,6),fpr:pct(r.fpr),fnr:pct(r.fnr),balanced_accuracy:pct(r.balanced_accuracy)}));
  return <State data={d} error={error}>{d&&<section className="final-reanalysis">
    <h1>Final Research Reanalysis</h1>
    <p className="lead">Casting · calibration, numerical precision and dependence sensitivity</p>
    <Notice>Retrospective exploratory analysis of previously exposed data. Original tau remains {num(d.threshold,10)}. No training, CNN inference, mitigation or threshold optimization was performed. Physical component identity is unknown.</Notice>
    <p>Verified release: {d.version}. {report('ANALYSIS_PROTOCOL.md','Read the frozen retrospective protocol')} · {report('SOURCE_EVIDENCE_MANIFEST.json','Source identities and hashes')}</p>
    <nav className="toolbar" aria-label="Reanalysis sections">{[['calibration','Calibration'],['paired','Paired predictions'],['uncertainty','Uncertainty'],['dependence','Dependence'],['claims','Scientific claims']].map(([id,name])=><a key={id} href={'#reanalysis-'+id}>{name}</a>)}</nav>
    <label>Measured shifted condition<select aria-label="Reanalysis condition" value={condition} onChange={e=>{setCondition(e.target.value);setIndex(null);}}>{d.conditions.filter(x=>x!=='reference_1.00').map(x=><option key={x}>{x}</option>)}</select></label>
    <section id="reanalysis-calibration">
      <h2>Calibration inspector</h2>
      <p>80 normal validation images. P95 from rounded5 CSV: {num(d.calibration.quantile_from_csv,9)}. Bootstrap95% interval: {d.calibration.bootstrap_ci95.map(x=>num(x,6)).join(' to ')}. Exact reconstruction of all original unrounded validation outputs is blocked; the rounding envelope is documented.</p>
      <Plot data={[{type:'histogram',x:d.validation_scores.map(r=>r.anomaly_score),name:'Normal validation n=80'}]} layout={{title:'Actual validation score distribution',xaxis:{title:{text:'Anomaly score'}},yaxis:{title:{text:'Image count'}},shapes:[{type:'rect',x0:d.calibration.bootstrap_ci95[0],x1:d.calibration.bootstrap_ci95[1],y0:0,y1:1,yref:'paper',fillcolor:'#276b92',opacity:.12,line:{width:0}},{type:'line',x0:d.threshold,x1:d.threshold,y0:0,y1:1,yref:'paper',line:{color:'#a13d37',dash:'dash'}}]}}/>
      <p>Shaded: conditional validation-bootstrap interval. Dashed: original tau. Neither guarantees production FPR.</p>
      <Details title="Validation score table"><DataTable rows={d.validation_scores}/></Details>
      <label>Hypothetical threshold · retrospective sensitivity<input aria-label="Hypothetical reanalysis threshold" type="range" min={0} max={selected.length-1} step={1} value={ix} onChange={e=>setIndex(Number(e.target.value))}/></label>
      {current&&<><p aria-live="polite">Hypothetical threshold <strong>{num(current.threshold,9)}</strong>; original tau <strong>{num(d.threshold,9)}</strong>. Delta FPR: <strong>{num(100*(current.fpr-base.fpr),2)} percentage points</strong>. No setting is saved or recommended.</p><button onClick={()=>setIndex(null)}>Return to original tau</button>
        <DataTable rows={display([{condition:'reference_1.00',...base},{condition,...current}])} columns={['condition','threshold','fp','tn','fn','tp','fpr','fnr','balanced_accuracy','auroc']}/></>}
      <Plot data={['reference_1.00',condition].flatMap(c=>['fpr','fnr','balanced_accuracy'].map(m=>({name:c+' '+m,x:d.threshold_curves.filter(r=>r.condition_id===c).map(r=>r.threshold),y:d.threshold_curves.filter(r=>r.condition_id===c).map(r=>100*r[m]),mode:'lines'})))} layout={{title:'Sensitivity at validation-derived thresholds',xaxis:{title:{text:'Hypothetical threshold'}},yaxis:{title:{text:'Percent'},range:[0,100]},legend:{orientation:'h',font:{size:10}},shapes:[{type:'line',x0:d.threshold,x1:d.threshold,y0:0,y1:1,yref:'paper',line:{dash:'dash',color:'#37352f'}}]}} height={430}/>
      <Details title="Complete selected-condition sensitivity table"><DataTable rows={display(selected)} columns={['threshold','fp','tn','fn','tp','fpr','fnr','balanced_accuracy','auroc']} max={25}/></Details>
      <p>{report('THRESHOLD_SENSITIVITY_REPORT.md','Threshold interpretation')} · {report('NUMERICAL_PRECISION_AUDIT.md','Numerical precision audit')}</p>
    </section>
    <section id="reanalysis-paired"><h2>Paired prediction inspector</h2><PairedInspector key={condition} condition={condition}/></section>
    <section id="reanalysis-uncertainty"><h2>Statistical uncertainty</h2>
      <p>Primary: brightness0.60 minus reference, delta FPR and delta AUROC. All other condition comparisons are secondary. 10,000 stratified paired source-image resamples, pointwise95% percentile intervals. Conditional source-image independence is assumed; physical independence is not established. Holm-adjusted McNemar families contain20 comparisons per class.</p>
      <DataTable rows={d.uncertainty.filter(r=>r.condition_id===condition).map(r=>({metric:r.metric,observed:r.observed,ci_low:r.ci_low,ci_high:r.ci_high,units:'Proportions; rate delta ×100 = pp',B:r.B,primary:r.primary}))}/>
      <p>{report('STATISTICAL_UNCERTAINTY_REPORT.md','Statistical assumptions and Monte Carlo checks')} · {report('artifacts/mcnemar.csv','Complete exact paired tests')}</p>
    </section>
    <section id="reanalysis-dependence"><h2>Dataset dependence explorer</h2>
      <Notice>Strong/broad pHash groups are heuristic relationships, not physical component IDs. Mixed-label clusters remain intact. Excluding train-connected candidates changes the evaluated population and does not retrain the detector or create a clean holdout.</Notice>
      <DataTable rows={d.graphs}/>
      <Plot data={[{type:'scatter',mode:'markers',x:d.scenarios.map(r=>100*r.delta_fpr),y:d.scenarios.map(r=>r.scenario.split('_')[0]),error_x:{type:'data',symmetric:false,array:d.scenarios.map(r=>100*(r.fpr_ci_high-r.delta_fpr)),arrayminus:d.scenarios.map(r=>100*(r.delta_fpr-r.fpr_ci_low))},name:'Primary FPR effect'}]} layout={{title:'Primary effect across dependence scenarios',xaxis:{title:{text:'Delta FPR (percentage points)'}},yaxis:{title:{text:'Scenario'},automargin:true},margin:{l:65,r:25,t:45,b:60}}}/>
      <DataTable rows={d.scenarios.map(r=>({scenario:r.scenario,normal:r.n_normal,defective:r.n_defective,groups:r.candidate_groups,delta_FPR_pp:100*r.delta_fpr,low_pp:100*r.fpr_ci_low,high_pp:100*r.fpr_ci_high,delta_AUROC:r.delta_auroc,invalid:r.invalid_draws}))}/>
      <p>Whole-group draws preserve mixed classes jointly; ratios remain image-weighted and class denominators may vary. Broad exclusion retains25 normal images, so precision is limited. {report('DATASET_DEPENDENCE_SENSITIVITY.md','Read scenario definitions and limitations')}.</p>
    </section>
    <section id="reanalysis-claims"><h2>Scientific claim explorer</h2>
      {d.claims.map(r=><Details key={r.claim} title={r.claim+' · '+r.status}><p><strong>Defensible wording:</strong> {r.wording}</p><p><strong>Reanalysis:</strong> {r.result}</p><p><strong>Assumptions:</strong> {r.assumptions}</p><p><strong>Limitation:</strong> {r.limitation}</p><p><strong>Evidence:</strong> {r.evidence}</p>{report('FINAL_RESEARCH_CLAIM_MATRIX.md','Open source claim report')}</Details>)}
      <p><strong>{d.readiness}</strong>. Academic approval, physical generalization and independent confirmation remain separate decisions.</p>
      <ul>{['EXECUTIVE_SUMMARY_ID.md','THESIS_READY_RESULTS_TABLES.md','THESIS_RESEARCH_ALIGNMENT_ID.md','SUPERVISOR_DISCUSSION_BRIEF_ID.md','FINAL_TECHNICAL_READINESS_VERDICT_ID.md','REMAINING_RESEARCH_GAPS.md','REPRODUCIBILITY_REPORT.md'].map(x=><li key={x}>{report(x,x)}</li>)}</ul>
    </section>
  </section>}</State>;
}
