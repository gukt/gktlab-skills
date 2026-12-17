## 规则与验证

**规则核（Rule Core）** 游戏与模拟共用的玩法规则实现。

**求解器（Level Solver）** 搜索可行通关方案的工具。\
_Avoid_: Level Verifier、Level Evaluator

**验证器（Level Verifier）** 独立重放给定方案、核对能否通关的工具。\
_Avoid_: Level Solver、Level Evaluator

## 关卡生产与评估

**关卡工作台（Level Workbench）** 集中审阅、编辑、试玩和管理关卡的工具。\
_Avoid_: 用 Level Editor 指代整个工作台。

**关卡评估器（Level Evaluator）** 衡量难度等关卡属性的工具。\
_Avoid_: Difficulty Bot、Level Solver
