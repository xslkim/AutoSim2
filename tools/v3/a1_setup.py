"""Restore the A1 kit from its CC0 manifests without copying private evidence."""
from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path
import shutil
from tempfile import TemporaryDirectory
from urllib.parse import urlsplit
from urllib.request import Request, urlopen

ROOT = Path(__file__).resolve().parents[2]


def restore(folder: Path, item: dict, check: bool) -> None:
    name = item["name"]
    url = item.get("download_url") or item["url"]
    parsed = urlsplit(url)
    if (Path(name).name != name or parsed.scheme != "https"
            or parsed.netloc != "dl.polyhaven.org"
            or not parsed.path.startswith("/file/ph-assets/Textures/")
            or Path(parsed.path).name != name):
        raise ValueError(f"Invalid texture entry {name}")
    dest = folder / name

    def verify(path: Path):
        with path.open("rb") as stream:
            actual = hashlib.file_digest(stream, "sha256").hexdigest()
        if actual != item["sha256"]:
            raise ValueError(f"Unexpected SHA-256 for {path}. Existing files are left in place.")

    if check or dest.exists():
        verify(dest)
        return
    print(f"Fetching {name}", flush=True)
    with TemporaryDirectory(dir=folder) as tmp:
        download = Path(tmp) / name
        req = Request(url, headers={"User-Agent": "AutoSim2/0.1 (A1 material setup)"})
        with urlopen(req, timeout=90) as source, download.open("xb") as output:
            shutil.copyfileobj(source, output)
        verify(download)
        if dest.exists():
            verify(dest)
        else:
            download.rename(dest)


def setup(root: Path, check=False) -> None:
    total = 0
    for pack in ("M1-v01", "M2-v01"):
        kit = root / "assets/materials" / pack
        spec = json.loads((kit / "manifest.json").read_bytes())
        for material in spec["materials"]:
            for item in material["files"]:
                restore(kit, item, check)
                total += 1
        marker = kit / "READY"
        if not marker.exists():
            if check:
                raise FileNotFoundError(marker)
            marker.touch(exist_ok=False)
    bark = root / "assets/street/A1-tree-v01/textures"
    for item in json.loads((bark / "source.json").read_bytes())["files"]:
        restore(bark, item, check)
        total += 1
    config = root / "ue/AutoSim2City/Config"
    local = config / "DefaultEngine.ini"
    if not local.exists():
        if check:
            raise FileNotFoundError(local)
        with local.open("xb") as stream:
            stream.write((config / "DefaultEngine.example.ini").read_bytes())
    print(f"A1 ready. Verified {total} textures. Engine config present.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="Offline check only. Do not write anything.")
    setup(ROOT, parser.parse_args().check)
