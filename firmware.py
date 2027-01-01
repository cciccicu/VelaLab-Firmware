"""Fetch or verify selected VelaLab full OTA packages. Python 3.10+."""
import argparse
import hashlib
import json
from http.client import HTTPException
import sys
import tempfile
from concurrent.futures import ThreadPoolExecutor
from contextlib import closing
from pathlib import Path
from urllib.request import urlopen

ROOT = Path(__file__).resolve().parent


def check(src, sha, size, dest=None):
    digest = hashlib.sha256()
    length = 0
    while block := src.read(1024 * 1024):
        length += len(block)
        digest.update(block)
        if dest:
            dest.write(block)
    if length != size or digest.hexdigest() != sha:
        raise ValueError(f"文件不匹配，实际 {length} B，SHA-256 {digest.hexdigest()}")


def store(sha, package, args):
    sources = package["sources"]
    path = args.directory / sources[0].rsplit("/", 1)[1]
    size = package["bytes"]
    try:
        if path.exists() or args.command == "verify":
            with path.open("rb") as src:
                check(src, sha, size)
            return True, f"已校验 {path.name}"
        source = None
        if args.cache:
            for url in sources:
                cached = args.cache / url.rsplit("/", 1)[1]
                if cached.is_file():
                    source = cached
                    break
        with closing(source.open("rb") if source else urlopen(sources[0], timeout=90)) as src:
            tmp = tempfile.NamedTemporaryFile(dir=args.directory, suffix=".part", delete=False)
            part = Path(tmp.name)
            try:
                with tmp:
                    check(src, sha, size, tmp)
                part.replace(path)
            finally:
                part.unlink(missing_ok=True)
        return True, f"{'已导入' if source else '已下载'} {path.name}"
    except (ValueError, OSError, HTTPException) as exc:
        return False, f"失败 {path.name}  {exc}"


def main():
    parser = argparse.ArgumentParser(description="按板型归档 VelaLab 原厂全量固件")
    parser.add_argument("command", choices=["list", "fetch", "verify"])
    parser.add_argument("targets", nargs="*", metavar="板型[@版本]")
    parser.add_argument("--all", action="store_true", help="包含所有板型和固件版本")
    parser.add_argument("--directory", type=Path, default=ROOT / "archive", help="本地存档目录")
    parser.add_argument("--cache", type=Path, help="从 VelaLab 缓存导入已有包，缺少时才下载")
    parser.add_argument("--jobs", type=int, default=2, help="同时处理的文件数")
    args = parser.parse_args()
    catalog = json.loads((ROOT / "catalog.json").read_text(encoding="utf8"))
    devices, packages = catalog["devices"], catalog["packages"]
    if args.jobs < 1 or (args.all and args.targets):
        parser.error("请指定正数并发，--all 和板型二选一")
    if args.command != "list" and not args.all and not args.targets:
        parser.error("请指定板型、板型@版本，或显式使用 --all")
    selected = {}
    for target in args.targets or devices:
        board, sep, version = target.partition("@")
        dev = devices.get(board)
        if not dev or (sep and version not in dev["versions"]):
            parser.error(f"未收录 {target}")
        versions = dev["versions"] if not sep and (args.all or args.command == "list") else [version or dev["default"]]
        for v in versions:
            entry = dev["versions"][v]
            sha = entry["sha256"]
            selected[sha] = packages[sha]
            if args.command == "list":
                star = "*" if dev["default"] == v else " "
                label = "标准版" if dev["primary"] == board else "同系列 " + dev["primary"]
                note = {None: "", "no_service": "无快应用服务", "launch_crash": "快应用启动崩溃",
                        "limited_launcher": "原厂界面无法启动第三方快应用"}[entry["quick_app_note"]]
                print(f"{star} {board}@{v:<12} {label}  {dev['name']}  {note}".rstrip())
    if args.command == "list":
        return 0
    if args.command == "fetch":
        args.directory.mkdir(parents=True, exist_ok=True)
    failed = 0
    with ThreadPoolExecutor(max_workers=args.jobs) as pool:
        for ok, message in pool.map(lambda sha: store(sha, selected[sha], args), selected):
            print(message, flush=True)
            failed += int(not ok)
    print(f"共 {len(selected)} 份，失败 {failed} 份")
    return int(bool(failed))


if __name__ == "__main__":
    sys.exit(main())
