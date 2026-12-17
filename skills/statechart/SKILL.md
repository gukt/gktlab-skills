---
name: gktlab-statechart
description: 当用户输入 /gktlab-statechart 时，检查 TLA+ 模型或 Lean 4 证明，画成用户能看懂的 Mermaid 图。TLA+ 给出被打破的底线和最短路径；Lean 4 给出引理图、证明树、缺口、失败步骤、原生计算和自定义公理。
disable-model-invocation: true
---

# 状态图

用用户自己的话画出系统怎么在状态之间移动，或一份 Lean 4 证明怎么成立。图必须由检查命令生成，不要手画。

## 运行

`scripts/statechart` 会运行同目录的 `scripts/statechart.ts`。运行时用 Node 22.18 到 22.x、Node 23.6 或更高、Bun 1.1.5 或更高、Deno 2.0 或更高。在原生 Windows 上改为：

```sh
node --disable-warning=ExperimentalWarning <技能目录>/scripts/statechart.ts
```

Node 版本要求同上，限 22.18 到 22.x，或 23.6 及更高。第一个位置参数决定走 TLA+ 还是 Lean 4。两种模式的 `--out DIR` 都必须是新建的或空的目录。

### TLA+ 模型

在仓库外的临时目录写规格和配置，然后运行：

```sh
<技能目录>/scripts/statechart SPEC.tla [--config FILE] [--view FILE] [--out DIR]
```

没设 `TLA2TOOLS` 时，第一次跑 TLA+ 会用 mise 安装 TLC 和 `java@temurin-25`，需要网络。设了 `TLA2TOOLS` 就用这个 jar，不再调用 mise，也不联网。`JAVA` 可选，不设就用 `PATH` 上的 `java`。只设 `JAVA`、不设 `TLA2TOOLS`，仍然会走 mise。`--tactics` 只对 `.lean` 有效，用在 `.tla` 上会以状态码 2 退出。

### Lean 4 证明

对钉在 Lean `v4.34.1` 的 `.lean` 文件，或没有 `lean-toolchain` 的独立 `.lean` 文件运行：

```sh
<技能目录>/scripts/statechart FILE.lean THEOREM [--view FILE] [--tactics] [--out DIR]
```

- `THEOREM` 写 `FILE.lean` 里的完整声明名，或唯一的点分后缀。unsafe 声明和不是定理的定义会以状态码 2 退出。
- `--out` 指到仓库外的临时目录，图不要进检出目录。不写 `--out` 时，输出在 `FILE.lean` 旁边的 `<定理短名>-proof`。
- `--view FILE` 用白话视图模块改写 `lemmas.mmd` 和 `proof.mmd`。
- `--tactics` 在 `proof.mmd` 的框里显示原始 Lean 策略行。
- `--config` 只对 TLA+ 有效，用在 `.lean` 上会以状态码 2 退出。
- 工具链按这个顺序找：`LEAN_SYSROOT`，然后包根目录 `PATH` 上的 `lean` 和 `lake`，然后 mise 里钉死的 `http:lean` `v4.34.1`。每个解析到的可执行文件都必须报告 `v4.34.1`。其他钉版本或版本号以状态码 2 退出。
- 在 Lake 包里运行时，命令会就地调用 `lake setup-file`。它会写入被 git 忽略的 `.lake/`，包里没有 `lake-manifest.json` 时还可能创建它。先把 Lake 包复制到临时目录，再跑，这样 `.lake/` 不会进检出目录。

## TLA+ 流程

### 写规格

- 用户同意的每条规矩写成一条 `INVARIANT`。规矩可以检查界面、结果、存下来的值或一条消息。规矩要用到的变量都加上。禁止为了让规矩成立而把规矩改弱。
- `Next` 写成动作的析取，例如 `YouPressPlay \/ YouPressStop`。否则 TLC 会把每一步都叫作 `Next`。
- 没有出口的状态会打破 `NoDeadlock`，哪怕它是合法的结束状态。已有 `INVARIANT` 或 `PROPERTY` 用了 `NoDeadlock` 时，这条规矩的名字是 `CHECK_DEADLOCK`。给结束状态加一个空动作放进 `Next`，例如 `Done == phase \in {"paid", "failed"} /\ UNCHANGED vars`，并在 `step()` 里给它标签。

### 选定图的形状

把用户看到的状态名、箭头文字、阶段、颜色和标题放进 `--view FILE`。`state(vars)` 决定图的形状：

- 返回字符串：平铺的图。`export const state = (v) => (v.paid ? "Paid" : "Paying");`
- 返回数组：带父状态。`export const state = (v) => v.main.split(".");`
- 返回对象：每个键是一块并行区域。`export const state = (v) => ({ Playback: v.playback, Volume: v.volume });`

状态名写用户看到或在意的事，例如「正在付款」或「租约还在，写入未完成」。不要写变量名。在 `vars` 里，TLA+ 序列是从 1 开始的对象，所以 `pc[1]` 写成 `v.pc[1]`。集合是数组。

导出 `step(action, from, to)`，用 TLC 的动作名以及前后 `vars` 给箭头写字。写用户看到发生了什么，例如「你点了播放」或「连接失败」。不要写代码或 TLA+ 动作名。两个动作产生同一条图上的转移时，用同一个标签，让它们共用一条箭头。

一步有条件时，用用户的话把条件放进方括号，例如 `你点了播放 [文件还在加载]`。并行区域图里，不要为其他区域写方括号。命令会自动加上其他区域的条件，文字是英文，例如 `[when Offline]`。你自己写的方括号会盖过自动条件。某个没写进标签的值决定了去向时，把结果写进标签，例如「名册读取失败」。

视图还可以导出三个可选项：

- `group(vars)` 返回阶段名。一个图状态背后的模型状态属于不同阶段时，这个状态不上色。
- `colors` 把阶段名映射到 `blue`、`orange`、`purple`、`yellow`、`teal`、`tan`、`pink` 之一。
- `title` 设置图的标题。

`state()`、`group()` 和 `step()` 只依赖自己的参数。命令对每个模型状态最多调用一次 `state()` 和 `group()`，对每一步最多调用一次 `step()`，图和 `report.md` 共用这些结果。

停在同一个状态标签里的步骤不会画出来。用户必须看见这一步时，把标签拆开。

箭头尽量不超过 20 条。先把 `state()` 的标签写粗。合并行为相同的值，去掉用户不需要的细节，例如一次进行中的调用，返回后什么都不改变。违反路径上的每个状态、每个标记都要留下。禁止把 `breaks` 改成 `mayBreak`，也禁止合并打破不同规矩的状态。图还是太密时，对不需要的步骤从 `step()` 返回 `null`，例如全局重置或重复箭头。隐藏步骤时遵守四条：

- 每个图状态都能从某个起点沿箭头到达。
- 模型里还能走出一步的图状态，至少留一条出去的箭头。
- 一条箭头后面的步骤要么全藏，要么全留，避免把条件写窄。
- 在交付说明里列出藏起的步骤。

### 读 TLA+ 报告

- 一个图状态背后的每个模型状态都打破规矩时，标 `breaks`。只有一部分打破时，标 `mayBreak`。图例按标记列出被打破的规矩，多条规矩会并到同一个标记上，所以交付说明里要写明哪个状态打破哪条规矩。并行区域图里，包含该状态的每一种区域组合都可能打破规矩时，这个状态才得到标记。某种组合可能打破规矩，而其中没有任何状态有标记时，这个组合里的每个状态都得到标记。
- TLC 会继续探索已经打破规矩的状态，所以图里包含出错之后的状态。没有上界的模型会一直跑。常量保持小，或加 `CONSTRAINT`。
- 有 `VIEW` 或 `SYMMETRY` 时，TLC 把等价状态收成一个代表。箭头可能指向这个代表，而不是这一步真正到达的状态。`report.md` 会注明。
- TLC 会检查越过 `CONSTRAINT` 或 `ACTION_CONSTRAINT` 的状态上的规矩，但不会探索它们，也不检查它们是否死锁。只有最短违反路径停在越界状态时，图才画这个状态，路径写在 `report.md`。被 `ACTION_CONSTRAINT` 排除的步骤，TLC 仍会在该步骤之后检查规矩，即使另有路径到达下一个状态。只有最短违反路径以这个被排除的步骤结束时，图才画它。
- 命令按配置原文、用一个 worker 跑 TLC。一条规矩被打破后，丢掉这条规矩再跑，直到没有规矩被打破。第一次打破之后的重跑，到 100,000 个不同状态就停。重跑碰到这个上限或出错时，`report.md` 在 “Rules not checked” 下列出没检查的规矩，图上也不给它们打标记。这些规矩可能成立，也可能被打破。从配置里去掉已打破的规矩，或缩小模型，才能继续检查。上限模块会改变 TLC 的变量顺序，所以 `PROPERTY` 的重跑可能给出另一条反例。
- `tlc.out` 是按配置原文跑 TLC 的输出。图省掉某条被打破规矩的路径时，发现它的那次输出在 `tlc-RULE.out`。Java 使用 `-XX:+UseParallelGC` 且 TLC 重复第一条警告时，`tlc.out` 只记一次，因为 TLC 会从 `-tool` 输出里去掉重复警告。

## Lean 4 流程

一次运行只展开 `FILE.lean` 一次，最多往 `--out` 写四个文件：

- `lemmas.mmd` 画定理依赖，`flowchart TD`，最多 60 个节点。每条引理先写文档字符串摘要，按词或分句截断，下面是短名。图例注明箭头表示使用。实线只穿过编译器辅助定义。虚线 `via def` 穿过用户的定义、opaque 或归纳类型。粗线标出最短的未证路径。
- `proof.mmd` 在定理有策略步骤时画证明树，`flowchart TD`，最多 40 块。框里去掉类型和绑定前导，并去掉嵌套拆分里重复的父前缀，例如 `mp.`。标准 Lean 情形标签 `mp`、`mpr`、`inl`、`inr`、`zero`、`succ`、`nil`、`cons`、`true`、`false` 译成白话。不加 `--tactics` 时，框里不放原始策略脚本，只显示断言、新的局部假设、用到的引理，以及结果：`Proven`、`Unproven gap (sorry)`、`Failing step`、`Open goal` 或 `Depends on unproven gap`。
- `report.md` 列出审计结论、最短未证路径、完整公理表、未截断的假设、目标和每块的策略脚本、引理陈述，以及限定在目标定理上的 Lean 诊断。
- `facts.json` 存放 `scripts/lean/Extract.lean` 产出的 `format: 1` JSON。

### 写 Lean 4 视图

把白话标题、断言摘要、分组名和分支说明放进 `--view FILE`：

- `title` 是字符串，或 `{ lemmas?: string, proof?: string }`。
- `lemma(info)` 返回白话字符串、`{ label, group?, hide? }`、用来隐藏一条干净辅助引理的 `null`，或 `undefined`。
- `group(info)` 返回用来替换原始模块名的白话子图标题、`null` 或 `undefined`。
- `branch(info)` 为证明树节点返回白话字符串或 `{ label, detail? }`。`info` 带有稳定 `id`，例如 `"root"` 和 `"root.0"`，以及 `goal`、`newHyps`、`tactics`、`lemmas`、`status`、`caseTag`、`rawCaseTag`、`depth`、`isRoot`、`isLeaf`、`times`。`times > 1` 把目标不同的分支折到一起时，`info.goal` 是 `""`，`info.newHyps` 是空的。
- `caseLabel(tag, info)` 为拆分分支返回白话边标签，或 `undefined`。

编译器执行三条可靠性规则：

- 视图不能隐藏目标定理、任何带 `sorry` 或失败步骤的节点、任何自定义公理、任何原生计算节点，以及任何依赖未证缺口或公理的引理。视图试图隐藏其中之一时，命令以状态码 2 退出。
- 视图不能改变信任级别，也不能把未证分支涂成绿色。状态类别、红或琥珀色形状、粗边和信任徽章都来自 Lean 事实。
- 视图隐藏一条干净的辅助引理时，编译器补上跨过它的传递依赖边，保留全部公理，使 `checkAxioms` 仍与 `Lean.collectAxioms` 一致，并在图例和 `report.md` 里记下隐藏数量。

### 退出码和信任边界

- 退出码 `0`：证明闭合，最多只用 `propext`、`Classical.choice` 和 `Quot.sound`。
- 退出码 `1`：有审计发现。包括 `sorry`、目标定理里的失败步骤、未完成目标、未经检查的原生代码（如 `native_decide` 或 `Lean.ofReduceBool`），或自定义公理。
- 退出码 `2`：参数无效、`--view` 导出有问题或违反可靠性、Lean 钉版本不受支持、文件有 `module` 头、定理缺失或有歧义，或 `checkAxioms`、`checkTree` 的不变量失败。
- 退出码 `130` 或 `143`：`SIGINT` 或 `SIGTERM` 停止了运行，杀掉了工作进程组，并且没有写入文件。

策略提取会展开包里的代码。Lean 图用来解释证明，不能代替一次独立构建或公理检查关卡。

## 展示图

TLA+ 展示 `chart.mmd`。Lean 4 先展示 `lemmas.mmd`，`proof.mmd` 作为可选的下钻。都用 `mermaid` 代码块。

TLA+ 的图预算是配置原文上 TLC 数到的 500 个状态。超过 500 个状态时，命令只画违反路径；没有规矩被打破时不写 `chart.mmd`。每条规矩仍会检查，`report.md` 给出状态数和每条违反路径。要画出整张图，就缩小模型。

用户要图片，或图大到不适合当文本读时，按 `references/render.md` 用 Pele 渲染。用户没有另点名时，不用别的渲染器。

## 交付

把每张图、它的 Mermaid 文本，以及重新生成到一个新 `--out` 目录的命令交给用户。

- TLA+：每条违反写一行，包含规矩名、用户对这条规矩的说法，以及 `report.md` 里的编号路径。写明模型没覆盖什么，以及 `--view` 藏起了哪些步骤。
- Lean 4：先给白话引理图 `lemmas.mmd`，`proof.mmd` 作为可选下钻。列出每条未证路径和 `report.md` 里的退出结论，并注明 `--view` 藏起的辅助引理。

TLA+ 模型描述的是代码时，把每条违反路径拿到真实代码里重放，做成测试或当场复现，一个动作对应一步。代码里没有出现这个错误时，先把模型当成错的，直到能证明不是。

设计参考 [Lauren Tan 的 pstack statechart](https://github.com/cursor/plugins/blob/main/pstack/skills/statechart/SKILL.md)。检查命令和 `references/render.md` 保持上游原文。原许可见 [LICENSE](LICENSE)。
