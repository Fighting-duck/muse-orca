"""在新建任务目录合成 SOUL.md，或只读核对已安装的文件。"""

import argparse
import re
from pathlib import Path


TEMPLATE = Path(__file__).resolve().parents[1] / "templates/execution_principles.md"
BOUNDARY = "## 角色执行边界"


def compose(draft, principles, version):
    principles = principles.strip()
    title, _, body = principles.partition("\n")
    if not re.fullmatch(r"v\d+\.\d+\.\d+", version) or title != f"## 自主执行原则（{version}）":
        raise ValueError("模板标题与创建单指定的原则版本不符。")
    entries = [line for line in body.splitlines() if line.strip()]
    if len(entries) != 7 or any(
        not re.fullmatch(rf"{i}\. \S.*", line) for i, line in enumerate(entries, 1)
    ):
        raise ValueError("请核对执行原则模板中的七条原则。")

    # 保留第三方模板的首段职责简介和末尾的 Never、Purpose。
    lines = draft.splitlines()
    if not draft.startswith("# ") or "<Name>" in draft or "<Owner>" in draft:
        raise ValueError("请先填写新 Bot 的名称和职责。")
    if any(re.match(r"^\s*##\s+自主执行原则", line) for line in lines):
        raise ValueError("草稿已有自主执行原则，请使用未合成的角色草稿。")
    for heading in (BOUNDARY, "## Never", "## Purpose"):
        if lines.count(heading) != 1:
            raise ValueError(f"草稿须包含且仅包含一个「{heading}」。")
    start = lines.index(BOUNDARY)
    end = lines.index("## Never")
    if not 0 < start < end < lines.index("## Purpose"):
        raise ValueError("请在职责简介后、Never 和 Purpose 前填写角色执行边界。")
    for label in ("可自行执行", "禁止事项", "停报条件"):
        prefix = f"- {label}："
        values = [line[len(prefix):].strip() for line in lines[start + 1:end] if line.startswith(prefix)]
        value = values[0] if len(values) == 1 else ""
        if value.casefold() in ("", "无", "待填", "待定", "tbd", "todo", "...", "…") or re.search(r"<[^>]+>", value):
            raise ValueError(f"请按角色具体填写一条「{label}」。")
    lines[start:start] = [principles, ""]
    return "\n".join(lines) + "\n"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("task_dir", type=Path, help="含 SOUL.draft.md 的本单工作目录")
    parser.add_argument("version", help="本单指定的原则版本，含 v 前缀")
    parser.add_argument("--check", type=Path, metavar="SOUL.md", help="只读比对新实例的 SOUL.md")
    args = parser.parse_args()
    try:
        if (args.task_dir / "bot.json").exists():
            raise ValueError("请在本单独立工作目录合成，不可使用 Bot 主目录。")
        draft = (args.task_dir / "SOUL.draft.md").read_text(encoding="utf-8-sig")
        principles = TEMPLATE.read_text(encoding="utf-8-sig")
        expected = compose(draft, principles, args.version)
        target = args.check or args.task_dir / "SOUL.md"
        if args.check is None:
            try:
                with target.open("x", encoding="utf-8", newline="\n") as output:
                    output.write(expected)
            except FileExistsError:
                pass  # 原单重试只比对，绝不覆盖。
        if target.read_text(encoding="utf-8-sig") != expected:
            raise ValueError(f"{target} 与本单草稿及原则模板不符，已保留原文件。")
    except (OSError, ValueError) as error:
        parser.error(str(error))
    print(f"核对通过　自主执行原则 {args.version}　{target}")


if __name__ == "__main__":
    main()
