"""Independent F01 cross-section adjustment. Does not publish or replace BJ09."""
import sys,subprocess
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"tools"))
import beijing_bj09_trial as trial

if __name__=="__main__":
    trial.OUT=trial.OUT/"corridor"
    trial.OUT.mkdir(parents=True,exist_ok=True)
    if "--" in sys.argv:
        trial.detail("nanyuan")
    else:
        import beijing_bj09 as b
        with b.q.one_process():
            trial.build_trial("nanyuan-brt")
            with (trial.OUT/"blender.log").open("w") as log:
                subprocess.run([b.q.BLENDER,"-b","--factory-startup","--python-exit-code","1","--python",__file__,"--","nanyuan"],
                               cwd=trial.ROOT,stdout=log,stderr=subprocess.STDOUT,timeout=480,check=True)
