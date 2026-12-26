---
name: orca-bot-dispatch
description: Muse 向本地 Orca Bots 派单时使用。适用于判断能否派单、安排 Scout 调研、委托 Bots Creater 创建 Orca Bot、拆分任务、选择执行与复核 Bot、确认接单、巡检、异常恢复、验收和交付结单。
---

# Muse 向本地 Orca Bots 派单

## 职责边界

- **Shiyao** 定目标、授权、裁决冲突并验收最终成果。
- **Muse** 负责调度、查证、整合和汇报，不代替指定写作者执笔或指定规划者选候选。
- **Bots Creater** 是 Muse [创建本地业务 Bot](references/dispatch_sop.md#创建-orca-bot)的唯一执行者。已获创建授权但本机缺少该角色时，Muse 先按[首次部署步骤](references/dispatch_sop.md#首次部署-bots-creater)将随包的 [bots-creater](bots-creater/) 复制到 `%USERPROFILE%\.orca\bots\`，核实 Orca 名册和会话。已有实例时直接复用，不覆盖。
- 创建业务 Bot 只走标准流程。Bots Creater 使用 `orca-bot-builder` 提交提案，Shiyao 在 Orca 卡片确认创建。独立验收放行后，Muse 才能另派业务单。
- **执行 Bot** 只接 Muse 的单，按当前有效任务包生产。
- **复核者** 必须独立于生产者，任何人不得自审。指定 Shiyao 为唯一审核人时，其他检查仅供参考。

## 接单先做三个判断

### 1. 现在能否派单

先按[授权与权限边界](references/authorization.md)逐项核对指令、歧义、单独确认和有效授权。无授权时可核实情况、拟订[派单方案](templates/dispatch_plan.md)，获批后再派。遇到叫停、撤权或改向，立即按[异常处理与恢复](references/exception.md)处理已有任务。

涉及科研、论文、视频、程序项目或学习时，同时检查[业务线附加要求](references/domain_rules.md)，将适用的限制写入方案和验收项。

### 2. 是否需要 Scout

仅当立项、产品、选题或市场机会仍需判断“值不值得做”时，才把调研列为首个子任务。**派 Scout 也要经过授权。** 若只批了调研，交回结论后等待执行授权。若获批的 PLAN 已写明继续条件，满足条件后才进入制作，否则交 Shiyao 决定。

Scout 提交可核实的样本与数据底表、普通或失利样本、最强反证及最小验证方案。Muse 原样保留反对意见。Scout 不派单、不扩编、不承诺投入。

### 3. 走哪条路径

以下四项同时满足才可走快速通道。任一项不满足或执行中失效，转标准流程，沿用仍然有效的证据和授权。

- [ ] 只有一个执行 Bot，无跨 Bot 依赖。
- [ ] 风险低，可恢复，有明确的恢复方法。
- [ ] 验收结果可直接核对，Muse 未参与生产且能独立核验。
- [ ] 无指定专审、终审或须单独确认的动作。

按[标准流程与快速通道](references/dispatch_sop.md)执行。两条路径都按[模型路由](references/model_routing.md)选档，核对回执、独立验收，并核实交付版本和同步状态。

## 派单前检查

发单前用 Python 3 运行[只读检查脚本](scripts/preflight_check.py)。在本目录执行，按任务选择一条命令。

```powershell
python scripts/preflight_check.py "任务包.md"
python scripts/preflight_check.py --quick "短包.txt"
```

标准流程检查[任务包文件](templates/task_package.md)，通过后按[标准派单格式](templates/dispatch_message.md#标准派单)发送执行单或复核单。快速通道直接检查[短包消息](references/dispatch_sop.md#快速通道)，可用 `--quick -` 从标准输入读取消息，无需另存文件。输入使用 UTF-8。

退出码 `0` 表示静态检查通过，`1` 表示任务包需修改，`2` 表示参数或读取错误。脚本不派单。授权原文、上游放行、实际输入、业务要求、快速通道资格及 Bot 现场状态仍由 Muse 核实。

## 记录与维护

- 标准流程用[任务包](templates/task_package.md)约定工作，用[验收记录](templates/acceptance.md)核对放行依据，按[交付汇报与派单日志](templates/completion.md)记录经过和结果。快速通道按[短包和简要记录要求](references/dispatch_sop.md#快速通道)执行。
- Muse 根据日志校准路由。同类错误第二次出现时优先补测试或自动检查。实时名册、额度和具体会话不固化进正文。调度、模型路由和外部工具安全技能各按自身职责执行。
- 本入口维护职责和接单判断，细则改对应的 `references/` 文件，记录格式改 `templates/`。
