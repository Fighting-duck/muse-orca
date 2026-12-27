"""用随包模板在内存中合成新 Bot 职责，不访问 Orca 实例。"""

import re
import runpy
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
CREATOR = ROOT / "bots-creater"
compose = runpy.run_path(str(CREATOR / "scripts/compose_soul.py"))["compose"]
PRINCIPLES = (CREATOR / "templates/execution_principles.md").read_text(encoding="utf-8")
VERSION = re.search(r"v\d+\.\d+\.\d+", PRINCIPLES).group()
DRAFT_TEMPLATE = """# {name}

我负责{purpose}。

## 角色执行边界

- 可自行执行：{allowed}。
- 禁止事项：{forbidden}。
- 停报条件：输入版本不符时停报 Muse。

## Never

我只接受经核实且已获授权的 Muse 任务。

## Purpose

{purpose}，提交证据。
"""
DRAFT = DRAFT_TEMPLATE.format(name="清单核验员", purpose="核对两份清单",
                              allowed="并行只读核对清单，仅写差异报告", forbidden="不修改被审原件")


class ComposeSoulTests(unittest.TestCase):
    def test_preserves_distinct_role_boundaries(self):
        developer = DRAFT_TEMPLATE.format(name="开发员", purpose="修复程序",
                                          allowed="修复获准的代码并运行测试", forbidden="不得自行发布")
        researcher = DRAFT_TEMPLATE.format(name="调研员", purpose="核实市场需求",
                                           allowed="并行核对来源和反例", forbidden="不得承诺投入")
        for draft in (DRAFT, developer, researcher):
            with self.subTest(role=draft.splitlines()[0]):
                soul = compose(draft, PRINCIPLES, VERSION)
                self.assertEqual(soul.count("## 自主执行原则"), 1)
                self.assertEqual(soul.replace(PRINCIPLES.strip() + "\n\n", ""), draft)
                self.assertLess(soul.index("## 自主执行原则"), soul.index("## 角色执行边界"))
                with self.assertRaises(ValueError):
                    compose(soul, PRINCIPLES, VERSION)

    def test_rejects_wrong_version_or_incomplete_principles(self):
        with self.assertRaisesRegex(ValueError, "版本"):
            compose(DRAFT, PRINCIPLES, VERSION + "0")
        incomplete = re.sub(r"^3\. .*", "3. ", PRINCIPLES, flags=re.MULTILINE)
        with self.assertRaises(ValueError):
            compose(DRAFT, incomplete, VERSION)

    def test_rejects_missing_or_ambiguous_boundaries(self):
        for draft in (
            DRAFT.replace("禁止事项", "其他"),
            DRAFT.replace("不修改被审原件。", "<待填>"),
            DRAFT.replace("## Never", "- 停报条件：另一个条件\n\n## Never"),
            DRAFT.replace("## 角色执行边界", "  ## 自主执行原则（v0.1.0）\n\n## 角色执行边界"),
        ):
            with self.subTest(draft=draft), self.assertRaises(ValueError):
                compose(draft, PRINCIPLES, VERSION)

    def test_creation_example_uses_current_version(self):
        example = (ROOT / "examples/任务包-v1.md").read_text(encoding="utf-8")
        self.assertIn("原则 " + VERSION, example)
