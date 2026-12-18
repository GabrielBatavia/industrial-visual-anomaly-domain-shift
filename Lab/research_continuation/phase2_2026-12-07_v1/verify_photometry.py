"""Verify historical stimulus equivalence without detector evaluation."""
import ast
from PIL import Image
from common import *


def run():
    check_inputs()
    source = SOURCE/'scripts/run_exp003_illumination_shift.py'
    tree = ast.parse(source.read_text(encoding='utf-8'))
    nodes = [n for n in tree.body if isinstance(n,ast.FunctionDef) and n.name=='apply_illumination_shift']
    assert len(nodes)==1
    ns = {'np':np}
    exec(compile(ast.Module(body=nodes,type_ignores=[]),str(source),'exec'),ns)
    test,conditions,_ = inputs()
    max_floor_difference = 0
    pairs = 0
    for index,row in test.iterrows():
        with Image.open(SOURCE/row.relative_path) as im: original = np.asarray(im.convert('RGB'),dtype=np.uint8).astype(np.float32)/255
        for condition in conditions:
            family,param = condition.rsplit('_',1)
            expected = ns['apply_illumination_shift'](original,family,float(param))[0]
            actual,_,_,_,_ = pixels(original,condition)
            assert np.array_equal(actual,np.round(expected*255).astype(np.uint8)),(row.image_id,condition)
            pairs += 1
        for control,target in [('ctrl_ref_floor','reference_1.00'),('ctrl_b140_floor','brightness_1.40')]:
            delta = pixels(original,target)[0].astype(np.int16)-pixels(original,control)[0].astype(np.int16)
            assert delta.min()>=0 and delta.max()<=1
            max_floor_difference = max(max_floor_difference,int(delta.max()))
        if (index+1)%200==0: print(f'Photometric equivalence: {index+1}/870 images',flush=True)
    result = dict(historical_uint8_pairs_bitwise_equal=pairs,source_images=870,floor_max_level_difference=max_floor_difference,source_function='AST-isolated apply_illumination_shift; no top-level execution',source_sha256=digest(source),new_float_domain_input=False)
    json_out(ART/'photometric_bridge.json',result)
    print(json.dumps(result),flush=True)


if __name__=='__main__': run()
