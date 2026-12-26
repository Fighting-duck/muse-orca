<div align="center">

# Muse × Orca

**给 Muse 使用的本地 Orca 派单技能包**

让 Muse 找到合适的 Bot、分配任务、核验交付。缺少合适的角色时，由 Bots Creater 提交创建提案。

[流程总览](#流程总览) · [快速开始](#快速开始) · [首次部署](#首次部署) · [派单流程](#派单流程) · [本地验证](#本地验证) · [文档索引](#文档索引)

</div>

## 流程总览

<img src="assets/muse-orca-workflow.png" width="100%" alt="Muse 核对授权后优先复用现有 Bot。没有合适的 Bot 且获准创建时，由 Bots Creater 提案，你确认创建。新 Bot 通过独立验收后，Muse 再次核对业务授权。预检通过后派单，Bot 执行并提交证据。独立验收未通过则退回补正，通过后由 Muse 交付结单。">

如果你只授权[创建新 Bot](#创建新-bot)，Muse 会在新 Bot 通过验收后向你汇报，等你授权后再派业务单。

## 快速开始

**运行环境**　Windows · Orca · PowerShell · Python 3

用 Git 克隆仓库，或下载 ZIP 后解压。请保留完整目录结构，Muse 会从根目录的 [`SKILL.md`](SKILL.md) 加载 `orca-bot-dispatch`，按需读取流程、模板和随包的 Bot。

```powershell
git clone https://github.com/Fighting-duck/muse-orca.git
Set-Location -LiteralPath .\muse-orca
python scripts/preflight_check.py "examples/任务包-v1.md"
```

最后一条命令用模拟任务包验证格式，不会发送消息、写入 Orca 或创建 Bot。

### 给 Muse 的第一条指令

让 Muse 打开仓库根目录，先用一条只读请求试运行。

> Muse，请读取当前目录的 SKILL.md，检查本地有没有能比对两份清单的 Bot。列出可复用的角色和职责差异，先不派单。

确认需要新角色后，可以直接给 Muse 一份有明确边界的请求。

> Muse，授权在本地创建「清单核验员」。如果没有 Bots Creater，先从技能包部署。新 Bot 只读取指定的两份清单并报告差异，不改原件、不增加费用或技能。把创建卡片的位置发给我，验收通过后先不要派业务。

## 首次部署

**Muse 会在首次需要创建本地 Bot 时检查 `Bots Creater`。** 普通派单和只读评估不会触发部署。获得创建授权后，Muse 先查 Orca 名册、已有会话和未确认的创建卡片。

| 本地状态 | Muse 的操作 |
| --- | --- |
| Orca 名册中已有 `Bots Creater` | 按实际 ID 定位主目录，核对会话和技能后复用。保留现有配置与记忆。 |
| 名册无记录，也没有待确认的卡片或目标目录 | 将整个 [bots-creater](bots-creater/) 文件夹直接复制到当前用户的 `%USERPROFILE%\.orca\bots\`，保留目录名和内部结构。 |
| 已有待确认的卡片 | 返回原会话和卡片位置，等待确认，不重复创建。 |
| 目录已存在，名册无记录 | 保留目录，检查未完成的创建请求和注册状态。不要覆盖或重复复制。 |

复制后，应能在以下位置找到职责文件和创建技能。

```text
%USERPROFILE%\.orca\bots\bots-creater\
├── SOUL.md
├── bot.json
└── skills\orca-bot-builder\SKILL.md
```

> [!IMPORTANT]
> **复制文件后还要核对 Orca 名册。** 如果名册仍无记录且没有待确认的请求，请在 [Orca 的新建入口](https://github.com/stablyai/orca/blob/main/docs/site/content/docs/bots/index.mdx) 创建名为 `Bots Creater` 的 Bot。Orca 可能分配 [带数字后缀的目录](https://github.com/stablyai/orca/blob/main/src/main/bots/core/bot-home-allocation.ts#L97-L109)。Muse 按新 ID 找到实际主目录，补齐职责和技能，保留 Orca 生成的身份文件。见[首次部署步骤](references/dispatch_sop.md#首次部署-bots-creater)。

## 派单流程

本包在流程和模板中用 `Shiyao` 指代负责授权、裁决和最终验收的用户。

| 环节 | 负责人 | 完成标志 |
| --- | --- | --- |
| 明确范围 | 你和 Muse | 交付物、授权范围、预算与验收条件明确 |
| 派单 | Muse | 选择执行者与独立复核者，预检通过，收到编号和版本匹配的回执 |
| 执行 | 接单 Bot | 按当前任务包交付产物、自检结果与证据 |
| 验收与交付 | 独立复核者、Muse | 验收通过，交付版本一致，必要的同步已完成 |

普通任务默认采用[标准流程](references/dispatch_sop.md#标准流程)。单 Bot、低风险可恢复、Muse 能独立核验且无需专审或单独确认的工作，可用[快速短包](references/dispatch_sop.md#快速通道)。

### 创建新 Bot

新建业务 Bot 始终走标准流程。Muse 将[创建单](templates/dispatch_message.md#创建单)交给 **Bots Creater**，由它在自己的会话中提交 Orca 卡片。

- **提案待确认**　核对卡片上的名称、职责和配置，再点击 **Create bot**。已有卡片时沿用原单，不重复提交。
- **已创建待验收**　核对实际 ID、主目录、`SOUL.md`、权限与技能。需要新增技能时，先审核来源、用途和安装范围。
- **放行**　Muse 才能按授权另派业务。创建「清单核验员」与让它处理真实清单是两张单。

## 本地验证

在仓库根目录运行测试，无需连接 Orca。

```powershell
python -B -m unittest discover -s tests -v
```

真实派单前，按所选流程运行一条预检命令。文件使用 UTF-8 编码，路径替换为实际任务包或短包的位置。

```powershell
python scripts/preflight_check.py "任务包.md"
python scripts/preflight_check.py --quick "短包.txt"
```

预检退出码 `0` 表示格式检查通过，`1` 表示任务包需要修改，`2` 表示参数或读取错误。脚本不会核实真实授权、在线状态或卡片结果。

## 文档索引

| 我想了解 | 入口 |
| --- | --- |
| Muse 何时可以派单 | [技能入口](SKILL.md) · [授权规则](references/authorization.md) · [业务要求](references/domain_rules.md) |
| 如何选人、定档、处理阻塞 | [派单流程](references/dispatch_sop.md) · [模型路由](references/model_routing.md) · [异常恢复](references/exception.md) |
| 怎样写一张可执行的单 | [派单方案](templates/dispatch_plan.md) · [任务包](templates/task_package.md) · [发单与回执](templates/dispatch_message.md) · [完整示例](examples/任务包-v1.md) |
| 如何确认完成 | [验收记录](templates/acceptance.md) · [交付与日志](templates/completion.md) |
| Bots Creater 如何工作 | [角色职责](bots-creater/SOUL.md) · [随包技能](bots-creater/skills/orca-bot-builder/SKILL.md) · [Orca 官方指南](https://github.com/stablyai/orca/blob/main/src/cli/skills/guides/orca-cli/references/takeover.md) |

## 第三方组件

[`orca-bot-builder`](https://github.com/aaitor/orca-bots/tree/622a67314d5a274b0b531b87ff3160d0bd8e463b/skills/orca-bot-builder) 由 Aitor Argomaniz 开发，采用 [MIT 许可证](bots-creater/skills/orca-bot-builder/LICENSE)。随包版本保留脚本、模板和文档，省略示例 PNG 图片。生成头像时另需 Python 3.9+ 和 Pillow。
