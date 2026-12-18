import os
os.environ['MPLCONFIGDIR']=str(__import__('pathlib').Path(__file__).resolve().parent/'logs/matplotlib')
import json
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from evidence import HERE,ART,FIG,ROOT,C,P1,P2,CONFIG,dump,digest

def records(df):return json.loads(df.to_json(orient='records'))
def mdtable(df,cols=None):
    if cols is not None:df=df[cols]
    def f(v):return f'{v:.6g}' if isinstance(v,float) else str(v)
    return '| '+' | '.join(df.columns)+' |\n|'+ '|'.join(['---']*len(df.columns))+'|\n'+'\n'.join('| '+' | '.join(f(v) for v in r)+' |' for r in df.itertuples(index=False,name=None))
def source(p):return f'[{p.relative_to(ROOT).as_posix()}](/F:/SkripsiIndo/{p.relative_to(ROOT).as_posix()})'
def main():
    data=json.loads((ART/'summary.json').read_text());cal=data['calibration'];tau=CONFIG['tau']
    metrics=pd.read_csv(ART/'observed_metrics.csv');u=pd.read_csv(ART/'paired_uncertainty.csv');dep=pd.read_csv(ART/'dependence_scenarios.csv');sweep=pd.read_csv(ART/'threshold_sensitivity.csv');pairs=pd.read_csv(ART/'paired_predictions.csv');precision=pd.read_csv(ART/'precision_comparison.csv');pp=pd.read_csv(ART/'precision_per_image.csv');g=pd.read_csv(ART/'similarity_groups.csv');graph=pd.read_csv(ART/'graph_summary.csv');trans=pd.read_csv(ART/'transition_counts.csv');val=pd.read_csv(ART/'validation_scores.csv');boot=pd.read_csv(ART/'calibration_bootstrap.csv');bound=data['threshold_effect_bounds'][0]
    plt.rcParams.update({'font.size':10,'axes.spines.top':False,'axes.spines.right':False,'svg.fonttype':'none'})
    figs=[]
    def finish(name,fig,caption):
        fig.text(.02,.015,caption,fontsize=7,wrap=True);fig.tight_layout(rect=(0,.08,1,1))
        for ext in ['png','svg']:fig.savefig(FIG/f'{name}.{ext}',dpi=160)
        plt.close(fig);figs.append(dict(name=name,caption=caption,files=[f'figures/{name}.png',f'figures/{name}.svg']))
    caption='Source: artifacts/validation_scores.csv; n=80 normal validation images; anomaly score units; descriptive; dashed line=original P95 tau.'
    fig,ax=plt.subplots(figsize=(8,4));ax.hist(val.anomaly_score,bins=18,color='#276b92');ax.axvline(tau,color='#a13d37',ls='--');ax.axvspan(*cal['bootstrap_ci95'],alpha=.12,color='#276b92');ax.set(xlabel='Validation anomaly score',ylabel='Image count',title='Validation scores and conditional bootstrap interval');finish('01_validation_distribution',fig,caption)
    tail=val.anomaly_score.sort_values().tail(12);fig,ax=plt.subplots(figsize=(8,4));ax.plot(tail,np.arange(69,81),'o-');ax.axvline(tau,color='#a13d37',ls='--');ax.set(xlabel='Anomaly score',ylabel='Order statistic (1-based)',title='Upper validation tail; P95 interpolates X76 and X77');finish('02_validation_upper_tail',fig,caption)
    fig,ax=plt.subplots(figsize=(8,4));ax.hist(boot.threshold,bins=30,color='#276b92');ax.axvline(tau,color='#a13d37',ls='--');ax.axvspan(*cal['bootstrap_ci95'],alpha=.18,color='#276b92');ax.set(xlabel='P95 threshold per resample',ylabel='Bootstrap draws',title='Calibration uncertainty: 20,000 validation resamples');finish('03_calibration_bootstrap',fig,'Source: artifacts/calibration_bootstrap.csv; n=80; B=20,000; seed2026121201; percentile95% CI; conditional image-IID, not production guarantee.')
    chosen=['reference_1.00','brightness_0.60','brightness_1.40','contrast_1.30'];fig,axes=plt.subplots(2,2,figsize=(10,7))
    for ax,cond in zip(axes.flat,chosen):
        for label,name in [(0,'Normal n=89'),(1,'Defective n=781')]:
            d=pairs[(pairs.condition_id==('brightness_0.60' if cond=='reference_1.00' else cond))&(pairs.label==label)];sc=np.sort(d.original_score if cond=='reference_1.00' else d.shifted_score);ax.plot(sc,np.arange(1,len(sc)+1)/len(sc),label=name)
        ax.axvline(tau,color='#a13d37',ls='--');ax.set(title=cond,xlabel='Anomaly score',ylabel='Empirical CDF');ax.legend(fontsize=8)
    finish('04_class_score_distributions',fig,'Source: artifacts/paired_predictions.csv; same870 source IDs; actual score ECDF; dashed=original tau; descriptive, not factory prevalence.')
    sw=sweep[sweep.domain=='calibration95'];ps=sw[sw.condition_id=='brightness_0.60'];bs=sw[sw.condition_id=='reference_1.00']
    for num,title,ms in [('05','FPR and FNR across calibration-supported thresholds',['fpr','fnr']),('06','Balanced accuracy across calibration-supported thresholds',['balanced_accuracy'])]:
        fig,ax=plt.subplots(figsize=(9,4))
        for cond in ['reference_1.00','brightness_0.60']:
            d=sw[sw.condition_id==cond]
            for m in ms:ax.plot(d.threshold,100*d[m],label=cond+' '+m)
        ax.axvline(tau,color='black',ls='--');ax.set(xlabel='Hypothetical threshold',ylabel='Percent',title=title);ax.legend(fontsize=8)
        finish(num+'_threshold_curves',fig,'Source: artifacts/threshold_sensitivity.csv; n=89 normal+781 defective; fixed score arrays; retrospective sensitivity only; original tau dashed.')
    fig,ax=plt.subplots(figsize=(9,4));ax.plot(ps.threshold,100*(ps.fpr.to_numpy()-bs.fpr.to_numpy()));ax.axvline(tau,color='#a13d37',ls='--');ax.axhline(0,color='grey');ax.set(xlabel='Hypothetical threshold',ylabel='Delta FPR (percentage points)',title='Brightness0.60 minus reference at the same threshold');finish('07_delta_fpr_threshold',fig,'Source: artifacts/threshold_sensitivity.csv; n=89 paired normal images; validation-only domain; retrospective sensitivity; no threshold selected.')
    fig,ax=plt.subplots(figsize=(8,4));ax.hist(pp.error,bins=30,color='#276b92');ax.set(xlabel='Absolute difference: float32 grid max vs rounded6 CSV',ylabel='Image-condition pairs',title='Stored-score precision (13,050 pairs)');finish('08_precision_discrepancy',fig,'Source: artifacts/precision_per_image.csv; n=13,050=15x870 repeated observations; numerical comparison, not independent samples.')
    fig,ax=plt.subplots(figsize=(10,4));d=precision.iloc[:15];ax.bar(d.condition_id,d.ambiguous);ax.tick_params(axis='x',rotation=65);ax.set(xlabel='Historical condition',ylabel='Numerically ambiguous predictions',ylim=(0,max(1,d.ambiguous.max()+1)),title='Round6 half-unit envelopes around original tau');finish('09_precision_ambiguity',fig,'Source: artifacts/precision_comparison.csv;89 normal+781 defective each; rounding bound±0.5e-6; original tau fixed; no arbitrary jitter.')
    primary=pairs[pairs.condition_id=='brightness_0.60'];fig,axes=plt.subplots(1,2,figsize=(9,4))
    for label,ax in enumerate(axes):
        d=primary[primary.label==label];matrix=np.zeros((2,2),int)
        for r in d.itertuples():matrix[r.original_pred,r.shifted_pred]+=1
        ax.imshow(matrix,cmap='Blues');ax.set(xticks=[0,1],yticks=[0,1],xlabel='Brightness0.60 prediction',ylabel='Reference prediction',title=('Normal n=89' if label==0 else 'Defective n=781'))
        for i in range(2):
            for j in range(2):ax.text(j,i,str(matrix[i,j]),ha='center',va='center',color='black',bbox=dict(facecolor='white',alpha=.8,edgecolor='none'))
    finish('10_paired_transition_matrices',fig,'Source: artifacts/paired_predictions.csv; actual matched IDs;0=normal prediction,1=anomaly prediction; original fixed tau; descriptive.')
    forest=u[(u.metric=='fpr')&u.condition_id.isin(['brightness_0.60','brightness_1.10','brightness_1.40','contrast_1.30','ctrl_b140_smooth','ctrl_c130_smooth'])];fig,ax=plt.subplots(figsize=(9,5));xx=forest.observed.to_numpy()*100;ax.errorbar(xx,np.arange(len(forest)),xerr=np.stack((xx-forest.ci_low*100,forest.ci_high*100-xx)),fmt='o');ax.set(yticks=np.arange(len(forest)),yticklabels=forest.condition_id,xlabel='Delta FPR vs reference (pp)',title='Observed effects and paired pointwise95% intervals');ax.axvline(0,color='grey');finish('11_secondary_effect_forest',fig,'Source: artifacts/paired_uncertainty.csv; n=89 normal,10,000 paired stratified resamples; pointwise intervals, not simultaneous or confirmation.')
    fig,ax=plt.subplots(figsize=(9,5));xx=dep.delta_fpr.to_numpy()*100;ax.errorbar(xx,np.arange(len(dep)),xerr=np.stack((xx-dep.fpr_ci_low*100,dep.fpr_ci_high*100-xx)),fmt='o');ax.set(yticks=np.arange(len(dep)),yticklabels=dep.scenario,xlabel='Delta FPR (pp)',title='Primary effect: image versus candidate-group uncertainty');ax.axvline(0,color='grey');finish('12_dependence_intervals',fig,'Source: artifacts/dependence_scenarios.csv; retained counts in table;10,000 paired draws; heuristic groups, unknown physical IDs; pointwise conditional intervals.')
    fig,ax=plt.subplots(figsize=(8,4))
    for graphname,d in g.groupby('graph'):
        counts=d['size'].value_counts().sort_index();ax.plot(counts.index,counts.values,'o-',label=graphname)
    ax.set(yscale='log',xlabel='Connected-component size (all1,300 source IDs)',ylabel='Group count (log scale)',title='Similarity graph components, including singletons');ax.legend();finish('13_group_sizes',fig,'Source: artifacts/similarity_groups.csv; strong=63 reviewed edges,broad=772 pHash<=4; groups are heuristic, not physical components.')
    fig,ax=plt.subplots(figsize=(8,4));x=np.arange(len(graph));w=.22
    for j,c in enumerate(['edges','cross_split_edges','train_test_edges']):ax.bar(x+(j-1)*w,graph[c],width=w,label=c)
    ax.set(xticks=x,xticklabels=graph.graph,ylabel='Candidate edges',title='Similarity relationships across dataset splits');ax.legend();finish('14_cross_split_candidates',fig,'Source: artifacts/graph_summary.csv;1,300 source IDs; candidate edges are not confirmed leakage; thresholds frozen before outcomes.')
    fig,ax=plt.subplots(figsize=(10,4));ax.bar(dep.scenario,100*dep.delta_fpr);ax.tick_params(axis='x',rotation=35);ax.set(ylabel='Delta FPR (pp)',title='Effect direction across prespecified dependence scenarios');finish('15_scenario_effect_stability',fig,'Source: artifacts/dependence_scenarios.csv; original tau; exclusions change evaluated population; all observations remain previously exposed.')
    fig,ax=plt.subplots(figsize=(10,4));x=np.arange(len(dep));ax.bar(x-.18,dep.n_normal,.36,label='Normal');ax.bar(x+.18,dep.n_defective,.36,label='Defective');ax.set(xticks=x,xticklabels=dep.scenario,ylabel='Retained source images',title='Sample retention by dependence scenario');ax.tick_params(axis='x',rotation=35);ax.legend();finish('16_sample_retention',fig,'Source: artifacts/dependence_scenarios.csv; no retraining or split replacement; broad exclusion leaves few normal images, limiting precision.')
    dump(ART/'figure_manifest.json',figs)
    primaryu=u[u.primary];primarytrans=trans[trans.condition_id=='brightness_0.60'];fpr=primaryu[primaryu.metric=='fpr'].iloc[0];auc=primaryu[primaryu.metric=='auroc'].iloc[0]
    def report(name,title,text):
        (HERE/name).write_text('# '+title+'\n\n12 Desember 2026, Asia/Taipei. Retrospective exploratory reanalysis; no new inference.\n\n'+text.strip()+'\n',encoding='utf-8')
    basis=f'Sumber utama: {source(C/"experiments/001_patchcore_baseline/validation_scores.csv")}, {source(C/"experiments/004_illumination_shift_stress_test/per_image_predictions.csv")}, {source(P1/"artifacts/measured_arrays.npz")}, {source(P2/"artifacts/controls")}. Identitas/hashes: SOURCE_EVIDENCE_MANIFEST.json. Semua rate differences menggunakan shifted minus reference; pp=100×selisih proporsi.'
    calibration=f'''Threshold asli dipertahankan **{tau:.16g}**, aturan score>=tau. Source run_baseline_experiment.py memakai float32 model output→Python float→NumPy float64 array dan np.percentile(...,95), default linear, sebelum export round(score,5). Untuk80 observasi, indeks zero-based75,05 adalah0,95X76+0,05X77. Validation hanya normal, IDs cocok dengan split.

CSV memberi **{cal['quantile_from_csv']:.9f}**, selisih **{cal['difference_csv_minus_original']:.9g}** dari tau. Selisih masuk envelope pembulatan {cal['csv_quantile_rounding_envelope']}. Exact original80 full-precision scores belum ditemukan: rekonstruksi exact BLOCKED, bootstrap dan sensitivitas dari rounded CSV COMPLETE dengan asumsi terdokumentasi.

Ada80 skor unik,4 skor>=tau; resolusi empiris1/80=1,25pp. Rentang skor[{cal['min']},{cal['max']}], X76/X77={cal['bracketing_values']}; spacing={cal['bracketing_spacing']:.8g}. Ini tidak menjamin5% FPR test. n kecil membatasi tail dan komponen IID belum diketahui.

Bootstrap20.000, seed2026121201 memberi percentile95% CI **{cal['bootstrap_ci95']}**. Seed independen2026121202 memberi{cal['bootstrap_repeat_ci95']}; endpoint differences{cal['mc_endpoint_difference']}. Empat block endpoints{cal['block_ci']}. Kesamaan endpoint tidak menghilangkan sampling/dependence uncertainty; bootstrap empiris bersifat diskrit.

Order-statistic interval memakai X{cal['order_ranks'][0]} dan X{cal['order_ranks'][1]} = {cal['order_statistic_interval']}, cakupan binomial aktual{cal['order_statistic_coverage']:.6f} di bawah asumsi continuous IID. Ini estimasi uncertainty population95th quantile, bukan jaminan FPR produksi. Calibration uncertainty berbeda dari test-bootstrap conditional on tau. Lihat artifacts/calibration.json dan validation_upper_tail.csv.

![Validation](figures/01_validation_distribution.png)
![Upper tail](figures/02_validation_upper_tail.png)
![Bootstrap](figures/03_calibration_bootstrap.png)

Metode: [NumPy percentile](https://numpy.org/doc/stable/reference/generated/numpy.percentile.html), [SciPy bootstrap](https://docs.scipy.org/doc/scipy/reference/generated/scipy.stats.bootstrap.html). Versi runtime lokal ada pada environment.json; dokumen web bukan klaim versi yang diinstal.'''
    report('THRESHOLD_CALIBRATION_AUDIT.md','Kalibrasi threshold dan batas sampel',basis+'\n\n'+calibration)
    report('THRESHOLD_SENSITIVITY_REPORT.md','Sensitivitas threshold',f'''Domain utama dari validasi saja **[{bound['lower']:.9f},{bound['upper']:.9f}]**. Sebanyak201 grid points plus tau/endpoints; semua21 kondisi dipertahankan. Domain sekunder dari minimum–maksimum validation{cal['secondary_domain']}. Tidak ada threshold test-optimal dipilih, disarankan atau dipasang.

Pemeriksaan semua empirical decision steps pada domain tetap memberi delta FPR utama minimum **{100*bound['delta_fpr_min']:.2f}pp**, maksimum **{100*bound['delta_fpr_max']:.2f}pp**, seluruhnya positif. Jadi arah bertahan, tetapi besarnya bergantung threshold. Pada domain validasi penuh minimum–maksimum delta={100*data['threshold_effect_bounds'][1]['delta_fpr_min']:.2f}–{100*data['threshold_effect_bounds'][1]['delta_fpr_max']:.2f}pp. Ini batas observed curve, bukan interval statistik atau bukti recalibration sukses.

Pada grid domain utama, delta sensitivitas berkisar+0,38 sampai+2,30pp dan delta balanced accuracy−22,71 sampai−1,72pp. Tidak ada practical margin yang disetujui, sehingga angka tersebut tidak dinyatakan acceptable atau meaningful secara operasional. FNR/sensitivitas dan BA lengkap ada pada threshold_sensitivity.csv; perubahan trade-off harus dilaporkan, bukan hanya false alarm. AUROC tetap sama pada seluruh threshold karena hanya mengukur ranking. Severe brightness1.40 AUROC~0,425 tetap buruk meskipun threshold dipindah; tidak ada klaim threshold-only repair.

![FPR/FNR](figures/05_threshold_curves.png)
![BA](figures/06_threshold_curves.png)
![Delta FPR](figures/07_delta_fpr_threshold.png)

Scenario-specific primary curves juga tersedia pada scenario_threshold_sensitivity.csv. Kurva tersebut mengubah threshold hipotetis saja, tidak membangun ulang bank atau menghapus bias adaptif.''')
    report('NUMERICAL_PRECISION_AUDIT.md','Audit presisi skor',basis+'\n\n'+mdtable(precision,['condition_id','max_abs_error','prediction_mismatches','auc_full','auc_rounded','ambiguous'])+'''

Pada contrast0.70, pembulatan menambah satu tied normal–defect pair dan mengubah AUROC sebesar−0.0000071933. Temuan reference versus brightness0.60 tidak berubah. Klaim yang tepat adalah keputusan utama tidak sensitif terhadap presisi yang diuji, bukan semua ranking di seluruh kondisi persis identik.

Skor float32 adalah maksimum stored32×32 patch grid; review tidak menghitung CNN lagi. EXP003 membulatkan6 desimal, EXP001 membulatkan5. Semua15 kondisi historical dibandingkan perID. Interval rounding setengah unit adalah±5e-7 dan±5e-6; bukan noise acak. Definitively normal bila upper<tau, anomalous bila lower>=tau; sisanya ambiguous. Equality >= diuji secara eksplisit.

cross_class_ranking_changes/ties/AUROC discrepancy dan threshold5 rounding audit tercantum lengkap di precision_comparison.csv; per-image margins/errors tersedia. Baseline vs Phase1 dapat mencakup perbedaan batch/chunk selain round5, sehingga tidak seluruh selisih ditafsir sebagai pembulatan. Full80 validation outputs BLOCKED; score envelope quantile dipakai alih-alih substitute inference. Presisi stored scores tidak mengubah klaim utama pada tau asli, tetapi itu tidak menjamin identik lintas perangkat atau batch.

![Errors](figures/08_precision_discrepancy.png)
![Ambiguity](figures/09_precision_ambiguity.png)''')
    report('PAIRED_FAILURE_ANALYSIS.md','Transisi prediksi berpasangan',basis+'\n\n'+mdtable(primarytrans)+'''

Transisi dihitung dari pasangan image_id aktual, bukan disimpulkan dari confusion aggregate. Untuk normal: stable_correct=TN kedua kondisi, stable_incorrect=FP kedua, new_false_positive dan recovered_error=FP→TN. Untuk defective: stable_correct=TP kedua, stable_incorrect=FN kedua, new_false_negative dan recovered_error=FN→TP. Tabel17400 rows mencakup20 shifted/control conditions×870; ini repeated measurements, bukan17400 komponen independen.

Model/bank/threshold konsisten dengan source hashes/protocol dan stored outcomes; preprocessing selain transform mengikuti float32→clipping/round→PIL256→ImageNet normalization. Historis ini tidak memverifikasi identitas fisik. Existing panels dapat dibuka di Lab Phase2/inspector tanpa output model baru; tidak ada raw images yang didistribusikan dalam paket ini.

![Transitions](figures/10_paired_transition_matrices.png)''')
    report('STATISTICAL_UNCERTAINTY_REPORT.md','Ketidakpastian perbedaan berpasangan',mdtable(primaryu,['metric','observed','ci_low','ci_high','B','invalid'])+'''

10.000 stratified paired source-image resamples, seed2026121203; fixed class counts89/781. Weights sama untuk seluruh compared conditions dan metrik. CI95% percentile pointwise; tidak simultaneous dan tidak mengukur physical environment uncertainty. Degenerate draws disimpan sebagai invalid; count ada pada tabel. source-image IID adalah asumsi, bukan fakta metadata.

Delta AUROC interval meliputi0; itu bukan bukti equivalence karena tidak ada margin equivalence yang disetujui. FPR effect positif pada image bootstrap, tetapi statistik ini bukan independent confirmation. Primary dipilih oleh brief dari finding terdahulu; tidak disebut prospective primary outcome.

Semua20 comparisons ×6 effect metrics=120 interval dipertahankan. Exact McNemar per kelas adalah supplement,40 tests. p_holm_20 dikoreksi terpisah pada20 tests normal dan20 defective; raw primary p juga ada, tanpa klaim konfirmasi. Untuk defective primary, empat recovered errors dan nol new misses memberi McNemar exact p=0.125. CI bootstrap FNR tidak mencakup nol, tetapi bootstrap hanya mengulang tipe pasangan yang diamati dan tidak menciptakan harm yang belum terlihat. Ketidaksesuaian ini dipertahankan: jangan menyimpulkan sensitivitas meningkat secara meyakinkan berdasarkan CI bootstrap dekat boundary saja.

Empat block CI endpoint untuk setiap interval berada pada paired_uncertainty.csv. Ini menilai Monte Carlo error terbatas, bukan sampling/dependence yang hilang. Dataset prevalence memengaruhi precision/AP/accuracy; AUROC tidak otomatis meningkat karena imbalance.

![Effects](figures/11_secondary_effect_forest.png)
![CI comparison](figures/12_dependence_intervals.png)''')
    cols=['scenario','n_normal','n_defective','candidate_groups','delta_fpr','fpr_ci_low','fpr_ci_high','delta_auroc','auroc_ci_low','auroc_ci_high','invalid_draws']
    report('DATASET_DEPENDENCE_SENSITIVITY.md','Sensitivitas terhadap dependensi kandidat',mdtable(graph)+'\n\n'+mdtable(dep,cols)+'''

pHash source=bilinear32,DCT64-bit,median AC,threshold distance<=4. Dataset_manifest saved pHashes discreen ulang844350 pairs dan menghasilkan772. PHashes/pixels langsung sudah diperiksa pada reassessment12Des; hash source/data dijaga sekarang. Strong=63 exact saved manual classifications; broad=semua772 reviewed edges. Tidak ada similarity threshold yang disetel berdasarkan performa.

Graph dibuat pada1300 IDs lengkap; connected components mencakup singleton dan transitive chaining. Summary memuat mixed-label dan split-spanning groups. Secondary MAE256,SSIM,rotation SSIM,backbone cosine berada pada near_duplicate_review.csv; nilai tersebut bukan serial IDs. Mixed-label groups tetap utuh saat cluster sampling, bukan dibelah secara naive menurut kelas.

S0 image bootstrap full. S1/S2 whole strong/broad component bootstrap full. S3a/S3b mengecualikan test yang komponennya connected ke train, lalu image bootstrap. S4a/S4b cluster bootstrap setelah eksklusi. Sampling G clusters dengan replacement mempertahankan pairing; semua test images di cluster memperoleh multiplicity sama, kelas dapat bervariasi. Estimand rate dihitung sebagai ratio total gambar, bukan mean tiap-cluster rates. Variasi denominator dan degeneracy dilaporkan. Group proxy bukan physical sampling truth.

Eksklusi strong menghapus15 normal; broad menghapus64 normal+35 defective. Broad retention25 normal membuat estimasi kurang presisi. Semua delta FPR observed tetap positif; lihat interval per skenario sebelum menafsir besarnya. Broad graph dapat menyatukan produk berbeda, dan robustness terhadap graph tidak membuktikan bebas dependensi tersembunyi. Exclusion bukan clean retrain atau untouched holdout. Tidak ada practical margin industri yang dibuat.

![Groups](figures/13_group_sizes.png)
![Cross split](figures/14_cross_split_candidates.png)
![Effects](figures/15_scenario_effect_stability.png)
![Retention](figures/16_sample_retention.png)''')
    claims=[
      dict(claim='Ranking tinggi dapat bersamaan dengan kenaikan false alarm pada tau tetap',evidence='observed_metrics.csv; paired_predictions.csv',result=f'Delta FPR{100*fpr.observed:.2f}pp; deltaAUROC{auc.observed:.6f}',status='SUPPORTED WITHIN CURRENT SCOPE',assumptions='Satu frozen pipeline dan historical split',limitation='Bukan hukum baru atau validasi produksi',wording='Pada pasangan citra yang diuji, ranking tinggi tidak menjamin keputusan source-threshold stabil.'),
      dict(claim='Arah FP increase bertahan pada uncertainty calibration',evidence='threshold_effect_bounds.json',result=f'Observed minimum{100*bound["delta_fpr_min"]:.2f}pp sepanjang domain utama',status='SUPPORTED WITH QUALIFICATIONS',assumptions='Rounded validation P95 bootstrap dan digital test scores',limitation='Besarnya berubah; CI tau bukan production guarantee',wording='Arah bertahan dalam rentang validation-derived yang ditetapkan; magnitude sensitif threshold.'),
      dict(claim='Temuan ditentukan pembulatan CSV',evidence='precision_comparison.csv',result=f'Historical prediction mismatch total{int(precision.iloc[:15].prediction_mismatches.sum())}; ambiguous total{int(precision.iloc[:15].ambiguous.sum())}',status='NOT SUPPORTED',assumptions='Verified round5/round6 exports, canonical tau',limitation='Full validation scores unavailable; cross-device belum diuji',wording='Tidak ditemukan perubahan keputusan akibat precision bounds yang diuji.'),
      dict(claim='Efek bertahan pada heuristic dependence scenarios',evidence='dependence_scenarios.csv',result=f'DeltaFPR observed range{100*dep.delta_fpr.min():.2f}–{100*dep.delta_fpr.max():.2f}pp',status='SUPPORTED WITH QUALIFICATIONS',assumptions='Strong/broad candidate graphs sebagai sensitivity proxies',limitation='Tidak mengidentifikasi physical dependence; retained population berubah',wording='Pola utama bertahan pada skenario yang diuji, tanpa membuktikan component independence.'),
      dict(claim='Arah perubahan AUROC utama stabil terhadap dependensi',evidence='dependence_scenarios.csv',result='DeltaAUROC negatif pada full/strong, positif pada broad exclusion; semua CI meliputi nol',status='SENSITIVE TO ANALYSIS ASSUMPTIONS',assumptions='Heuristic exclusions mengubah evaluasi',limitation='Sampel normal broad tinggal25; bukan equivalence test',wording='Ranking tetap tinggi, tetapi arah perubahan kecil AUROC tidak dapat dipastikan.'),
      dict(claim='Feature representation stabil secara umum',evidence='Phase1 FEATURE_DRIFT_RESULTS; FEATURE_DRIFT_SUMMARY',result='Feature/layer drift diukur dan bervariasi antar-kondisi',status='NOT SUPPORTED',assumptions='Stored extraction/provenance reports',limitation='No new full-feature extraction; PCA lossy',wording='Keputusan positif yang stabil tidak sama dengan representasi invariant.'),
      dict(claim='Feature drift menyebabkan kegagalan',evidence='Phase1 DRIFT_SCORE_ASSOCIATIONS',result='Asosiasi exploratory, tidak intervention mediator',status='EXPLORATORY ASSOCIATION',assumptions='Within-class/condition analyses',limitation='Confounding dan mathematical coupling',wording='Drift berkaitan dengan score changes dalam observasi yang tersedia.'),
      dict(claim='Moving maximum mempunyai kontribusi skor',evidence='Phase2 PATCH_SCORE_DECOMPOSITION',result='A+B exact stored identity; dark19/29 newFP memerlukan selection increment',status='SUPPORTED WITH QUALIFICATIONS',assumptions='Old-location diagnostic dengan reference sama',limitation='Bukan target-only repair atau causal mediation',wording='Dekomposisi aljabar memisahkan perubahan di lokasi lama dan tambahan maksimum.'),
      dict(claim='Hard clipping diperlukan untuk semua observed failures',evidence='Phase2 photometry.csv dan dark transitions',result='Dark.60 hardclip0 dengan29 newFP',status='NOT SUPPORTED',assumptions='Definisi hard pre-boundary clipping',limitation='Tidak menolak kontribusi clipping pada severe bright',wording='Hard clipping bukan syarat perlu seluruh FP inflation pada stimulus yang diuji.'),
      dict(claim='Robustness terhadap pencahayaan fisik industri',evidence='Digital-only operators',result='Tidak ada physical acquisition experiment',status='OUTSIDE CURRENT SCOPE',assumptions='Tidak diekstrapolasi',limitation='Camera/light/session metadata tidak ada',wording='Studi menguji perturbasi fotometrik digital.'),
      dict(claim='Generalisasi ke komponen fisik baru terkonfirmasi',evidence='Source metadata; exposed test history',result='Serial/session/untouched component holdout unavailable',status='INCONCLUSIVE',assumptions='Unknown components',limitation='Graph bukan serial',wording='Generalisasi fisik belum ditetapkan.'),
      dict(claim='Mitigasi atau upper-tail aggregation unggul',evidence='Tidak ada superiority experiment',result='Tidak dijalankan',status='OUTSIDE CURRENT SCOPE',assumptions='Future authorization needed',limitation='Test-guided hypothesis',wording='Mitigasi masih hipotesis masa depan.'),
      dict(claim='Akurasi lokalisasi casting tervalidasi',evidence='Tidak ada defect masks dalam active protocol',result='Heatmap hanya descriptive',status='NOT SUPPORTED',assumptions='No spatial ground truth',limitation='Cannot calculate defect localization accuracy',wording='Peta menunjukkan respons model, bukan bukti lokasi cacat benar.'),
      dict(claim='Implementasi ekuivalen official PatchCore',evidence='Local model vs official comparison in reassessment',result='Feature construction/scoring differences documented',status='NOT SUPPORTED',assumptions='Defined Simplified PatchCore only',limitation='Official matched baseline not run',wording='Kesimpulan berlaku untuk pipeline Simplified PatchCore yang dijelaskan.')]
    dump(ART/'claims.json',claims)
    report('FINAL_RESEARCH_CLAIM_MATRIX.md','Matriks klaim final',mdtable(pd.DataFrame(claims).rename(columns={'claim':'Claim','evidence':'Evidence','result':'Reanalysis result','status':'Status','assumptions':'Assumptions','limitation':'Limitation','wording':'Defensible wording'})))
    synthesis=f'''Temuan utama bertahan: deltaFPR **{100*fpr.observed:.2f}pp**, CI95% image-level **[{100*fpr.ci_low:.2f},{100*fpr.ci_high:.2f}]pp**; deltaAUROC **{auc.observed:.6f}**, CI **[{auc.ci_low:.6f},{auc.ci_high:.6f}]**. Ini tidak membuktikan equivalence ranking. Perubahan terbesar dari interpretasi lama adalah besarnya FP inflation harus dinyatakan kondisional terhadap tau: calibration-supported observed range **{100*bound['delta_fpr_min']:.2f}–{100*bound['delta_fpr_max']:.2f}pp**.

Observed canonical delta FPR tetap positif pada seluruh skenario dengan range{100*dep.delta_fpr.min():.2f}–{100*dep.delta_fpr.max():.2f}pp; broad exclusion25 normal perlu kehati-hatian. Sebaliknya, deltaAUROC berubah dari negatif menjadi positif pada broad exclusion dan semua CI primary AUROC mencakup nol. Jadi arah perubahan ranking kecil tidak stabil terhadap asumsi populasi evaluasi, dan equivalence belum dibuktikan. Numerical precision yang diuji tidak mengubah keputusan utama. Interval uncertainty source-image dan candidate-group bersifat conditional heuristic, bukan estimasi tanpa asumsi tentang komponen fisik.

Phase1 full-dimensional L2/cosine/layer-relative drift dan nearest-neighbor changes tetap direct computational observations dalam extraction terdahulu, bukan identifikasi mekanisme fisik. PCA berbasis sama adalah visual supporting view. Phase2 A+B merupakan mathematical property yang terukur; korelasi drift adalah association; clipping/counterfactual tone controls merupakan hypothesis probes. Falsifikasi terbatas: clipping tidak diperlukan untuk seluruh FP inflation. Clipping masih dapat berkontribusi pada severe ranking collapse.

Technical package mendukung penulisan hasil studi deskriptif. Tidak ada evidence untuk production robustness, official method equivalence, intervention superiority atau independent confirmation. Kalibrasi exact dari original unrounded validation BLOCKED, tetapi rounded envelope konsisten dengan tau canonical sehingga tidak memblokir deskripsi terbatas. Tidak ada additional mandatory CNN experiment untuk tujuan ini; jika klaim diperluas, persetujuan protokol/data baru diperlukan.'''
    answers='''
## Jawaban keputusan penelitian

1. Finding utama tetap stabil dalam arah pada analisis yang ditentukan.
2. Besar FP inflation sensitif terhadap threshold calibration; rentang bukan satu angka universal.
3. Keputusan utama tidak berubah pada precision bounds yang diperiksa; satu tie contrast0.70 memberi AUROC discrepancy kecil.
4. Strong/broad graph dan exclusions mempertahankan arah; broad retention25 normal memperlebar ketidakpastian.
5. Calibration conditional uncertainty, image-paired differences, rounding envelope dan graph-proxy intervals dapat dihitung.
6. Ketergantungan komponen/sesi yang tak tercatat, defect visibility dan transfer fisik tetap tidak teridentifikasi.
7. Revisi klaim zero leakage, equivalence ranking, sensitivity improvement kuat, physical causality dan universal method behavior.
8. Paired digital response dan keterbatasan keputusan fixed-threshold merupakan temuan empiris bermakna dalam scope ini.
9. Kontribusi primer adalah karakterisasi terukur dengan audit sensitivitas, bukan algoritme baru.
10. Tidak ada analisis CNN mandatory tambahan untuk aim deskriptif; keterbatasan exact calibration harus disertakan.
11. Data/inference tambahan perlu hanya untuk klaim diperluas dan izin baru; judul/kontribusi S1 perlu persetujuan pembimbing.
12. Paket teknis siap mendukung draf tesis dengan batas dan verifikasi software/preservasi yang dilaporkan terpisah.
'''
    report('INTEGRATED_RESEARCH_FINDINGS.md','Sintesis temuan',basis+'\n\n'+synthesis+'\n\n'+answers)
    contribution='''Usulan kontribusi primer: **karakterisasi berpasangan yang dapat direproduksi atas respons representasi dan keandalan keputusan fixed-threshold dari satu pipeline Simplified PatchCore pada dataset casting di bawah perturbasi fotometrik digital, dilengkapi audit sensitivitas kalibrasi, presisi dan dependensi kandidat.**

Dua analisis pendukung: feature/patch score characterization dari Phase1/2, serta falsifikasi terbatas hard-clipping necessity. Jangan memisahkan setiap metrik sebagai novelty. Robustness, feature response dan threshold drift telah diteliti; kontribusi di sini empiris dan spesifik kasus. Novelty global belum ditetapkan. Matriks literatur pada reassessment terdahulu tetap rujukan, termasuk PatchCore, Farady2023, Wang2024 dan TRAC-AD2026; local MVTec tetap inactive. Persetujuan kontribusi S1 dan judul berasal dari pembimbing, bukan paket analisis.'''
    report('RESEARCH_CONTRIBUTION_PROPOSAL_ID.md','Usulan kontribusi tesis',contribution)
    report('THESIS_RESEARCH_ALIGNMENT_ID.md','Usulan penyelarasan penelitian','''Status: usulan untuk pembimbing, bukan perubahan judul resmi. Judul terdaftar yang disahkan belum dapat diverifikasi; bila dokumen resmi berbeda, pertahankan sampai perubahan disetujui.

| Unsur | Usulan dan kaitan bukti |
|---|---|
| Judul kerja | Analisis Ketahanan Deteksi Anomali Visual Berbasis Representasi Fitur terhadap Variasi Fotometrik Citra |
| Masalah | Ranking tinggi tidak otomatis menghasilkan keputusan stabil ketika citra berubah secara digital |
| RQ1 | Bagaimana brightness/gamma/contrast mengubah ranking dan keputusan pada tau asli? |
| RQ2 | Apakah temuan utama bertahan terhadap calibration/precision/candidate-dependence sensitivity? |
| RQ pendukung | Bagaimana feature/NN/patch responses berkaitan dengan perubahan keputusan, tanpa klaim kausal? |
| Tujuan | Mengukur perubahan dan batas kestabilannya pada satu pipeline casting |
| Independent variables | Operator/strength historis; hypothetical tau validasi; scenario dependence sebagai analisis asumsi |
| Dependent variables | FPR/FNR/sensitivity/specificity/BA/AUROC; paired transitions; stored feature drift |
| Controls | Source IDs,label,backbone,bank,tau asli,preprocessing selain operator; tidak retrain |
| Metode | Paired metrics, image-stratified bootstrap, whole candidate-cluster bootstrap, validation bootstrap, quantization envelope |
| Bukti | EXP001/AUDIT002/EXP003,Phase1/2; source hashes; CSV/JSON paket ini |
| Kesimpulan defensibel | Digital response kasus ini dan sensitivitasnya; bukan independent physical-domain validation |
''')
    report('THESIS_READY_RESULTS_TABLES.md','Tabel hasil untuk draf tesis',mdtable(metrics[metrics.condition_id.isin(chosen)],['condition_id','n_normal','n_defective','auroc','fp','tn','tp','fn','fpr','fnr','balanced_accuracy'])+'\n\nDelta primary dan CI (proporsi, bukan persen):\n\n'+mdtable(primaryu,['metric','observed','ci_low','ci_high'])+'\n\nDependence sensitivity (delta rate dalam proporsi):\n\n'+mdtable(dep,cols)+'\n\nTabel lengkap: observed_metrics.csv, threshold_sensitivity.csv, paired_uncertainty.csv, scenario_all_conditions.csv. Semua denominators dan precision mengikuti source. Tambahkan pernyataan retrospective exploratory di setiap penggunaan, jangan tulis sebagai validasi produksi.')
    gaps='''1. Original80 validation outputs full precision tidak tersimpan pada lokasi yang ditemukan: exact reconstruction BLOCKED; bootstrap conditional rounded sample tersedia.
2. Serial komponen, sesi kamera/cahaya dan capture batches tidak tersedia; physical dependence tidak dapat diidentifikasi dari pHash.
3. Tidak ada untouched confirmation: resplit exposed data tidak memperbaiki adaptivity.
4. Expert defect visibility dan spatial ground truth tidak tersedia dalam active protocol; information loss/loc accuracy belum dapat dibuktikan.
5. Metode bukan numeric official PatchCore reproduction; lintas-device/batch numerical behavior tidak diuji ulang.
6. Standar novelty formal kampus dan final approved title belum terverifikasi. Kecukupan kontribusi bounded S1 memerlukan keputusan pembimbing.

Tidak ada blocker statistik tersisa untuk mendeskripsikan pipeline/split ini dengan batas yang dinyatakan. New inference/data diperlukan hanya jika pertanyaan diperluas ke superiority, physical acquisition atau unseen components; itu di luar izin sekarang.'''
    report('REMAINING_RESEARCH_GAPS.md','Kesenjangan tersisa',gaps)
    report('SUPERVISOR_DISCUSSION_BRIEF_ID.md','Bahan diskusi pembimbing',synthesis+'\n\n'+contribution+'\n\nKeputusan yang diminta: terima/tolak fokus studi evaluatif S1, setujui final RQ/judul, tentukan apakah klaim diperluas sehingga memerlukan data baru. Tidak ada permintaan mengesahkan optimum threshold atau mitigation pada tahap ini.')
    report('FINAL_TECHNICAL_READINESS_VERDICT_ID.md','Kesiapan teknis penelitian','''**READY FOR THESIS DRAFTING**, untuk tujuan deskriptif terbatas dengan limitations di paket ini. Ini menilai kesiapan bukti teknis untuk draf, bukan penyelesaian seluruh validasi ilmiah atau persetujuan akademis.

1. Finding original vs brightness.60 bertahan secara observed dan conditional uncertainty.
2. Besarnya sensitif calibration, arahnya bertahan pada fixed validation-derived domain.
3. Stored numerical precision tidak mengubah keputusan utama.
4. Strong/broad candidate sensitivities mempertahankan arah, tanpa identifikasi physical independence.
5. Calibration bootstrap, paired test intervals, quantization bounds dan heuristic clusters dapat dihitung; latent physical dependence/causality belum identifiable.
6. Revisi klaim menjadi dataset/pipeline-specific exploratory; tidak equivalence atau production calibration.
7. Primary contribution adalah controlled paired characterization dengan sensitivity audit, bukan algoritme baru.
8. Tidak ada additional mandatory model experiment untuk aim ini; exact original validation reconstruction BLOCKED, sehingga keterbatasannya wajib ditulis.
9. Data/visibility/official comparator hanya dibutuhkan bila klaim diperluas dan diotorisasi.
10. Final title, contribution adequacy dan academic approval tetap keputusan pembimbing.

Software/data verification, figure quality, source preservation dan Lab integration dilaporkan terpisah pada REPRODUCIBILITY_REPORT.md. Jangan menganggap label readiness sebagai konfirmasi independen.''')
    report('EXECUTIVE_SUMMARY_ID.md','Ringkasan reanalisis final',synthesis+'\n\n**Putusan teknis: READY FOR THESIS DRAFTING**, untuk penelitian deskriptif terbatas. Scope tetap casting; tidak ada training/inference/mitigation/EXP004. Baca claim matrix sebelum memakai angka pada bab hasil; persetujuan akademis dan judul masih terpisah.')
    required=['EXECUTIVE_SUMMARY_ID.md','ANALYSIS_PROTOCOL.md','SOURCE_EVIDENCE_MANIFEST.json','THRESHOLD_CALIBRATION_AUDIT.md','THRESHOLD_SENSITIVITY_REPORT.md','NUMERICAL_PRECISION_AUDIT.md','PAIRED_FAILURE_ANALYSIS.md','STATISTICAL_UNCERTAINTY_REPORT.md','DATASET_DEPENDENCE_SENSITIVITY.md','INTEGRATED_RESEARCH_FINDINGS.md','FINAL_RESEARCH_CLAIM_MATRIX.md','RESEARCH_CONTRIBUTION_PROPOSAL_ID.md','THESIS_RESEARCH_ALIGNMENT_ID.md','THESIS_READY_RESULTS_TABLES.md','REMAINING_RESEARCH_GAPS.md','SUPERVISOR_DISCUSSION_BRIEF_ID.md','FINAL_TECHNICAL_READINESS_VERDICT_ID.md','REPRODUCIBILITY_REPORT.md','CHANGE_MANIFEST.md']
    report('README.md','Final casting reanalysis','''Scope: active casting, frozen Simplified PatchCore, previously exposed test. No model execution. Technical verdict: READY FOR THESIS DRAFTING within the bounded descriptive scope, subject to verified final software/preservation checks. Exact original validation reconstruction is BLOCKED; other authorized analyses use available stored artifacts.

'''+ '\n'.join(f'- [{n}]({n})' for n in required)+'''

## Reproduction

Use F:/SkripsiIndo/.venv/Scripts/python.exe -B. From this package: pytest test_statistics.py test_results.py -q -p no:cacheprovider; then python run_analysis.py; python render_package.py. These scripts write only this package. Source mismatch halts analysis. For a new audited run, copy the scripts/protocol to a new versioned package rather than overwrite a delivered package. Execution logs and source hashes preserve the delivered state. Lab publication is a separate verified read-only stage; no HTTP route executes analysis.

artifacts contains complete CSV/JSON, figures contains PNG/SVG pairs and figure_manifest.json documents captions/sources. Calibration CIs, conditional test CIs and precision bounds are different analyses and must not be merged into a production guarantee. Original threshold remains unchanged.
''')
    lab=dict(available=True,version=CONFIG['version'],threshold=tau,calibration=cal,conditions=list(metrics.condition_id),metrics=records(metrics),threshold_curves=records(sw),uncertainty=records(u),scenarios=records(dep),graphs=records(graph),validation_scores=records(val[['image_id','anomaly_score']]),claims=claims,figures=figs,readiness='READY FOR THESIS DRAFTING within bounded descriptive scope',limits=gaps,protocol_sha256=digest(HERE/'ANALYSIS_PROTOCOL.md'),source_manifest_sha256=digest(HERE/'SOURCE_EVIDENCE_MANIFEST.json'))
    dump(ART/'lab_summary.json',lab)
    print('Rendered',len(figs),'PNG/SVG figure pairs and research reports',flush=True)

if __name__=='__main__':main()
