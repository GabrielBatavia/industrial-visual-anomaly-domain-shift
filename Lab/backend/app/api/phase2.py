"""Read-only views over validated, separately generated mechanism evidence."""
from functools import lru_cache
import json
from pathlib import Path
import re
from fastapi import APIRouter, HTTPException
from fastapi.responses import FileResponse
from app.core.config import settings
from app.services.visual_evidence import check_hash

router = APIRouter(prefix='/api/phase2', tags=['mechanism investigation'])
DOWNLOADS = {'PHASE2_RESEARCH_PROTOCOL.yaml','MECHANISM_HYPOTHESES.md','PHOTOMETRIC_CONTROL_DESIGN.md',
    'PHOTOMETRIC_CONTROL_RESULTS.csv','PATCH_SCORE_DECOMPOSITION.csv','PATCH_MAXIMUM_RELOCATION.csv',
    'PATCH_DISTRIBUTION_ANALYSIS.csv','THRESHOLD_STABILITY_RESULTS.csv','DATASET_DEPENDENCE_REPORT.md',
    'CONFIRMATION_READINESS_REPORT.md','MECHANISM_EVIDENCE_MATRIX.md','STATISTICAL_ANALYSIS.md',
    'RESEARCH_FINDINGS.md','VALIDATION_REPORT.md','REPRODUCIBILITY_GUIDE.md','EVIDENCE_MANIFEST.md','NEXT_PHASE_RECOMMENDATION.md'}


def verified_file(root, manifest, relative):
    if relative not in manifest['files']:
        raise HTTPException(404,'Unregistered Phase 2 artifact')
    path = (root/relative).resolve()
    if not path.is_relative_to(root): raise HTTPException(403,'Invalid artifact path')
    check_hash(path,manifest['files'][relative])
    return path


@lru_cache(maxsize=4)
def verify_snapshot(root_string, fingerprint):
    root = Path(root_string)
    for relative,sha,_,_ in fingerprint:
        path = (root/relative).resolve()
        if not path.is_relative_to(root): raise HTTPException(403,'Invalid Phase 1 snapshot path')
        check_hash(path,sha)
    return True


def release():
    pointer = settings.runtime_dir/'phase2_current.json'
    if not pointer.is_file(): return None
    try:
        current = json.loads(pointer.read_text(encoding='utf-8'))
        if not re.fullmatch(r'phase2_\d{4}-\d{2}-\d{2}_v\d+',current['version']): raise ValueError('Invalid version')
        base = (settings.lab_root/'research_continuation').resolve()
        root = (base/current['version']).resolve()
        if not root.is_relative_to(base): raise ValueError('Version escapes Lab')
        path = root/'artifacts/release.json'
        check_hash(path,current['release_sha256'])
        manifest = json.loads(path.read_text(encoding='utf-8'))
        if manifest['status']!='validated' or manifest['version']!=current['version']: raise ValueError('Unvalidated evidence')
        for relative,sha in manifest['source_hashes'].items():
            source = (settings.casting_root/relative).resolve()
            if not source.is_relative_to(settings.casting_root.resolve()): raise ValueError('Invalid source path')
            check_hash(source,sha)
        phase1 = base/'phase1_2026-12-07_v1'
        fingerprint = []
        for relative,sha in sorted(manifest['phase1_files'].items()):
            source = (phase1/relative).resolve()
            if not source.is_relative_to(phase1): raise ValueError('Invalid Phase 1 path')
            stat = source.stat()
            fingerprint.append((relative,sha,stat.st_size,stat.st_mtime_ns))
        verify_snapshot(str(phase1),tuple(fingerprint))
        verified_file(root,manifest,'artifacts/validation.json')
        return root,manifest
    except HTTPException: raise
    except (OSError,ValueError,KeyError,TypeError) as exc:
        raise HTTPException(409,'Phase 2 evidence is missing or invalid; no replacement computation was performed') from exc


def required():
    loaded = release()
    if loaded is None: raise HTTPException(404,'No validated Phase 2 release')
    return loaded


def read_json(root,manifest,relative):
    return json.loads(verified_file(root,manifest,relative).read_text(encoding='utf-8'))


@router.get('/summary')
def summary():
    loaded = release()
    if loaded is None: return {'available':False,'reason':'No validated Phase 2 release. This view never starts an experiment.'}
    return read_json(*loaded,'artifacts/lab_summary.json')


@router.get('/condition/{condition_id}')
def condition(condition_id:str):
    root,manifest = required()
    summary = read_json(root,manifest,'artifacts/lab_summary.json')
    if condition_id not in {r['condition_id'] for r in summary['conditions']}:
        raise HTTPException(404,'Condition is outside the validated mechanism protocol')
    return {'condition_id':condition_id,'rows':read_json(root,manifest,f'artifacts/condition_{condition_id}.json')}


def registered_case(root,manifest,case_id):
    cases = read_json(root,manifest,'artifacts/cases.json')
    if case_id not in {r['case_id'] for r in cases}: raise HTTPException(404,'No measured case for this identifier')
    return read_json(root,manifest,f'artifacts/cases/{case_id}.json')


@router.get('/case/{case_id}')
def case(case_id:str):
    root,manifest = required()
    return registered_case(root,manifest,case_id)


@router.get('/case/{case_id}/image')
def case_image(case_id:str):
    root,manifest = required()
    record = registered_case(root,manifest,case_id)
    return FileResponse(verified_file(root,manifest,'figures/'+record['figure']),media_type='image/png')


@router.get('/provenance')
def provenance():
    root,manifest = required()
    return {'version':manifest['version'],'validation':manifest['validation'],'source_hashes':manifest['source_hashes'],
        'protocol':verified_file(root,manifest,'PHASE2_RESEARCH_PROTOCOL.yaml').read_text(encoding='utf-8'),
        'environment':read_json(root,manifest,'artifacts/environment.json'),
        'photometric_bridge':read_json(root,manifest,'artifacts/photometric_bridge.json'),
        'phase1_snapshot_files':len(manifest['phase1_files'])}


@router.get('/case/{case_id}/comparison')
def case_comparison(case_id:str):
    root,manifest = required()
    record = registered_case(root,manifest,case_id)
    if 'comparison_figure' not in record: raise HTTPException(404,'This historical case has no new-control comparison')
    return FileResponse(verified_file(root,manifest,'figures/'+record['comparison_figure']),media_type='image/png')


@router.get('/file/{name}')
def download(name:str):
    if name not in DOWNLOADS: raise HTTPException(404,'File is outside the local report registry')
    root,manifest = required()
    return FileResponse(verified_file(root,manifest,name),filename=name)
