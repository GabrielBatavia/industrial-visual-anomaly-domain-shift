"""Presentation refinement from validated tables only; no model execution."""
import os
from pathlib import Path
os.environ.setdefault('MPLCONFIGDIR',str(Path(__file__).resolve().parents[2]/'runtime/phase1-matplotlib'))
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import pandas as pd
from analysis import HERE

def main():
    summary=pd.read_csv(HERE/'artifacts/FEATURE_DRIFT_SUMMARY.csv')
    results=pd.read_csv(HERE/'DOMAIN_SHIFT_RESULTS.csv').set_index('condition_id')
    features=pd.read_csv(HERE/'FEATURE_DRIFT_RESULTS.csv')
    fig,axes=plt.subplots(1,3,figsize=(13,4),layout='constrained',sharey=True)
    for axis,family in zip(axes,['brightness','gamma','contrast']):
        ids=results[(results.family==family)|(results.family=='reference')].sort_values('param').index
        for label in ['normal','defective']:
            group=summary[(summary.class_subset==label)&summary.condition_id.isin(ids)].set_index('condition_id').loc[ids]
            axis.plot(results.loc[ids,'param'],group.patch_l2_mean_median,'o-',label=label)
        axis.set(title=family,xlabel='Historical parameter (severity unmatched across families)')
        axis.legend()
    axes[0].set_ylabel('Class median of mean aligned-patch L2 drift (1536-D)')
    fig.suptitle('Same 89 normal / 781 defective images; frozen bank and model; exploratory')
    fig.savefig(HERE/'figures/feature_drift.png',dpi=160);plt.close(fig)
    fig,axes=plt.subplots(1,3,figsize=(14,4),layout='constrained',sharex=True,sharey=True)
    for axis,condition in zip(axes,['brightness_0.60','brightness_1.40','contrast_1.30']):
        for key,marker,alpha in [('reference_1.00','.',.3),(condition,'x',.5)]:
            group=features[features.condition_id==key]
            axis.scatter(group.pca1,group.pca2,s=9,marker=marker,alpha=alpha,label=key)
        axis.set(title=condition,xlabel='PC1, shared basis AND axis scale',ylabel='PC2')
        axis.legend(fontsize=7)
    fig.suptitle('Spatial-mean descriptor proxies; one normal-bank basis, not the scoring space')
    fig.savefig(HERE/'figures/shared_pca.png',dpi=160);plt.close(fig)
    print('PASS refined figures: within-family drift curves and shared PCA axis ranges',flush=True)

if __name__=='__main__':main()
