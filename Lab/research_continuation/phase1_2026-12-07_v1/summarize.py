"""Paired saved-score statistics, measured drift consolidation, figures and validation."""
import json
from pathlib import Path
import sys
import os
os.environ.setdefault("MPLCONFIGDIR", str(Path(__file__).resolve().parents[2] / "runtime/phase1-matplotlib"))
import numpy as np
import pandas as pd
from scipy import stats
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from PIL import Image
from analysis import HERE, LAB, SOURCE, ART, digest, check_inputs, inputs, metrics, transition, write_csv, write_json


def bootstrap_metrics(scores, predictions, indices, n_normal=89):
    sampled = scores[indices]
    ranks = stats.rankdata(sampled, axis=1, method="average")
    positive = indices.shape[1]-n_normal
    auroc = (ranks[:, n_normal:].sum(1)-positive*(positive+1)/2)/(positive*n_normal)
    order = np.argsort(-sampled, axis=1, kind="stable")
    s = np.take_along_axis(sampled, order, axis=1)
    y = (order >= n_normal).astype(int)
    tp = y.cumsum(axis=1)
    endpoints = np.column_stack((s[:, :-1] != s[:, 1:], np.ones(len(s), dtype=bool)))
    previous = np.maximum.accumulate(np.where(endpoints, tp, 0), axis=1)
    previous = np.column_stack((np.zeros(len(s)), previous[:, :-1]))
    ap = (((tp-previous)/positive)*(tp/np.arange(1, s.shape[1]+1))*endpoints).sum(1)
    pred = predictions[indices]
    fpr = pred[:, :n_normal].mean(1)
    fnr = 1-pred[:, n_normal:].mean(1)
    return dict(auroc=auroc, average_precision=ap, fpr=fpr, fnr=fnr, balanced_accuracy=1-(fpr+fnr)/2)


def holm(values):
    result = np.empty(len(values))
    order = np.argsort(values)
    result[order] = np.minimum(1, np.maximum.accumulate(np.asarray(values)[order]*(len(values)-np.arange(len(values)))))
    return result


def score_statistics():
    check_inputs()
    test, pred, cond, conditions = inputs()
    order = pd.concat((test[test.numeric_label == 0], test[test.numeric_label == 1])).image_id
    lookup = {c: pred[pred.condition_id == c].set_index("image_id").loc[order] for c in conditions}
    reference = lookup[conditions[0]]
    n0, n1 = 89, 781
    rng = np.random.default_rng(20261207)
    indices = np.column_stack((rng.integers(0, n0, size=(2000,n0)), rng.integers(n0,n0+n1,size=(2000,n1))))
    base = bootstrap_metrics(reference.shifted_score.values, reference.shifted_pred.values, indices)
    rows, tests, sensitivity, clusters = [], [], [], []
    membership = pd.read_csv(SOURCE / "independent_review/tables/candidate_graph_membership.csv")
    strong = membership[membership.graph == "strong_candidates"].set_index("image_id")
    excluded = set(strong[strong.connected_to_train.astype(str).str.lower() == "true"].index) & set(test.image_id)
    assert len(excluded) == 15
    groups = [strong.loc[i,"component"] if i in strong.index else i for i in order[:n0]]
    group_ids = list(dict.fromkeys(groups))
    group_n = np.asarray([groups.count(g) for g in group_ids])
    cluster_indices = rng.integers(0,len(group_ids),size=(2000,len(group_ids)))
    for condition in conditions[1:]:
        current = lookup[condition]
        point = metrics(current.numeric_label, current.shifted_score, current.shifted_pred)
        base_point = metrics(reference.numeric_label, reference.shifted_score, reference.shifted_pred)
        bs = bootstrap_metrics(current.shifted_score.values, current.shifted_pred.values, indices)
        for key in base:
            delta = bs[key]-base[key]
            low, high = np.quantile(delta,[.025,.975])
            rows.append(dict(condition_id=condition, metric=key, observed_delta=point[key]-base_point[key], ci95_low=float(low), ci95_high=float(high), resamples=2000, unit="proportion", assumptions="stratified paired image bootstrap, physical capture dependence unresolved", scope="exploratory_pointwise"))
        for label, name in [(0,"normal"),(1,"defective")]:
            group = current.numeric_label.values == label
            before = reference.shifted_pred.values[group] == label
            after = current.shifted_pred.values[group] == label
            b, c = int((before & ~after).sum()), int((~before & after).sum())
            p = float(stats.binomtest(min(b,c),b+c,.5).pvalue) if b+c else 1.
            delta_score = current.shifted_score.values[group]-reference.shifted_score.values[group]
            nonzero = delta_score != 0
            ranks = stats.rankdata(np.abs(delta_score[nonzero]))
            effect = float((ranks[delta_score[nonzero]>0].sum()-ranks[delta_score[nonzero]<0].sum())/ranks.sum()) if len(ranks) else 0.
            tests.append(dict(condition_id=condition, class_subset=name, n=int(group.sum()), newly_wrong=b, corrected=c, mcnemar_exact_p=p, median_score_delta=float(np.median(delta_score)), rank_biserial_signed=effect))
        keep = ~current.index.isin(excluded)
        sensitivity.append(dict(condition_id=condition, scenario="exclude_existing_strong_train_connected_candidates", removed=15, **metrics(current.numeric_label[keep],current.shifted_score[keep],current.shifted_pred[keep])))
        changes = current.shifted_pred.values[:n0]-reference.shifted_pred.values[:n0]
        totals = np.asarray([changes[np.asarray(groups)==g].sum() for g in group_ids])
        delta = totals[cluster_indices].sum(1)/group_n[cluster_indices].sum(1)
        low, high = np.quantile(delta,[.025,.975])
        clusters.append(dict(condition_id=condition, metric="fpr", observed_delta=point["fpr"]-base_point["fpr"], ci95_low=float(low), ci95_high=float(high), groups=len(group_ids), resamples=2000, assumptions="strong candidate components, not validated physical IDs; normal-only ratio cluster bootstrap", scope="exploratory_sensitivity"))
    for name in ["normal","defective"]:
        selected = [r for r in tests if r["class_subset"] == name]
        for r, adjusted in zip(selected,holm([r["mcnemar_exact_p"] for r in selected])):
            r["holm_p"] = float(adjusted)
            r["holm_family"] = "14 shifted conditions within " + name
    write_csv(ART / "PAIRED_BOOTSTRAP.csv",rows)
    write_csv(ART / "PAIRED_TESTS.csv",tests)
    write_csv(ART / "CANDIDATE_EXCLUSION_SENSITIVITY.csv",sensitivity)
    write_csv(ART / "CLUSTER_BOOTSTRAP_FPR.csv",clusters)
    print(json.dumps({"stage":"statistics","paired_intervals":len(rows),"paired_tests":len(tests),"candidate_excluded":len(excluded),"normal_candidate_clusters":len(group_ids)}),flush=True)


def consolidate():
    check_inputs()
    test, pred, cond, conditions = inputs()
    tables, pooled, raw = [], [], []
    for index, start in enumerate(range(0,len(test),32)):
        path = ART / f"batches/batch_{index:03d}.npz"
        receipt = json.loads(path.with_suffix(".receipt.json").read_text())
        assert digest(path) == receipt["npz_sha256"]
        assert digest(path.with_suffix(".csv")) == receipt["csv_sha256"]
        assert receipt["protocol_sha256"] == digest(HERE / "EXPERIMENT_PROTOCOL.yaml")
        assert receipt["input_manifest_sha256"] == digest(ART / "input_manifest.json")
        assert receipt["extractor_sha256"] == digest(HERE / "analysis.py")
        with np.load(path,allow_pickle=False) as data:
            assert list(data["image_ids"]) == list(test.iloc[start:start+32].image_id)
            assert list(data["conditions"]) == conditions
            raw.append(data["raw_distances"])
            pooled.append(data["pooled_descriptors"])
        tables.append(pd.read_csv(path.with_suffix(".csv")))
    full = pd.concat(tables,ignore_index=True)
    assert len(full) == 13050 and not full.duplicated(["image_id","condition_id"]).any()
    assert full.prediction_matches.all() and full.score_error.max() <= 1e-6
    assert np.isfinite(full.select_dtypes(include="number")).all().all()
    reference = full[full.condition_id == "reference_1.00"]
    assert reference.patch_l2_mean.max() == 0 and reference.nn_abs_change_mean.max() == 0
    assert reference.layer2_l2_mean.max() == reference.layer3_l2_mean.max() == 0
    full.to_csv(HERE / "FEATURE_DRIFT_RESULTS.csv",index=False,float_format="%.10g")
    raw = np.concatenate(raw,axis=1)
    pooled = np.concatenate(pooled,axis=1)
    np.savez_compressed(ART / "measured_arrays.npz",image_ids=test.image_id.to_numpy(dtype=str),conditions=np.asarray(conditions),raw_distances=raw,pooled_descriptors=pooled)
    failure = pred.copy()
    failure["transition"] = [transition(int(y),int(a),int(b)) for y,a,b in zip(failure.numeric_label,failure.original_pred,failure.shifted_pred)]
    failure = failure.merge(full[["condition_id","image_id","patch_l2_mean","patch_cosine_mean","nn_abs_change_mean","pca1","pca2"]],on=["condition_id","image_id"],validate="one_to_one")
    failure.to_csv(HERE / "PAIRED_FAILURE_ANALYSIS.csv",index=False,float_format="%.10g")
    summaries, associations = [], []
    for (condition,label), group in full.groupby(["condition_id","numeric_label"],sort=False):
        record = dict(condition_id=condition,class_subset="normal" if label==0 else "defective",n=len(group))
        for key in ["patch_l2_mean","patch_l2_p95","patch_cosine_mean","relative_frobenius","layer2_relative_frobenius","layer3_relative_frobenius","nn_abs_change_mean"]:
            record[key+"_median"] = float(group[key].median())
        summaries.append(record)
        if condition != "reference_1.00":
            drift = group.patch_l2_mean.values
            delta = np.abs(group.saved_shifted_score.values-group.saved_clean_score.values)
            result = stats.spearmanr(drift,delta)
            associations.append(dict(condition_id=condition,class_subset=record["class_subset"],n=len(group),spearman_drift_abs_score_delta=float(result.statistic),raw_p=float(result.pvalue),interpretation="within class/condition exploratory association, not causality"))
    for record, adjusted in zip(associations,holm([r["raw_p"] for r in associations])):
        record["holm_p_28_associations"] = float(adjusted)
    write_csv(ART / "FEATURE_DRIFT_SUMMARY.csv",summaries)
    write_csv(ART / "DRIFT_SCORE_ASSOCIATIONS.csv",associations)
    matrix = pd.read_csv(HERE / "EXPERIMENT_MATRIX.csv")
    matrix["feature_evidence"] = "measured_870_pairs_validated_against_saved_scores"
    matrix.to_csv(HERE / "EXPERIMENT_MATRIX.csv",index=False)
    write_json(ART / "validation.json",dict(status="validated",image_condition_rows=len(full),images=870,conditions=15,score_error_max=float(full.score_error.max()),prediction_mismatches=0,reference_feature_drift_max=0,paired_patch_grid=[32,32],descriptor_dimension=1536,projection_basis="same training-bank basis for all conditions",undefined_cosine_patches=int(full.undefined_cosine_patches.sum()),protocol_sha256=digest(HERE / "EXPERIMENT_PROTOCOL.yaml")))
    return full, failure, raw


def figures_and_cases(full,failure,raw):
    test, pred, cond, conditions = inputs()
    figures = HERE / "figures"
    cases_dir = figures / "cases"
    cases_dir.mkdir(parents=True,exist_ok=True)
    results = pd.read_csv(HERE / "DOMAIN_SHIFT_RESULTS.csv")
    fig, axes = plt.subplots(1,3,figsize=(13,4),layout="constrained")
    for axis, family in zip(axes,["brightness","gamma","contrast"]):
        selected = results[(results.family==family)|(results.family=="reference")].sort_values("param")
        for metric in ["auroc","fpr","fnr"]:
            axis.plot(selected.param,selected[metric],"o-",label=metric.upper())
        axis.set(title=family+" (unmatched severity)",xlabel="Historical parameter",ylabel="Proportion",ylim=(-.02,1.02))
        axis.legend()
    fig.suptitle("Same 870 images; frozen model/bank/source threshold; exploratory saved-score evidence")
    fig.savefig(figures/"robustness_curves.png",dpi=160);plt.close(fig)
    summary = pd.read_csv(ART/"FEATURE_DRIFT_SUMMARY.csv")
    order = conditions[1:]
    fig, ax = plt.subplots(figsize=(12,5),layout="constrained")
    for label in ["normal","defective"]:
        selected = summary[(summary.class_subset==label)&(summary.condition_id!="reference_1.00")].set_index("condition_id").loc[order]
        ax.plot(range(14),selected.patch_l2_mean_median,"o-",label=label)
    ax.set_xticks(range(14),order,rotation=50,ha="right")
    ax.set(ylabel="Median per-image mean aligned-patch L2 drift (1536-D)",title="Measured descriptor drift, by class; same source image pairs")
    ax.legend();fig.savefig(figures/"feature_drift.png",dpi=160);plt.close(fig)
    fig, axes = plt.subplots(1,3,figsize=(14,4),layout="constrained")
    for axis, condition in zip(axes,["brightness_0.60","brightness_1.40","contrast_1.30"]):
        for c,marker,alpha in [("reference_1.00",".",.3),(condition,"x",.5)]:
            g=full[full.condition_id==c]
            axis.scatter(g.pca1,g.pca2,s=9,marker=marker,alpha=alpha,label=c)
        axis.set(title=condition,xlabel="PC1 (shared normal-bank basis)",ylabel="PC2")
        axis.legend(fontsize=7)
    fig.suptitle("Spatial-mean descriptor proxies; projection is not the scoring space")
    fig.savefig(figures/"shared_pca.png",dpi=160);plt.close(fig)
    selected = []
    for (condition,category), group in failure[failure.condition_id!="reference_1.00"].groupby(["condition_id","transition"],sort=False):
        row = group.sort_values("abs_score_change",ascending=False,kind="stable").iloc[0]
        selected.append((row,"largest_absolute_score_change_in_transition"))
    for (condition,label), group in failure[failure.condition_id!="reference_1.00"].groupby(["condition_id","numeric_label"],sort=False):
        selected.append((group.sort_values("patch_l2_mean",ascending=False,kind="stable").iloc[0],"largest_mean_descriptor_drift_in_class"))
    import ast
    source = SOURCE/"scripts/run_exp003_illumination_shift.py"
    tree=ast.parse(source.read_text(encoding="utf-8"))
    namespace={"np":np}
    nodes=[n for n in tree.body if isinstance(n,ast.FunctionDef) and n.name=="apply_illumination_shift"]
    exec(compile(ast.Module(body=nodes,type_ignores=[]),str(source),"exec"),namespace)
    image_lookup=test.set_index("image_id")
    ids=list(test.image_id)
    case_records=[]
    seen=set()
    for row,reason in selected:
        key=(row.image_id,row.condition_id)
        if key in seen: continue
        seen.add(key)
        info=image_lookup.loc[row.image_id]
        with Image.open(SOURCE/info.relative_path) as im: original=np.asarray(im.convert("RGB"),dtype=np.uint8)
        r=cond.loc[row.condition_id]
        shifted,cl,ch,_,_=namespace["apply_illumination_shift"](original.astype(np.float32)/255,r.family,float(r.param))
        shifted=np.round(shifted*255).astype(np.uint8)
        j,ci=ids.index(row.image_id),conditions.index(row.condition_id)
        case_id=f"case_{len(case_records)+1:03d}"
        fig,axes=plt.subplots(1,4,figsize=(12,3.8),layout="constrained")
        for axis,pixels,title in [(axes[0],original,"Original source pixels"),(axes[1],shifted,"Exact transformed uint8")]:
            axis.imshow(pixels);axis.set_title(title,fontsize=9);axis.axis("off")
        for axis,grid,title in [(axes[2],raw[0,j],"Clean 32x32 NN distance"),(axes[3],raw[ci,j],"Shifted 32x32 NN distance")]:
            image=axis.imshow(grid,vmin=1.17,vmax=3.79,cmap="inferno");axis.set_title(title,fontsize=9);axis.axis("off")
        fig.colorbar(image,ax=axes[2:],shrink=.65,label="Raw feature distance; fixed validation scale")
        fig.suptitle(f"{row.image_id}\n{row.condition_id} | {row.transition} | true={row.numeric_label}, predicted {row.original_pred}->{row.shifted_pred}\nraw score {row.original_score:.6f}->{row.shifted_score:.6f}; threshold 2.3677060485; no pixel ground truth",fontsize=9)
        filename=f"cases/{case_id}.png"
        fig.savefig(figures/filename,dpi=120);plt.close(fig)
        case_records.append(dict(case_id=case_id,image_id=row.image_id,condition_id=row.condition_id,transition=row.transition,ground_truth=int(row.numeric_label),clean_score=float(row.original_score),shifted_score=float(row.shifted_score),clean_prediction=int(row.original_pred),shifted_prediction=int(row.shifted_pred),mean_patch_l2=float(row.patch_l2_mean),clip_low=float(cl),clip_high=float(ch),selection_reason=reason,figure=filename,source_sha256=info.sha256))
    write_csv(ART/"CASE_SELECTION.csv",case_records)
    write_json(ART/"cases.json",case_records)


if __name__ == "__main__":
    stage=sys.argv[1]
    if stage=="statistics": score_statistics()
    elif stage=="finalize":
        full,failure,raw=consolidate()
        figures_and_cases(full,failure,raw)
        print(json.dumps({"stage":"finalize","feature_rows":len(full),"failure_rows":len(failure),"case_figures":len(json.loads((ART/'cases.json').read_text()))}),flush=True)
