"""Generate the catalog from VelaLab's export_ota_selections output."""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent


def build(rows):
    devices, packages = {}, {}
    for row in rows:
        board, version = row["target"].split("@")
        device = devices.setdefault(board, {
            key: row[key] for key in ("name", "model_number", "product", "public")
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
        if row["url"] not in package["sources"]:
            package["sources"].append(row["url"])
        versions[version] = {"sha256": sha, "quick_app_note": row["quick_app_note"]}
    if not devices or all(d["public"] for d in devices.values()):
        raise ValueError("缺少实验板型，请按 README 启用 velalab_device_lab")
    return {"devices": devices, "packages": packages}


def table(catalog):
    devices, packages = catalog["devices"], catalog["packages"]
    total = sum(p["bytes"] for p in packages.values()) / 1e9
    targets = sum(len(d["versions"]) for d in devices.values())
    lines = ["# 固件目录", "",
             f"{len(devices)} 个板型，{targets} 个版本组合，{len(packages)} 份全量包，共 {total:.2f} GB。",
             "加粗为默认版本。点击版本打开上游原包。快应用限制在对应版本旁标注。", ""]
    for public, heading in [(True, "公开预设"), (False, "实验板型")]:
        lines.extend([f"## {heading}", "", "| 机型 | 板型 | 型号 | 固件 |", "| --- | --- | --- | --- |"])
        for board, d in devices.items():
            if d["public"] != public:
                continue
            cells = []
            for version, entry in d["versions"].items():
                link = packages[entry["sha256"]]["sources"][0]
                label = f"[{version}](<{link}>)"
                if version == d["default"]:
                    label = f"**{label}**"
                note = {None: "", "no_service": "（无快应用服务）",
                        "launch_crash": "（快应用启动崩溃）"}[entry["quick_app_note"]]
                cells.append(label + note)
            lines.append(f"| {d['name']} | `{board}` | {d['model_number']} | {' · '.join(cells)} |")
        lines.append("")
    return "\n".join(lines)


if __name__ == "__main__":
    marker = "VELALAB_OTA "
    lines = Path(sys.argv[1]).read_text(encoding="utf-8-sig").splitlines()
    data, = [json.loads(line[len(marker):]) for line in lines if line.startswith(marker)]
    catalog = build(data)
    rendered = table(catalog)
    (ROOT / "catalog.json").write_text(json.dumps(catalog, indent=2, ensure_ascii=False) + "\n", encoding="utf8")
    (ROOT / "CATALOG.md").write_text(rendered, encoding="utf8")
    print(rendered.splitlines()[2])
