"""Local-only versioned output paths shared by the Python builder and Blender."""
import re
from pathlib import Path


def review_root(root, tag=""):
    base = Path(root)/"outputs"/"beijing_local"
    if not tag:
        return base
    if not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9_-]{0,47}", tag):
        raise ValueError("Invalid local review name")
    target = base/"versions"/tag
    if target.resolve() != (Path(root)/"outputs").resolve()/"beijing_local"/"versions"/tag:
        raise ValueError("Unexpected local output link")
    return target
