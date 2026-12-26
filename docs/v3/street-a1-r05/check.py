"""Offline R05 capture manifest QA. Reads only the local batch. Never contacts a map service."""
import argparse
import csv
from hashlib import sha256
from pathlib import Path
import sys

from PIL import Image

FIRST = tuple(f"S{i:02d}" for i in range(1, 7))
EXPECTED = {f"S{i:02d}": "first" if i<7 else "extra" for i in range(1, 13)}
FOLDER = {"ok": "", "candidate": "candidates/"}
NO_FILE = {"view_only", "blocked", "missing"}
REQUIRED = set("shot stage target status file source locator usage capture_date group position direction evidence note".split())


def check(batch, first=False):
    issues, notes = [], []
    with (batch / "manifest.csv").open(encoding="utf-8-sig", newline="") as f:
        reader = csv.DictReader(f)
        if set(reader.fieldnames or []) != REQUIRED or len(reader.fieldnames) != len(REQUIRED):
            raise ValueError("请使用原 14 列清单模板")
        rows = list(reader)
    if len(rows) != len(EXPECTED) or {r["shot"] for r in rows} != set(EXPECTED):
        raise ValueError("需要完整保留 12 行机位，无重复、无漏项")
    records = {}
    digests = {}
    used = set()
    for row in rows:
        if None in row or None in row.values():
            raise ValueError("列数错误，请检查 CSV 引号")
        r = {k: v.strip() for k, v in row.items()}
        shot, status, file = r["shot"], r["status"], r["file"]
        records[shot] = r
        if r["stage"] != EXPECTED[shot]:
            issues.append(shot + " 批次类型被修改")
        if status == "todo" and first and shot not in FIRST and not file:
            continue
        if status in NO_FILE:
            if file or not r["note"]:
                issues.append(shot + " 无图行应清空 file 并说明原因")
            if status == "view_only" and not (r["source"] and r["locator"]):
                issues.append(shot + " 仅在线查看的来源需注明检索路径")
            continue
        if status not in FOLDER:
            issues.append(shot + " 状态不符合要求或未登记")
            continue
        for key in ("source", "locator", "usage", "capture_date", "group", "position", "direction", "evidence"):
            if not r[key] or (key in ("source","usage","group","position","evidence")
                              and r[key].casefold() in {"unknown", "未知", "待定", "无"}):
                issues.append(shot + " 缺少有效 " + key)
        if status == "candidate" and not r["note"]:
            issues.append(shot + " 候选图需记录局限")
        permitted = {FOLDER[status] + shot + ext for ext in (".png", ".jpg", ".jpeg")}
        if file not in permitted:
            issues.append(shot + " 文件名或相对目录错误")
            continue
        path = batch / file
        if (not path.is_file() or path.is_symlink() or path.parent.is_symlink()
                or path.resolve().parent != path.parent):
            issues.append(shot + " 找不到本地原图或文件指向其他目录")
            continue
        used.add(file)
        try:
            with Image.open(path) as im:
                if im.format != ("PNG" if path.suffix == ".png" else "JPEG"):
                    issues.append(shot + " 扩展名与原图格式不符")
                if im.width < 1280 or im.height < 720 or im.width <= im.height:
                    notes.append(shot + " 请人工确认分辨率和画面可读性")
                im.verify()
            digest = sha256(path.read_bytes()).hexdigest()
            if digest in digests:
                issues.append(shot + " 与 " + digests[digest] + " 文件完全重复")
            digests[digest] = shot
        except (OSError, SyntaxError, ValueError, Image.DecompressionBombError):
            issues.append(shot + " 图片无法通过完整性校验")
    points = {records[s]["position"].casefold() for s in FIRST if records[s]["status"] == "ok"}
    if len(points) < 3:
        notes.append("首批少于三个有效站位，请在报告说明限制，按部分交付处理")
    if not first:
        for sub in ("", "candidates"):
            root = batch / sub
            if root.is_symlink() or root.resolve() != root:
                issues.append("不允许使用链接目录")
                continue
            if not root.is_dir():
                continue
            for path in root.iterdir():
                if path.is_file() and path.suffix.lower() in (
                        ".png", ".jpeg", ".jpg", ".heif", ".heic", ".webp", ".mp4", ".mov", ".mkv",
                        ".m4v", ".webm", ".mts", ".avi") and path.relative_to(batch).as_posix() not in used:
                    issues.append("批次中存在未登记媒体，请移出或登记")
        if not (batch / "report.md").is_file():
            issues.append("缺少 report.md")
    n = sum(records[s]["status"] == "ok" for s in FIRST)
    print("首批登记可用", str(n) + "/6", " ".join(s + "=" + records[s]["status"] for s in FIRST))
    for m in notes:
        print("提示", m)
    for m in issues:
        print("需修正", m)
    if issues:
        return 1
    print("清单检查通过。仍需人工确认图源授权、地点、视差和遮挡。")
    return 0


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--batch", required=True, type=Path)
    parser.add_argument("--first", action="store_true", help="Allow todo rows outside the first six shots")
    args = parser.parse_args()
    try:
        sys.exit(check(args.batch.resolve(), args.first))
    except (OSError, ValueError, csv.Error) as error:
        print("清单读取失败", type(error).__name__, str(error) if isinstance(error, ValueError) else "")
        sys.exit(2)
