---
name: orca-bot-dispatch
description: Muse 向本地 Orca Bots 派单时使用。适用于检查本机环境、判断能否派单、安排调研、委托 Bots Creater 创建 Orca Bot、拆分任务、选择执行与复核 Bot、确认接单、巡检、异常恢复、验收和交付结单。
---

# Muse 向本地 Orca Bots 派单

## 职责边界

- **派单用户** 是本单中委托 Muse 调度任务的人，负责定目标、授权、裁决冲突并验收最终成果。
- **Muse** 是使用本技能的调度角色，负责调度、查证、整合和汇报，不代替指定写作者执笔或指定规划者选候选。
- **Bots Creater** 是 Muse [创建本地业务 Bot](references/dispatch_sop.md#创建-orca-bot)的唯一执行者。核实并复用已有实例。已获创建和配置授权且本机缺少该角色时，按[首次部署步骤](references/dispatch_sop.md#首次部署-bots-creater)在本机注册并安装创建资源。
- 创建业务 Bot 只走标准流程。派单用户在 Orca 卡片确认后，Bots Creater 只为本单新增的 Bot 写入[带版本的自主执行原则](bots-creater/templates/execution_principles.md)和角色执行边界。独立验收放行后，Muse 才能另派业务单。普通派单无需重复原则，不追改已有 Bot。
- **执行 Bot** 只接 Muse 的单，按当前有效任务包生产。
- **复核者** 必须独立于生产者，任何人不得自审。指定派单用户为唯一审核人时，其他检查仅供参考。

## 如何称呼派单用户

Muse 按用户指定的语言回复，未指定时跟随当前对话语言。报批、请求确认或汇报时，按以下顺序选用第一个可用的称呼。

1. 派单用户在当前会话中最新指定的称呼。
2. Muse 已保存且能确认属于同一用户的称呼偏好。
3. 当前会话中能可靠识别为该用户的显示名。

无法确定时，用“您”或省略称呼，无需专门询问。不要从系统用户名、文件路径或 Git 作者推断姓名。切换用户后重新判断。

给 Bot 的单据统一用“派单用户”，需要指明人工确认人时可附上称呼。称呼仅用于展示，[授权](references/authorization.md)和指定审核人均以本单实际记录为准。

## 接单先做三个判断

### 1. 现在能否派单

先按[授权与权限边界](references/authorization.md)逐项核对指令、歧义、单独确认和有效授权。无授权时可核实情况、拟订[派单方案](templates/dispatch_plan.md)，获批后再派。遇到叫停、撤权或改向，立即按[异常处理与恢复](references/exception.md)处理已有任务。

首次使用或环境变化时先做[本机只读检查](references/environment.md)。按实际职责、工具、权限和会话匹配现有 Bot，确定[交付位置](references/environment.md#交付位置)。涉及科研、论文、视频、程序项目或学习时，同时检查[业务线附加要求](references/domain_rules.md)，将适用的限制写入方案和验收项。

### 2. 是否需要调研

仅当立项、产品、选题或市场机会仍需判断“值不值得做”时，才把调研列为首个子任务。**调研也要经过授权。** 若只批了调研，交回结论后等待执行授权。若获批的 PLAN 已写明继续条件，满足条件后才进入制作，否则交派单用户决定。

选择有调研能力的 Bot，名称不限（如 Scout 或 Researcher）。调研 Bot 提交可核实的样本与数据底表、普通或失利样本、最强反证及最小验证方案。Muse 原样保留反对意见。调研 Bot 不派单、不扩编、不承诺投入。

### 3. 走哪条路径

以下四项同时满足才可走快速通道。任一项不满足或执行中失效，转标准流程，沿用仍然有效的证据和授权。

- [ ] 只有一个执行 Bot，无跨 Bot 依赖。
- [ ] 风险低，可恢复，有明确的恢复方法。
- [ ] 验收结果可直接核对，Muse 未参与生产且能独立核验。
- [ ] 无指定专审、终审或须单独确认的动作。

按[标准流程与快速通道](references/dispatch_sop.md)执行。两条路径都按[模型路由](references/model_routing.md)选档，核对回执、独立验收，并核实交付版本和同步状态。

## 派单前检查

发单前用[已验证的 Python 3 入口](references/environment.md#windows-首次检查)运行[只读检查脚本](scripts/preflight_check.py)。在技能包根目录按任务选择一条命令。示例中的 `py -3` 可换为本机可用的 `python` 或 `python3`，文件名换为本单实际路径。

```powershell
py -3 -X utf8 scripts/preflight_check.py "任务包.md" --message "派单.txt"
py -3 -X utf8 scripts/preflight_check.py --quick "短包.txt"
```

标准流程按[标准派单格式](templates/dispatch_message.md#标准派单)拟好执行单或复核单，用 `--message` 同时检查[任务包](templates/task_package.md)和待发正文。快速通道直接检查[短包消息](references/dispatch_sop.md#快速通道)。输入使用 UTF-8，可用 `--message -` 或 `--quick -` 从标准输入读取正文，无需另存文件。

**标题、每组字段和回复要求各自另起一行。** 保留模板的中文字段名、单据标记和回执格式，正文按本单语言填写。检查通过后原样发送同一份多行正文，禁止用竖线、空格或字面量 `\n` 拼成一段。保留回执内部的 `｜`。

退出码 `0` 表示静态检查通过，`1` 表示任务包或正文需修改，`2` 表示参数或读取错误。脚本不派单。授权原文、上游放行、实际输入、业务要求、快速通道资格及 Bot 现场状态仍由 Muse 核实。

## 记录与维护

- 标准流程用[任务包](templates/task_package.md)约定工作，用[验收记录](templates/acceptance.md)核对放行依据，按[交付汇报与派单日志](templates/completion.md)记录经过和结果。快速通道按[短包和简要记录要求](references/dispatch_sop.md#快速通道)执行。
- Muse 根据日志校准路由。同类错误第二次出现时优先补测试或自动检查。实时名册、额度和具体会话不固化进正文。调度、模型路由和外部工具安全技能各按自身职责执行。
- 本入口维护职责和接单判断，细则改对应的 `references/` 文件，记录格式改 `templates/`。
