"""Input verification, photometry and frozen-model control evaluations."""
import argparse
import ast
import hashlib
import importlib.util
import json
from datetime import datetime, timezone
import time
from common import *


def prepare():
    ART.mkdir(exist_ok=True)
    assert not (ART / 'input_manifest.json').exists(), 'Use a new version for changed definitions'
    old = json.loads((P1 / 'artifacts/release.json').read_text())
    for relative, sha in old['files'].items(): assert digest(P1 / relative) == sha, relative
    phase1 = {str(p.relative_to(P1)).replace('\\','/'): digest(p) for p in P1.rglob('*') if p.is_file() and '__pycache__' not in p.parts}
    sources = dict(old['source_hashes'])
    for relative in ['outputs/audit002/near_duplicate_review.csv', 'outputs/data_audit/near_duplicate_candidates.csv', 'independent_review/evidence/uncertainty.json', 'independent_review/tables/candidate_graph_summary.csv', 'references/REFERENCE_REGISTER.md']:
        sources[relative] = digest(SOURCE / relative)
    test, conditions, raw = inputs()
    assert raw.shape == (15,870,32,32) and np.isfinite(raw).all()
    for index, start in enumerate(range(0,870,32)):
        path = P1 / f'artifacts/batches/batch_{index:03d}.npz'
        receipt = json.loads(path.with_suffix('.receipt.json').read_text())
        assert digest(path) == receipt['npz_sha256']
        with np.load(path, allow_pickle=False) as batch:
            assert list(batch['image_ids']) == list(test.iloc[start:start+32].image_id)
            assert list(batch['conditions']) == conditions
            assert np.array_equal(batch['raw_distances'], raw[:,start:start+32])
    for row in test.to_dict('records'): assert digest(SOURCE / row['relative_path']) == row['sha256']
    json_out(ART / 'input_manifest.json', dict(created_utc=datetime.now(timezone.utc).isoformat(), phase1_files=phase1,
        source_hashes=sources, protocol_sha256=digest(HERE / 'PHASE2_RESEARCH_PROTOCOL.yaml'), control_code_sha256=digest(HERE / 'common.py'),
        test_image_hashes=dict(zip(test.image_id,test.sha256)), batch_arrays_bitwise_verified=28, conditions=conditions, controls=CONTROLS))
    print(json.dumps(dict(stage='prepared', phase1_files=len(phase1), batches=28, test_images=870)), flush=True)


def luma(image):
    rgb = np.asarray(image, dtype=np.float32)/255
    return rgb @ np.asarray([.299,.587,.114],dtype=np.float32)


def structure(a):
    import cv2
    mean = cv2.boxFilter(a, -1, (7,7))
    local = np.sqrt(np.maximum(0, cv2.boxFilter(a*a,-1,(7,7))-mean*mean))
    grad = np.hypot(cv2.Sobel(a,-1,1,0,ksize=3)/8,cv2.Sobel(a,-1,0,1,ksize=3)/8)
    return local, grad


def ssim(a,b):
    import cv2
    blur = lambda x: cv2.GaussianBlur(x,(11,11),1.5)
    ma, mb = blur(a), blur(b)
    va, vb, cov = blur(a*a)-ma*ma, blur(b*b)-mb*mb, blur(a*b)-ma*mb
    return float((((2*ma*mb+.01**2)*(2*cov+.03**2))/((ma*ma+mb*mb+.01**2)*(va+vb+.03**2))).mean())


def tile(a):
    assert a.shape == (256,256)
    return a.reshape(32,8,32,8).mean((1,3))


def photometry():
    from PIL import Image
    check_inputs()
    test, historical, _ = inputs()
    conditions = historical+list(CONTROLS)
    rows = []
    started = time.perf_counter()
    for n,row in enumerate(test.to_dict('records')):
        with Image.open(SOURCE / row['relative_path']) as im: original8 = np.asarray(im.convert('RGB'))
        original = original8.astype(np.float32)/255
        base = luma(Image.fromarray(original8).resize((256,256),Image.Resampling.BILINEAR))
        local0, grad0 = structure(base)
        cache = {}
        for condition in conditions:
            image8, bounded, raw, param, hard = pixels(original,condition)
            image = Image.fromarray(image8).resize((256,256),Image.Resampling.BILINEAR)
            lum = luma(image)
            local, grad = structure(lum)
            saturated = (image8 == 255) & (original8 != 255)
            new_low = (image8 == 0) & (original8 != 0)
            sat256 = np.asarray(Image.fromarray((saturated.any(2)*255).astype(np.uint8)).resize((256,256),Image.Resampling.BOX), dtype=np.float32)/255
            sat_tiles = tile(sat256)
            loss = tile(np.maximum(grad0-grad,0))
            r = dict(image_id=row['image_id'],condition_id=condition,numeric_label=row['numeric_label'], parameter=param,
                raw_rgb_mean=float(bounded.mean()),raw_rgb_std=float(bounded.std()),pre_boundary_low=float((raw<0).mean()),pre_boundary_high=float((raw>1).mean()),
                hard_clip_low=float((raw<0).mean()) if hard else 0.,hard_clip_high=float((raw>1).mean()) if hard else 0.,
                newly_saturated_high=float(saturated.mean()),newly_saturated_low=float(new_low.mean()),
                model_luma_mean=float(lum.mean()),model_luma_std=float(lum.std()),model_luma_p05=float(np.quantile(lum,.05)),model_luma_median=float(np.median(lum)),model_luma_p95=float(np.quantile(lum,.95)),
                local_std_mean=float(local.mean()),local_std_ratio=float(local.mean()/local0.mean()),gradient_mean=float(grad.mean()),gradient_ratio=float(grad.mean()/grad0.mean()),ssim=ssim(base,lum),
                quantization_mae=float(np.abs(image8.astype(np.float32)/255-bounded).mean()),saturation_tile_max=float(sat_tiles.max()),
                saturated_tile_fraction=float((sat_tiles>0).mean()),gradient_loss_tile_fraction=float((tile(grad)<.5*tile(grad0)).mean()),
                gradient_loss_top10_share=float(np.sort(loss.ravel())[-103:].sum()/loss.sum()) if loss.sum()>0 else 0.,
                model_luma_mean_delta=float(lum.mean()-base.mean()),model_luma_std_delta=float(lum.std()-base.std()))
            cache[condition] = r
            if condition in CONTROLS:
                target = cache[CONTROLS[condition]]
                r.update(matched_target=CONTROLS[condition],raw_mean_residual=r['raw_rgb_mean']-target['raw_rgb_mean'],model_mean_residual=r['model_luma_mean']-target['model_luma_mean'],model_std_residual=r['model_luma_std']-target['model_luma_std'])
            rows.append(r)
        if (n+1)%50 == 0: print(json.dumps(dict(stage='photometry',images=n+1,total=870,elapsed_s=round(time.perf_counter()-started,1))),flush=True)
    table(ART / 'photometry.csv',rows)
    print(json.dumps(dict(stage='photometry_complete',rows=len(rows))),flush=True)


def infer():
    import torch
    import torch.nn.functional as F
    import torchvision
    from torchvision import transforms
    from torch.utils.data import Dataset
    from PIL import Image
    import cv2
    manifest = check_inputs()
    torch.set_num_threads(4)
    torch.manual_seed(42)
    np.random.seed(42)
    assert torch.cuda.is_available()
    cache = LAB / 'runtime/visualizations/torch/hub'
    weights = cache / 'checkpoints/wide_resnet50_2-95faca4d.pth'
    assert digest(weights) == '95faca4d11227dddf8633dbb5ff6c8a9003c1aa5b8945c73834b8007b10950b8'
    torch.hub.set_dir(str(cache))
    def blocked(*args, **kwargs): raise RuntimeError('Downloads disabled')
    torch.hub.download_url_to_file = blocked
    checkpoint = torch.load(SOURCE / 'experiments/001_patchcore_baseline/checkpoints/patchcore_model.pt',map_location='cpu',weights_only=True)
    bank = checkpoint['memory_bank'].contiguous()
    assert hashlib.sha256(bank.numpy().tobytes()).hexdigest() == 'aeeb755bbfa1df5c5ef187525588a9a41e85eee836735f35e4430a95c881cc31'
    spec = importlib.util.spec_from_file_location('phase2_frozen_original',SOURCE / 'src/models/patchcore.py')
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    model = module.PatchCore(device=torch.device('cuda'))
    model.memory_bank = bank.cuda()
    model.eval()
    assert all(not p.requires_grad for p in model.parameters())
    ns = dict(np=np,torch=torch,F=F,Image=Image,transforms=transforms,Dataset=Dataset,pd=pd,cv2=cv2,PatchCore=module.PatchCore)
    source = SOURCE / 'scripts/run_exp003_illumination_shift.py'
    names = {'apply_illumination_shift','ssim_cv2_01','ShiftedTestDataset','score_batch_fast'}
    tree = ast.parse(source.read_text(encoding='utf-8'))
    nodes = [n for n in tree.body if isinstance(n,(ast.FunctionDef,ast.ClassDef)) and n.name in names]
    assert {n.name for n in nodes} == names
    exec(compile(ast.Module(body=nodes,type_ignores=[]),str(source),'exec'),ns)
    tf = transforms.Compose([transforms.Resize((256,256),interpolation=transforms.InterpolationMode.BILINEAR),transforms.ToTensor(),transforms.Normalize([.485,.456,.406],[.229,.224,.225])])
    test, _, historical = inputs()
    capture = {}
    extract = model.extract_patch_features
    def features(x):
        result = extract(x)
        capture.update(patch=result[0],layer2=model.features['layer2'],layer3=model.features['layer3'])
        return result
    model.extract_patch_features = features
    shards = ART / 'controls'
    shards.mkdir(exist_ok=True)
    started = time.perf_counter()
    for start in range(0,870,32):
        index = start//32
        out = shards / f'batch_{index:03d}.npz'
        receipt_path = out.with_suffix('.receipt.json')
        if out.exists() and receipt_path.exists():
            receipt = json.loads(receipt_path.read_text())
            assert digest(out) == receipt['npz_sha256'] and digest(out.with_suffix('.csv')) == receipt['csv_sha256']
            assert receipt['protocol_sha256'] == manifest['protocol_sha256'] and receipt['extractor_sha256'] == digest(__file__)
            continue
        batch = test.iloc[start:start+32].reset_index(drop=True)
        originals = []
        for row in batch.to_dict('records'):
            with Image.open(SOURCE / row['relative_path']) as im: originals.append(np.asarray(im.convert('RGB'),dtype=np.uint8).astype(np.float32)/255)
        ds = ns['ShiftedTestDataset'](originals,batch,'reference',1.)
        x = torch.stack([tf(Image.fromarray(pixels(im,'reference_1.00')[0])) for im in originals])
        assert torch.equal(x,torch.stack([ds[i]['image'] for i in range(len(batch))]))
        with torch.inference_mode():
            base_scores, base_raw = ns['score_batch_fast'](model,x)
            base = {key: value.detach().clone() for key,value in capture.items()}
        bridge_error = float(np.max(np.abs(base_raw-historical[0,start:start+32])))
        assert bridge_error <= 1e-6, bridge_error
        assert np.array_equal(base_scores >= TAU,historical[0,start:start+32].max((1,2)) >= TAU)
        arrays, records = [], []
        for condition in CONTROLS:
            x = torch.stack([tf(Image.fromarray(pixels(im,condition)[0])) for im in originals])
            with torch.inference_mode():
                scores, raw = ns['score_batch_fast'](model,x)
                drift = {}
                for key,value in capture.items():
                    a,b = base[key],value
                    if key == 'patch':
                        distance = torch.linalg.vector_norm(b-a,dim=-1)
                    else:
                        distance = torch.linalg.vector_norm(b-a,dim=1).flatten(1)
                    drift[key+'_l2_mean'] = distance.mean(1).cpu().numpy()
                    drift[key+'_relative_frobenius'] = torch.sqrt((b-a).square().flatten(1).sum(1)/a.square().flatten(1).sum(1)).cpu().numpy()
            arrays.append(raw)
            for i,row in batch.iterrows():
                records.append(dict(image_id=row.image_id,condition_id=condition,numeric_label=int(row.numeric_label),score=float(scores[i]),**{k:float(v[i]) for k,v in drift.items()}))
        np.savez_compressed(out,image_ids=batch.image_id.to_numpy(dtype=str),conditions=np.asarray(list(CONTROLS)),raw_distances=np.stack(arrays))
        table(out.with_suffix('.csv'),records)
        json_out(receipt_path,dict(npz_sha256=digest(out),csv_sha256=digest(out.with_suffix('.csv')),protocol_sha256=manifest['protocol_sha256'],control_code_sha256=manifest['control_code_sha256'],extractor_sha256=digest(__file__),input_manifest_sha256=digest(ART/'input_manifest.json'),bridge_tensor_bitwise_equal=True,bridge_map_max_error=bridge_error,images=len(batch),evaluations=len(batch)*6))
        print(json.dumps(dict(stage='control_inference',images=start+len(batch),total=870,controls=6,elapsed_s=round(time.perf_counter()-started,1),bridge_error=bridge_error)),flush=True)
    json_out(ART / 'environment.json',dict(python=sys.version,torch=torch.__version__,torchvision=torchvision.__version__,numpy=np.__version__,device=torch.cuda.get_device_name(0),cuda=torch.version.cuda,batch=32,chunk=2048,weights_sha256=digest(weights),memory_bytes_sha256=hashlib.sha256(bank.numpy().tobytes()).hexdigest(),extractor_sha256=digest(__file__),controls=list(CONTROLS),model_mode='eval, inference_mode, float32, no autocast',downloads='disabled'))


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('stage',choices=['prepare','photometry','infer'])
    globals()[parser.parse_args().stage]()
