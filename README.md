# 个人项目目录

`/Users/gukt/projects` 下的个人项目备忘。目录名中的数字前缀（如 `801-`、`906-`）仅作排序与归档用，与开发优先级无关。

**最后更新**：2026-05-24

---

## 微信小程序

| 目录 | 说明 | 技术栈 |
|------|------|--------|
| [wx-salary-calc](./wx-salary-calc/) | **工资、年终奖、社保、公积金综合计算器**（当前主版本） | Taro 4、React 18、TypeScript、TailwindCSS 4、Taroify |
| [weapp-salary-calc](./weapp-salary-calc/) | 同上产品的早期迭代，含完整产品规格文档（`docs/PRODUCT_SPEC.md`），偏 Shadcn 风格探索 | Taro 4、React、TailwindCSS、Lucide |
| [wx-real-rate](./wx-real-rate/) | **真实年化利率计算器**：把分期、日息、手续费等不同口径统一换算为真实年化，便于比较资金成本 | Taro 4、React、TypeScript、TailwindCSS |
| [wx-color-master](./wx-color-master/) | **辨色大师**：在纯色网格中找出亮度微差的色块，色感找茬小游戏（当前主版本） | Taro 4、React、TypeScript |
| [wx-color-find](./wx-color-find/) | 辨色类小游戏的较早版本（Vue 3 实现），玩法相近 | Taro、Vue 3 |
| [weapp-starter](./weapp-starter/) | 微信小程序脚手架模板：Taro + React + TailwindCSS + Webpack5 + Lucide + Shadcn UI | Taro 4 |
| [weapp-taroify-starter](./weapp-taroify-starter/) | 微信小程序脚手架模板：Taro 4 + React 18 + TailwindCSS + **Taroify** | Taro 4 |

> **归档**：`archived/wx-finance-calc`（金算通）为理财/金融类计算器早期版本，已停用。

---

## iOS 应用

| 目录 | 说明 | 技术栈 |
|------|------|--------|
| [green-time](./green-time/) | **Green Time**：安静的植物生长记录应用——记录发生的，保存重要的 | SwiftUI、SQLite + GRDB、Clean Architecture |
| [801-Plantok](./801-Plantok/) | 植物养护记录的 **早期 iOS 版本**（Plantok），含植物、养护记录、成长 Moment 等；可视为 Green Time 的前身 | Swift、Core Data、CloudKit |

---

## Web 与全栈

| 目录 | 说明 | 技术栈 |
|------|------|--------|
| [906-blog](./906-blog/) | 个人博客站点，支持 MDX 文章、项目页、链接页等 | Next.js 15、React 19、TailwindCSS 4 |
| [908-poetry](./908-poetry/) | **诗词雅集**：中国古典诗词数据平台（后端 API + 前端/小程序 + 爬虫采集） | Spring Boot、Vue/小程序、Scrapy |
| [907-xiaobot](./907-xiaobot/) | **小报童精选**爬虫：Scrapy 抓取精选内容，配合 Cloudflare Worker 定时同步至 Notion | Python、Scrapy、Cloudflare Workers |
| [trade-tool](./trade-tool/) | **交易工具**：前后端分离的现代化交易辅助应用（Monorepo） | Spring Boot 3、Vue 3、Vant、MySQL、Redis、Docker |
| [next-app-shadcn](./next-app-shadcn/) | Next.js + shadcn/ui 的 Web 项目模板，用于快速起盘 | Next.js、shadcn/ui |

---

## 工具与生成器

| 目录 | 说明 |
|------|------|
| [logo-generator](./logo-generator/) | 配置驱动的**圆形双色 Logo** 生成器（SVG / PNG），可为各小程序产出品牌图标；如 `configs/salary-tax.json` 对应工资计算器 |

---

## 内容与写作（非代码仓库）

| 目录 | 说明 |
|------|------|
| [910-writing](./910-writing/) | 个人写作与知识库目录：`drafts`（草稿）、`published`（已发布）、`fleeting`（闪念）、`library`（资料）等，非应用工程 |

---

## 备份与占位

| 目录 | 说明 |
|------|------|
| [805-trade](./805-trade/) | `trade-tool` 相关仓库的**压缩包备份**（含 master 分支快照），非活跃开发目录 |
| [tbd](./tbd/) | 占位目录，暂无项目 |

---

## 归档目录 `archived/`

较早或已停用的项目统一放在 [archived](./archived/)，以下为简要索引（共 40+ 项，含 zip 备份）。

### 小程序 / 前端

| 目录 | 说明 |
|------|------|
| `wx-finance-calc` | 金算通——金融/理财计算器小程序（Vue 3 + Taro） |
| `904-crx-highlighter` | Chrome 扩展：网页高亮 |
| `905-vue-admin` / `905-vue-admin-api` / `905-vue-admin-mock-api` | Vue 管理后台及配套 API |
| `909-youtube-ad-skipper` | YouTube 广告跳过相关脚本/扩展 |
| `912-prompt0` | 浏览器扩展：**Prompt Manager**，提示词管理与侧边栏检索 |

### 博客 / 内容

| 目录 | 说明 |
|------|------|
| `903-blog-hexo` | Hexo 静态博客（早期） |
| `906-blog_副本` / `906-blog-v1` | 906-blog 的历史副本 |
| `907-streamlit-chatgpt` | Streamlit + ChatGPT 实验 |

### 工具 / 趣味

| 目录 | 说明 |
|------|------|
| `001-fixurl` ~ `005-x001` | 早期小工具与实验项目 |
| `101-yfs` ~ `107-chat` | 各类 Web / 聊天 / 房源等小项目 |
| `201-rainbow` | 彩虹相关 Web 项目 |
| `801-Plantok_副本` | Plantok 备份 |
| `802-recording` / `803-woodfish` / `804-exam` | 录音、木鱼、考试类小应用 |
| `901-netty-guides` / `902-springboot-tutorial` | Java 学习笔记与教程仓库 |
| `911-dify-workflows` | Dify 工作流配置 |
| `green-time_副本` / `green_time_backend_backup` | Green Time 相关备份 |
| `tgg` | 临时/杂项目录 |

---

## 项目演进关系（备忘）

```text
801-Plantok  ──►  green-time          （植物记录 iOS）
weapp-salary-calc  ──►  wx-salary-calc （工资计算器）
wx-color-find  ──►  wx-color-master     （辨色小游戏）
logo-generator  ──►  各 wx-* 小程序品牌资源
weapp-starter / weapp-taroify-starter  ──►  多个 wx-* 业务项目的起点
```

---

## 常用命令速查

```bash
# 微信小程序（以 wx-salary-calc 为例）
cd wx-salary-calc && pnpm install && pnpm dev:weapp

# Logo 生成
cd logo-generator && pnpm logo-gen build -c configs/salary-tax.json

# 个人博客
cd 906-blog && pnpm dev
```

---

如需补充某个项目的细节，可在对应仓库的 `README.md` / `AGENTS.md` 中维护；本文件只做目录级索引。
# skills
