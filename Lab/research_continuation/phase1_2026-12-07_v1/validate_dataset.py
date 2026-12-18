"""Recheck decoded pixels and exhaustive primary pHash screening without importing audit side effects."""
import ast
import hashlib
import json
import numpy as np
import pandas as pd
from PIL import Image
import scipy.fftpack
from analysis import HERE, SOURCE, ART, digest, write_json

def main():
    source=SOURCE/'scripts/audit_dataset.py'
    tree=ast.parse(source.read_text(encoding='utf-8'))
    nodes=[n for n in tree.body if isinstance(n,ast.FunctionDef) and n.name=='compute_phash']
    namespace=dict(np=np,Image=Image,scipy=scipy)
    exec(compile(ast.Module(body=nodes,type_ignores=[]),str(source),'exec'),namespace)
    manifest=pd.read_csv(SOURCE/'data/manifests/dataset_manifest.csv')
    primary=manifest[manifest.dataset_collection=='casting_512x512']
    for row in primary.to_dict('records'):
        with Image.open(SOURCE/row['relative_path']) as image:
            assert hashlib.sha256(np.array(image).tobytes()).hexdigest()==row['decoded_pixel_hash']
            assert namespace['compute_phash'](np.asarray(image.convert('L')))==row['perceptual_hash']
    values=primary[['image_id','perceptual_hash']].to_dict('records')
    pairs=set()
    for i,a in enumerate(values):
        for b in values[i+1:]:
            if (int(a['perceptual_hash'],16)^int(b['perceptual_hash'],16)).bit_count()<=4:
                pairs.add(tuple(sorted([a['image_id'],b['image_id']])))
    saved=pd.read_csv(SOURCE/'outputs/data_audit/near_duplicate_candidates.csv')
    saved_pairs={tuple(sorted([r.image_id_1,r.image_id_2])) for r in saved.itertuples() if r.image_id_1 in set(primary.image_id) and r.image_id_2 in set(primary.image_id)}
    assert pairs==saved_pairs,(len(pairs),len(saved_pairs))
    write_json(ART/'dataset_recheck.json',dict(decoded_images_verified=len(primary),phashes_recomputed=len(primary),exhaustive_primary_pairs_screened=len(primary)*(len(primary)-1)//2,phash_distance_max=4,candidate_pairs=len(pairs),candidate_set_matches_saved=True,source_hashes={'scripts/audit_dataset.py':digest(source),'outputs/data_audit/near_duplicate_candidates.csv':digest(SOURCE/'outputs/data_audit/near_duplicate_candidates.csv')},limitation='pHash screening has false positives/negatives and does not establish physical identity'))
    print(json.dumps(json.loads((ART/'dataset_recheck.json').read_text())),flush=True)

if __name__=='__main__': main()
