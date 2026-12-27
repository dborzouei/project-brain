"""Rebuild with python tests/test_docs.py using the current package."""
import argparse
import re
import unittest
from pathlib import Path

from project_brain.cli import ROUTES, build_parser
from project_brain import __version__

ROOT = Path(__file__).resolve().parents[1]
GUIDE = ROOT / "docs/CLI.md"
NOTES = {
    "publish": "فهرست فایل‌های مجاز را با --dry-run ببین. با --audit بررسی کن و با --export خروجی تازه و مستقل بساز.",
    "handoff": "مسئول نوشتن فعالیت را با claim تعیین کن. برای تحویل با offer مقصد و کار بعد و با accept شناسهٔ کامیت و نقطهٔ ثبت را بده. status وضعیت را نمایش می‌دهد.",
    "recover": "برای بررسی عملیات ناتمام، دامنهٔ همان فعالیت را بده. پیش‌فرض پیش‌نمایش است. پس از بررسی با --apply وضعیت را از آخرین CP معتبر بازسازی کن.",
    "init": "برای نگهداری محلی --memory local و برای اشتراک --memory git بده. یک بار در ریشهٔ پروژهٔ تازه اجرا کن. پیشوند شناسه‌ها را پیش از ثبت نخستین سند انتخاب کن.",
    "profile": "با profile add راهنمای تخصصی را به تنظیمات پروژه اضافه کن. چند پروفایل می‌توانند هم‌زمان فعال باشند.",
    "workstream": "شناسه‌ای مثل WS-0001 را به شاخهٔ جاری یا نام مشخص وصل کن. مبنا باید در Git قابل بازیابی باشد. شاخه را ابتدا با Git بساز.",
    "resume": "وضعیت، نقطهٔ ثبت و درخواست‌های ناتمام را هنگام ورود به پروژه بخوان.",
    "search": "عبارت یا شناسه را در اسناد جست‌وجو کن. برای بررسی همهٔ فعالیت‌ها از --all استفاده کن.",
    "show": "متن سند و ارجاع‌های ورودی آن را با شناسهٔ کامل بخوان.",
    "route": "مسیر راهنماهای عامل را به ترتیب اجرا چاپ می‌کند. رویدادها عبارت‌اند از " + "، ".join(ROUTES) + ".",
    "turn start": "پیش از اقدام، درخواست را ثبت کن. شناسهٔ SES چاپ‌شده را برای بستن نوبت نگه دار.",
    "turn finish": "شناسهٔ SES همان دامنه را به همراه نتیجه، محدودیت‌ها و اقدام بعد بده. پاسخ DISC به درخواست متصل می‌شود.",
    "record": "نوع سند را بعد از record بنویس. وضعیت پیش‌فرض recorded است. پیشنهاد را با proposed ثبت کن و منبعش را پیوند بده.",
    "checkpoint": "با checkpoint create نتیجهٔ قابل بازیابی، شاهد آزمون و گام بعد را در CP ثبت کن.",
    "chat add": "هر پیام را با نقش، ترد و شناسهٔ سند ثبت کن. متن را از ورودی استاندارد می‌خواند. برای پاسخ، والد را بده. منشأ و خلاصه الزامی‌اند.",
    "chat match": "فایل JSON زمینه را از ورودی استاندارد بخوان. ابتدا نتیجه را بررسی کن. برای ذخیرهٔ تطبیق معتبر با --apply، سند، خلاصه و منشأ لازم است.",
    "chat export": "آرشیو JSON را روی خروجی استاندارد می‌نویسد. آن را به مسیر خصوصی خارج از مخزن هدایت کن.",
    "viewer": "نقشهٔ محلی را در مرورگر باز کن. برای نمونه از --demo و برای ذخیره بدون باز شدن از --no-open و نام فایل تازه استفاده کن.",
    "doctor": "درخواست‌های ناتمام، موضوع تصمیم‌های نیازمند بازبینی، پروفایل‌ها و وضعیت Git را بررسی کن.",
    "validate": "ساختار و ارجاع‌ها را بررسی کن. با --closed نوبت ناتمام هم باعث شکست بررسی می‌شود.",
    "index": "نمایه‌های محلی را از اصل اسناد بازسازی کن. تغییر دستی نمایه‌ها در بازسازی از بین می‌رود.",
    "upgrade": "ابتدا پیش‌نمایش بگیر. پس از تهیهٔ پشتیبان و بررسی اختلاف‌ها با --apply تغییرات را اعمال کن. پس از وقفه با --resume ادامه بده یا با --rollback برگرد.",
}


def commands(parser):
    for action in parser._actions:
        if isinstance(action, argparse._SubParsersAction):
            for child in action.choices.values():
                yield from commands(child)
            return
    yield parser.prog.removeprefix("brain "), parser


def reference():
    parsers = dict(commands(build_parser()))
    if parsers.keys() != NOTES.keys():
        raise ValueError(f"Update command notes: {parsers.keys() ^ NOTES.keys()}")
    sections = []
    for name, note in NOTES.items():
        usage = " ".join(parsers[name].format_usage().split()[1:])
        sections.append(f"### `brain {name}`\n\n{note}\n\n```text\n{usage}\n```")
    return "\n\n".join(sections) + "\n"


class Documentation(unittest.TestCase):
    def test_wheel_examples(self):
        names = re.findall(r"project_brain_memory-[^\s/]+\.whl", (ROOT / "docs/INSTALL.md").read_text(encoding="utf-8"))
        self.assertEqual(set(names), {f"project_brain_memory-{__version__}-py3-none-any.whl"})

    def test_reference(self):
        self.assertEqual(GUIDE.read_text(encoding="utf-8").split("<!-- CLI -->\n")[1], reference())

    def test_links(self):
        for path in [ROOT / "README.md", *ROOT.glob("docs/*.md")]:
            for link in re.findall(r"\]\(([^)# :]+)\)", path.read_text(encoding="utf-8")):
                self.assertTrue((path.parent / link).exists(), (path, link))


if __name__ == "__main__":
    intro = GUIDE.read_text(encoding="utf-8").split("<!-- CLI -->")[0]
    GUIDE.write_text(intro + "<!-- CLI -->\n" + reference(), encoding="utf-8")
