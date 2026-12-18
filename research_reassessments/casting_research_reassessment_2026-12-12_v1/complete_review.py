from pathlib import Path
import json, hashlib, re
import numpy as np
import pandas as pd
from sklearn.metrics import roc_auc_score
R=Path(__file__).resolve().parents[2];O=Path(__file__).resolve().parent
C='casting_product_anomaly_detection';P1='Lab/research_continuation/phase1_2026-12-07_v1';P2='Lab/research_continuation/phase2_2026-12-07_v1'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def link(p):
    assert (R/p).exists(),p
    return f'[{p}](/F:/SkripsiIndo/{p})'
def doc(n,title,s):(O/n).write_text('# '+title+'\n\n12 Desember 2026, Asia/Taipei.\n\n'+s.strip()+'\n',encoding='utf-8')
def save(n,v):(O/n).write_text(json.dumps(v,indent=2,ensure_ascii=False),encoding='utf-8')
items=[]
spec=[
('EXP001','experiments/001_patchcore_baseline','Baseline normal-only','Apakah pipeline membedakan normal/defect pada split historis?','Input/labels test; satu konfigurasi','AUROC0.997338; TN79 FP10 FN6 TP775','EXPLORATORY; VERIFIED saved-score metrics','Tidak, untuk studi deskriptif; multi-run baru hanya bila menaksir variasi fitting'),
('REPRO_A_B','experiments/002_baseline_reproduction','Reproduksi checkpoint dan refit','Apakah skor/bank dapat direproduksi dengan konfigurasi sama?','Load/refit path','Audit lama melaporkan bank identik dan zero prediction flips','REPORTED BUT NOT REPRODUCED inference/refit; source artifacts inspected','Tidak untuk reassessment; jangan refit otomatis'),
('AUDIT002','outputs/audit002','Audit data/implementasi/calibration/visualisasi','Adakah kebocoran terdeteksi atau ketidaksesuaian laporan?','Hash/pHash candidates dan audit bookkeeping','772 candidates, bukan772 confirmed leaks; model simplified','VERIFIED bounded data recheck; visual classifications reported','Tidak perlu inference; pembuktian physical identity masih unavailable'),
('EXP002','experiments/003_photometric_bias_analysis','Asosiasi statistik citra dan skor','Bagaimana brightness/contrast berbeda menurut kelas dan berkaitan dengan skor?','Photometric descriptors; bukan random causal intervention','Asosiasi deskriptif; mask foreground tidak valid sebagai isolasi objek','EXPLORATORY; INVALID FOR A SPECIFIC CLAIM: foreground causality','Tidak perlu mengulang untuk kontribusi primer; buang klaim mask valid'),
('EXP003','experiments/004_illumination_shift_stress_test','Stress test digital berpasangan','Apakah ranking dan keputusan threshold merespons operator secara sama?','Brightness/gamma/contrast;15 unique conditions','13,050 rows; ranking vs threshold diverge','EXPLORATORY; VERIFIED saved metrics/identity sets','Tidak untuk deskripsi; perlu data baru hanya untuk independent confirmation'),
('REVIEW001','independent_review','Review dan recomputation','Klaim mana sesuai evidence?','Independent analytical checks','Keterbatasan metadata, calibration dan teori dicatat','Supporting review; independent findings not ground truth by title','Tidak; gunakan source/code untuk pemeriksaan baru'),
('PHASE1',P1,'Frozen-model full-feature analysis','Bagaimana L2/cosine/layer/NN drift berkaitan dengan perubahan skor?','15 historical stimuli; layer outputs','Stored grid maxima match rounded scores within4.9997e-7; zero flips','EXPLORATORY; VERIFIED stored-grid consistency; inference not rerun','Tidak untuk descriptive study'),
('PHASE2',P2,'Kontrol fotometrik dan patch analysis','Apakah hard clipping diperlukan? Bagaimana moving maximum terkait FP?','6 new fixed stimuli; selection A+B; graph sensitivity','29 dark new FP without hard clipping; selection required19/29 under old-location diagnostic','EXPLORATORY; VERIFIED bounded algebra; controls stored not inferred anew','Tidak wajib; kontrol lanjutan hanya untuk klaim kausal tertentu')]
for id,path,purpose,q,iv,find,status,repeat in spec:
    p=path if path.startswith('Lab/') else C+'/'+path
    artifacts=[str(x.relative_to(R)).replace('\\','/') for x in sorted((R/p).glob('*')) if x.is_file() and x.suffix in {'.md','.csv','.json','.yaml'}]
    items.append(dict(experiment_id=id,path=str(R/p),purpose=purpose,question=q,dataset='casting_512x512; 350 normal train,80 normal validation,89 normal+781 defective test',model='Simplified PatchCore WRN50-2 V1,1536D,max1NNL2',checkpoint=C+'/experiments/001_patchcore_baseline/checkpoints/patchcore_model.pt',memory_bank='5000x1536, aeeb755bbfa1df5c5ef187525588a9a41e85eee836735f35e4430a95c881cc31; reproduction B independently refits as historical report',independent_variables=iv,controlled_variables='Historical split/backbone/bank/tau fixed for EXP003/Phase1/Phase2; EXP001 and reproduction B fit normal bank; audit/review observational',dependent_variables='scores, decisions; feature/patch response where present',metrics='AUROC,AP,FPR,FNR,balanced accuracy,confusion; paired drift/relocation/uncertainty for relevant phases',findings=find,evidence_artifacts=artifacts,limitations='One inspected dataset/split; no verified physical IDs/holdout; no physical-light claim',scientific_status=status,repeat=repeat))
save('active_experiments.json',items)
doc('ACTIVE_EXPERIMENT_INVENTORY.md','Inventaris eksperimen casting','''ID folder tidak selalu sama dengan ID ilmiah: folder004 adalah EXP003. Tidak ada completed EXP004 mitigation yang ditemukan dalam inventaris aktif. Review bukan eksperimen model. Semua field dataset/model/bank/variables/metrics/evidence/status/repeat disediakan dalam active_experiments.json. VERIFIED terbatas pada pemeriksaan yang disebut; tidak ada klaim CONFIRMATORY untuk rangkaian test historis.

| ID | Tujuan / pertanyaan | Variabel dan hasil | Status dan pengulangan |
|---|---|---|---|
'''+ '\n'.join(f"| {x['experiment_id']} | {x['purpose']}: {x['question']} | {x['independent_variables']}; {x['findings']} | {x['scientific_status']}; {x['repeat']} |" for x in items)+'\n\n'+ '\n\n'.join(link(x['path'].replace(str(R)+'\\','').replace('\\','/')) for x in items))
doc('VERIFIED_FINDINGS.md','Temuan dan arti verifikasinya',f'''## Bukti yang diperiksa ulang sekarang

dataset_verification.json:1.300 source files/pixel hashes/pHashes cocok,0 exact duplicate hashes;844.350 pasangan menghasilkan772 candidate pairs yang cocok dengan saved candidate set. Split IDs tidak overlap. Ini bukan pengujian independensi fisik.

recomputed_metrics.csv berisi hitung ulang seluruh15 kondisi dari prediksi tersimpan. Semua kondisi memakai870 ID yang sama dan satu threshold tersimpan2.367706. Tau full precision dalam config2.3677060484886168; pembulatan CSV tidak memberi mismatch label pada pemeriksaan ini. Kalibrasi memakai80 normal, tidak menggunakan label test untuk tau asli. Memastikan bank yang sama secara historis bergantung pada protokol/provenance; hash bank sekarang cocok dengan digest yang dicatat Phase2, bukan observasi langsung setiap eksekusi lama.

| Kondisi | AUROC | FP/TN | TP/FN | Balanced accuracy |
|---|---:|---|---|---:|
| Reference |0.997338|10/79|775/6|0.939979|
| Brightness0.60 |0.996231|39/50|779/2|0.779618|
| Brightness1.40 |0.425355|89/0|781/0|0.500000|
| Contrast1.30 |0.867988|89/0|781/0|0.500000|

P95 dari validation adalah kebijakan keputusan, bukan jaminan5% FPR populasi.10/89 baseline tidak cukup untuk menyatakan domain shift fisik. AP/precision/accuracy merefleksikan proporsi defect89,77%, bukan prevalensi produksi. Semua-positif menghasilkan recall100% tetapi specificity0%.

## Phase1

Sumber {link(P1+'/analysis.py')}, {link(P1+'/FEATURE_DRIFT_RESULTS.csv')}, {link(P1+'/artifacts/FEATURE_DRIFT_SUMMARY.csv')}, {link(P1+'/artifacts/validation.json')}. Full-dimensional L2 dan cosine dihitung per patch1536D; layer-relative Frobenius dan perubahan NN merupakan pengukuran computational. PCA memakai basis normal-bank yang sama antar-kondisi, sehingga display dapat dibandingkan, tetapi tidak mempertahankan seluruh informasi scoring. Cosine reference mempunyai residual floating-point kecil, bukan perubahan biologis/semantik.

Review ini memuat kembali stored float32 raw_distances berukuran15×870×32×32, menghitung maksimum setiap grid, dan mencocokkannya dengan source CSV: error maksimum4.9996948226e-7 dan zero prediction mismatches. Itu memverifikasi13.050 stored score identities. Inferensi13.050 pasangan adalah pekerjaan Phase1 yang dilaporkan dan tidak diulang sekarang. Feature drift mentah penuh tidak diekstrak ulang. Panel80 kasus/paired uncertainty didokumentasikan Phase1; seleksi panel bukan sampel representatif populasi dan tidak seluruhnya diperiksa visual ulang.

## Phase2

Kontrol lengkap dan formula terdapat pada {link(P2+'/PHASE2_RESEARCH_PROTOCOL.yaml')} dan {link(P2+'/common.py')}. Enam kontrol: smooth boundary pada1.4I, headroom lift dengan mean matching, smooth gain dengan32 bisections mean matching, smooth contrast1.3, floor quantization brightness1.4, dan reference floor. Smooth boundary: x<.2→.2exp((x−.2)/.2); x>.8→1−.2exp(−(x−.8)/.2); selain itu x. Seluruhnya kemudian quantized keuint8, PIL bilinear256, ImageNet normalize.

Operator historis: brightness alphaI clipped pada alpha=.60,.75,.90,1.10,1.25,1.40; gamma I^g pada g=.70,.85,1.15,1.40; contrast mu+beta(I−mu) clipped pada beta=.70,.85,1.15,1.30; reference1 satu kali. Inputfloat32 RGB/255, clipping lalu round*255, resize. Tidak ada geometri yang berubah secara sengaja, tetapi clipping/quantization dapat menghapus texture/defect. Gamma mengubah tone dan bukan exposure fisik; parameter antar-family tidak matched severity. Ini controlled digital photometric perturbation atau simulated shift, bukan pengukuran lampu pabrik.

Dekomposisi menggunakan p0=argmax grid asli, A=d1(p0)−s0, B=max(d1)−d1(p0)>=0, sehingga delta score=A+B. Hitung ulang empat kondisi dari grid lama memberi residual0. Selection old-location diagnostic diperlukan untuk19/29 dark new FP,29/34 brightness1.10,18/79 brightness1.40,54/79 contrast1.30. Ini kontribusi aljabar maksimum, bukan causal mediation. p0 membutuhkan reference gambar yang sama dan bukan detector target-only yang deployable.

Photometry tabel melaporkan hard clip0 pada brightness.60 yang memberi29 new FP; hasil tersebut memfalsifikasi 'hard clipping diperlukan untuk semua FP inflation pada grid ini'. Ia tidak memfalsifikasi kontribusi clipping pada severe brightness. Alternatif: representasi sensitif gain, pergeseran distribusi distance, moving maximum, margin threshold kecil. Kontrol smooth/mean-matched juga mengubah contrast dan tone; tidak mengidentifikasi clipping fisik terisolasi.

Sumber: {link(C+'/experiments/004_illumination_shift_stress_test/config.yaml')}, {link(P2+'/artifacts/photometry.csv')}, {link(P2+'/PATCH_SCORE_DECOMPOSITION.csv')}. Batas verifikasi kontrol tambahan tersedia dalam additional_verification.json.''')
claims=[
('Baseline ranking tinggi','recomputed_metrics.csv; EXP001 predictions','VERIFIED saved scores','Satu split, bukan population estimate','Ranking tinggi pada sampel historis','Cantumkan FPR dan denominator'),
('AUROC stabil tidak menjamin fixed-threshold stability','Brightness.60 AUC.996231 FPR39/89','VERIFIED','Tidak equivalence test dan fenomena umum sudah dikenal','Ranking/decision empirically diverge','Jangan mengklaim hukum baru'),
('1.300 files dan772 pairs','dataset_verification.json','VERIFIED file/pixel/phash recomputation','Tidak physical identities','No detected exact duplicates; candidates exist','Ledger jika ingin claim component independence'),
('Tidak ada leakage sama sekali','Split hashes dan candidates','NOT ESTABLISHED','Repeated components belum diketahui','No exact duplicate leakage detected','Hapus guaranteed zero leakage'),
('Hard clipping perlu bagi semua FP inflation','Dark.60 newFP29 dan hard clip0','CONTRADICTED for observed digital stimuli','Tidak menyimpulkan semua jenis clipping tidak relevan','Clipping not necessary here','Tidak perlu kontrol baru untuk falsifikasi terbatas'),
('A+B menjelaskan mekanisme fisik','stored_grid_verification.json','INVALID FOR A SPECIFIC CLAIM','Algebraic coupling; stimuli covary','Extreme selection computational contribution','Gunakan computational diagnostic wording'),
('Feature/layer drift terkait skor','Phase1 FEATURE_DRIFT_RESULTS; DRIFT_SCORE_ASSOCIATIONS','EXPLORATORY association','Tidak intervention feature causal, PCA lossy','Respons internal terukur','Tidak perlu inferensi baru untuk bounded description'),
('Robust top-k memperbaiki pipeline','Phase2 NEXT_PHASE_RECOMMENDATION','INCONCLUSIVE / not tested','Tidak validation/holdout efficacy','Hipotesis intervensi','Protokol baru jika kelak disetujui'),
('Physical illumination robustness','Digital-only EXP003/Phase2','NOT ESTABLISHED','No acquisition intervention','Digital stress response','Butuh akuisisi fisik hanya jika klaim diperluas'),
('Foreground terisolasi / localization valid','EXP002 statistics; independent technical/method review','INVALID FOR A SPECIFIC CLAIM','Mask memasukkan latar; tidak ground truth cacat','High-intensity subset diagnostic','Jangan jadikan foreground/localization contribution'),
('Official PatchCore behavior terwakili','Local model source vs official code','NOT ESTABLISHED','Operator deskriptor dan skala berbeda','Simplified PatchCore case study','Reference comparator conditional on broader RQ'),
('Ada untouched confirmation dalam dataset primer','Exposure history dan split','NOT ESTABLISHED','Seluruh primer audited; test inspected','Existing continuation exploratory','Resplit bukan konfirmasi baru'),
('MVTec ANOVA melemahkan active casting','Root corrected scope','INVALID FOR A SPECIFIC CLAIM','Tidak ada dependency eksperimen yang relevan','Historical local track excluded','Jangan pakai temuan itu untuk casting verdict')]
doc('RESEARCH_EVIDENCE_MATRIX.md','Matriks klaim dan bukti','Status mengetahui/menduga/belum terbukti/dibantah mengikuti baris di bawah. Klaim terverifikasi menyebut lingkup, bukan seluruh eksperimen.\n\n| Klaim | Bukti | Status verifikasi | Batas | Interpretasi defensibel | Sisa kerja |\n|---|---|---|---|---|---|\n'+'\n'.join('| '+' | '.join(x)+' |' for x in claims)+'\n\nSource paths lengkap terdapat di ACTIVE_EXPERIMENT_INVENTORY.md, VERIFIED_FINDINGS.md dan source_inventory.json; tidak ada inference baru. Angka per claim berasal dari source tables atau output verifikasi yang disebut.')
lit=[
('Towards Total Recall in Industrial Anomaly Detection','2022 CVPR','https://arxiv.org/html/2106.08265v2','Cold-start nominal patch memory','MVTec AD, MTD, mSTC','PatchCore coreset','Bukan sweep casting ini','Local multiscale features','Utama AUROC/PRO','Patch descriptors dan ablation','Memory nominal patch mendukung deteksi/lokalisasi','Fondasi, bukan proof local equivalence','Case-specific reliability belum dijawab paper ini','Full HTML dan official source dibuka'),
('Robustness benchmark for unsupervised anomaly detection models','2024 JUSTC54(1)0103','https://doi.org/10.52396/JUSTC-2022-0165','Common corruption robustness','MVTec-C','Beberapa paradigma, PatchCore/FAM','8 corruption types,5 severity menurut ringkasan primer','Feature drift/alignment','Detail source-threshold tidak diverifikasi penuh','Modul PatchCore dianalisis','Robustness dan feature correction telah diteliti','Menolak gap umum belum ada photometric/feature study','Protokol casting spesifik tetap mungkin empiris','Publisher HTML captcha; PDF/search primer tersedia, full protocol tidak diklaim dibaca'),
('Hierarchical Image Transformation and Multi-Level Features for Anomaly Defect Detection','2023 Sensors23(2)988','https://doi.org/10.3390/s23020988','Robust anomaly detection pada nonideal images','Casting dan data industri dalam paper','Hierarchical transforms, multilevel Gaussian features','Brightness,contrast,shadow,noise','Multilevel features','P95 source-normal identik tidak ditemukan','Tidak dinyatakan identik local max-grid analysis','Evaluasi casting nonideal sudah ada','Overlap dataset+photometric; tidak first casting robustness','Kasus source threshold/max selection masih perlu comparison rinci','Primary HTML dibuka, paragraf transform diperiksa'),
('RAD: A Comprehensive Dataset for Benchmarking the Robustness of Image Anomaly Detection','2024 arXiv','https://arxiv.org/abs/2406.07176','Robustness benchmark','RAD','Berbagai metode','Viewpoint,illumination,blur','Detail tidak dinilai dari abstrak','Tidak diverifikasi','Tidak diverifikasi','Robustness bergantung perubahan yang diuji','Konteks eksternal; tidak menuntut dataset replacement','Tidak mendukung novelty umum','Abstrak saja, bukan full-paper review'),
('The MVTec AD 2 Dataset: Advanced Scenarios for Unsupervised Anomaly Detection','2025 preprint','https://arxiv.org/abs/2503.21622','Advanced visual inspection benchmark','MVTec AD2','Benchmark anomaly methods','Lighting recorded at acquisition','Bukan basis local casting inference','Detail tidak diekstrak ulang','Benchmark localization','Menyediakan perubahan cahaya nyata','EXTERNAL_REFERENCE; local artifacts tetap HISTORICAL','Membedakan digital/physical scope','Abstrak primer, local experiment tidak dibuka ulang'),
('TRAC-AD: Transformation-Response-Aware Correction for Anomaly Detection','2026 Electronics15(23)5488','https://doi.org/10.3390/electronics15235488','Paired photometric response correction','AeBAD-S,RobustAD-derived,MVTec AD2','Frozen DINOv2 response subspace','Photometric/acquisition conditions','Paired response/deep residual','Source-calibrated decisions','Patch/reference residuals','Correction trade-offs vary by criterion','Overlap feature response/threshold storyline; no direct casting equivalence','Local algebra diagnostics not automatic novel method','Primary HTML sections inspected; no results replicated')]
save('literature_matrix.json',[dict(zip(['title','year','url','question','dataset','method','conditions','feature_analysis','threshold_evaluation','patch_analysis','main_findings','relationship','gap_limits','access'],x)) for x in lit])
doc('LITERATURE_GAP_MATRIX.md','Literatur dan batas novelty','''Penelusuran terarah12 Desember2026, bukan systematic review. Tidak adanya paper identik tidak membuktikan gap. Matriks machine-readable literature_matrix.json memuat semua field termasuk tingkat akses. Publikasi tidak direplikasi. Tidak ada bukti aturan novelty formal universitas yang dapat diverifikasi dari sumber aktif.

| Paper/tahun/sumber | RQ/data/metode/kondisi | Analisis fitur/threshold/patch | Temuan dan relevansi/gap | Akses |
|---|---|---|---|---|
'''+ '\n'.join(f'| [{x[0]}]({x[2]}) ({x[1]}) | {x[3]}; {x[4]}; {x[5]}; {x[6]} | {x[7]}; {x[8]}; {x[9]} | {x[10]}. {x[11]}. {x[12]} | {x[13]} |' for x in lit)+f'''

Tambahan sama-dataset: artikel JKIIE2025 DOI10.7232/JKIIE.2025.51.4.329 dan repo [ORAIL](https://github.com/orail-inha/Casting-impeller-dataset) dibuka sebagai primary source; repo mengaitkan anotasi dengan Kaggle sehingga bukan holdout baru. Audit literatur lama {link(C+'/independent_review/reports/RESEARCH_GAP_REVIEW_ID.md')} mencatat perbedaan EfficientAD/split/F1-max; detail lengkap itu dicatat sebagai review terdahulu, bukan seluruhnya diverifikasi ulang sekarang. Jangan bandingkan angka antar-paper tanpa split/protokol sama.

Established: corruptions memengaruhi representasi/skor, AUROC dan keputusan threshold dapat berbeda, patch-memory bukan metode baru. Potential empirical contribution: karakterisasi casting yang traceable berikut falsifikasi terbatas dan sensitivity. Potential methodological contribution: belum ada intervensi baru yang diuji. Unsupported: first photometric study, first class-specific drift, universal two-mechanism law. Kontribusi S1 dapat berupa evaluasi empiris yang ketat; standar penerimaan ditentukan pembimbing, tidak diasumsikan setara top-tier conference.''')
# Fresh additional verification, no imports of experiment runners.
a=np.load(R/P1/'artifacts/measured_arrays.npz',allow_pickle=False); ids=list(a['image_ids']);conds=list(a['conditions']);scores=[];receipts=True
for p in sorted((R/P2/'artifacts/controls').glob('batch_*.npz')):
    rec=json.loads(p.with_suffix('.receipt.json').read_text());receipts &= sha(p)==rec['npz_sha256'] and sha(p.with_suffix('.csv'))==rec['csv_sha256']
    z=np.load(p,allow_pickle=False); scores.append(z['raw_distances'].max((2,3)))
controls=np.concatenate(scores,axis=1);names=list(np.load(next((R/P2/'artifacts/controls').glob('*.npz')),allow_pickle=False)['conditions'])
y=pd.read_csv(R/C/'data/splits/test.csv');orig=pd.read_csv(R/C/'experiments/004_illumination_shift_stress_test/per_image_predictions.csv');labels=orig[orig.condition_id=='reference_1.00'].set_index('image_id').loc[ids].numeric_label.to_numpy();cm=[]
for i,n in enumerate(names):
    s=controls[i];pred=s>=2.3677060484886168;cm.append(dict(condition_id=str(n),auroc=float(roc_auc_score(labels,s)),fp=int(pred[labels==0].sum()),tp=int(pred[labels==1].sum())))
photo=pd.read_csv(R/P2/'artifacts/photometry.csv');dark=photo[photo.condition_id=='brightness_0.60']
save('additional_verification.json',dict(control_batches=len(scores),control_receipt_hashes_match=bool(receipts),control_grid_metrics=cm,dark_photometry_rows=len(dark),dark_max_hard_clip=float(dark[['hard_clip_low','hard_clip_high']].to_numpy().max()),physical_illumination_test=False,expert_visibility_test=False,inference_rerun=False))
files=['EXECUTIVE_SUMMARY_ID.md','WORKSPACE_SCOPE_AUDIT.md','ACTIVE_EXPERIMENT_INVENTORY.md','DATASET_VALIDITY_REASSESSMENT.md','PATCHCORE_IMPLEMENTATION_REVIEW.md','VERIFIED_FINDINGS.md','RESEARCH_EVIDENCE_MATRIX.md','LITERATURE_GAP_MATRIX.md','SCIENTIFIC_LIMITATIONS.md','TEST_EXPOSURE_AUDIT.md','RESEARCH_CONTRIBUTION_ASSESSMENT.md','CONTINUATION_OPTIONS.md','FINAL_RESEARCH_VERDICT_ID.md','NEXT_STEPS_ROADMAP_ID.md','CHANGE_MANIFEST.md']
doc('README.md','Casting reassessment package','''Verdict: **REFINE SUBSTANTIALLY**. Casting tetap primer sesuai scope peneliti; keputusan reviewer menilai scientific defensibility secara terpisah. Mulai dari ringkasan, verdict, findings dan roadmap, lalu telusuri audit rinci.

'''+ '\n'.join(f'{i+1}. [{n}]({n})' for i,n in enumerate(files))+'''

Verifikasi: dataset_verification.json, recomputed_metrics.csv, checkpoint_verification.json, phase1_saved_score_comparison.json, stored_grid_verification.json, phase2_table_verification.json, additional_verification.json. Inventaris: active_experiments.json, literature_matrix.json, source_inventory.json. Preservation: preservation_before.json dan preservation_comparison.json. Script verifikasi membaca source dan menulis paket ini; tidak menjalankan model. Script dokumentasi adalah catatan eksekusi dan tidak boleh dijalankan ulang di atas paket final karena dapat menimpa backup dokumentasi.

Tidak ada training, inference, fit bank, mitigation, threshold selection, akuisisi data, publikasi atau commit pada tugas ini. Reproduksi inferensi Phase1/2 hanya dilaporkan oleh paket terdahulu; review baru mengaudit stored artifacts. Tidak semua gambar/panel dan full-dimensional features diekstrak ulang.''')
src=[]
for p in [R/C/'src/models/patchcore.py',R/C/'src/dataset/dataset.py',R/C/'scripts/run_exp003_illumination_shift.py',R/P1/'analysis.py',R/P2/'common.py',R/P2/'derive.py',R/P2/'PHASE2_RESEARCH_PROTOCOL.yaml']:
    src.append(dict(path=str(p),sha256=sha(p),inspection='Source read directly; not executed as runner'))
save('source_inventory.json',src)
# Required Lab continuity documentation only; no UI/API behavior changes.
continuity=['Lab/docs/AGENT_HANDOVER.md','Lab/docs/IMPLEMENTATION_STATUS.md','Lab/docs/ACCEPTANCE_CHECKLIST.md','Lab/docs/CHANGELOG.md']
for rel in continuity:
    p=R/rel;backup=O/'original_documentation'/rel;backup.parent.mkdir(parents=True,exist_ok=True);backup.write_bytes(p.read_bytes())
    p.write_text(p.read_text(encoding='utf-8-sig')+'\n\n## Casting scope correction, 12 December 2026\n\n+Root RESEARCH_SCOPE.md, RESEARCH_STATUS.md and RESEARCH_SCOPE_REGISTRY.json now establish active casting and historical local MVTec/acoustic boundaries. Independent reassessment: ../../research_reassessments/casting_research_reassessment_2026-12-12_v1/README.md. Verdict REFINE SUBSTANTIALLY for a bounded exploratory casting study. Existing Overview/Journey labels were inspected in source and already distinguish active/history. No frontend/backend route, database or scientific behavior was changed; no new browser/software suite was run for these documentation-only edits. Numerical and bounded preservation checks are recorded in the package. No new experiment is authorized.\n'.replace('\n+','\n'),encoding='utf-8')
changes=json.loads((O/'documentation_changes.json').read_text())+continuity
save('documentation_changes.json',changes)
before=json.loads((O/'preservation_before.json').read_text());changed=[];missing=[]
for p,h in before.items():
    q=R/p
    if not q.exists():missing.append(p)
    elif sha(q)!=h:changed.append(p)
authorized=['experiments/visual_patchcore_illumination/README.md']
unexpected=[p for p in changed if p.replace('\\','/') not in authorized]
save('preservation_comparison.json',dict(tracked_files=len(before),changed=changed,missing=missing,unexpected_changes=unexpected,authorized_documentation_changes=authorized,policy='Full SHA256 of selected scientific text/tables/source/checkpoints/NPZ; excludes environments, original raw media and general Lab runtime. Primary1300 raw files independently checked against manifest.',no_claim_of_full_disk_hash=True))
doc('CHANGE_MANIFEST.md','Perubahan dan pemeriksaan penerimaan','''Paket ini baru; tidak menimpa review lama. Semua dokumen root/notice/continuity yang diganti disalin ke original_documentation/ sebelum edit. Daftar perubahan lengkap: documentation_changes.json. RESEARCH_SCOPE_REGISTRY.json mencakup current path classifications, tanpa relocation.

Historical numerical/config/source evidence tidak diedit. Perubahan historis yang diizinkan hanyalah penambahan notice README pada experiments/visual_patchcore_illumination; isi awal dicadangkan. preservation_comparison.json memeriksa748 file terpilih dengan SHA256 (bukan full disk). Dataset1.300 file diperiksa langsung terhadap manifest. Lingkup hash tidak mencakup seluruh image/panel/runtime/environment; jangan menyebut full repository byte-for-byte audit.

Acceptance: root AGENTS/README/SCOPE/STATUS menyatakan casting primer; historical MVTec dan acoustic dikeluarkan dari active claims; Lab labels diperiksa source dan notice ditambahkan; scientific matrices membedakan observed/reported/recomputed/inference status; tidak ada numerical metric dari historical MVTec dipakai. Scope bukan keputusan bahwa scientific claims pasti benar.

Perintah: root .venv/Scripts/python.exe -B menjalankan verify_evidence.py, build_documents.py dan complete_review.py di paket ini. Mereka melakukan metadata/hash/pixel/pHash/stored-array/metric computation dan penulisan dokumen. Tidak ada model forward/training/refit. Tidak ada software suite/browser test baru untuk dokumentasi; existing UI tidak diubah. Tidak ada commit/staging/network upload.

Keterbatasan: metode bukan reproduksi official PatchCore, per-image independence belum physical, full feature extraction/inference tidak diulang, live Kaggle page tidak terbaca, beberapa literatur hanya abstrak/partial, standar S1 kampus belum terverifikasi. Raw approval instruksi terdahulu tidak diperlakukan sebagai izin eksperimen baru.''')
missingfiles=[n for n in files+['README.md'] if not (O/n).exists()]
broken=[]
for p in list(O.glob('*.md'))+[R/'README.md',R/'RESEARCH_SCOPE.md',R/'RESEARCH_STATUS.md']:
    for target in re.findall(r'\]\(([^)]+)\)',p.read_text(encoding='utf-8')):
        if target.startswith('http'):continue
        q=Path(target.removeprefix('/')) if target.startswith('/F:') else p.parent/target
        if not q.exists():broken.append(dict(file=str(p),link=target))
save('acceptance_checks.json',dict(required_reports=16,missing_reports=missingfiles,broken_document_links=broken,unexpected_preservation_changes=unexpected,missing_preserved_files=missing,expensive_experiments_launched=False,ui_source_changed=False,verdict='REFINE SUBSTANTIALLY'))
print(json.dumps(dict(missing_reports=missingfiles,broken_links=broken,preservation_changes=changed,unexpected=unexpected,control_batches=len(scores)),indent=2),flush=True)
