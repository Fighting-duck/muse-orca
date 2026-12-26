# 标准流程与快速通道

先完成[接单判断](../SKILL.md)，按[业务线附加要求](domain_rules.md)核对本单限制。选择[标准流程](#标准流程)或[快速通道](#快速通道)。两条路径共用[发单核对方法](#发单时的核对方法)、[模型路由](model_routing.md)和[版本与结单规则](#版本与结单规则)。

## 标准流程

以每个可单独验收的子任务为记录单位。Muse 维护任务目录内的[派单日志](../templates/completion.md#派单日志)。**任务包规定做什么，日志记录实际发生了什么。** 变更时保留旧版，写明生效版本并通知相关 Bot。

| 步骤 | 主责 | 操作 | 进入下一步的凭据 |
| --- | --- | --- | --- |
| 1 对齐目标 | Muse | 复述目标、交付物、范围和通过标准，记录假设、歧义及指定审核人。 | 目标可核对，关键歧义已解决。 |
| 2 核实现场 | Muse | 查输入路径、版本、行数和数据口径，核对上次产出及审核结论。查 Bot 职责、忙闲、暂停状态、会话与实际配置。 | 有核查时间和来源。已删除、暂停或被否决的内容已排除。 |
| 3 拆解与选人 | Muse | 按交付物拆单，[创建 Orca Bot](#创建-orca-bot)单独派给 Bots Creater。列依赖、唯一写者、独立复核者及巡检节点，按[模型路由](model_routing.md)为生产和验收分别定档。无依赖的准备工作可并行。 | 每项有负责人、输出位置、验收方法和前置条件。共享文件无并发写入。 |
| 4 核对授权 | Muse、Shiyao | 按[授权与权限边界](authorization.md)逐项核对。人工模式用[派单方案](../templates/dispatch_plan.md)报批，已有授权则引用依据。 | 记录覆盖本次派发的授权和必要的单独确认。未获批项留待授权。 |
| 5 发单与接单 | Muse、接单 Bot | 保存[任务包](../templates/task_package.md)，运行[派单前检查](../SKILL.md#派单前检查)，复查现场和上游放行记录，按[标准派单格式](../templates/dispatch_message.md#标准派单)发送。 | 按[发单核对方法](#发单时的核对方法)确认消息可见，且收到本单当前版本的“已接单”回执。 |
| 6 执行与巡检 | 执行 Bot、Muse | Bot 按包执行并保存证据。Muse 按约定检查状态、进度和成本。遇到异常按[异常处理与恢复](exception.md)执行。 | 产物、证据及自检结果可读。只读审计也须提交报告文件。 |
| 7 独立验收 | 指定复核者、Muse | 按[验收记录](../templates/acceptance.md)逐条读原始证据、复算关键数字、核对分项总和。指定人工审核时等待本人对该版本的结论。 | 所有必验项通过，指定审核记录齐全，才可交下游。退回或待审均不得放行。 |
| 8 交付与结单 | Muse | 整合已放行产物，按仓库约定同步至 `D:\Users\Muse`，校验路径和内容，填写[交付汇报](../templates/completion.md)并补齐日志。 | 交付、必要同步及约定的最终审核均已完成。离线或校验失败标为待同步，补传核验后结单。 |

### 首次部署 Bots Creater

仅在已获准创建本地 Bot 且确需新建时执行。Muse 先核对 Orca 本机名册、原会话和待确认的卡片。名册不可用或有多个同名对象时先查证。已有 `Bots Creater` 时按实际 ID 定位主目录，直接核验现有实例，不重新部署。

**确认名册无此 Bot 且没有未决提案时**，由 Muse 在技能包根目录运行以下 PowerShell。复制整个 [bots-creater](../bots-creater/) 到当前用户的 `%USERPROFILE%\.orca\bots\` 下。目标已存在时保留原目录，继续核对注册状态。

```powershell
$source = Join-Path (Get-Location) 'bots-creater'
$root = Join-Path $env:USERPROFILE '.orca\bots'
$target = Join-Path $root 'bots-creater'
if (-not (Test-Path -LiteralPath $target)) {
    foreach ($file in 'bot.json', 'SOUL.md', 'skills\orca-bot-builder\SKILL.md') {
        if (-not (Test-Path -LiteralPath (Join-Path $source $file) -PathType Leaf)) {
            throw "随包的 bots-creater 缺少 $file，已停止部署。"
        }
    }
    New-Item -ItemType Directory -Path $root -Force -ErrorAction Stop | Out-Null
    Copy-Item -LiteralPath $source -Destination $root -Recurse -ErrorAction Stop
}
```

复制后刷新 Orca，检查 `orca bot list --json` 或应用名册。随包的 `bot.json` 来自模板，不能单凭其中的 ID 判定注册成功。

- **名册可见**。用名册返回的 ID 对照本机各主目录的 `bot.json`，核实名称、会话、[职责文件](../bots-creater/SOUL.md)和[创建技能](../bots-creater/skills/orca-bot-builder/SKILL.md)。缺件、身份不匹配或会话不可用时停报，不覆盖已有文件。
- **仍未注册**。请 Shiyao 在 Orca 的 **Bots → + → New bot → Start from scratch** 中创建 `Bots Creater`。Orca 可能分配 `bots-creater-2` 等新目录。核对新 ID 后，Muse 将随包职责写入新实例的默认 `SOUL.md`，将 `skills/orca-bot-builder/` 复制到该实例的 `skills/` 下。保留本机生成的 `bot.json`、`AGENTS.md`、`CLAUDE.md` 和记忆。已有自定义内容时先核实差异，不直接覆盖。

仅在 Orca 能找到对应会话且可读到创建技能时继续。首次部署只补齐创建专员，业务 Bot 仍由该专员提案。

### 创建 Orca Bot

1. **区分意图。** 仅评估需求、拟职责、复核或维护已有 Bot 时不发创建单。确需新建时，Muse 先查原单日志、会话中的未决卡片和名册，核实[授权](authorization.md)覆盖创建与配置。已有提案就跟进原卡片，即使名册尚无新 ID 也不重派。目标已存在或职责重叠时先核实能否复用。
2. **锁定收件人。** 在本机 Orca 名册中核对 `Bots Creater` 的实际 ID 与目标会话。若不存在，先按[首次部署步骤](#首次部署-bots-creater)处理。确认该 Bot 主目录下的 `skills/orca-bot-builder/SKILL.md` 可读。按[模型路由](model_routing.md#派单与核验)核对全局与会话配置，若显示 `Fast`，先核实该模式已关闭再发单。核对失败时暂停并报告 Shiyao。Muse 不代建业务 Bot，也不转给其他 Bot。
3. **发标准单。** 参照[任务包示例](../examples/任务包-v1.md)和[创建消息](../templates/dispatch_message.md#创建单)，写明新 Bot 的职责、禁区、权限、配置、技能需求与证据路径。按[模型路由](model_routing.md)分别记录创建工作的档位和新 Bot 的常规档位。预检任务包，核对回执。由 Bots Creater 在自己的会话中使用原版 [orca-bot-builder](https://github.com/aaitor/orca-bots/blob/main/skills/orca-bot-builder/SKILL.md)，只交付任务包约定的职责文件、Runbook 或头像候选。
4. **跟进卡片。** 收到“提案待确认”后核对编号、版本、拟建名称与卡片位置，记入[派单日志](../templates/completion.md#派单日志)。提醒 Shiyao 核对卡片并亲自点击 **Create bot**。任务授权允许提交提案，不能替代点击。等待期间不重复提交，不放行业务。卡片被编辑时核对变更，影响范围或验收时先更新任务包。拒绝、撤权或换版后停用原提案，按[异常处理](exception.md)核实现场。
5. **核实创建结果。** 由 Bots Creater 对照原卡片和新增 ID 配置新 Bot。新增技能须先报 Shiyao 审核，列清来源、用途、版本、权限与安装位置。卡片状态不明、身份冲突或部分成功时，保留证据查原会话与名册，禁止重发创建命令或删除重建。
6. **独立验收。** 收到“已创建待验收”后，独立复核者核对确认记录、Orca 新增记录、实际 ID、主目录及配置，回读 `SOUL.md`，查验实际权限、技能及审批依据。职责文字不能证明系统权限已受限。必验项缺证据不放行。通过后 Muse 更新名册记录，按授权另派后续业务。

## 快速通道

1. **确认。** Muse 复核[接单判断](../SKILL.md)、实际输入及 Bot 会话。无授权先[报批](../templates/dispatch_plan.md)。
2. **派发。** 按下方格式填写短包和[模型路由](model_routing.md#派单与核验)，用 `--quick` 做[派单前检查](../SKILL.md#派单前检查)。可见消息兼作短任务包，保存消息位置，按[发单核对方法](#发单时的核对方法)核对回执。
3. **独立核验。** 未参与生产的 Muse 打开产物，对照输入逐项验证，记录产物版本、结论和证据。无法直接判断时，暂停放行并补齐[标准流程](#标准流程)所需的复核安排。
4. **汇报。** 按[版本与结单规则](#版本与结单规则)核实交付与同步状态，写一行[派单日志](../templates/completion.md#派单日志)，向 Shiyao 报告结果、路径和未决项。

将 `<接单 Bot>` 换成实际收件人。短包各值用两侧带空格的 ` / ` 分隔。

```text
【快速单】Muse → <接单 Bot>
任务编号 / 版本：
输入 / 允许操作 / 输出：
通过条件 / 证据：
档位 / 决定维度 / effort / 升档条件：
停报条件：
请回复「已接单｜编号｜版本」或「阻塞｜编号｜版本｜原因」。
```

**示例**　已授权把一份清单转为 CSV，保留原件。Muse 比对字段名、逐行内容、行数与顺序，全部一致即可交付。若发现同名记录需要判断是否合并，先保留原记录，暂停合并并确认口径。

## 发单时的核对方法

- 刷新 Orca 本机名册，对照 `%USERPROFILE%\.orca\bots\` 中的实际主目录，按职责选人。新建前检查职责重叠。名册、模型供应和路径均以现场为准。
- 在 Orca APP 刷新对话，核对 session ID、更新时间和末条消息。主对话与分支无法区分时，请 Shiyao 在目标会话留标记。群发不可用时逐个发到可见对话并说明。
- 确认消息可见，核对[回执](../templates/dispatch_message.md#回执)来自目标 Bot。只有“已接单”且编号、版本相符才算接单，按授权模式告知 Shiyao 可查看的位置。
- 无回执记为“待接单”，先查原会话，避免重复执行。收到“阻塞”或编号、版本不符时，暂停受影响的工作，按[异常处理与恢复](exception.md)核实原因。
- 如另派复核 Bot，同样核对授权、可见性与回执。复核单输出验收结论，Muse 核实证据并按既定审核链放行。

## 版本与结单规则

审核结论只适用于记录中的产物版本。内容变更后，标明新版本，复验受影响项及相关依赖。涉及指定审核时，须取得审核人对新版本的明确结论。交付前，Muse 核对交付版本与审核通过的版本一致。

需要同步时，Muse 核对目标路径及文件内容。同步或校验未完成时，状态记为“待同步”，可以汇报进度，不能结单。无需同步时，在交付记录中注明“不适用”。
