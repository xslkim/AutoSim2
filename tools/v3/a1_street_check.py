"""R04 preflight using the integrated R03 bikes. Only test the tree patch on copies."""
from pathlib import Path
from tempfile import TemporaryDirectory
import json
import shutil
import subprocess
import sys
import yaml

ROOT=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(ROOT/'src'))
from autosim2.citygen import builder
from autosim2.citygen.districts.beijing_assets import roads_streetscape as roads, street_life
from autosim2.citygen.districts import beijing

OUT=ROOT/'outputs/v3/r04/preflight'
DAY=ROOT/'outputs/a1/day'
TILE=Path('beijing/yizhuang_ronghua_01')
TREE=ROOT/'assets/street/A1-tree-v01/enable-sw01.patch'
MODULES=(roads,street_life,beijing)


def offline_load():
    # Only load project-local code. Keep original paths for kit lookups in the isolated process.
    with TemporaryDirectory(prefix='a1-preview-') as tmp:
        dst=Path(tmp)
        for module in MODULES:
            path=Path(module.__file__)
            f=dst/path.relative_to(ROOT)
            f.parent.mkdir(parents=True,exist_ok=True)
            shutil.copyfile(path,f)
        # R03 revised the bike implementation after applying the original patch.
        # The built scenes below check that the ten actors actually exist.
        cmd=['git','apply','--no-index']
        if subprocess.run(cmd+['--reverse','--check',str(TREE)],cwd=dst,capture_output=True).returncode==0:
            print('Already applied',TREE.name)
        else:
            subprocess.run(cmd+['--check',str(TREE)],cwd=dst,check=True)
            subprocess.run(cmd+[str(TREE)],cwd=dst,check=True)
        for module in MODULES:
            path=Path(module.__file__)
            src=(dst/path.relative_to(ROOT)).read_text('utf8')
            exec(compile(src,str(path),'exec'),module.__dict__)


def build(cfg,key,bikes,tree):
    work=OUT/key
    work.mkdir(exist_ok=True,parents=True)
    cfg=dict(cfg,a1_cycle_preview=bikes,a1_tree_preview=tree)
    spec=work/'test.yaml'
    spec.write_text(yaml.safe_dump(cfg,allow_unicode=True),encoding='utf8')
    builder.OUTPUTS_DIR=work
    scene,ir,_=builder.build_city_ir(spec)
    assert not scene.validate(),scene.validate()
    group=[a.id for a in scene.props if 'A1_Cycle' in a.tags]
    assert sorted(group)==[f'A1_cycle_{i:02d}' for i in range(10*int(bikes))],group
    trees=[a for a in scene.vegetation if a.id=='A1_tree_sw_01']
    assert len(trees)==int(bool(tree))
    assert len([a for a in scene.vegetation if a.id=='street_trees_rongjing'])==1
    for mesh in scene.custom_meshes:
        path=ir.parent/mesh.obj_path
        assert path.exists(),path
        if mesh.id.startswith('A1_'):
            with path.open(encoding='utf8') as obj:
                used={line.split()[1] for line in obj if line.startswith('usemtl ')}
            assert used==set(mesh.materials) and used<=scene.materials.keys(), (used,mesh.materials)
    for t in scene.textures:
        assert (ir.parent/t.path).is_file(),t
    if tree:
        assert trees[0].mesh_id==('A1_Scholar_LOD1' if tree=='mid' else 'A1_Scholar_LOD0')
        assert scene.materials['A1_wood'].roughness_texture_id=='a1_tree_rough'
        if tree=='mid':
            assert scene.materials['A1_frond'].masked and scene.materials['A1_frond'].two_sided
    if not tree:
        original=DAY/'city_ir'/TILE/'meshes/beijing_trees.obj'
        assert (ir.parent/'meshes/beijing_trees.obj').read_bytes()==original.read_bytes()
    result=dict(variant=key,cycle_count=10*int(bikes),trees=len(trees),meshes=len(scene.custom_meshes),
                textures=len(scene.textures),scene=ir.relative_to(ROOT).as_posix())
    print(result,flush=True)
    return result


if __name__=='__main__':
    cfg=yaml.safe_load((DAY/'resolved.yaml').read_text('utf8'))
    assert cfg['a1_finish']
    offline_load()
    report=[]
    for args in [('cycle_only',True,False),('cycle_mid',True,'mid'),('cycle_near',True,'near')]:
        report.append(build(cfg,*args))
    (OUT/'checks.json').write_text(json.dumps(report,indent=2)+'\n',encoding='utf8')
