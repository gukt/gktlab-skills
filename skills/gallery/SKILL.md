---
name: gktlab-gallery
description: 从游戏工程打开独立本地图鉴，查询原版对象、素材、试玩记录、引用、缺口和收藏，核验或重建 SQLite 索引。
---

在游戏项目目录运行 `gktlab-gallery open --project .`。确认启动输出的项目路径与端口。无需初始化 Studio。若 PATH 未注册，使用同级 gktlab-art-studio/bin/ 下的同名命令。端口读取 ports.json 的 gallery。

- 查询状态用 `gktlab-gallery status --project .`。按需停止用 `gktlab-gallery stop --project .`，遇到冲突保留其他服务。
- 核对文件用 `gktlab-gallery check --project .`。重建仅用 `gktlab-gallery rebuild --project .`。缓存位于 .cache/gktlab-gallery/，保留 data/local/gktlab-gallery/ 人工标注。
- 以清单、对象 ID、字段和证据说明来源。区分静态引用与实机观察。原始输入只读，查看图鉴无需启动游戏、采集、建单或替换。
