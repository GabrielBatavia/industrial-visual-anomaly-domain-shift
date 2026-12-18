"""Standalone scientific figures in absolute score units."""
from common import *
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt


def run():
    check_inputs()
    assert json.loads((ART/'validation.json').read_text())['status']=='numerically_validated'
    out = HERE/'figures'
    out.mkdir(exist_ok=True)
    dec = pd.read_csv(HERE/'PATCH_SCORE_DECOMPOSITION.csv')
    metrics = pd.read_csv(HERE/'THRESHOLD_STABILITY_RESULTS.csv').set_index('condition_id')
    primary = ['brightness_0.60','brightness_1.10','brightness_1.40','contrast_1.30']
    plt.rcParams.update({'font.size':10,'axes.spines.top':False,'axes.spines.right':False,'figure.facecolor':'white'})
    fig,axes = plt.subplots(1,2,figsize=(12,5),sharey=True,layout='constrained')
    for label,ax in enumerate(axes):
        group = dec[(dec.numeric_label==label)&dec.condition_id.isin(primary)].groupby('condition_id')[['old_peak_change_A','selection_increment_B','signed_score_change']].mean().loc[primary]
        ix = np.arange(4)
        ax.bar(ix-.18,group.old_peak_change_A,.35,label='A: old peak change',color='#276b92')
        ax.bar(ix+.18,group.selection_increment_B,.35,label='B: maximum selection',color='#a13d37')
        ax.plot(ix,group.signed_score_change,'k_',markersize=20,label='Total mean score change')
        ax.axhline(0,color='#66645f',lw=.8)
        ax.set_xticks(ix,[s.replace('brightness','b').replace('contrast','c') for s in primary])
        ax.set_title(f'{"Normal" if label==0 else "Defective"} (n={89 if label==0 else 781})')
        ax.set_ylabel('Mean paired distance change (absolute score units)')
    axes[0].legend(fontsize=8,loc='upper left')
    fig.suptitle('Exact score identity: mean(A) + mean(B) = mean(shifted − reference)\nDigital historical conditions; computational contributions, not physical causality')
    fig.savefig(out/'score_decomposition.png',dpi=180)
    plt.close(fig)
    fig,axes = plt.subplots(1,2,figsize=(12,5),layout='constrained')
    control_ids = list(CONTROLS)
    for key,ax in zip(['auroc','fpr'],axes):
        values = [metrics.loc[c,key] for c in control_ids]
        targets = [metrics.loc[CONTROLS[c],key] for c in control_ids]
        yy = np.arange(len(control_ids))
        for y,a,b in zip(yy,targets,values): ax.plot([a,b],[y,y],color='#66645f',lw=1)
        ax.scatter(targets,yy,marker='s',color='#a13d37',label='Historical target')
        ax.scatter(values,yy,color='#276b92',label='Diagnostic control')
        ax.set_yticks(yy,[c.removeprefix('ctrl_') for c in control_ids])
        ax.set_xlim(-.03,1.03)
        ax.set_xlabel(key.upper()+' (proportion)')
        ax.grid(axis='x',alpha=.2)
    axes[0].legend(fontsize=8)
    fig.suptitle('Fixed photometric controls: ranking and frozen-threshold FPR\n870 same source images; controls change multiple output statistics')
    fig.savefig(out/'control_comparisons.png',dpi=180)
    plt.close(fig)
    fig,axes = plt.subplots(2,2,figsize=(12,8),layout='constrained',sharex=True)
    lower,upper = dec.shifted_score.min(),dec.shifted_score.max()
    bins = np.linspace(lower,upper,55)
    for condition,ax in zip(primary,axes.ravel()):
        g = dec[dec.condition_id==condition]
        for label,color in [(0,'#276b92'),(1,'#a13d37')]:
            ax.hist(g[g.numeric_label==label].shifted_score,bins=bins,density=True,histtype='step',lw=1.5,color=color,label=f'{"Normal" if label==0 else "Defective"} n={89 if label==0 else 781}')
        ax.axvline(TAU,color='black',ls='--',label='Frozen tau')
        ax.set_title(condition)
        ax.set_xlabel('Absolute maximum nearest-bank distance')
        ax.set_ylabel('Class density')
    axes[0,0].legend(fontsize=8)
    fig.suptitle('Class-conditional score distributions, common absolute bins\nDensity integrates separately within each class; no condition normalization')
    fig.savefig(out/'threshold_distributions.png',dpi=180)
    plt.close(fig)
    print('Three standalone scientific figures generated',flush=True)


if __name__=='__main__': run()
