"""Reconstruct candidate components and inspect available acquisition metadata."""
from collections import Counter
from PIL import Image
from common import *


def run():
    check_inputs()
    manifest = pd.read_csv(SOURCE/'data/manifests/dataset_manifest.csv')
    primary = manifest[manifest.dataset_collection=='casting_512x512']
    ids = set(primary.image_id)
    splits = pd.concat([pd.read_csv(SOURCE/f'data/splits/{s}.csv').assign(split=s) for s in ['train','validation','test']]).set_index('image_id')
    reviewed = pd.read_csv(SOURCE/'outputs/audit002/near_duplicate_review.csv')
    candidates = pd.read_csv(SOURCE/'outputs/data_audit/near_duplicate_candidates.csv')
    membership = pd.read_csv(SOURCE/'independent_review/tables/candidate_graph_membership.csv')
    assert len(reviewed)==len(candidates)==772
    assert all(set(reviewed[k])<=ids for k in ['image_id_1','image_id_2'])
    summaries,rows = [],[]
    for graph,edges in [('all_phash_candidates',reviewed),('strong_candidates',reviewed[reviewed.classification=='Strong candidate for repeated capture of the same component'])]:
        parent = {i:i for i in ids}
        def find(i):
            while parent[i]!=i:
                parent[i] = parent[parent[i]]
                i = parent[i]
            return i
        for r in edges.itertuples():
            a,b = find(r.image_id_1),find(r.image_id_2)
            parent[max(a,b)] = min(a,b)
        groups = {}
        for i in sorted(ids): groups.setdefault(find(i),[]).append(i)
        original = membership[membership.graph==graph].set_index('image_id')
        test_ids = set(splits[splits.split=='test'].index)
        assert set(original.index)==test_ids
        expected_sets = {frozenset(g.image_id) for _,g in original.reset_index().groupby('component')}
        assert expected_sets == {frozenset(set(g)&test_ids) for g in groups.values() if set(g)&test_ids}
        for representative,images in groups.items():
            train = any(splits.loc[i,'split']=='train' for i in images)
            crosssplit = len({splits.loc[i,'split'] for i in images})>1
            for i in images:
                if i in original.index:
                    assert bool(original.loc[i,'connected_to_train'])==train
                    assert int(original.loc[i,'component_size'])==len(images)
                rows.append(dict(graph=graph,image_id=i,component=representative,size=len(images),connected_to_train=train,cross_split_component=crosssplit,split=splits.loc[i,'split'],numeric_label=int(splits.loc[i,'numeric_label'])))
        selected = pd.DataFrame([r for r in rows if r['graph']==graph])
        normal_test = selected[(selected.split=='test')&(selected.numeric_label==0)]
        summaries.append(dict(graph=graph,edges=len(edges),components=len(groups),nontrivial_components=sum(len(g)>1 for g in groups.values()),largest_component=max(map(len,groups.values())),cross_split_components=int(selected[selected.cross_split_component].component.nunique()),cross_split_edges=int(edges.is_cross_split.sum()),train_test_edges=int(edges.is_train_test.sum()),cross_label_edges=int(edges.is_cross_label.sum()),train_connected_test=int(((selected.split=='test')&selected.connected_to_train).sum()),train_connected_normal_test=int(((selected.split=='test')&(selected.numeric_label==0)&selected.connected_to_train).sum()),normal_test_groups=int(normal_test.component.nunique())))
    table(ART/'verified_candidate_membership.csv',rows)
    table(ART/'dependence_summary.csv',summaries)
    metadata = []
    info_counts = Counter()
    for r in primary.itertuples():
        with Image.open(SOURCE/r.relative_path) as im:
            exif = im.getexif()
            info_counts.update(im.info.keys())
            metadata.append(dict(image_id=r.image_id,format=im.format,exif_entries=len(exif),has_camera_make=271 in exif,has_camera_model=272 in exif,has_datetime=306 in exif,has_datetime_original=36867 in exif,has_body_serial=42033 in exif,info_keys=';'.join(sorted(im.info))))
    table(ART/'acquisition_metadata.csv',metadata)
    inspected = ['docs/DATASET_SOURCE.md','independent_review/reports/INDEPENDENT_SCIENTIFIC_REVIEW_ID.md','independent_review/reports/RESEARCH_GAP_REVIEW_ID.md','data/manifests/download_manifest.json','outputs/audit002/kaggle_metadata_evidence.json']
    json_out(ART/'dependence_validation.json',dict(primary_images=len(primary),graph_membership_sets_equal=True,summary=summaries,manifest_columns=list(manifest.columns),exif_nonempty=sum(r['exif_entries']>0 for r in metadata),info_key_counts=dict(info_counts),source_hashes={p:digest(SOURCE/p) for p in inspected},external_source=dict(url='https://github.com/orail-inha/Casting-impeller-dataset',access_date='2026-12-07',finding='README identifies the same Kaggle source and pixel annotations; no new images acquired; not established independent'),limits='File names, pixel hashes and candidate components are not physical serial IDs. Missing EXIF cannot prove that capture metadata never existed.'))
    print(json.dumps(dict(stage='dependence',summaries=summaries,images=len(metadata),exif_nonempty=sum(r['exif_entries']>0 for r in metadata))),flush=True)


if __name__=='__main__': run()
