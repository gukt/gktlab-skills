# 图鉴适配器

工作台负责素材列表、筛选、批次、评审和通用预览。每个工程通过 `.studio/project.json` 的 `adapter` 选择已注册的实现。工作台只读取项目数据，不执行游戏目录提供的插件脚本。

| 接入点 | 位置 | 作用 |
| --- | --- | --- |
| 基础 Cocos 扫描 | [注册表](../src/adapters/index.mjs) | 提供扫描目录、默认分类和规范 |
| 项目规则 | [108 示例](../src/adapters/meowdoku.mjs) | 提供中文名、参考图、排序和旧图鉴映射 |
| 预览 | [前端注册表](../web/adapters/index.ts) | 按适配器选择程序绘制、字体文字、取景范围和底色 |
| 游戏实景 | [108 采集器](../src/adapters/meowdoku-capture.mjs) | 操作已有 Web 构建，输出截图和场景关联 |

## Cocos 工程路径

`--project` 指向仓库根目录，配置和历史图鉴随仓库保存。108 的适配器指定 `gameDirectory = 'game'`，从 `game/assets/` 和 `game/native/engine/` 读取文件，从 `game/build/web-mobile/` 采集实景。通用 Cocos 适配器优先识别 `game/assets/`，也兼容根目录的 `assets/`。

素材清单和批次中的路径以 Creator 工程目录为基准。例如 `assets/content/` 对应 108 仓库的 `game/assets/content/`。读盘时由 `engineRoot` 解析工程目录。

## 增加 Cocos 项目

1. 只需浏览文件时，使用 [README 中的初始化命令](../README.md#接入另一款-cocos-游戏)。基础适配器扫描 assets 和 native/engine，按文件名展示，统一放到「待分类」。
2. 需要专属逻辑时，在 src/adapters 添加模块并注册独立名称。覆盖 directories、describe 和 guide。describe 返回 name、family、scenes 和 source。确保每个 family 都在 guide 中。初始化时写入的规范由工程保存，修改默认值只影响新建工程。
3. 按需提供 legacyGallery、inventory、sortAssets 和 capture。只有接入旧清单的项目才显示旧图鉴差异。采集命令为 `pnpm run capture "../my-game"`，省略路径会选择默认 108。
4. 有专属绘制时，用相同名称在前端注册表中注册预览组件。组件按需加载。程序绘制示意和游戏截图分开显示。
5. 运行 `pnpm test` 和 `pnpm run test:ui`。后者包含临时 Cocos 工程和 108 副本。默认服务启动后，用 `node tests/asset-samples.mjs` 检查 108 的绘制与字体。

## 当前范围

基础扫描共用媒体清单与 Spine 文件分组。Cocos 从 JSON 元数据读取 UUID，Unity 从 game/Assets 下的 .meta 读取 GUID。Unity 的原包对象、场景依赖和实景采集尚未接入。108 的原版对照和归档仍由旧图鉴提供。
