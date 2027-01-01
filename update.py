"""Generate the catalog from VelaLab's export_ota_selections output."""
import argparse
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent
ARCHIVE = "https://github.com/cciccicu/VelaLab-Firmware/releases/download/"


def build(rows, previous):
    devices, packages = {}, {}
    for row in rows:
        board, version = row["target"].split("@")
        device = devices.setdefault(board, {
            key: row[key] for key in ("name", "model_number", "product", "primary")
        })
        if row["default"]:
            device["default"] = version
        versions = device.setdefault("versions", {})
        if version in versions:
            raise ValueError(f"重复条目 {board}@{version}")
        sha = row["sha256"]
        package = packages.setdefault(sha, {
            "bytes": row["bytes"], "ap_sha256": row["ap_sha256"], "sources": []
        })
        url = row["url"]
        if url.startswith(ARCHIVE):
            if sha in previous:
                package["sources"] = previous[sha]["sources"].copy()
            elif url not in package["sources"]:
                package["sources"].append(url)
        elif url not in package["sources"]:
            package["sources"].append(url)
        versions[version] = {"sha256": sha, "quick_app_note": row["quick_app_note"]}
    if not devices:
        raise ValueError("未找到设备预设")
    return {"devices": devices, "packages": packages}


def table(catalog, release=None):
    devices, packages = catalog["devices"], catalog["packages"]
    total = sum(p["bytes"] for p in packages.values()) / 1e9
    targets = sum(len(d["versions"]) for d in devices.values())
    primary = [b for b, d in devices.items() if b == d["primary"]]
    lines = ["# 固件目录", "",
             f"{len(primary)} 款设备，{len(devices)} 个板型，{targets} 个版本组合，{len(packages)} 份全量包，共 {total:.2f} GB。",
             "加粗为默认版本。快应用限制在对应版本旁标注。"]
    if release:
        base = ARCHIVE + release
        lines.append(f"点击版本号下载本仓库的固件存档（{release}），点击「来源」访问上游原包。")
    else:
        lines.append("点击版本号访问上游原包。")
    lines.append("")
    for model in primary:
        heading = devices[model]["name"]
        lines.extend([f"## {heading}", "", "| 机型 | 板型 | 型号 | 固件 |", "| --- | --- | --- | --- |"])
        for board, d in devices.items():
            if d["primary"] != model:
                continue
            cells = []
            for version, entry in d["versions"].items():
                source = packages[entry["sha256"]]["sources"][0]
                link = f"{base}/{source.rsplit('/', 1)[1]}" if release else source
                label = f"[{version}](<{link}>)"
                if version == d["default"]:
                    label = f"**{label}**"
                note = {None: "", "no_service": "（无快应用服务）",
                        "limited_launcher": "（原厂界面无法启动第三方快应用）",
                        "launch_crash": "（快应用启动崩溃）"}[entry["quick_app_note"]]
                if release:
                    label += f" [来源](<{source}>)"
                cells.append(label + note)
            lines.append(f"| {d['name']} | `{board}` | {d['model_number']} | {' · '.join(cells)} |")
        lines.append("")
    return "\n".join(lines)


if __name__ == "__main__":
    marker = "VELALAB_OTA "
    parser = argparse.ArgumentParser(description="从 VelaLab 导出记录生成固件目录")
    parser.add_argument("input", type=Path)
    parser.add_argument("--release", help="包含本次全部原包的 GitHub Release 标签")
    args = parser.parse_args()
    lines = args.input.read_text(encoding="utf-8-sig").splitlines()
    data, = [json.loads(line[len(marker):]) for line in lines if line.startswith(marker)]
    previous = json.loads((ROOT / "catalog.json").read_text(encoding="utf8"))["packages"]
    catalog = build(data, previous)
    rendered = table(catalog, args.release)
    (ROOT / "catalog.json").write_text(json.dumps(catalog, indent=2, ensure_ascii=False) + "\n", encoding="utf8")
    (ROOT / "CATALOG.md").write_text(rendered, encoding="utf8")
    print(rendered.splitlines()[2])
