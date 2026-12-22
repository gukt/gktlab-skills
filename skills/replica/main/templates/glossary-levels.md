## 规则与验证

**规则核（Rule Core）** 玩法规则的代码，游戏和各种模拟工具共用同一份。

**求解器（Level Solver）** 自动找出过关走法的工具。\
_Avoid_: Level Verifier、Level Evaluator

**验证器（Level Verifier）** 拿一条现成走法重放一遍，确认确实能过关的工具。\
_Avoid_: Level Solver、Level Evaluator

## 关卡生产与评估

**关卡工作台（Level Workbench）** 集中查看、编辑、试玩和管理关卡的工具。\
_Avoid_: 用 Level Editor 指代整个工作台。

**关卡评估器（Level Evaluator）** 衡量关卡难度等属性的工具。\
_Avoid_: Difficulty Bot、Level Solver
