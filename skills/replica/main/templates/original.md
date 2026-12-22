# 原版资料

核实后在 baseline.json 写实际版本，如 `{"version":"1.2.3"}`。目录只用版本号，app_version 保留构建号。

- <版本>/raw/ 原包与来源清单。
- <版本>/extracted/ 提取物。manifest 记指纹，catalog 供查询，receipt 记结果。
- <版本>/captures/<设备>/ 试玩媒体及清单。

每台设备用 manifest.json 登记采集。clips/、screenshots/、receipts/、videos/、archive/ 各自平铺，文件名为 `<scene>-<topic>[-<variant>].<ext>`，如 `clips/level-victory.mp4`。日期和批次只进元数据。

原包和提取物只读。核对输入后切换基线。
