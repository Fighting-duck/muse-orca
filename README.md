# Muse 派单与 Orca Bot 创建

把目标交给 Muse。Muse 核实授权、选择执行者、跟进回执并安排独立验收。需要新增本地 Orca Bot 时，由 **Bots Creater** 提交创建卡片，**Shiyao 在 Orca 中确认**。新 Bot 通过验收后才接业务单。

| 技能 | 谁使用 | 负责什么 |
| --- | --- | --- |
| [orca-bot-dispatch](SKILL.md) | Muse | 判断能否派单，拆分任务，选择模型，跟进执行、验收与交付 |
| [orca-bot-creator](bot-skills/orca-bot-creator/SKILL.md) | Bots Creater | 查重、设计角色、提交创建提案，确认后配置新 Bot 并交回证据 |

两份技能都是供智能体执行的操作指南。项目里的 Python 脚本只读检查任务包，不会发送消息或创建 Bot。

## 快速开始

在 Muse 会话里使用 `orca-bot-dispatch`。说明想得到什么、允许动哪些文件、如何判断完成，以及这次是只出方案还是可以执行。

**只想评估是否需要新 Bot**，可以这样说。

> Muse，先查现有 Bot 有没有能比对两份清单的。请给出复用或新建的建议，暂不派单。

**确定要新建**，可以这样说。

> Muse，授权你把创建“清单核验员”的任务派给 Bots Creater。用 Codex，只读我指定的两份清单并报告差异，不改原件，不新增费用、工具或技能。请把创建卡片的位置发给我，等我确认。创建后独立验收，先不派业务。

收到卡片位置后，在 **Bots Creater 的原会话**中核对名称、职责和配置。符合预期再点 **Create bot**。若修改了卡片，告诉 Muse 哪些内容有变化，以便按实际版本核验。

## 普通任务怎么派

1. **确认范围。** Muse 检查[授权](references/authorization.md)和[业务要求](references/domain_rules.md)。无有效授权时先交[派单方案](templates/dispatch_plan.md)。仅在需要判断是否值得做时，安排获授权的 Scout 调研。
2. **选人和定档。** 按交付物拆任务，明确唯一写者与独立复核者。依据[模型路由](references/model_routing.md)分别给执行和验收定档。
3. **选流程并预检。** 常规任务填写[标准任务包](templates/task_package.md)。仅当单 Bot、低风险可恢复、Muse 可独立直验、无专审或单独确认事项时，才用[快速短包](references/dispatch_sop.md#快速通道)。创建 Bot 始终走标准流程。
4. **发单与跟进。** 按[派单消息与回执](templates/dispatch_message.md)向核对过的会话发送。编号、版本和接单人一致才算接单。未收到回执先查原会话。遇到冲突或停工按[异常处理](references/exception.md)执行。
5. **验收与结单。** 复核者对照原始证据填写[验收记录](templates/acceptance.md)。Muse 核对交付版本和必要的同步状态，更新[交付汇报与派单日志](templates/completion.md)。快速通道按简要记录要求执行。

## 创建 Bot 时如何跟进

Muse 先查原单、未决卡片和现有 Bot。需要新建时，将目标写成 `【创建 Orca Bot】清单核验员`，执行 Bot 和唯一写者都填 `Bots Creater`。创建工作的模型档位与新 Bot 的默认模型分开记录。

| 当前状态 | 下一步 |
| --- | --- |
| 已接单 | Bots Creater 核对角色、权限和配置，在自己的 Bot 会话用 `orca bot create --offer` 提交一次提案。 |
| 提案待确认 | Muse 告知 Shiyao 卡片位置。等待本人确认，未生成 ID 时也不重复提交。 |
| 已创建待验收 | Bots Creater 交回实际 ID、目录、职责文件和核查记录。独立复核者逐项核对。 |
| 阻塞 | 保留原单、卡片和已有 ID。查明名称不符、权限缺口或部分创建等原因后再继续。 |
| 放行 | Muse 更新名册记录。若还要执行具体业务，按授权另行派单。 |

新 Bot 需要额外技能时，先列出用途、来源、版本、依赖、权限和安装位置，交 Shiyao 审核。只在批准范围内安装。写进 `SOUL.md` 的职责约束与系统实际权限要分别核实。

完整示例见[创建任务包](examples/任务包-v1.md)、[创建消息与状态回报](templates/dispatch_message.md#创建单)和[创建流程](references/dispatch_sop.md#创建-orca-bot)。Orca 的卡片机制见[官方 Bot 指南](https://github.com/stablyai/orca/blob/main/src/cli/skills/guides/orca-cli/references/takeover.md)。

## 在本地验证

在项目根目录用 Python 3 运行以下命令。示例使用模拟授权，只用于演练。

```powershell
python scripts/preflight_check.py "examples/任务包-v1.md"
python -B -m unittest discover -s tests -v
```

实际派单前把标准任务包另存到任务目录，替换示例内容和授权依据，核对「当前有效包路径」。用 UTF-8 保存文件，按所选流程执行一条命令。

```powershell
python scripts/preflight_check.py "任务包.md"
python scripts/preflight_check.py --quick "短包.txt"
```

退出码 `0` 表示静态检查通过，`1` 表示内容需修正，`2` 表示参数或文件读取错误。预检按目标开头的创建标记检查名称与派单对象。真实授权、会话、卡片确认、实际权限和验收结果仍需现场核实。

## 技能位置与排查

- Muse 使用本项目根目录的 [SKILL.md](SKILL.md)，配合 `references/`、`templates/`、`examples/` 和 `scripts/`。
- Bots Creater 的专属技能位于 `C:\Users\XiaoYao\.orca\bots\bots-creater\skills\orca-bot-creator\SKILL.md`，它的 `SOUL.md` 指向该文件。项目里的 [技能源文件](bot-skills/orca-bot-creator/SKILL.md) 便于审阅和维护。更新源文件后要同步安装副本，两处不会自动同步。
- 在 Orca 打开 **Bots Creater → 设置 → 技能 → Bots Creater 自己的技能**，可以查看 `orca-bot-creator`。若模型栏显示 `Fast`，按项目的[模型规则](references/model_routing.md#派单与核验)先核实全局和会话配置，确认关闭后再发单。
- 若找不到卡片，先核对 Bots Creater 的身份、原会话和技能文件。普通终端执行预检不会产生卡片。切勿通过手建目录或改写 `bot.json` 补建 Bot。
