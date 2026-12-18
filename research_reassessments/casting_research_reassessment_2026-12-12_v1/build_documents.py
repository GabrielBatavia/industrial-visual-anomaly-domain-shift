"""Generate additive scope governance and a source-linked research review."""
from pathlib import Path
import json, shutil, hashlib
R=Path(__file__).resolve().parents[2]; O=Path(__file__).resolve().parent
C='casting_product_anomaly_detection';P1='Lab/research_continuation/phase1_2026-12-07_v1';P2='Lab/research_continuation/phase2_2026-12-07_v1'
def link(p):
    assert (R/p).exists(),p
    return f'[{p}](/F:/SkripsiIndo/{p})'
def doc(name,title,body):
    (O/name).write_text('# '+title+'\n\n12 Desember 2026, Asia/Taipei. Reviewer: Codex.\n\n'+body.strip()+'\n',encoding='utf-8')
changes=[]
def edit(p,text):
    q=R/p
    if q.exists():
        b=O/'original_documentation'/p;b.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(q,b)
    q.parent.mkdir(parents=True,exist_ok=True);q.write_text(text,encoding='utf-8');changes.append(p)
entries=[]
def reg(path,track,status,purpose,default=False,deps=None,conditions='Relevant to the active review or explicitly requested'):
    assert (R/path).exists(),path
    entries.append(dict(path=str(R/path),relative_path=path,research_track=track,status=status,purpose=purpose,relevance_to_thesis=purpose,inspect_by_default=default,consult_when=conditions,dependencies=deps or []))
reg(C,'casting','ACTIVE','Primary normal-only casting dataset, implementation and immutable experiments',True)
for p in ['data/manifests','data/splits','src','configs','experiments/001_patchcore_baseline','experiments/002_baseline_reproduction','experiments/003_photometric_bias_analysis','experiments/004_illumination_shift_stress_test','outputs/audit002','independent_review','docs']:
    reg(C+'/'+p,'casting','ACTIVE','Casting evidence; historical wording may require qualification',True)
reg(P1,'casting','ACTIVE','Frozen-model feature characterization',True,[C])
reg(P2,'casting','ACTIVE','Diagnostic controls and dependence analysis',True,[C,P1])
reg('Lab','shared','SUPPORTING','Monitoring, protected evidence viewers and research history',False,[C,P1,P2])
reg('docs','shared','SUPPORTING','Container: classify children rather than infer activity from folder name')
reg('experiments','shared','SUPPORTING','Container: no assumption that all experiments are active')
reg('experiments/visual_patchcore_illumination','MVTec AD 2','HISTORICAL','Inactive pilot, retained numerical evidence',False,conditions='Explicit reactivation or documented dependency only')
for p in sorted((R/'docs').rglob('*')):
    if p.is_file():reg(p.relative_to(R).as_posix(),'MVTec AD 2','HISTORICAL','Historical pilot documentation/results; not casting evidence')
reg(C+'/references','literature','EXTERNAL_REFERENCE','Scientific literature; consult irrespective of local historical track status',True)
reg(C+'/data/raw/casting_data','casting-source-alternative','HISTORICAL','Excluded augmented source collection, not an independent holdout')
reg(C+'/data/raw/casting_512x512','casting','ACTIVE','Selected primary 1,300-image source collection',True)
registry=dict(date='2026-12-12',authority='Explicit researcher scope correction in this chat',default_scope='casting',entries=entries,unresolved=['Official approved thesis title','Formal university novelty requirements','Physical component/session identity','Independent untouched casting confirmation data'],external_references=[dict(title='The MVTec AD 2 Dataset',status='EXTERNAL_REFERENCE',url='https://arxiv.org/abs/2503.21622',local_experiments_status='HISTORICAL')])
(R/'RESEARCH_SCOPE_REGISTRY.json').write_text(json.dumps(registry,indent=2,ensure_ascii=False),encoding='utf-8');changes.append('RESEARCH_SCOPE_REGISTRY.json')
scope='''# Canonical research scope

Effective 12 December 2026. Authority: explicit researcher correction in the current chat.

## Active identity and problem

Industrial visual anomaly detection under controlled visual domain shift, with emphasis on representation, anomaly scores and detection reliability. Primary dataset: Real-Life Industrial Dataset of Casting Product, https://www.kaggle.com/datasets/ravirajsinh45/real-life-industrial-dataset-of-casting-product . Target construction/calibration is normal-only; the pretrained backbone has prior ImageNet supervision.

Approved governance: casting remains primary; local MVTec AD 2 and acoustic MIMII-DUE are inactive. The approved final thesis title and final formal research questions are not established by this review. A working question is: how do specified digital photometric changes affect this frozen Simplified PatchCore pipeline's representations, ranking and fixed-threshold decisions? This wording is a reviewer recommendation, not supervisor approval.

## Active evidence and boundaries

Use casting_product_anomaly_detection (EXP001, reproduction A/B, AUDIT002, EXP002, EXP003, independent_review), and Lab/research_continuation/phase1_2026-12-07_v1 and phase2_2026-12-07_v1. EXP004 mitigation remains proposed and unexecuted under this review. Folder 004_illumination_shift_stress_test is EXP003, not EXP004.

Local experiments/visual_patchcore_illumination and the current files individually registered under docs are historical MVTec pilot artifacts. Their aspect-ratio, resolution, AU-PRO and ANOVA findings are excluded from active casting claims. The containers docs, experiments and Lab are shared and must not be classified wholesale as historical. MIMII-DUE is outside this visual thesis; external historical dependencies displayed by Lab do not reactivate it.

See RESEARCH_SCOPE_REGISTRY.json for verified absolute paths, classifications, purposes, dependencies and default consultation rules. Unknown artifacts receive UNRESOLVED until their contents/provenance establish a track. Do not silently promote an unresolved artifact into current evidence.

## Reopening and decision history

Historical consultation requires an explicit researcher request or a documented scientific dependency; reactivation requires a researcher decision with a dated scope update. Literature concerning MVTec AD 2 remains a legitimate EXTERNAL_REFERENCE. Do not infer dataset replacement from the presence of historical files.

Earlier reassessment incorrectly broadened the scope and used MVTec weaknesses to recommend a casting pivot. This scope correction supersedes that governance inference, while preserving old reports and numerical evidence. The new reviewer verdict is documented separately and does not itself approve experiments or a title.

Unresolved: final title/RQs, acceptable novelty standard for the university, physical component IDs/acquisition sessions, confirmatory data availability, and future mitigation authorization. No numerical results from unrelated pipelines may be combined.
'''
edit('RESEARCH_SCOPE.md',scope)
edit('AGENTS.md','''# Research agent instructions

Read RESEARCH_SCOPE.md, RESEARCH_STATUS.md and RESEARCH_SCOPE_REGISTRY.json before research analysis, planning or writing. Then read casting_product_anomaly_detection/docs/RESEARCH_DECISION_LOG_02.md, the current reassessment index, and the relevant experiment protocol. For Lab work also read Lab/AGENTS.md and its required continuity files.

When performing research analysis, methodology reviews, experiment planning, thesis writing, or scientific reassessment, use the active casting research scope by default. Historical MVTec AD 2 artifacts must not be treated as active research evidence unless the researcher explicitly requests their inclusion or a documented scientific dependency makes consultation necessary.

An independent reviewer may identify a fundamental scientific limitation requiring an alternative dataset or research direction. Such a recommendation must be justified using evidence from the active research and relevant literature, rather than inferred from the presence of historical experiments.

The active primary dataset is the Kaggle Casting Product dataset, selected collection casting_512x512. The method is Simplified/Modified PatchCore, not a numerical reproduction of official PatchCore. Active roots are casting_product_anomaly_detection and Lab/research_continuation/phase1_2026-12-07_v1 and phase2_2026-12-07_v1. Local experiments/visual_patchcore_illumination and registered MVTec pilot docs/results are HISTORICAL. MIMII-DUE/acoustics are inactive and outside default review. Lab is shared supporting infrastructure and may display history. External MVTec scientific literature is allowed.

Do not merge metrics across pipelines, reinterpret proposals as approvals, invent an approved title, delete/move evidence, rewrite historical reports/configurations, or modify Git history. Classify unknown sources UNRESOLVED and document why. Preserve user edits and source-specific precision, labels, units and hashes. VERIFIED always states what was actually checked. Saved-score recomputation is not inference reproduction; frozen-model test reuse is exploratory and does not by itself mean label training.

Read-only verification and new additive review documents are permitted when requested. New training, inference, bank reconstruction, threshold selection, mitigation, dataset acquisition or experimental changes require explicit authorization and a separate versioned protocol. This reassessment authorizes none of those. Scope/status/navigation edits explicitly requested by the researcher may change documentation while preserving original content backups; this is not authority to edit protected numerical evidence. Keep reports and source data local unless sharing is separately authorized.
''')
pkg=O.relative_to(R).as_posix()
edit('README.md',f'''# Active casting research

The current undergraduate thesis studies representation, anomaly scoring and detection reliability under controlled visual domain shift using the **Real-Life Industrial Dataset of Casting Product**. MVTec AD 2 is an inactive historical track. No officially approved final title is asserted here.

The primary collection is casting_512x512 (1,300 images). The target normal-only Simplified PatchCore pipeline uses a frozen ImageNet-pretrained WideResNet50-2, a 5,000-vector memory bank, maximum 1-NN Euclidean scoring, and source-normal P95 calibration. Existing findings concern controlled digital photometric perturbations; physical illumination robustness and a new algorithm's superiority are not established.

Start with [scope](RESEARCH_SCOPE.md), [status](RESEARCH_STATUS.md), [machine-readable registry](RESEARCH_SCOPE_REGISTRY.json), and [latest independent reassessment]({pkg}/README.md).

| Path | Role |
|---|---|
| casting_product_anomaly_detection | Active dataset, code, EXP001–EXP003, AUDIT002, independent review |
| Lab/research_continuation/phase1_2026-12-07_v1 | Active saved-feature and reproduction evidence |
| Lab/research_continuation/phase2_2026-12-07_v1 | Active controls, patch analysis, dependence sensitivity |
| Lab | Shared monitoring and evidence inspection application |
| experiments/visual_patchcore_illumination | Historical local MVTec pilot |
| docs | Shared container; existing pilot children classified individually in registry |

The latest review verdict is **REFINE SUBSTANTIALLY**. Technical delivery is substantial; independent physical-component confirmation and final thesis claim approval remain unresolved. No EXP004 or new inference is authorized by this review. Source reports are retained as history; use the current review to resolve obsolete scope and overclaims. The replaced root README is preserved in the review's original_documentation/README.md.
''')
edit('RESEARCH_STATUS.md',f'''# Active casting research status

Updated 12 December 2026. Dataset: casting_512x512 from the Kaggle Casting Product source. Researcher-selected scope is active; final approved thesis title is unverified.

Completed technical work: dataset/split preparation, normal-only baseline, reproduction A/B, AUDIT002, observational EXP002, digital stress EXP003, Phase 1 frozen feature extraction and Phase 2 diagnostic controls. Their completion is documented, not a claim that all inference was reproduced during this review.

Current verification: this review recomputes saved-score metrics and performs bounded dataset, checkpoint and stored-array checks. See [{pkg}]({pkg}/README.md) and its verification JSON/CSV. Scientific status remains exploratory, conditional on one dataset/split/pipeline. No physical identities, untouched component holdout, physical-lighting causality or validated mitigation is established. Historical MVTec and acoustic results are excluded from current evidence.

Independent verdict: **REFINE SUBSTANTIALLY**. Preserve casting and existing method for a descriptive undergraduate thesis; narrow claims, reconcile calibration/dependence/novelty limitations, and approve a final question with the supervisor. A second dataset, new algorithm and official implementation are not mandatory for that bounded aim. They become relevant only for broader claims. Do not begin the next experimental phase.
''')
notice='''\n\n## Scope notice, 12 December 2026

**ARCHIVED RESEARCH TRACK — NOT PART OF THE ACTIVE CASTING THESIS**

This local MVTec AD 2 pilot is preserved for reproducibility and research history. Its metrics, objectives, localization and ANOVA analyses are not current casting results. Consult it only on explicit request or for a documented dependency. Reactivation requires a researcher decision. No numerical evidence or experiment configuration was changed. See ../../RESEARCH_SCOPE.md.
'''
q='experiments/visual_patchcore_illumination/README.md';edit(q,(R/q).read_text(encoding='utf-8-sig')+notice)
edit('docs/HISTORICAL_RESEARCH_NOTICE.md','''# Historical MVTec pilot documents

The MVTec reports, results and dataset audit files individually listed in ../RESEARCH_SCOPE_REGISTRY.json are HISTORICAL. Their original claims are retained without endorsement. This shared docs container may receive other tracks in future; classify new files individually. Current casting evidence starts in ../casting_product_anomaly_detection and ../Lab/research_continuation. No historical file was relocated or deleted.
''')
for q in ['Lab/README.md','Lab/AGENTS.md']:
    edit(q,(R/q).read_text(encoding='utf-8-sig')+'\n\n## Active research scope, 12 December 2026\n\n+Canonical boundary: ../RESEARCH_SCOPE.md and ../RESEARCH_SCOPE_REGISTRY.json. Casting is ACTIVE; local MVTec AD 2 and acoustic tracks are HISTORICAL. The Overview casting heading and Journey historical labels already distinguish them; no UI redesign or route change is needed. This task explicitly authorizes additive governance/navigation documents and preservation backups, without changing protected numerical artifacts or historical reports. Read ../RESEARCH_STATUS.md for the independent review.\n'.replace('\n+','\n'))
doc('WORKSPACE_SCOPE_AUDIT.md','Audit batas workspace',f'''Governance mengikuti keputusan peneliti dalam lampiran 12 Desember, bukan rekomendasi reviewer terdahulu. Registri root memuat path absolut yang diperiksa. Container docs/experiments/Lab tidak diberi satu status historis menyeluruh. Dokumen lama dipertahankan dan README awal disalin sebelum penggantian.

Repository .git berada pada root; banyak perubahan Lab sudah ada sebelum tugas ini. Tidak ada staging/commit. Nested AGENTS hanya ditemukan di Lab. Batas write-only-inside-Lab berlaku untuk implementasi aplikasi; permintaan sekarang secara eksplisit mengizinkan dokumentasi governance root dan notice arsip. Persyaratan read-only untuk hasil ilmiah tetap berlaku.

Lab frontend/src/Research.tsx menampilkan Phase E casting pada Overview dan label historis pada Journey; PRODUCT_SPECIFICATION juga menyebut MVTec Phase D historis. Karena label sudah benar, source UI tidak diubah. Pemeriksaan ini berupa inspeksi source, bukan browser QA baru.

Sumber: {link('Lab/frontend/src/Research.tsx')}, {link('Lab/docs/PRODUCT_SPECIFICATION.md')}, {link('Lab/AGENTS.md')}. Dependensi Lab pada historical roots untuk viewer/hash tidak membuat track tersebut aktif. Unresolved title dan standar novelty kampus dicatat di scope, tidak ditebak. Ringkasan casting lama yang masih overclaim dirujuk melalui status root dan review baru; laporan historis tidak ditulis ulang.''')
doc('PATCHCORE_IMPLEMENTATION_REVIEW.md','Rekonstruksi dan perbandingan implementasi',f'''Nama yang disarankan: **Simplified PatchCore**, dengan definisi operator yang eksplisit. Modified PatchCore juga dapat dipakai bila semua modifikasi dijelaskan. Menyebut hanya PatchCore tanpa kualifikasi memberi kesan ekuivalensi yang belum diuji; PatchCore-inspired tepat tetapi tidak wajib.

Sumber langsung: {link(C+'/src/models/patchcore.py')}; preprocessing {link(C+'/src/dataset/dataset.py')}; konfigurasi {link(C+'/experiments/001_patchcore_baseline/config.yaml')}; scoring batch EXP003 {link(C+'/scripts/run_exp003_illumination_shift.py')}.

| Komponen | Implementasi casting | Referensi dan konsekuensi |
|---|---|---|
| Backbone | WideResNet50-2 IMAGENET1K_V1, eval, parameter frozen | Keluarga backbone sesuai; normal-only mengacu target bank, bukan seluruh riwayat pretraining |
| Input | PIL bilinear 512→256, RGB, ToTensor, ImageNet normalization; tanpa center crop | Berbeda dari preprocessing referensi umum resize/crop; batas berlaku untuk pipeline ini |
| Fitur | layer2 512 kanal, layer3 1024; layer3 bilinear ke layer2 | Grid 32×32 pada input256, bukan mask defect |
| Deskriptor | concatenate lalu avgpool3×3 stride1 pad1, 1.536 dimensi | Official code patchifies tiap layer lalu MeanMapper/Aggregator adaptive pooling; operator tidak identik |
| Bank | 350×1024=358.400 kandidat normal; target_capacity5000 lebih prioritas daripada ratio0.1 | Rasio efektif1,395%; bukan bank10%; kontrol kapasitas sah, bukan novelty otomatis |
| Coreset | Gaussian projection1536→128 untuk seleksi; random first anchor lalu farthest-first minimum-distance update | Heuristik k-center, bukan optimum atau jaminan seluruh distribusi; bank akhir tetap1536D |
| Jarak | torch.cdist Euclidean 1-NN, chunk1024 baseline /2048 EXP003 | Official FAISS default squared L2; kuadrat monotone tidak mengubah ranking max bila fitur sama, tetapi skala/map berbeda |
| Image score | maksimum1024 skor patch, tanpa density reweighting | Paper membahas reweighting; official default code juga perlu dibedakan dari formula paper. Jangan menganggap kode resmi selalu reweighting |
| Threshold | P95 dari80 validation normal, tau presisi penuh2,3677060484886168 | Aturan studi, bukan jaminan FPR populasi5%; keputusan EXP003 >=tau |
| Peta | bilinear ke256 dan scipy gaussian sigma4; skor citra sebelum smoothing | Tidak ada evaluasi akurasi lokalisasi pada protokol casting tanpa mask |
| Checkpoint | bank+metadata, tidak menyimpan state backbone/proyeksi/ownership anchor lengkap | Reproduksi perlu bobot V1/cache dan source yang sama; metadata guard saja bukan integritas lengkap |

Perbandingan eksternal: [paper](https://arxiv.org/html/2106.08265v2), [official model](https://github.com/amazon-science/patchcore-inspection/blob/main/src/patchcore/patchcore.py), [official common](https://github.com/amazon-science/patchcore-inspection/blob/main/src/patchcore/common.py). Detail operator diperiksa langsung; efek numerik dari perbedaan fitur belum diukur dalam review ini. Tidak ada alasan metodologis mewajibkan official comparator jika estimand adalah perilaku satu pipeline yang didefinisikan. Comparator diperlukan sebelum menggeneralisasi temuan sebagai sifat PatchCore resmi atau mengklaim keunggulan metode baru.''')
doc('DATASET_VALIDITY_REASSESSMENT.md','Kualitas data dan independensi',f'''Sumber utama: {link(C+'/data/manifests/dataset_manifest.csv')}, {link(C+'/data/manifests/download_manifest.json')}, {link(C+'/data/splits/split_config.json')}, {link(C+'/outputs/audit002/near_duplicate_review.csv')}. Hasil komputasi ulang tersimpan di dataset_verification.json.

Koleksi aktif casting_512x512 berisi519 normal+781 defective. Split shuffled seed42:350 normal train,80 normal validation,89 normal+781 defective test. Semua defect ada di test; tidak digunakan untuk membentuk bank/kalibrasi. Koleksi casting_data beraugmentasi dikecualikan dan bukan domain independen.

Audit baru membaca ulang1.300 file, decoded pixels dan pHash, lalu memeriksa844.350 pasangan pada Hamming<=4. Interpretasi angka harus mengikuti JSON aktual, bukan hanya catatan lama. Tidak ada exact file/pixel duplicates yang ditemukan dalam koleksi primer bila pemeriksaan selesai tanpa mismatch. Tidak adanya exact duplicates tidak menjamin independensi komponen.

Review kandidat lama mengklasifikasikan772 pasangan:519 similar geometry,140 ambiguous,63 strong repeated-capture candidates,50 cross-label review. Ada310 cross-split candidate edges dan148 train-test edges;15 strong train-test edges menghubungkan15 test normal. Klasifikasi visual ini bersifat judgment, bukan identitas serial terverifikasi. Jangan menyebut772 kebocoran. Tidak ada confirmed physical-identity leakage yang dapat ditetapkan dari metadata yang tersedia.

Tidak ditemukan ledger serial komponen/sesi akuisisi dalam manifes aktif. Ketiadaan metadata lokal tidak membuktikan ledger sumber tidak pernah ada. pHash grouping adalah sensitivity assumption dan bisa false positive/negative; broad graph bahkan memiliki cross-label edges. Phase2 dependence_summary.csv dan candidate_sensitivity.csv mendukung batas ini. Eksklusi strong menaikkan FPR referensi10/74=13,51%; itu analisis sensitivitas, bukan split pengganti yang pasti lebih benar.

Lisensi: metadata primer yang disimpan AUDIT002 menyebut CC BY-NC-ND4.0, sedangkan docs/DATASET_LICENSE.md lama menyebut BY-NC. Konflik tersebut harus diungkap; tidak ada izin distribusi citra turunan yang diasumsikan. Halaman Kaggle dibuka pada review ini tetapi tidak mengembalikan teks, sehingga lisensi live belum diverifikasi ulang. Bukti metadata: {link(C+'/outputs/audit002/kaggle_metadata_evidence.json')}. Tidak dilakukan penetapan legal baru.

Dataset layak untuk skripsi studi kasus digital yang eksploratori dan spesifik pipeline. Ia belum mendukung estimasi generalisasi antar-komponen fisik atau pabrik. Tidak ada kewajiban mengganti dataset untuk kontribusi deskriptif tersebut.''')
doc('TEST_EXPOSURE_AUDIT.md','Paparan test dan batas konfirmasi',f'''Sumber: split_config.json, EXP001 config/log, RESEARCH_DECISION_LOG_02.md, EXP003 config.yaml, Phase1 EXPERIMENT_PROTOCOL.yaml, Phase2 PHASE2_RESEARCH_PROTOCOL.yaml. Bukti kronologi adalah dokumen/source yang tersedia; percakapan tidak lengkap tidak direkonstruksi sebagai fakta.

| Tahap | Penggunaan data | Implikasi |
|---|---|---|
| Bank EXP001 |350 normal train | Pembentukan representasi target normal-only |
| Tau EXP001 |80 normal validation | Kalibrasi source, tidak memakai test labels untuk tau asli |
| EXP001 evaluation/AUDIT002 |870 test dan review kesalahan | Test sudah diketahui setelah baseline |
| EXP002/EXP003 |Test historis membentuk analisis fotometrik dan pertanyaan stress | Hasil diagnostik eksploratori |
| Phase1 |15 kondisi870 gambar; bank/tau dibekukan | Reproduksi internal dan analisis fitur, bukan holdout baru |
| Phase2 |Kontrol dipilih sesudah hasil lama, parameter kontrol ditetapkan sebelum pengukuran baru | Protokol kontrol terencana tetapi pada data terpapar; tetap eksploratori |
| Hipotesis agregasi |Diusulkan dari relocation/selection findings | Belum diuji; bukan winning algorithm |

Seluruh1.300 citra primer telah diaudit dan seluruh870 test dinilai. Train/validation bukan holdout yang belum terpakai. Tidak ada untouched casting sample yang terverifikasi dalam koleksi primer. Koleksi augmented dan anotasi ORAIL yang berasal dari Kaggle tidak otomatis independen.

Mengulang frozen detector tidak melatih parameter dengan test labels. Namun pemilihan cerita, corruption, kontrol dan intervensi dipengaruhi hasil sehingga ada adaptive test bias. Resplit gambar yang sudah dieksplorasi tidak menghapus pengetahuan itu; refitting bank akan menjawab studi sensitivitas baru, bukan konfirmasi independen.

Konfirmasi independen dibutuhkan untuk klaim superiority/generalization intervensi. Bisa berasal dari akuisisi casting baru dengan serial/sesi terpisah, tanpa mengganti jenis dataset utama, bila akses tersedia. Akses itu belum diketahui. Studi deskriptif saat ini dapat selesai tanpa mengklaim konfirmasi.''')
doc('SCIENTIFIC_LIMITATIONS.md','Kelemahan yang tersisa',f'''Risiko utama adalah **validitas eksternal dan independensi fisik**, disertai test yang sudah dieksplorasi. Definisikan estimand sebagai respons satu pipeline/split terhadap operator digital tertentu. Tidak boleh mengekstrapolasi FPR ke lini produksi tanpa asumsi tambahan.

Kalibrasi P95 dari80 normal adalah estimasi tail terbatas. Tau tidak menjamin FPR populasi5%; baseline10/89 tidak sendirinya membuktikan physical domain shift. Review lama mengestimasi ketidakpastian tau dari skor validation dibulatkan; bootstrap tail memiliki cakupan observasi terbatas dan asumsi IID tidak terjamin. Sumber: {link(C+'/independent_review/reports/METHODOLOGICAL_REVIEW_ID.md')}.

781/870 test defective membuat AP/precision/accuracy tidak mewakili prevalensi pabrik. AUROC tidak otomatis tinggi karena imbalance, tetapi memiliki ketidakpastian yang dipengaruhi sampel normal89. Semua-positif memberi accuracy89,77%, recall100%, specificity0%, balanced accuracy50%.

Keluarga corruption tidak matched dalam tingkat kerusakan visual. Gamma yang lebih stabil pada grid ini tidak intrinsik lebih robust. Clipping/rounding/contrast/information loss berinteraksi. Tidak ada expert visibility labels atau mask defect untuk memisahkan perubahan nuisance dan hilangnya informasi tugas. Mask foreground EXP002 tidak mengisolasi objek menurut audit independen; statistik tersebut tidak menjadi klaim foreground kausal.

Korelasi drift–score dan dekomposisi A+B tidak mengidentifikasi mediator kausal. PCA merupakan proyeksi visual dengan basis sama, bukan fitur penuh scoring atau probabilitas. Coreset-to-source ownership, checkpoint loader yang lengkap, dan reproduksi lintas perangkat belum terjamin. Hindari menyebut semua buffer/source/bank terjamin hanya karena metadata cocok.

Argumen penguji terkuat: fenomena robustness sudah dikenal; mengapa karakterisasi satu pipeline pada data terpapar menambah pengetahuan? Jawaban defensibel adalah studi kasus yang dapat ditelusuri dengan batas klaim dan falsifikasi terukur. Kelayakan S1 bergantung pada persetujuan standar kontribusi pembimbing, bukan klaim arsitektur baru.''')
doc('RESEARCH_CONTRIBUTION_ASSESSMENT.md','Kontribusi yang dapat dipertahankan',f'''Kontribusi primer yang disarankan: **karakterisasi terukur hubungan perubahan representasi/skor dan keandalan keputusan Simplified PatchCore pada casting di bawah perturbasi fotometrik digital yang ditentukan**. Status: kontribusi empiris studi kasus eksploratori, bukan prinsip baru tentang anomaly detection.

Peringkat dukungan: (1) pemisahan ranking dan fixed-threshold decisions, didukung hitung ulang; (2) deskripsi perubahan distribusi patch dan pergeseran kelas, didukung stored grids; (3) falsifikasi hard clipping sebagai syarat perlu semua false-positive inflation pada stimulus yang diuji; (4) fitur/layer/PCA sebagai penjelas pendukung, belum sebab kausal; (5) dependence sensitivity sebagai pemeriksaan validitas, bukan kontribusi algoritmik; (6) agregasi alternatif hanya hipotesis masa depan.

Satukan1–4 menjadi satu cerita ilmiah, dengan dependence sebagai batasnya. Jangan mempromosikan tiap CSV menjadi novelty terpisah. Literatur telah membahas robustness, respons fitur, dan fixed-threshold reliability. Keunikan kombinasi model/dataset/parameter bukan bukti gap.

Tidak didukung: arsitektur baru, metode mitigasi unggul, generalisasi physical illumination, akurasi lokalisasi casting, causal mediation, dan klaim pertama di dunia. Tidak ada aturan novelty kampus yang diperiksa; supervisor harus memutuskan kecukupan kontribusi S1. Hasil negatif atau tidak adanya mitigasi masih dapat menjadi skripsi evaluatif jika pertanyaan dan batasnya disepakati.''')
doc('CONTINUATION_OPTIONS.md','Pilihan kelanjutan',f'''Rekomendasi reviewer: **A, dilengkapi bagian B yang dapat dijawab dari artefak**. Casting tetap primer. Jangan mulai eksperimen pada tahap reassessment.

| Strategi | Validitas/kontribusi/novelty | S1 dan preservasi | Data/komputasi/beban | Risiko dan keberatan penguji |
|---|---|---|---|---|
| A Selesaikan studi casting | Kuat sebagai deskripsi terbatas; novelty empiris modest | Paling realistis bila studi evaluatif diterima; semua evidence terpakai | Data lama; CPU reanalysis; rendah | Tidak confirmatory; harus jujur tentang independensi |
| B Targeted validation | Memperkuat pertanyaan spesifik; tidak otomatis metode baru | Baik jika pertanyaan belum terjawab; preserves primary | Existing artifacts dahulu; expert ratings/IDs jika tersedia; sedang | Proxy bukan visibility truth; akses ahli belum diketahui |
| C Satu mitigasi | Potensial kontribusi metode; belum ada bukti manfaat | Memerlukan protokol baru dan batas klaim | Validation baru/holdout ideal; inference tambahan; sedang–tinggi | Test adaptivity dan hilangnya small-defect sensitivity |
| D Konfirmasi eksternal | Memperluas validitas untuk klaim tertentu | Tambahan, tidak mengganti casting | Dataset/akuisisi/overlap audit dan inference; tinggi | Dataset kedua tidak menyelesaikan identitas casting; tidak wajib untuk A |
| E Pivot fundamental | Perlu hanya bila A–D tidak memenuhi kontribusi yang wajib | Membatalkan fokus dan menambah waktu | Beban/data/implementasi tinggi | Belum ada blocker ilmiah yang membuktikan A tidak dapat menjadi S1 |

Originalitas A moderat/rendah secara global tetapi rigor dan transparansi dapat memadai untuk S1. B dapat menaikkan kualitas tanpa overengineering. Potensi publikasi C/D tidak boleh disamakan dengan probabilitas sukses; belum ada estimasi yang terverifikasi. Tenggat dan sumber daya sekarang belum dikonfirmasi, sehingga durasi pasti tidak diberikan.''')
doc('NEXT_STEPS_ROADMAP_ID.md','Prioritas pekerjaan lanjutan',f'''## MANDATORY sebelum seminar

Tentukan pertanyaan dan kontribusi S1 bersama pembimbing; gunakan judul kerja yang dibatasi pada perturbasi digital. Koreksi narasi yang menyamakan reproducibility dengan validity, pHash dengan leakage, atau AUROC dengan operational reliability. Rujuk evidence matrix dan hasil hitung ulang; jangan mengubah laporan lama. Tulis unit analisis, keluarga statistik, data exposure, keterbatasan lisensi dan metadata. Ini pekerjaan dokumentasi/reanalysis, tidak membutuhkan training/inference baru.

## Rancangan pekerjaan dan kriteria keputusan

| Prioritas/usulan | Pertanyaan dan hipotesis | Data, konfigurasi, variabel/kontrol | Metrik/falsifikasi | Biaya/risiko dan keputusan |
|---|---|---|---|---|
| STRONGLY RECOMMENDED: audit presisi/calibration dari artefak | Apakah kesimpulan besar bertahan atas ketidakpastian tau/rounded scores? H: arah kenaikan FP bertahan |80 saved validation,870 saved test; bank dan tau asli tetap; endpoint hanya sensitivitas |FPR/FNR/BA/CI; bila arah berubah, persempit klaim |CPU rendah, tidak memilih tau test-optimal; artifacts dapat menjawab |
| STRONGLY RECOMMENDED: satukan ketidakpastian/dependence | H: efek besar bertahan pada strong/broad candidate sensitivity |CSV lama, grouping heuristic dibekukan; source image dipasangkan |Delta FPR/AUC dan cluster intervals; jika hilang, laporkan rapuh |CPU rendah; graph bukan serial truth; artifacts cukup |
| OPTIONAL: expert defect visibility | Apakah severe shifts menghapus bukti cacat? H: sebagian error terkait visibility |Panel asli/shift dengan sampling aturan tertulis, ahli blinded terhadap score; tanpa fit |Agreement dan visibility versus errors; label tidak konsisten membatasi kesimpulan |Tidak perlu inference; perlu akses ahli, selection bias; diperlukan hanya bila klaim information loss dipertahankan |
| DEFERRED C: upper-tail aggregation | H: menurunkan FP tanpa mengorbankan sensitivitas di luar toleransi yang disetujui |Grid test ada, tetapi perlu validation patch scores dan credible heldout untuk superiority; baseline max tetap; pilih k dari development saja |Paired FPR/FNR/BA/AUC; falsified bila FP tidak membaik atau FN melewati margin |Bank tidak perlu dibangun ulang; kemungkinan inference validation, risiko tiny defects dan adaptivity; belum diizinkan |
| DEFERRED D: komponen casting independen | H: pola bertahan pada komponen/sesi baru |Ledger serial dan capture setting; frozen pipeline/tau; kondisi nuisance dan visibility tercatat |Paired metrics dan intervals per komponen; tidak bertahan membatasi generalisasi |Data baru+inference, biaya belum diketahui; hanya wajib bagi klaim generalisasi/mitigasi baru |
| NOT NECESSARY untuk A: official reference/new model | Generalisasi ke official PatchCore bukan pertanyaan primer |Bila nanti dipilih, matched split/preprocess/capacity harus ditetapkan |Perbedaan respons antar-pipeline |Komputasi tambahan tidak menyelesaikan physical independence |

Tidak ada eksperimen training/inference baru yang mandatory bagi penyelesaian studi deskriptif A. Jika universitas mengharuskan superiority metode baru atau konfirmasi fisik, kebutuhan berubah dan harus diputuskan terlebih dahulu. Threshold-only correction tidak dipresumsikan memulihkan ranking collapse. Jangan menjalankan seluruh daftar hanya untuk menambah eksperimen.''')
answers=[
('Apakah casting defensibel?','Ya, sebagai studi kasus eksploratori respons pipeline terhadap operator digital; tidak sebagai validasi produksi.'),
('Apakah dataset sesuai?','Ya untuk estimand tersebut; independensi komponen dan sesi belum terjamin.'),
('Temuan terkuat?','Pada brightness0,60, AUROC tetap0,996231 sementara FPR39/89; ranking tinggi tidak menjamin stabilitas threshold.'),
('Kelemahan terberat?','Identitas fisik/holdout independen tidak tersedia dan pertanyaan lanjutan memakai test terpapar.'),
('Kontribusi yang dapat dibela?','Karakterisasi digital berpasangan yang menautkan representasi, skor dan keputusan, dengan falsifikasi terbatas dan sensitivity audit.'),
('Yang belum dapat dibela?','Keunggulan algoritme baru, physical-light robustness, kausalitas clipping universal dan akurasi lokalisasi.'),
('Eksperimen berguna?','EXP001, reproduction A/B, AUDIT002, EXP002 dengan batas mask, EXP003, Phase1 dan Phase2.'),
('Yang dikeluarkan?','MVTec lokal/acoustic dari evidence casting; klaim foreground valid, dua mekanisme kausal terpisah, zero leakage dan mitigation superiority.'),
('Eksperimen tambahan mandatory?','Tidak untuk aim deskriptif; mandatory adalah konsistensi protokol, klaim dan bukti serta kesepakatan kontribusi S1.'),
('Dataset kedua perlu?','Tidak untuk karakterisasi casting. Konfirmasi eksternal hanya untuk klaim transfer yang ditentukan; tidak otomatis mengganti primary.'),
('Algoritme baru perlu?','Tidak untuk evaluasi/failure characterization. Ya hanya bila tuntutan institusi yang terverifikasi memang mensyaratkannya.'),
('Official PatchCore perlu?','Tidak untuk satu pipeline yang didefinisikan; diperlukan untuk klaim official equivalence atau sifat umum PatchCore.'),
('Arah sekarang dipertahankan?','Ya, dengan penyempitan substansial klaim dan penegasan studi eksploratori.'),
('Langkah langsung?','Baca review, tetapkan satu kontribusi dan judul/RQ kerja dengan pembimbing; jangan mulai EXP004.')]
doc('FINAL_RESEARCH_VERDICT_ID.md','Putusan independen casting', '**REFINE SUBSTANTIALLY.** Putusan ini menilai active casting saja. Tidak ada bukti bahwa studi deskriptif yang dibatasi tidak dapat dipertahankan sebagai S1, sehingga PIVOT/RESTART belum beralasan. Kecukupan novelty formal kampus belum diverifikasi.\n\n'+ '\n\n'.join(f'{i+1}. **{q}** {a}' for i,(q,a) in enumerate(answers))+'\n\nKeputusan peneliti: scope casting tetap. Rekomendasi reviewer: strategi A+B reanalysis, belum approval supervisor atau intervensi baru. Kritik tetap material: novel architecture/production claim tidak boleh dipertahankan hanya karena scope dipilih. Sumber numerik baru: recomputed_metrics.csv, dataset_verification.json, stored_grid_verification.json; sumber protokol ada pada experiment inventory.')
doc('EXECUTIVE_SUMMARY_ID.md','Penilaian ulang khusus casting','''**REFINE SUBSTANTIALLY.** Pertahankan dataset casting dan Simplified PatchCore untuk studi karakterisasi digital yang eksploratori. Rekomendasi pivot terdahulu tercampur kritik MVTec historis dan tidak merupakan penilaian yang tepat atas active thesis.

Angka utama dihitung ulang dari score tersimpan: baseline AUROC0,997338 dengan10/89 FP; brightness0,60 AUROC0,996231 dengan39/89 FP; brightness1,40 AUROC0,425355 dengan89/89 FP; contrast1,30 AUROC0,867988 dengan89/89 FP. Fenomena ranking versus keputusan bukan novelty umum, tetapi dapat menjadi kontribusi empiris S1 bila protokol dan batasnya jelas.

Clipping bukan syarat perlu seluruh false-positive inflation pada stimulus yang diuji. Perpindahan maksimum patch mempunyai kontribusi aljabar yang dapat diukur, tetapi bukan bukti kausal fisik atau bahwa top-k akan memperbaiki model.

Risiko utama adalah dependensi komponen yang tidak diketahui, test berulang untuk membentuk hipotesis, kalibrasi80 normal, dan tidak adanya expert visibility labels/mask cacat. Dataset kedua, metode baru dan implementasi resmi tidak mandatory bagi tujuan deskriptif satu pipeline. Review tidak meluncurkan eksperimen baru. Mulai dari verdict, evidence matrix dan roadmap; periksa JSON untuk batas verifikasi baru versus laporan inferensi lama.''')
(O/'documentation_changes.json').write_text(json.dumps(changes,indent=2),encoding='utf-8')
print('Governance and core reports written',len(changes),flush=True)
