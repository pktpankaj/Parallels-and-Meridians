import json
import re

from django.conf import settings
from django.core.management.base import BaseCommand, CommandError

SOURCE = "docs/MASTER_SCREEN_SUBSCREEN_ARCHITECTURE.md"
TARGET = "apps/shell/catalogue.json"


def parse(text):
    modules = []
    for block in re.split(r"^### (?=M\d\d — )", text, flags=re.M)[1:]:
        code, name = re.match(r"(M\d\d) — (.+)", block).groups()
        area, _group, label = re.search(
            r"\*\*Area:\*\* (.+?) · \*\*Navigation:\*\* (.+?) / (.+)", block
        ).groups()
        primary = re.search(r"\*\*Primary screens:\*\* (.+)", block).group(1)
        modules.append(
            {
                "code": code,
                "name": name.strip(),
                "area": area.strip(),
                "label": label.strip(),
                "screens": re.findall(r"\*\*(.+?)\*\*", primary),
                "subscreens": re.search(r"\*\*Subscreens.+?:\*\* (.+)", block).group(1).strip(),
                "journey": re.search(r"\*\*Critical.+?:\*\* (.+)", block).group(1).strip(),
            }
        )
    return modules


class Command(BaseCommand):
    help = "Regenerate the module catalogue from the canonical screen architecture document."

    def add_arguments(self, parser):
        parser.add_argument("--check", action="store_true", help="Fail if the file is out of date.")

    def handle(self, *args, **options):
        modules = parse((settings.BASE_DIR / SOURCE).read_text(encoding="utf-8"))
        if [m["code"] for m in modules] != [f"M{n:02d}" for n in range(1, 41)]:
            raise CommandError("The document must describe exactly modules M01 to M40.")
        content = json.dumps(modules, ensure_ascii=False, indent=1) + "\n"
        target = settings.BASE_DIR / TARGET
        if options["check"]:
            if target.read_text(encoding="utf-8") != content:
                raise CommandError("catalogue.json is out of date. Run manage.py sync_catalogue.")
        else:
            target.write_text(content, encoding="utf-8")
        screens = sum(len(m["screens"]) for m in modules)
        self.stdout.write(f"{len(modules)} modules, {screens} primary screens")
