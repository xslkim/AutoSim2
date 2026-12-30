"""Verify the public byte-exact sources. --install restores only missing working copies.
Local evidence, renderer caches and signed manifests belong to the private snapshot.
"""
import argparse
from hashlib import sha256
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
INDEX = Path(__file__).with_name("sources.json")
OUT = ROOT / "outputs/beijing_polish"


def under(base, name):
    path = (base / name).resolve()
    if not path.is_relative_to(base) or any(p == ".." for p in Path(name).parts):
        raise ValueError(name)
    return path


def restore(install=False, traffic_only=False, out=OUT):
    tasks = []
    known = set()
    for relative, path, expected in json.loads(INDEX.read_bytes()):
        if traffic_only and not relative.startswith("05/agent1/traffic-library/"):
            continue
        target = under(out, relative)
        src = under(ROOT, path)
        if target in known or sha256(src.read_bytes()).hexdigest() != expected:
            raise ValueError(path)
        known.add(target)
        if target.exists():
            if sha256(target.read_bytes()).hexdigest() != expected:
                raise FileExistsError(f"Keep local edits; source differs at {target}")
        else:
            tasks.append((target, src))
    if install:
        for path, src in tasks:
            path.parent.mkdir(parents=True, exist_ok=True)
            with path.open("xb") as f:
                f.write(src.read_bytes())
        # Keep the hash-pinned set available to acquire.py even without Internet.
        traffic = out / "05/agent1/traffic-library"
        cache = traffic / "sources/tevy.html"
        if not cache.exists():
            entries = json.loads((traffic / "catalogue.json").read_bytes())
            cache.parent.mkdir(parents=True, exist_ok=True)
            with cache.open("x", encoding="utf8") as f:
                json.dump({"models": list(entries.values())}, f, ensure_ascii=False)
    print(f"{len(known)} source entries verified; {len(tasks)} {'installed' if install else 'not present locally'}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--install", action="store_true")
    parser.add_argument("--traffic-only", action="store_true")
    args = parser.parse_args()
    restore(args.install, args.traffic_only)

