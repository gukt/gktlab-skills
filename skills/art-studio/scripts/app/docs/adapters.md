# 图鉴适配器

工作台负责素材列表、筛选、批次、评审和通用预览。每个工程在 `.studio/project.json` 的 `adapter` 里选一个已注册的适配器。工作台只读项目数据，不会运行游戏目录里带的插件脚本。

| 接入点 | 位置 | 作用 |
| --- | --- | --- |
| 基础 Cocos 扫描 | [注册表](../src/adapters/index.mjs) | 提供要扫描的目录、默认分类和规范 |
| 项目规则 | [示例实现](../src/adapters/meowdoku.mjs) | 提供中文名、参考图、排序和旧图鉴映射 |
| 预览 | [前端注册表](../web/adapters/index.ts) | 按适配器选择程序绘制方式、字体文字、取景范围和底色 |
| 游戏实景 | [示例采集器](../src/adapters/meowdoku-capture.mjs) | 操作已有的 Web 构建，输出截图和场景关联 |

## Cocos 工程路径

`--project` 指向仓库根目录。配置和历史图鉴都跟着仓库走。

适配器可以用 `gameDirectory` 指定游戏目录，示例实现里设的是 `'game'`：

- 从 `game/assets/` 和 `game/native/engine/` 读文件。
- 从 `game/build/web-mobile/` 采集实景。

通用 Cocos 适配器优先找 `game/assets/`，也兼容把 `assets/` 直接放在仓库根目录的老布局。

素材清单和批次里的路径，以 Creator 工程目录为基准。比如 `gameDirectory` 是 `game` 时，`assets/content/` 对应仓库里的 `game/assets/content/`。读盘时由 `engineRoot` 换算出工程目录。

## 增加一个 Cocos 项目

1. 只想浏览文件：用 [README 里的初始化命令](../README.md#接入另一款-cocos-游戏)。基础适配器会扫描 assets 和 native/engine，按文件名展示，全部放进“待分类”。
2. 需要专门的逻辑：在 src/adapters 下加一个模块，用独立的名字注册。
   - 要覆盖 directories、describe 和 guide。
   - describe 返回 name、family、scenes 和 source。
   - 每个 family 都必须在 guide 里有对应项。
   - 初始化时写入的规范保存在工程里。之后改默认值，只影响新建的工程。
3. 按需提供 legacyGallery、inventory、sortAssets 和 capture。只有接入了旧清单的项目，才会显示旧图鉴差异。采集命令是 `pnpm run capture "../my-game"`，不写路径会采集内置的默认示例工程，所以要写路径。
4. 需要专门的绘制：在前端注册表里，用同样的名字注册预览组件，按需加载。程序绘制的示意图，和游戏截图分开显示。
5. 运行 `pnpm test` 和 `pnpm run test:ui`。后者包含临时 Cocos 工程和示例工程的副本。默认服务启动后，用 `node tests/asset-samples.mjs` 检查示例工程的绘制和字体。

## 目前支持到哪

- 基础扫描共用媒体清单，并按 Spine 文件分组。
- Cocos：从 JSON 元数据读 UUID。
- Unity：从 game/Assets 下的 .meta 读 GUID。Unity 的原包对象、场景依赖和实景采集还没接入。
- 原版对照和归档，凡是还没迁入的，仍由各项目自己的旧图鉴提供。
