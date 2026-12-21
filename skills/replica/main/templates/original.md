# 原版资料

核实后在 baseline.json 写实际版本，如 `{"version":"1.2.3"}`。目录只用版本号，app_version 保留构建号。

- raw/<版本>/ 原包与来源清单。
- extracted/<版本>/ 提取物。manifest 记指纹，catalog 供查询，receipt 记结果。
- captures/<版本>/<设备>/ 试玩媒体及清单。

原包和提取物只读。核对输入后切换基线。
