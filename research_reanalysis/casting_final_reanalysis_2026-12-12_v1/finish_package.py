from pathlib import Path
import json,re,shutil
from evidence import *

def main():
    browser=json.loads((HERE/'logs/browser-verification.json').read_text());assert browser['status']=='passed'
    visual=json.loads((HERE/'logs/visual-verification.json').read_text());assert visual['status']=='passed'
    assert '33 passed' in (HERE/'logs/lab-api-tests.log').read_text(encoding='utf-8')
    assert '26 passed' in (HERE/'logs/frontend-tests.log').read_text(encoding='utf-8')
    assert '15 passed' in (HERE/'logs/statistical-tests.log').read_text(encoding='utf-8')
    assert not verify_manifest()
    def write(name,title,text):
        (HERE/name).write_text('# '+title+'\n\n12 Desember 2026, Asia/Taipei.\n\n'+text+'\n',encoding='utf-8')
    write('REPRODUCIBILITY_REPORT.md','Eksekusi dan verifikasi',f'''Status: verified for the specified stored-evidence reanalysis. No CNN/model forward pass, feature extraction, training, bank reconstruction, mitigation, dataset acquisition or test-optimal threshold selection was performed.

Scientific fixtures/data tests: **15 passed**, logs/statistical-tests.log. Coverage: confusion, equality>=, weighted AUC with tied/repeated observations versus sklearn, ID alignment/missingness, rounding ambiguity, deterministic class-preserving image bootstrap, whole mixed-label groups, degeneracy, Holm, primary transitions, fixed-domain/AUROC invariance and actual source hashes. Fixtures are synthetic only for software tests and are never included in scientific tables.

Lab API and existing Phase1/Phase2 regressions: **33 passed**, logs/lab-api-tests.log; one existing Starlette/httpx deprecation warning retained. Tests include actual2100-ish source release validation, all registered condition pairing contract, missing release, whitelist/path rejection and isolated tamper fixture. This is not a claim of the entire Lab backend suite.

Frontend: **26 passed**, logs/frontend-tests.log; build passed, logs/frontend-build.log. The pre-existing large Plotly chunk warning remains; no unmeasured web-vitals claim. Browser: **{len(browser['checks'])} groups passed**, logs/browser-verification.json. Slider and keyboard/reset,870 actual pairs for each20 condition,29 normal newFP filter,empty states,reports,21 existing SPA route responses and chart rendering/no global overflow at1440/900/390px. No page errors. Route HTTP smoke does not replace exhaustive old-route interaction testing.

Scientific figures:16 actual-data figures, each PNG and SVG, with sources/captions in artifacts/figure_manifest.json. Representative failure images link to existing local Lab evidence; no new image/model output or public redistribution. Visual QA inspected selected statistical figures and desktop/mobile screenshots, not every individual source panel.

Calibration B=20,000 plus independent20,000 Monte Carlo check; test B=10,000 per specified resampling scheme. Source-image and cluster weights preserve paired conditions. All seeds/methods in config.json and frozen ANALYSIS_PROTOCOL.md. Statistical code and environment are recorded; no inference reproduction is claimed. Exact original80 unrounded validation outputs remain BLOCKED; rounded calibration reconstruction and documented half-unit envelope are complete.

Execution: run_analysis.py → render_package.py → statistical/data tests → publish_lab.py → API/frontend/build/browser verification → finish_package.py. Source code final hashes: CODE_MANIFEST.json. First attempts exposed an empty legacy CSV schema, a render f-string typo, a missing jsdom test annotation, and browser startup wait; corrected runs passed. Earlier attempt logs retained. No source scientific artifact was edited to fix those software issues.

Lab page: http://127.0.0.1:8421/reanalysis . Read-only API serves only hash-registered artifacts. Source-file checks and missing/tamper states fail closed; no HTTP analysis execution. Final focused visual checks additionally verify rendered axis labels and all3 responsive widths, logs/visual-verification.json. Local publishing is the explicitly authorized Lab integration, not external publication.

Readiness: READY FOR THESIS DRAFTING within the bounded descriptive objective. Academic title/contribution approval, independent confirmation and production robustness are not complete.''')
    modified=['Lab/backend/app/main.py','Lab/frontend/src/main.tsx','Lab/backend/app/api/reanalysis.py','Lab/frontend/src/Reanalysis.tsx','Lab/frontend/src/Reanalysis.test.tsx','Lab/tests/test_reanalysis.py','Lab/runtime/final_reanalysis_current.json','RESEARCH_STATUS.md','Lab/README.md','Lab/docs/AGENT_HANDOVER.md','Lab/docs/IMPLEMENTATION_STATUS.md','Lab/docs/ACCEPTANCE_CHECKLIST.md','Lab/docs/CHANGELOG.md']
    write('CHANGE_MANIFEST.md','Perubahan paket dan integrasi','''New versioned package: research_reanalysis/casting_final_reanalysis_2026-12-12_v1. It contains the20 requested documents (including source manifest JSON), scripts/config/tests, CSV/JSON results,16 PNG/SVG figure pairs, execution logs, source preservation and UI evidence. Previous packages are not overwritten.

Intentional application/status edits:

'''+ '\n'.join('- '+x for x in modified)+'''

Existing main.py/main.tsx receive only router/import/navigation additions; inherited user changes remain. New UI/API/tests implement read-only final reanalysis, not experiments. Documentation continuity and current research status link this package. Original status/continuity documents before this task's final update are backed up under original_documentation/. Compiled frontend/dist and runtime service/Bridge metadata change as expected from build and local launch; no dependencies were installed. No Git staging/commit/history rewrite or external publishing.

Integrity: protected source manifest hashes every registered input, including1,300 primary files and the entire previous reassessment package. Some historical MVTec paths are hashed solely to preserve the inherited integrity baseline; no historical experiment outcomes are analyzed or reactivated. PRESERVATION_VERIFICATION.json reports the exact count and mismatches; it is not a full-disk hash policy. Scientific configs, splits, checkpoint/bank, old scores, Phase1/Phase2 and prior review outputs are unchanged. Only files inside this new package are regenerated during implementation. ANALYSIS_PROTOCOL.md/config.json remain frozen inputs.

See logs for resolved failed attempts and passing checks. One analysis with different S0 Monte Carlo weights was recomputed so S0 uses exactly the same primary bootstrap draws as the primary table; this was an implementation consistency correction, not outcome selection or protocol revision.''')
    pkg=HERE.relative_to(ROOT).as_posix();backup=HERE/'original_documentation'
    for rel in ['RESEARCH_STATUS.md','Lab/README.md','Lab/docs/AGENT_HANDOVER.md','Lab/docs/IMPLEMENTATION_STATUS.md','Lab/docs/ACCEPTANCE_CHECKLIST.md','Lab/docs/CHANGELOG.md']:
        p=ROOT/rel;dest=backup/rel;dest.parent.mkdir(parents=True,exist_ok=True)
        if not dest.exists():shutil.copy2(p,dest)
        note=f'\n\n## Final casting reanalysis, 12 December 2026\n\nVerified package: [Final Research Reanalysis](/F:/SkripsiIndo/{pkg}/README.md). Calibration/precision and paired/dependence reanalysis completed using stored scores/grids only. Primary deltaFPR+32.58pp, image-bootstrap95% CI22.47–42.70pp. Direction persists across validation-supported threshold and strong/broad scenarios; magnitude depends on tau. DeltaAUROC is small and changes sign under broad exclusion; no equivalence established. No new inference/training/mitigation or EXP004. Original tau preserved. Exact reconstruction of80 original unrounded validation outputs BLOCKED; rounded-envelope audit completed. Physical component/session IDs, untouched confirmation and expert visibility labels remain absent.\n\nTechnical verdict: READY FOR THESIS DRAFTING for a bounded descriptive exploratory study, not final scientific/academic approval. Proposed contribution/title/RQs require supervisor approval. Lab read-only viewer: http://127.0.0.1:8421/reanalysis . Statistical tests15, relevant API/Phase1/Phase2 tests33, frontend tests26, build and browser checks passed; raw logs and scope of checks are in the package. No remaining mandatory model experiment for this aim; extended claims need new authorized evidence.\n'
        p.write_text(p.read_text(encoding='utf-8-sig')+note,encoding='utf-8')
    required=['README.md','EXECUTIVE_SUMMARY_ID.md','ANALYSIS_PROTOCOL.md','SOURCE_EVIDENCE_MANIFEST.json','THRESHOLD_CALIBRATION_AUDIT.md','THRESHOLD_SENSITIVITY_REPORT.md','NUMERICAL_PRECISION_AUDIT.md','PAIRED_FAILURE_ANALYSIS.md','STATISTICAL_UNCERTAINTY_REPORT.md','DATASET_DEPENDENCE_SENSITIVITY.md','INTEGRATED_RESEARCH_FINDINGS.md','FINAL_RESEARCH_CLAIM_MATRIX.md','RESEARCH_CONTRIBUTION_PROPOSAL_ID.md','THESIS_RESEARCH_ALIGNMENT_ID.md','THESIS_READY_RESULTS_TABLES.md','REMAINING_RESEARCH_GAPS.md','SUPERVISOR_DISCUSSION_BRIEF_ID.md','FINAL_TECHNICAL_READINESS_VERDICT_ID.md','REPRODUCIBILITY_REPORT.md','CHANGE_MANIFEST.md']
    assert all((HERE/n).is_file() and (HERE/n).stat().st_size>100 for n in required)
    broken=[]
    for p in HERE.glob('*.md'):
        for target in re.findall(r'\]\(([^)]+)\)',p.read_text(encoding='utf-8')):
            if target.startswith('http'):continue
            q=Path(target[1:]) if target.startswith('/F:') else p.parent/target
            if not q.exists():broken.append(dict(report=p.name,target=target))
    assert not broken,broken
    failures=verify_manifest();assert not failures
    manifest=json.loads((HERE/'SOURCE_EVIDENCE_MANIFEST.json').read_text())
    import pandas as pd
    primary=pd.read_csv(C/'data/manifests/dataset_manifest.csv');primary=primary[primary.dataset_collection=='casting_512x512']
    hashes={e['relative_path']:e['sha256'] for e in manifest['sources']}
    assert len(primary)==1300
    assert all(hashes['casting_product_anomaly_detection/'+r.relative_path]==r.sha256 for r in primary.itertuples())
    dump(ART/'primary_file_identity_check.json',dict(primary_images=1300,file_hashes_match_dataset_manifest=True,pixel_phash_redecode='Not rerun; prior direct reassessment results and their unchanged sources retained',screened_saved_phash_pairs=844350,candidates=772))
    dump(HERE/'PRESERVATION_VERIFICATION.json',dict(source_files=len(manifest['sources']),changed_or_missing=failures,all_sources_unchanged=True,policy='Full hash of registered artifacts, previous review package, and1300 primary image files; not entire disk',no_training_or_inference=True))
    dump(HERE/'CODE_MANIFEST.json',{p.name:digest(p) for p in HERE.glob('*.py')})
    dump(HERE/'ACCEPTANCE_CHECKS.json',dict(status='passed',required_deliverables=len(required),broken_report_links=broken,protected_source_files=len(manifest['sources']),source_mismatches=failures,statistical_tests=15,api_regression_tests=33,frontend_tests=26,browser_groups=len(browser['checks']),figures_png_svg=16,original_threshold_preserved=True,test_optimal_threshold_selected=False,new_inference=False,independent_confirmation=False,academic_approval=False,blocked=['Exact original80 validation full-precision reconstruction'],readiness='READY FOR THESIS DRAFTING within bounded descriptive scope'))
    from publish_lab import main as publish
    publish()
    print('Final acceptance PASS; protected source files',len(manifest['sources']))
if __name__=='__main__':main()
