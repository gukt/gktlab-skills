# GKT Lab Skills

[技能目录](skills/README.md) · [图鉴与美术工作台](skills/art-studio/scripts/app/README.md)

在本仓库运行 `bash scripts/sync-skills.sh` 注册技能，同时把 `art-studio-cli` 安装到 `~/.local/bin`。游戏目录执行 `just gallery` 或 `just studio`。需要 Python 3.11+、Node 22.13+ 和 pnpm。首次启动自动安装和构建，游戏项目无需安装前端依赖。

- **skills/art-studio/scripts/** 提供统一启动器，应用源码与依赖清单在 app/。
- **just studio** 打开工作台，**just gallery** 直达 /gallery。两个快捷方式共用 ports.json 的 studio 端口。
- **游戏项目的 .studio/** 保存运行文件和数据。保留 project.json，单独备份 annotations、scenes 和 production。
