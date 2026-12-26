"""在项目根目录运行 python -m unittest discover -s tests。"""

import unittest
from pathlib import Path

from scripts.preflight_check import check_package


ROOT = Path(__file__).resolve().parents[1]
PACKAGE = Path("派单 示例/清单任务.md")
ROUTE = "T1 / 规格清晰度 / low / 口径不明确时升级"


def fill_template(filename, values):
    """填入实际发布的模板，让文档与脚本的字段变动能在测试中体现。"""
    doc = (ROOT / filename).read_text(encoding="utf-8")
    block = doc.split("```text\n", 1)[1].split("```", 1)[0]
    answers = iter(values)
    return "\n".join(line + next(answers) if line.endswith("：") else line
                     for line in block.splitlines())


class PreflightTests(unittest.TestCase):
    def setUp(self):
        self.standard = fill_template("templates/task_package.md", [
            "CSV-01 / v1 / ./清单任务.md",
            "转换清单 / 本地测试 / 无",
            "已批准本地处理，未授权对外发布 / 不适用 / 0 元",
            "执行员 / 写入员 / 复核员 / 无",
            "C:/测试 文件/清单.tsv / v2 / 3 行 / 2026/12/26 10:00",
            "另存 CSV / 禁止删除原件 / 无",
            "./清单.csv / ./报告.txt",
            ROUTE,
            "不适用 / 不适用 / 不适用",
            "无 / 输入变化 / 从原件重新转换",
        ])
        self.row = "A1｜逐行核对｜内容及顺序一致｜./报告.txt"
        self.standard = self.standard.replace("所需证据\n", f"所需证据\n{self.row}\n")
        self.quick = fill_template("references/dispatch_sop.md", [
            "CSV-02 / v1", "./原件.tsv / 只读另存 / ./清单.csv",
            "逐行一致 / ./报告.txt", ROUTE, "输入变化",
        ])

    def test_published_templates(self):
        self.assertEqual(check_package(self.standard, PACKAGE), [])
        self.assertEqual(check_package(self.quick, PACKAGE, quick=True), [])
        example = ROOT / "examples/任务包-v1.md"
        self.assertEqual(check_package(example.read_text(encoding="utf-8"), example), [])

    def test_orca_bot_creation_route(self):
        creation = self.standard.replace("转换清单", "【创建 Orca Bot】清单核验员")
        for roles in ("执行员 / Bots Creater", "Bots Creater / 写入员"):
            with self.subTest(roles=roles):
                wrong = creation.replace("执行员 / 写入员", roles)
                self.assertIn("Bots Creater", "\n".join(check_package(wrong, PACKAGE)))
        routed = creation.replace("执行员 / 写入员", "Bots Creater / Bots Creater")
        self.assertEqual(check_package(routed, PACKAGE), [])
        quick = self.quick.replace("只读另存", "【创建 Orca Bot】清单核验员")
        self.assertIn("标准流程", "\n".join(check_package(quick, PACKAGE, quick=True)))

    def test_bot_creation_mention_does_not_change_route(self):
        review = self.standard.replace("转换清单", "评估是否创建 Orca Bot")
        review = review.replace("禁止删除原件", "禁止创建 Orca Bot")
        self.assertEqual(check_package(review, PACKAGE), [])

    def test_creation_requires_a_name(self):
        routed = self.standard.replace("执行员 / 写入员", "Bots Creater / Bots Creater")
        for name in ("", "<新 Bot 名称>", "待填", "无"):
            with self.subTest(name=name):
                package = routed.replace("转换清单", "【创建 Orca Bot】" + name)
                self.assertIn("新 Bot 名称", "\n".join(check_package(package, PACKAGE)))

    def test_standard_blockers(self):
        for old, new, reason in [
            ("清单任务.md", "旧包.md", "当前有效包路径"),
            ("已批准本地处理，未授权对外发布", "Shiyao 已撤销", "授权依据"),
            ("本地测试 / 无", "本地测试 / v1 待审核", "上游放行凭据"),
            ("复核员", "执行员", "自审"),
            ("复核员 / 无", "复核员 / 写入员", "自审"),
            (self.row, "---｜---｜---｜---", "验收项"),
            (self.row, self.row + "\nA2｜核对｜通过", "四列"),
            (self.row, self.row + "\nA2 缺少分隔符", "四列"),
            (self.row, self.row + "\n" + self.row, "编号重复"),
            ("T1", "T5", "档位"),
            ("low", "fast模式", "fast"),
        ]:
            with self.subTest(new=new):
                errors = check_package(self.standard.replace(old, new), PACKAGE)
                self.assertIn(reason, "\n".join(errors))

    def test_quick_blockers(self):
        for extra in ("授权依据：无", "指定审核人：Shiyao", "单独确认记录：已批准", "版本：v2"):
            with self.subTest(extra=extra):
                self.assertTrue(check_package(self.quick + "\n" + extra, PACKAGE, quick=True))
