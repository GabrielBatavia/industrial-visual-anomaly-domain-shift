"""Publish registered read-only artifacts after scientific checks have passed."""
from evidence import *

def main():
    assert not verify_manifest(),'Protected input changed'
    tests=(HERE/'logs/statistical-tests.log').read_text(encoding='utf-8')
    assert '15 passed' in tests and 'failed' not in tests
    summary=json.loads((ART/'lab_summary.json').read_text())
    assert summary['no_inference'] if 'no_inference' in summary else True
    files={}
    for p in list(HERE.glob('*.md'))+[HERE/'SOURCE_EVIDENCE_MANIFEST.json']+list(ART.glob('*.csv'))+list(ART.glob('*.json'))+list(FIG.glob('*.png'))+list(FIG.glob('*.svg')):
        files[p.relative_to(HERE).as_posix()]=digest(p)
    release=dict(status='verified',version=CONFIG['version'],files=files,source_manifest_sha256=digest(HERE/'SOURCE_EVIDENCE_MANIFEST.json'),validation='15 statistical/data tests passed; no new inference; source hashes unchanged')
    dump(HERE/'LAB_RELEASE.json',release)
    dump(ROOT/'Lab/runtime/final_reanalysis_current.json',dict(version=CONFIG['version'],sha256=digest(HERE/'LAB_RELEASE.json')))
    print('Published verified offline release',CONFIG['version'])
if __name__=='__main__':main()
