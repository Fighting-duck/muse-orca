"""只读检查 Muse 派单前的标准任务包、待发正文或快速通道短包。"""

import argparse
import os
import re
import sys
from pathlib import Path


COMMON = ("任务编号", "版本", "档位", "决定维度", "effort", "升档条件", "停报条件")
QUICK = ("输入", "允许操作", "输出", "通过条件", "证据")
STANDARD = (
    "当前有效包路径", "目标", "背景", "上游放行凭据", "授权依据", "单独确认记录", "成本边界",
    "执行 Bot", "唯一写者", "复核者", "指定审核人", "实查输入", "输入版本", "口径", "核查时间",
    "范围内", "禁止事项", "假设与未决项", "交付路径与格式", "证据路径", "巡检间隔", "状态文件",
    "超时判定", "可自行修复项", "恢复方式",
)
ALLOW_NA = {
    "背景", "上游放行凭据", "单独确认记录", "指定审核人", "输入版本", "禁止事项",
    "假设与未决项", "巡检间隔", "状态文件", "超时判定", "可自行修复项",
}
NA = {"无", "不适用", "无需", "n/a"}
EMPTY = {"", "-", "---", "?", "？", "...", "…", "todo", "tbd", "待填", "待填写", "待定", "待补", "待核实", "待确认"}
DIMENSIONS = ("规格清晰度", "判断深度", "出错代价", "可验证性", "上下文广度", "新颖度")
ACCEPTANCE = ["验收项编号", "检查方法", "通过门槛", "所需证据"]
# 允许“已批准本地处理，未授权对外发布”这类限定范围的说明。
BLOCKED = re.compile(
    r"^待|待(授权|审|确认|批准|放行)|未(获批|批准|确认|审核|放行|通过)"
    r"|^(未|无)授权|(未|无)授权$|已(撤销|撤权|过期|失效)|退回|暂停"
)


def split_fields(text):
    # 只按独立的斜杠分隔，保留文件路径、URL 和日期。
    return [part.strip() for part in re.split(r"(?<!\S)/(?!\S)", text)]


def check_message(text, quick=False):
    # 只检查行首，保留回执里的「｜」和长字段的续行。
    lines = [line.strip() for line in text.splitlines() if line.strip()]
    titles = ("【快速单】",) if quick else ("【执行单】", "【复核单】")
    if quick:
        labels = ("输入 / 允许操作 / 输出", "通过条件 / 证据", "档位 / 决定维度 / effort / 升档条件")
    else:
        labels = ("当前有效包路径", "任务", "边界", "交付 / 证据", "验收")
    missing = []
    if not lines or not lines[0].startswith(titles):
        missing.append("派单标题")
    for label in ("任务编号 / 版本", *labels, "停报条件"):
        if not any(line.startswith((label + "：", label + ":")) for line in lines):
            missing.append(label)
    if not any(line.startswith("请") and "回复" in line for line in lines):
        missing.append("回复要求")
    if missing:
        return ["请按派单模板补齐并用真实换行单独起行：" + "、".join(missing) + "。"]
    return []


def parse_package(text, quick):
    fields = {}
    errors = []
    in_checks = False
    check_ids = set()

    for number, raw in enumerate(text.splitlines(), 1):
        line = raw.strip()
        if not line or line.startswith("```"):
            in_checks = False
            continue

        if not quick and ("｜" in line or "|" in line):
            row = line.replace("｜", "|")
            if row.startswith("|") and row.endswith("|"):
                row = row[1:-1]
            cells = [c.strip() for c in row.split("|")]
            if cells == ACCEPTANCE:
                in_checks = True
                continue
            if in_checks:
                if all(re.fullmatch(r":?-{3,}:?", c) for c in cells):
                    continue
                if len(cells) != 4 or any(c.casefold() in EMPTY or c.casefold() in NA for c in cells):
                    errors.append(f"第 {number} 行验收项需填写完整的四列。")
                elif cells[0] in check_ids:
                    errors.append(f"第 {number} 行验收项编号重复。")
                else:
                    check_ids.add(cells[0])
                continue

        parts = re.split(r"[:：]", line, maxsplit=1)
        label = parts[0].strip()
        if label == "实查输入、版本、口径、核查时间":
            label = "实查输入 / 输入版本 / 口径 / 核查时间"
        names = split_fields(label)
        if len(parts) != 2 or names[0] not in COMMON + STANDARD + QUICK:
            if in_checks:
                errors.append(f"第 {number} 行验收项需用「｜」分隔四列。")
            continue
        in_checks = False
        content = parts[1].strip()
        values = split_fields(content) if len(names) > 1 else [content]
        if not content:
            values = [""] * len(names)
        elif len(names) != len(values):
            errors.append(f"第 {number} 行「{label}」应填 {len(names)} 项，用「 / 」分隔。")
            continue
        for name, value in zip(names, values):
            if name in fields:
                errors.append(f"第 {number} 行重复填写「{name}」。")
            else:
                fields[name] = value

    if not quick and not check_ids:
        errors.append("请在验收项表头下至少填写一条完整的验收项。")
    return fields, errors


def check_package(text, path, quick=False, *, allow_fast=False):
    fields, errors = parse_package(text, quick)
    required = COMMON + (QUICK if quick else STANDARD)
    missing = [name for name in required if name not in fields]
    for name, value in fields.items():
        if value.casefold() in EMPTY or (value.casefold() in NA and name not in ALLOW_NA):
            missing.append(name)
    if missing:
        errors.append("请补全以下字段：" + "、".join(missing) + "。")

    if fields.get("档位") and fields["档位"].upper() not in {"T1", "T2", "T3", "T4"}:
        errors.append("档位应为 T1、T2、T3 或 T4。")
    if fields.get("决定维度") and not any(d in fields["决定维度"] for d in DIMENSIONS):
        errors.append("决定维度应注明" + "、".join(DIMENSIONS) + "中的一项。")
    if not allow_fast and re.search(r"\bfast\b", fields.get("effort", ""), re.IGNORECASE | re.ASCII):
        errors.append("默认禁用 fast 模式。仅在用户明确允许本单使用 Fast 后加 --allow-fast。")

    for name in ("授权依据", "单独确认记录", "上游放行凭据"):
        if BLOCKED.search(fields.get(name, "")):
            errors.append(f"「{name}」尚未满足，请核实后再派单。")

    producers = {fields.get(key, "").casefold() for key in ("执行 Bot", "唯一写者")}
    # 只识别创建单标记，避免把评估、复核或禁止创建的说明误当成创建指令。
    marker = "【创建 Orca Bot】"
    if any(fields.get(key, "").startswith(marker) for key in ("目标", "允许操作")):
        if quick:
            errors.append("创建 Orca Bot 请用标准流程派给 Bots Creater。")
        else:
            name = fields.get("目标", "").partition(marker)[2].strip()
            if name.casefold() in EMPTY | NA or name == "<新 Bot 名称>":
                errors.append("请在「目标」的创建标记后填写新 Bot 名称。")
            if producers != {"bots creater"}:
                errors.append("创建 Orca Bot 的「执行 Bot」和「唯一写者」都应填写 Bots Creater。")

    for role in ("复核者", "指定审核人"):
        person = fields.get(role, "").casefold()
        if person and person not in NA and person in producers:
            errors.append(f"「{role}」不能由执行 Bot 或唯一写者自审。")

    if quick:
        for name in ("上游放行凭据", "单独确认记录", "指定审核人"):
            if fields.get(name, "无").casefold() not in NA:
                errors.append(f"短包中有「{name}」，请核对快速通道资格并转标准流程。")
    else:
        declared = fields.get("当前有效包路径")
        if declared and Path(os.path.abspath(path.parent / declared)) != Path(os.path.abspath(path)):
            errors.append("「当前有效包路径」与正在检查的任务包不一致。")
    return errors


def read_text(filename):
    if filename == "-":
        return sys.stdin.buffer.read().decode("utf-8-sig")
    return Path(filename).read_text(encoding="utf-8-sig")


def main():
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument("package", metavar="任务包", help="UTF-8 文本文件。短包可用 - 从标准输入读取。")
    parser.add_argument("--allow-fast", action="store_true", help="已核实用户明确允许本单使用 Fast，仍需单独确认费用")
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--quick", action="store_true", help="按快速通道短包检查")
    mode.add_argument("--message", metavar="正文", help="同时检查标准派单正文的换行，支持 UTF-8 文件或 - 标准输入")
    args = parser.parse_args()
    path = Path(args.package)
    if args.package == "-" and not args.quick:
        parser.error("标准包需要核对路径，请提供任务包文件。")
    try:
        text = read_text(args.package)
        errors = check_package(text, path, args.quick, allow_fast=args.allow_fast)
        if args.quick:
            errors.extend(check_message(text, quick=True))
        elif args.message is not None:
            errors.extend(check_message(read_text(args.message)))
    except (OSError, UnicodeError) as error:
        parser.error(f"无法读取任务包或正文，请核对路径和 UTF-8 编码。{error}")

    if errors:
        for error in errors:
            print(f"[未通过] {error}", file=sys.stderr)
        return 1

    if args.quick or args.message is not None:
        print("任务包静态检查和派单正文换行检查通过，仍需人工确认派单条件。")
    else:
        print("任务包静态检查通过，尚未检查派单正文。发单前请加 --message 检查待发原文。")
    if args.quick:
        print("核对快速通道四项条件，包括可恢复性与 Muse 独立核验资格。")
    print("核实授权及单独确认、上游放行、业务限制、实际输入、Bot 状态、会话和模型配置。")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
