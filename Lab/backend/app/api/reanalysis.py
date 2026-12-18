"""Read-only access to a separately verified retrospective analysis release."""
import csv
import json
import re
from functools import lru_cache
from pathlib import Path
from fastapi import APIRouter,HTTPException
from fastapi.responses import FileResponse
from app.core.config import settings
from app.services.visual_evidence import check_hash

router=APIRouter(prefix='/api/reanalysis',tags=['final research reanalysis'])

@lru_cache(maxsize=2)
def check_sources(fingerprint):
    for path,sha,_,_ in fingerprint:check_hash(Path(path),sha)
    return True

def required():
    pointer=settings.runtime_dir/'final_reanalysis_current.json'
    if not pointer.is_file():raise HTTPException(404,'No verified final reanalysis has been published locally')
    try:
        current=json.loads(pointer.read_text(encoding='utf-8'))
        version=current['version']
        if not re.fullmatch(r'casting_final_reanalysis_\d{4}-\d{2}-\d{2}_v\d+',version):raise ValueError('Invalid version')
        base=(settings.lab_root.parent/'research_reanalysis').resolve();root=(base/version).resolve()
        if not root.is_relative_to(base):raise ValueError('Invalid package path')
        p=root/'LAB_RELEASE.json';check_hash(p,current['sha256']);manifest=json.loads(p.read_text(encoding='utf-8'))
        if manifest['status']!='verified' or manifest['version']!=version:raise ValueError('Unverified release')
        check_hash(root/'SOURCE_EVIDENCE_MANIFEST.json',manifest['source_manifest_sha256'])
        sources=json.loads((root/'SOURCE_EVIDENCE_MANIFEST.json').read_text(encoding='utf-8'))
        fingerprint=[]
        for entry in sources['sources']:
            source=Path(entry['path']).resolve()
            if not source.is_relative_to(settings.lab_root.parent.resolve()):raise ValueError('Source outside workspace')
            stat=source.stat();fingerprint.append((str(source),entry['sha256'],stat.st_size,stat.st_mtime_ns))
        check_sources(tuple(fingerprint))
        return root,manifest
    except HTTPException:raise
    except (OSError,KeyError,TypeError,ValueError) as exc:
        raise HTTPException(409,'Final reanalysis release or source evidence is missing or changed; no replacement analysis was run') from exc

def artifact(root,manifest,relative):
    if relative not in manifest['files']:raise HTTPException(404,'Unregistered reanalysis artifact')
    path=(root/relative).resolve()
    if not path.is_relative_to(root):raise HTTPException(403,'Invalid artifact path')
    check_hash(path,manifest['files'][relative]);return path

@router.get('/summary')
def summary():
    root,manifest=required()
    return json.loads(artifact(root,manifest,'artifacts/lab_summary.json').read_text(encoding='utf-8'))

@router.get('/pairs/{condition}')
def pairs(condition:str):
    root,manifest=required();s=json.loads(artifact(root,manifest,'artifacts/lab_summary.json').read_text(encoding='utf-8'))
    if condition not in s['conditions'] or condition=='reference_1.00':raise HTTPException(404,'No registered shifted condition')
    with artifact(root,manifest,'artifacts/paired_predictions.csv').open(newline='',encoding='utf-8') as stream:
        rows=[r for r in csv.DictReader(stream) if r['condition_id']==condition]
    for r in rows:
        for k in ['label','original_pred','shifted_pred']:r[k]=int(r[k])
        for k in ['original_score','shifted_score','score_difference']:r[k]=float(r[k])
    return {'condition':condition,'rows':rows,'threshold':s['threshold']}

@router.get('/artifact/{relative:path}')
def download(relative:str):
    root,manifest=required()
    if Path(relative).suffix.lower() not in {'.md','.csv','.json','.png','.svg'}:raise HTTPException(404,'Unsupported download')
    return FileResponse(artifact(root,manifest,relative),filename=Path(relative).name)
