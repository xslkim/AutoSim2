"""Report project data size without counting hard links twice. Read only.

Run python -B tools/project_space.py [--json]. Folder rows attribute shared
files to the first matching bucket. They do not predict savings from deletion.
"""
import argparse
import json
import os
from pathlib import Path
import stat


def size_reader():
    if os.name != "nt":
        return lambda path, info: getattr(info, "st_blocks", 0) * 512

    import ctypes
    read_size = ctypes.WinDLL("kernel32", use_last_error=True).GetCompressedFileSizeW
    read_size.argtypes = [ctypes.c_wchar_p, ctypes.POINTER(ctypes.c_ulong)]
    read_size.restype = ctypes.c_ulong

    def size(path, info):
        # Ordinary NTFS files return their unrounded logical length via this API.
        if not info.st_file_attributes & (stat.FILE_ATTRIBUTE_COMPRESSED | stat.FILE_ATTRIBUTE_SPARSE_FILE):
            return info.st_size
        high = ctypes.c_ulong()
        ctypes.set_last_error(0)
        low = read_size(str(path), ctypes.byref(high))
        if low == 0xFFFFFFFF and ctypes.get_last_error():
            raise ctypes.WinError(ctypes.get_last_error())
        return (high.value << 32) | low
    return size


def scan(root):
    read_size = size_reader()
    seen = set()
    buckets = {}
    counts = dict(files=0, unique_files=0, logical=0, unique_bytes=0)
    result = dict(root=str(root), totals=counts, buckets=buckets, skipped_links=0, errors=0, examples=[])

    def error(exc):
        result["errors"] += 1
        if len(result["examples"]) < 5:
            result["examples"].append(str(exc))

    def visit(folder, parts):
        with os.scandir(folder) as entries:
            for entry in sorted(entries, key=lambda x: x.name):
                try:
                    if (entry.is_symlink() or
                        getattr(entry.stat(follow_symlinks=False), "st_file_attributes", 0)
                            & stat.FILE_ATTRIBUTE_REPARSE_POINT):
                        result["skipped_links"] += 1
                        continue
                    if entry.is_dir(follow_symlinks=False):
                        visit(entry.path, parts + (entry.name,))
                        continue
                    if not entry.is_file(follow_symlinks=False):
                        continue
                    info = os.stat(entry.path, follow_symlinks=False)
                    key = (info.st_dev, info.st_ino) if info.st_ino else entry.path
                    label = "/".join(parts[:2]) if parts else "."
                    unique = key not in seen
                    size = read_size(entry.path, info) if unique else 0
                    seen.add(key)
                    bucket = buckets.setdefault(label, dict.fromkeys(counts, 0))
                    for row in (counts, bucket):
                        row["files"] += 1
                        row["logical"] += info.st_size
                        row["unique_files"] += int(unique)
                        row["unique_bytes"] += size
                except OSError as exc:
                    error(exc)
    visit(root, ())
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--json", action="store_true")
    args = parser.parse_args()
    info = scan(Path(__file__).resolve().parents[1])
    if args.json:
        print(json.dumps(info, ensure_ascii=False, indent=2))
    else:
        print("GiB · 文件数据量不含目录、簇尾及文件系统元数据。跨目录硬链接仅首次计入。")
        print("  去重及压缩后     按路径累计    文件数     范围")
        rows = sorted(info["buckets"].items(), key=lambda e: -e[1]["unique_bytes"])
        for name, row in [("工程合计", info["totals"]), *rows[:16]]:
            print(f"{row['unique_bytes']/2**30:12.3f}   {row['logical']/2**30:12.3f}   {row['files']:8d}     {name}")
        print(f"跳过链接或重解析点 {info['skipped_links']}，读取异常 {info['errors']}")
        for message in info["examples"]:
            print(message)
    return int(info["errors"] != 0)


if __name__ == "__main__":
    raise SystemExit(main())
