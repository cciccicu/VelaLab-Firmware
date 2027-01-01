# VelaLab Firmware

[按机型下载固件](CATALOG.md) · [全部存档](https://github.com/cciccicu/VelaLab-Firmware/releases) · [机器可读目录](catalog.json) · [机型与固件支持](https://github.com/cciccicu/VelaLab/blob/main/docs/FIRMWARE_COVERAGE.md)

这里保存 VelaLab 原厂固件模拟器使用的全量 OTA。首批 [2027-01-01 存档](https://github.com/cciccicu/VelaLab-Firmware/releases/tag/ota-2027-01-01)包含 **84 份原包，共 12.61 GB**，覆盖 14 款设备、55 个板型的 155 种版本组合。

打开[固件目录](CATALOG.md)，点击版本号下载存档，或点击「来源」查看社区原包。共用相同固件的机型只保存一份附件，例如手环 10 和手环 10 NFC 的 3.1.33 共用同一个文件。

## 从存档创建设备

将下载的固件原样放到 `archive/` 下。以小米手环 10 为例，在本仓库目录运行下面的命令。VelaLab 会直接使用本地文件。

```powershell
velalab emulator create o66@3.1.33 lab10 --ota ./archive/miwear.watch.o66cn_v3.1.33_full_1426746f.bin
```

## 选择开发机型

Windows x64 下用本地存档短测过以下组合。手环 9 `n66@3.1.32` 完成测试应用的安装、三次启动和停止、控件树和截图读取。REDMI Watch 5 eSIM `o65m@3.110.078` 完成首次连接和三次灭屏、唤醒、重新取帧。手环 10 `o66@3.1.33` 在社区版 Canopus Manager 冷启动后重新激活，应用和表盘清单可读。

目录中的快应用限制来自模拟器预设，未标注的版本也可能存在功能限制。例如国际版 `q63gl@4.201.050` 在 Linux 上可安装第三方快应用，重启后仍有安装记录，但原厂导航无法打开，申请卸载后记录仍在。详见[国际版设备实测](https://github.com/cciccicu/VelaLab/blob/main/docs/DEVICE-STABILITY.md)。

## 从社区源下载和校验

`firmware.py fetch` 从 `catalog.json` 中的社区来源下载，`verify` 可校验从任一来源取得的原包。需要 Python 3.10 或更新版本，无第三方依赖。

```powershell
python firmware.py list
python firmware.py list o66
python firmware.py fetch o66@3.1.33
python firmware.py verify o66@3.1.33
```

`list` 用星号标记默认版本。`fetch` 和 `verify` 省略版本时只处理默认版本。可以一次传多个板型，使用 `--directory` 指向其他磁盘。正常创建模拟器仍可使用 VelaLab 自带的下载器，无需克隆此仓库。

## 维护本地存档

```powershell
python firmware.py fetch --all --cache "$env:LOCALAPPDATA\VelaLab\cache\firmware" --jobs 3
python firmware.py verify --all
```

`--all` 会包含全部板型和所有历史版本，空间需求见目录。`--cache` 只读取指定缓存中已登记的文件。未命中时按目录中的首个来源下载。每份文件校验长度和完整 SHA-256，再移入 `archive/`。已有文件会原地校验，失败时报告文件名并保留原件。命令结束时若有失败，退出码为 1。中断后可再次执行同一命令补齐缺件。

Git 跟踪索引、说明和维护工具。固件作为 Release 附件单独保存，`archive/` 仅供本地使用。原始下载地址保留在 `catalog.json` 的 `sources` 中。固件权利归原权利人所有。感谢以下社区项目整理和提供原始下载地址。

## 首批存档来源

| 社区仓库 | 去重全量包 |
| --- | ---: |
| [AstralSightStudios/MiWearFirmwareArchives](https://github.com/AstralSightStudios/MiWearFirmwareArchives) | 48 |
| [hrk666666/firmware-archives-public](https://github.com/hrk666666/firmware-archives-public) | 24 |
| [XiaomiFirmwareUpdaterReleases/wearables_firmware](https://github.com/XiaomiFirmwareUpdaterReleases/wearables_firmware) | 9 |
| [Aser-Mohamed/MiWatchesFirmwareArchive](https://github.com/Aser-Mohamed/MiWatchesFirmwareArchive) | 3 |

## 更新目录

在 VelaLab 主项目的 PowerShell 7 中执行以下命令。两个仓库在同一父目录时可直接使用。

```powershell
cargo test --locked -p velalab-emulator --lib export_ota_selections -- --ignored --nocapture > .local/catalog.txt
python ../VelaLab-Firmware/update.py .local/catalog.txt
```

更新已有存档时，脚本会按完整包的 SHA-256 从 `catalog.json` 取回社区来源。新增固件请先用社区原包地址生成目录，保留来源后再切换到存档地址。

默认生成的目录链接到社区原包。如果已将整批原包按原文件名上传到同一个 Release，生成目录时加 `--release <标签>`，即可同时显示存档和来源链接。

导出器读取已注册的设备和 AP 配置，无需启动模拟器。`devices` 用 `primary` 指向同系列标准版，并按板型与版本关联完整包摘要，`packages` 按完整包 SHA-256 保存大小、AP 摘要与来源。保留版本字符串中的前导零。新来源和新板型先在主项目核对，再重新生成这里的两份目录。差分包、无完整包的线索及未适配产品留在主项目的调查记录中。
