<div align="center">

# Muse × Orca

**给 Muse 使用的本地 Orca 派单技能包**

让 Muse 找到合适的 Bot、分配任务、核验交付。缺少合适的角色时，由 Bots Creater 提交创建提案。

[流程总览](#流程总览) · [快速开始](#快速开始) · [首次部署](#首次部署) · [创建 Bot 图解](bots-creater/README.md) · [派单流程](#派单流程) · [本地验证](#本地验证) · [文档索引](#文档索引)

</div>

## 流程总览

<img src="assets/muse-orca-workflow.png" width="100%" alt="Muse 核对授权后优先复用现有 Bot。没有合适的 Bot 且获准创建时，由 Bots Creater 提案，你确认创建。新 Bot 通过独立验收后，Muse 再次核对业务授权。预检通过后派单，Bot 执行并提交证据。独立验收未通过则退回补正，通过后由 Muse 交付结单。">

如果你只授权[创建新 Bot](#创建新-bot)，Muse 会在新 Bot 通过验收后向你汇报，等你授权后再派业务单。

## 快速开始

### 在 Windows 上试运行

在 Windows PowerShell 或 PowerShell 7 中使用 Python 3 即可完成离线预检。实际派单还需要可用的本机 Orca 会话，以及能读取本项目、运行预检、访问 Orca 名册和目标会话的调度助手。本项目把这个角色称为 **Muse**，无需先创建一个叫 Muse 的 Bot。

下载 ZIP 并解压，在含 [SKILL.md](SKILL.md) 的目录打开 PowerShell。使用 Git 的用户也可以运行以下两条命令。

```powershell
git clone https://github.com/Fighting-duck/muse-orca.git
Set-Location -LiteralPath .\muse-orca
```

在技能包根目录运行以下命令。若没有 `py` 启动器，把本文命令中的 `py -3` 换成[已核实可用的 Python 3 入口](references/environment.md#windows-首次检查)，例如 `python`。

```powershell
py -3 -X utf8 scripts/preflight_check.py "examples/任务包-v1.md"
```

看到“任务包静态检查通过”即表示示例可用。这里没有提供待发正文，提示尚未检查正文是正常的。脚本不会向 Orca 发消息或创建 Bot。

### 给 Muse 的第一条指令

让调度助手打开技能包根目录，先做[只读环境检查](references/environment.md)。不需要填写个人配置文件。

> 请读取当前目录的 SKILL.md，作为 Muse 检查本机环境。确认 Python 入口、Orca 名册、可用模型和能比对清单的 Bot。告诉我哪些步骤可用、缺什么。先不派单、不安装、不创建。

确认需要新角色后，可以直接给 Muse 一份有明确边界的请求。

> Muse，授权在本地创建「清单核验员」。如果没有 Bots Creater，请引导我在 Orca 注册创建专员，授权你为它安装随包的职责、模板、合成脚本和创建技能。新 Bot 只读取指定的两份清单并报告差异，不改原件、不增加费用或额外技能。把创建卡片的位置发给我，验收通过后先不要派业务。

## 首次部署

**Muse 会在首次需要创建本地 Bot 时检查 `Bots Creater`。** 普通派单和只读评估不会触发部署。获得创建授权后，Muse 先查 Orca 名册、已有会话和未确认的创建卡片。

| 本地状态 | Muse 的操作 |
| --- | --- |
| Orca 名册中已有 `Bots Creater` | 按实际 ID 定位主目录，核对职责、会话和技能后复用。保留现有配置与记忆。 |
| 名册可读，确认没有实例、待确认卡片或遗留目录 | 请你在 Orca 中注册创建专员，再按新 ID 定位本机实例。 |
| 已有待确认的卡片 | 返回原会话和卡片位置，等待确认，不重复创建。 |
| 名册不可读、同名多例或仅有遗留目录 | 先核实身份和注册状态，不覆盖、不重复创建。 |

需要首次注册时，在 Orca 的 **Bots → + → New bot → Start from scratch** 创建名为 `Bots Creater` 的专员，选择你本机可用且已授权的执行环境。Muse 核对实际 ID 与主目录后，仅为这个新实例安装以下资源。

```text
<本机创建专员的实际主目录>\
├── SOUL.md
├── templates\execution_principles.md
├── scripts\compose_soul.py
└── skills\orca-bot-builder\    （完整技能目录，含 SKILL.md 和 LICENSE）
```

> [!IMPORTANT]
> **保留本机身份与记忆。** 已有创建专员可直接从新创建单指定的[随包目录](bots-creater/)读取资源，无需改动它的主目录。不要把整个目录复制成 Bot，也不要覆盖本机的 `bot.json`、`AGENTS.md`、`CLAUDE.md` 或记忆。完成后按[首次部署步骤](references/dispatch_sop.md#首次部署-bots-creater)回读核验。

## 派单流程

委托 Muse 调度任务的人称为“派单用户”，负责授权、裁决和最终验收。无需配置姓名。你可以直接说“请叫我李老师”，Muse 会在报批和汇报时使用这个称呼。未指定时，Muse 依次参考你的称呼偏好和可信的会话显示名，无法确定时用“您”或省略称呼。详见[称呼规则](SKILL.md#如何称呼派单用户)。

| 环节 | 负责人 | 完成标志 |
| --- | --- | --- |
| 明确范围 | 你和 Muse | 交付物、授权范围、预算与验收条件明确 |
| 派单 | Muse | 选择执行者与独立复核者，预检通过，收到编号和版本匹配的回执 |
| 执行 | 接单 Bot | 按当前任务包交付产物、自检结果与证据 |
| 验收与交付 | 独立复核者、Muse | 验收通过，交付版本一致，必要的同步已完成 |

普通任务默认采用[标准流程](references/dispatch_sop.md#标准流程)。单 Bot、低风险可恢复、Muse 能独立核验且无需专审或单独确认的工作，可用[快速短包](references/dispatch_sop.md#快速通道)。

Muse 按职责匹配已有业务 Bot，按[任务难度和可用能力](references/model_routing.md)选择模型。同一模型可承担多个档位，复核者仍须独立。没有指定[交付位置](references/environment.md#交付位置)且任务包和项目均无约定时，产物放在本单任务目录的 `deliverables/` 下。额外同步需明确要求和授权。

### 创建新 Bot

第一次创建时，可跟着[创建 Bot 指南与流程图](bots-creater/README.md)操作。指南用「清单核验员」演示如何授权、确认卡片、验收和派发第一单。

新建业务 Bot 始终走标准流程。Muse 将[创建单](templates/dispatch_message.md#创建单)交给 **Bots Creater**，由它在自己的会话中提交 Orca 卡片。确认后，专员按[合成步骤](bots-creater/SOUL.md#新-bot-的-soulmd)将[自主执行原则](bots-creater/templates/execution_principles.md)全文、版本号和角色边界写入新 Bot 的 `SOUL.md`。例如开发者可修复授权范围内的产物，复核者只能记录问题并退回。普通派单无需重复这些规则。

原则版本与任务包版本独立。修订原则时更新模板标题中的版本号和创建示例。新 Bot 运行时无须访问模板，已有 Bot 不会被自动更新。

- **提案待确认**　核对卡片上的名称、职责和配置，再点击 **Create bot**。已有卡片时沿用原单，不重复提交。
- **已创建待验收**　核对实际 ID、主目录、`SOUL.md`、权限与技能。需要新增技能时，先审核来源、用途和安装范围。
- **放行**　Muse 才能按授权另派业务。创建「清单核验员」与让它处理真实清单是两张单。

## 本地验证

在仓库根目录运行测试，无需连接 Orca。

```powershell
py -3 -B -X utf8 -m unittest discover -s tests -v
```

真实派单前，按所选流程运行一条预检命令。标准流程同时检查任务包和待发正文，快速通道直接检查短包。文件使用 UTF-8 编码，路径替换为实际位置。

```powershell
py -3 -X utf8 scripts/preflight_check.py "任务包.md" --message "派单.txt"
py -3 -X utf8 scripts/preflight_check.py --quick "短包.txt"
```

平台无法调节 `effort` 时填“平台默认”。Fast 默认禁用。仅在核实用户明确允许本单使用 Fast 后才给该次命令追加 `--allow-fast`。该参数只影响静态检查，不开启模式，也不授权付费。

预检退出码 `0` 表示格式检查通过，`1` 表示任务包或正文需要修改，`2` 表示参数或读取错误。通过后原样发送多行正文。脚本不会核实真实授权、在线状态或卡片结果。

## 文档索引

| 我想了解 | 入口 |
| --- | --- |
| 如何检查环境和确定输出位置 | [本机环境与交付位置](references/environment.md) |
| Muse 何时可以派单 | [技能入口](SKILL.md) · [授权规则](references/authorization.md) · [业务要求](references/domain_rules.md) |
| 如何选人、定档、处理阻塞 | [派单流程](references/dispatch_sop.md) · [模型路由](references/model_routing.md) · [异常恢复](references/exception.md) |
| 怎样写一张可执行的单 | [派单方案](templates/dispatch_plan.md) · [任务包](templates/task_package.md) · [发单与回执](templates/dispatch_message.md) · [完整示例](examples/任务包-v1.md) |
| 如何确认完成 | [验收记录](templates/acceptance.md) · [交付与日志](templates/completion.md) |
| Bots Creater 如何工作 | [角色职责](bots-creater/SOUL.md) · [随包技能](bots-creater/skills/orca-bot-builder/SKILL.md) · [Orca 官方指南](https://github.com/stablyai/orca/blob/main/src/cli/skills/guides/orca-cli/references/takeover.md) |

## 第三方组件

[`orca-bot-builder`](https://github.com/aaitor/orca-bots/tree/622a67314d5a274b0b531b87ff3160d0bd8e463b/skills/orca-bot-builder) 由 Aitor Argomaniz 开发，采用 [MIT 许可证](bots-creater/skills/orca-bot-builder/LICENSE)。随包版本保留脚本、模板和文档，省略示例 PNG 图片。生成头像时另需 Python 3.9+ 和 Pillow。
