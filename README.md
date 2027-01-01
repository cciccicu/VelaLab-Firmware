# VelaLab Firmware

[按机型查找固件](CATALOG.md) · [机器可读目录](catalog.json) · [逐板型验证记录](https://github.com/cciccicu/VelaLab/blob/main/docs/FIRMWARE_COVERAGE.md)

这里记录 VelaLab 模拟器采用的原厂全量 OTA。每个板型都有自己的默认版本、可选版本和快应用限制。共享同一份 OTA 的设备只存一份文件。实验板型单列，归档成功只表示文件与登记的完整包相符。

## 选择开发机型

Windows x64 下用本地存档短测过以下组合。手环 9 `n66@3.1.32` 完成测试应用的安装、三次启动和停止、控件树和截图读取。REDMI Watch 5 eSIM `o65m@3.110.078` 完成首次连接和三次灭屏、唤醒、重新取帧。手环 10 `o66@3.1.33` 在社区版 Canopus Manager 冷启动后重新激活，应用和表盘清单可读。

目录中的快应用限制来自模拟器预设，未标注的版本也可能存在功能限制。例如实验板型 `q63gl@4.201.050` 在 Linux 上可安装第三方快应用，重启后仍有安装记录，但原厂导航无法打开，申请卸载后记录仍在。详见[国际版设备实测](https://github.com/cciccicu/VelaLab/blob/main/docs/DEVICE-STABILITY.md)。

## 获取和使用

需要 Python 3.10 或更新版本，无第三方依赖。在仓库目录运行以下命令。

```powershell
python firmware.py list
python firmware.py list o66
python firmware.py fetch o66@3.1.33
python firmware.py verify o66@3.1.33
velalab emulator create o66@3.1.33 lab10 --ota ./archive/miwear.watch.o66cn_v3.1.33_full_1426746f.bin
```

`list` 用星号标记默认版本。`fetch` 和 `verify` 省略版本时只处理默认版本。可以一次传多个板型，使用 `--directory` 指向其他磁盘。正常创建模拟器仍可使用 VelaLab 自带的下载器，无需克隆此仓库。

## 维护本地存档

```powershell
python firmware.py fetch --all --cache "$env:LOCALAPPDATA\VelaLab\cache\firmware" --jobs 3
python firmware.py verify --all
```

`--all` 会包含实验板型和所有历史版本，空间需求见目录。`--cache` 只读取指定缓存中已登记的文件。未命中时按目录中的首个来源下载。每份文件校验长度和完整 SHA-256，再移入 `archive/`。已有文件会原地校验，失败时报告文件名并保留原件。命令结束时若有失败，退出码为 1。中断后可再次执行同一命令补齐缺件。

Git 仅保存索引、说明与维护工具。原厂包保留在本地，`archive/` 不入库。文件来源见各条目的 `sources`，包含 [MiWearFirmwareArchives](https://github.com/AstralSightStudios/MiWearFirmwareArchives)、[firmware-archives-public](https://github.com/hrk666666/firmware-archives-public) 等社区存档。固件权利归原权利人所有。

## 更新目录

在 VelaLab 主项目的 PowerShell 7 中执行以下命令。两个仓库在同一父目录时可直接使用。

```powershell
$env:RUSTFLAGS = '--cfg velalab_device_lab'
cargo test --locked -p velalab-emulator --lib export_ota_selections -- --ignored --nocapture > .local/catalog.txt
Remove-Item Env:RUSTFLAGS
python ../VelaLab-Firmware/update.py .local/catalog.txt
```

导出器读取已注册的设备和 AP 配置，无需启动模拟器。`devices` 按板型与版本关联完整包摘要，`packages` 按完整包 SHA-256 保存大小、AP 摘要与来源。保留版本字符串中的前导零。新来源和新板型先在主项目核对，再重新生成这里的两份目录。差分包、无完整包的线索及未适配产品留在主项目的调查记录中。
