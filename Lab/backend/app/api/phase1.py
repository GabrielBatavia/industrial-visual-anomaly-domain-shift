"""Read validated Phase 1 artifacts. No model imports or execution endpoints."""
import csv
import json
from pathlib import Path
import re
from fastapi import APIRouter, HTTPException
from fastapi.responses import FileResponse
from app.core.config import settings
from app.services.visual_evidence import check_hash

router=APIRouter(prefix="/api/phase1",tags=["research continuation"])
DOWNLOADS={"EXPERIMENT_PROTOCOL.yaml","EXPERIMENT_MATRIX.csv","BASELINE_RESULTS.csv","DOMAIN_SHIFT_RESULTS.csv","FEATURE_DRIFT_RESULTS.csv","PAIRED_FAILURE_ANALYSIS.csv","RESEARCH_FINDINGS.md","STATISTICAL_ANALYSIS.md","REPRODUCIBILITY_GUIDE.md","BASELINE_VERIFICATION.md","DATASET_PROTOCOL_VALIDATION.md","NEXT_PHASE_RECOMMENDATION.md"}


def release():
    pointer=settings.runtime_dir/"phase1_current.json"
    if not pointer.is_file(): return None
    try:
        current=json.loads(pointer.read_text(encoding="utf-8"))
        if not re.fullmatch(r"phase1_\d{4}-\d{2}-\d{2}_v\d+",current["version"]):
            raise ValueError("Invalid version")
        base=(settings.lab_root/"research_continuation").resolve()
        root=(base/current["version"]).resolve()
        if not root.is_relative_to(base): raise ValueError("Version escapes research workspace")
        path=root/"artifacts/release.json"
        check_hash(path,current["release_sha256"])
        data=json.loads(path.read_text(encoding="utf-8"))
        if data["status"]!="validated" or data["version"]!=current["version"]:
            raise ValueError("Unvalidated release")
        for relative,expected in data["source_hashes"].items():
            source=(settings.casting_root/relative).resolve()
            if not source.is_relative_to(settings.casting_root.resolve()): raise ValueError("Invalid source")
            check_hash(source,expected)
        verified_file(root,data,"artifacts/validation.json")
        return root,data
    except HTTPException: raise
    except (OSError,ValueError,KeyError,TypeError) as exc:
        raise HTTPException(409,"Phase 1 release unavailable or invalid; no substitute evidence was generated") from exc


def verified_file(root,manifest,relative):
    if relative not in manifest["files"]: raise HTTPException(404,"Unregistered Phase 1 artifact")
    path=(root/relative).resolve()
    if not path.is_relative_to(root): raise HTTPException(403,"Invalid artifact path")
    check_hash(path,manifest["files"][relative])
    return path


def required():
    loaded=release()
    if loaded is None: raise HTTPException(404,"No validated Phase 1 release")
    return loaded


@router.get("/summary")
def summary():
    loaded=release()
    if loaded is None: return {"available":False,"reason":"No validated analytical release. The website does not start experiments."}
    root,data=loaded
    return json.loads(verified_file(root,data,"artifacts/lab_summary.json").read_text(encoding="utf-8"))


@router.get("/condition/{condition_id}")
def condition(condition_id:str):
    root,data=required()
    summary=json.loads(verified_file(root,data,"artifacts/lab_summary.json").read_text(encoding="utf-8"))
    if condition_id not in {r["condition_id"] for r in summary["conditions"]}: raise HTTPException(404,"Condition is outside the validated historical protocol")
    path=verified_file(root,data,f"artifacts/condition_{condition_id}.json")
    return {"condition_id":condition_id,"rows":json.loads(path.read_text(encoding="utf-8"))}


@router.get("/provenance")
def provenance():
    root,data=required()
    return {"version":data["version"],"validation":data["validation"],"source_hashes":data["source_hashes"],"protocol":verified_file(root,data,"EXPERIMENT_PROTOCOL.yaml").read_text(encoding="utf-8"),"environment":json.loads(verified_file(root,data,"artifacts/extraction_environment.json").read_text(encoding="utf-8"))}


@router.get("/case/{case_id}")
def case(case_id:str):
    root,data=required()
    cases=json.loads(verified_file(root,data,"artifacts/cases.json").read_text(encoding="utf-8"))
    record=next((r for r in cases if r["case_id"]==case_id),None)
    if record is None: raise HTTPException(404,"No generated case panel for this identifier")
    return FileResponse(verified_file(root,data,"figures/"+record["figure"]),media_type="image/png")


@router.get("/file/{name}")
def download(name:str):
    if name not in DOWNLOADS: raise HTTPException(404,"This file is not part of the public local artifact registry")
    root,data=required()
    return FileResponse(verified_file(root,data,name),filename=name)
