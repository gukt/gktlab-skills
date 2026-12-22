# 原版资料

核对后把实际版本写进 baseline.json，如 `{"version":"1.2.3"}`。目录名只用版本号，`app_version` 里保留构建号。

- <版本>/raw/ 原版安装包和来源清单。
- <版本>/extracted/ 从包里导出的东西。manifest 记文件校验值，catalog 供查询，receipt 记这次提取的结果。
- <版本>/captures/<设备>/ 试玩的截图、录像和清单。

每台设备用一个 manifest.json 登记采集到的文件。clips/、screenshots/、receipts/、videos/、archive/ 里直接放文件，不分子目录。
文件名是 `<scene>-<topic>[-<variant>].<ext>`，如 `clips/level-victory.mp4`。日期和批次只写在清单里。

安装包和提取物不要改。要换基线版本，先核对新输入再切换。
