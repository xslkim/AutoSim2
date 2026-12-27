"""Check emitted DistrictIR buffers, including precision loss at long distances."""
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
import json
import numpy as np
from beijing_city import OUT, save


def inspect(row):
    path = OUT / "mass"/ f'mass_{row["x"]}_{row["y"]}'
    section = json.loads((path/"section.json").read_bytes())
    assert section["stats"]["study_only"]
    assert row["cache"].split("/")[1] == section["stats"]["source_sha256"]
    totals = Counter()
    for batch in section["batches"]:
        with np.load(path / batch["file"], allow_pickle=False) as a:
            v = a["verts"].reshape(-1,3)
            ix = a["loops"]
            st = a["loop_starts"]
            count = a["loop_totals"]
            mats = a["mat_indices"]
            assert np.isfinite(v).all() and len(v)==batch["num_verts"]
            assert ix.min()>=0 and ix.max()<len(v)
            assert len(count)==batch["num_faces"] and len(st)==len(mats)==len(count)
            assert st[0]==0 and np.all(st[1:]==np.cumsum(count)[:-1]) and count.sum()==len(ix)
            assert mats.min()>=0 and mats.max()<len(section["materials"])
            assert np.isin(count,[3,4]).all()
            p,q,r = (v[ix[st+i]].astype(float) for i in range(3))
            cross = np.cross(q-p,r-p)
            totals["zero_area_faces"] += int(np.sum(~np.any(cross,axis=1)))
            totals["inverted_top_faces"] += int(np.sum((count==3)&(cross[:,2]<0)))
            totals["faces"] += len(count)
            totals["vertices"] += len(v)
    assert totals["faces"]==row["faces"]
    return totals


def main():
    data=json.loads((OUT/"mass.json").read_bytes())
    summary = Counter()
    flags=[]
    with ThreadPoolExecutor(4) as pool:
        for r,c in zip(data["index"],pool.map(inspect,data["index"])):
            summary.update(c)
            if c["zero_area_faces"] or c["inverted_top_faces"]:
                flags.append(dict(x=r["x"],y=r["y"],**c))
    assert summary["faces"]==data["faces"]
    report = dict(cache=data["cache"],checked=len(data["index"]),flagged=len(flags),**summary)
    save(OUT/"mass_check.json",dict(**report,review=flags))
    print(report)


if __name__=="__main__":
    main()
