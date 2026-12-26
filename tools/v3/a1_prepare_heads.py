"""Recreate the small, clothed commuter head assets from a local MPFB data folder.

Use the upstream revision and filenames recorded in assets/street/A1-head-v01.
Input is the MPFB data directory; only the head and upper neck are exported.
"""
from pathlib import Path
import argparse
import gzip
import numpy as np

ROOT = Path(__file__).resolve().parents[2]


def load_body(source):
    vertices,groups=[],{}
    for line in source.read_text(encoding="utf-8").splitlines():
        if line.startswith("v "):
            vertices.append([float(x) for x in line.split()[1:4]])
        elif line.startswith("g "):
            key=line.split()[1]
            groups[key]=[]
        elif line.startswith("f "):
            groups[key].append([int(x.split("/")[0])-1 for x in line.split()[1:]])
    return np.array(vertices),groups


def generate(source, dest):
    base,groups=load_body(source/"3dobjs/base.obj")
    mesh=np.array(groups["body"])
    dest.mkdir(parents=True,exist_ok=True)
    for i,(sex,age) in enumerate((("male",.31),("female",.17),("male",.05))):
        vertices=base.copy()
        for name,strength in (("young",1.-age),("old",age)):
            f=source/"targets/macrodetails"/f"asian-{sex}-{name}.target.gz"
            with gzip.open(f,"rt",encoding="utf-8") as fh:
                delta=np.loadtxt(fh)
            vertices[delta[:,0].astype(int)] += strength*delta[:,1:]
        eye=vertices[np.array(groups["joint-l-eye"])].mean(axis=(0,1))
        selected=mesh[(vertices[mesh][:,:,1]-eye[1]).min(axis=1)>-1.40]
        idx,quads=np.unique(selected,return_inverse=True)
        scale=.100 if sex=="male" else .104
        def local(vec):
            return (vec[...,[2,0,1]]-[eye[2],0,eye[1]])*scale+[.091,0.,.667]
        np.savez_compressed(dest/f"head_{i}.npz",xyz=local(vertices[idx]).astype("f4"),
                            face=quads.reshape(-1,4).astype("i4"),eye=local(eye))


if __name__=="__main__":
    parser=argparse.ArgumentParser()
    parser.add_argument("source",type=Path)
    parser.add_argument("--out",type=Path,default=ROOT/"assets/street/A1-head-v01")
    args=parser.parse_args()
    generate(args.source,args.out)
