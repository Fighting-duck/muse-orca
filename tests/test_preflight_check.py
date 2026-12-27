"""在项目根目录运行 python -m unittest discover -s tests。"""

import subprocess
import sys
import unittest
from pathlib import Path

from scripts.preflight_check import check_message, check_package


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

    def test_dispatch_line_breaks(self):
        doc = (ROOT / "templates/dispatch_message.md").read_text(encoding="utf-8")
        for block in doc.split("```text\n")[1:4]:
            message = block.split("```", 1)[0].strip()
            with self.subTest(title=message.splitlines()[0]):
                self.assertEqual(check_message(message), [])
                self.assertEqual(check_message(message.replace("\n", "\r\n\r\n")), [])
                for separator in (" | ", "｜", " ", r"\n"):
                    self.assertIn("换行", "".join(check_message(message.replace("\n", separator))))
                merged = message.replace("\n边界：", " | 边界：")
                self.assertIn("边界", "".join(check_message(merged)))

    def test_quick_line_breaks(self):
        self.assertEqual(check_message(self.quick, quick=True), [])
        merged = self.quick.replace("\n请回复", " | 请回复")
        self.assertIn("回复要求", "".join(check_message(merged, quick=True)))

    def test_portable_package(self):
        package = Path("C:/其他项目 [演示]/任务 01/清单任务.md")
        text = self.standard.replace("执行员 / 写入员", "Researcher / Researcher")
        text = text.replace("low", "平台默认").replace("./清单.csv", "./deliverables/清单.csv")
        self.assertEqual(check_package(text, package), [])
        self.assertIn("当前有效包路径", "".join(check_package(text, package.with_name("旧版.md"))))

    def test_bot_bundle_keeps_instance_files_local(self):
        bot = ROOT / "bots-creater"
        self.assertTrue((bot / "SOUL.md").is_file())
        for filename in ("SKILL.md", "LICENSE"):
            self.assertTrue((bot / "skills/orca-bot-builder" / filename).is_file(), filename)
        for filename in ("bot.json", "AGENTS.md", "CLAUDE.md", "MEMORY.md"):
            self.assertFalse((bot / filename).exists(), filename)

    def test_fast_requires_explicit_opt_in(self):
        text = self.standard.replace("low", "high + Fast")
        self.assertIn("fast", "".join(check_package(text, PACKAGE)))
        self.assertEqual(check_package(text, PACKAGE, allow_fast=True), [])
        revoked = text.replace("已批准本地处理，未授权对外发布", "已撤销")
        self.assertIn("授权依据", "".join(check_package(revoked, PACKAGE, allow_fast=True)))

    def test_quick_cli_utf8_and_fast(self):
        command = [sys.executable, "-B", "-X", "utf8", str(ROOT / "scripts/preflight_check.py"), "--quick", "-"]
        message = self.quick.replace("low", "平台默认 + Fast").replace("\n", "\r\n")
        for options, expected in [([], 1), (["--allow-fast"], 0)]:
            with self.subTest(options=options):
                result = subprocess.run(command + options, input=message.encode("utf-8-sig"),
                                        stdout=subprocess.PIPE, stderr=subprocess.PIPE)
                self.assertEqual(result.returncode, expected, result.stderr)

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

    def test_dispatch_user_labels(self):
        for label in ("林老师", "Alex", "派单用户"):
            with self.subTest(label=label):
                reviewed = self.standard.replace("复核员 / 无", f"复核员 / {label}")
                self.assertEqual(check_package(reviewed, PACKAGE), [])
                revoked = reviewed.replace("已批准本地处理，未授权对外发布", f"{label}已撤销")
                self.assertIn("授权依据", "\n".join(check_package(revoked, PACKAGE)))
                quick = self.quick + f"\n指定审核人：{label}"
                self.assertIn("指定审核人", "\n".join(check_package(quick, PACKAGE, quick=True)))

    def test_standard_blockers(self):
        for old, new, reason in [
            ("清单任务.md", "旧包.md", "当前有效包路径"),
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
        for extra in ("授权依据：无", "单独确认记录：已批准", "版本：v2"):
            with self.subTest(extra=extra):
                self.assertTrue(check_package(self.quick + "\n" + extra, PACKAGE, quick=True))
