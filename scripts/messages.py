"""Collect translatable strings and compile catalogues without the GNU gettext tools.

python scripts/messages.py extract   update locale/*/LC_MESSAGES/django.po
python scripts/messages.py compile   write the .mo files Django reads
python scripts/messages.py check     fail on missing, stale or broken translations
"""

import ast
import json
import re
import sys
from pathlib import Path

import polib

ROOT = Path(__file__).resolve().parent.parent
LANGUAGES = ("fr", "es", "it", "de")
NAMES = {"_", "_t", "gettext", "gettext_lazy"}
TRANSLATE = re.compile(r"""{%\s*translate\s+(["'])(.+?)\1""")
BLOCK = re.compile(r"{%\s*blocktranslate.*?%}(.+?){%\s*endblocktranslate\s*%}", re.S)
PLACEHOLDER = re.compile(r"%\(\w+\)[sd]")


def source_strings():
    found = {}
    for path in sorted((ROOT / "templates").rglob("*.html")):
        text = path.read_text(encoding="utf-8")
        strings = [match[1] for match in TRANSLATE.findall(text)]
        strings += [re.sub(r"{{\s*(\w+)\s*}}", r"%(\1)s", body) for body in BLOCK.findall(text)]
        for string in strings:
            found.setdefault(string, path)
    for folder in ("apps", "config"):
        for path in sorted((ROOT / folder).rglob("*.py")):
            for node in ast.walk(ast.parse(path.read_text(encoding="utf-8"))):
                if (
                    isinstance(node, ast.Call)
                    and isinstance(node.func, ast.Name)
                    and node.func.id in NAMES
                    and node.args
                    and isinstance(node.args[0], ast.Constant)
                    and isinstance(node.args[0].value, str)
                ):
                    found.setdefault(node.args[0].value, path)
    catalogue = ROOT / "apps/shell/catalogue.json"
    for module in json.loads(catalogue.read_text(encoding="utf-8")):
        found.setdefault(module["label"], catalogue)
    return {string: str(path.relative_to(ROOT)) for string, path in found.items()}


def po_path(language):
    return ROOT / "locale" / language / "LC_MESSAGES" / "django.po"


def extract():
    strings = source_strings()
    for language in LANGUAGES:
        path = po_path(language)
        known = {e.msgid: e.msgstr for e in polib.pofile(str(path))} if path.exists() else {}
        catalogue = polib.POFile(wrapwidth=100)
        catalogue.metadata = {
            "Content-Type": "text/plain; charset=UTF-8",
            "Content-Transfer-Encoding": "8bit",
            "Language": language,
        }
        for string, origin in sorted(strings.items()):
            catalogue.append(
                polib.POEntry(
                    msgid=string, msgstr=known.get(string, ""), occurrences=[(origin, "")]
                )
            )
        path.parent.mkdir(parents=True, exist_ok=True)
        catalogue.save(str(path))
    print(f"{len(strings)} strings in {len(LANGUAGES)} languages")


def compile_all():
    for language in LANGUAGES:
        path = po_path(language)
        polib.pofile(str(path)).save_as_mofile(str(path.with_suffix(".mo")))


def check():
    strings, problems = set(source_strings()), []
    for language in LANGUAGES:
        entries = {e.msgid: e.msgstr for e in polib.pofile(str(po_path(language)))}
        problems += [f"{language}: not extracted: {s}" for s in strings - entries.keys()]
        problems += [f"{language}: stale: {s}" for s in entries.keys() - strings]
        for msgid, msgstr in entries.items():
            if not msgstr:
                problems.append(f"{language}: untranslated: {msgid}")
            elif sorted(PLACEHOLDER.findall(msgid)) != sorted(PLACEHOLDER.findall(msgstr)):
                problems.append(f"{language}: placeholders differ: {msgid}")
    return problems


if __name__ == "__main__":
    command = sys.argv[1] if len(sys.argv) > 1 else ""
    if command == "extract":
        extract()
    elif command == "compile":
        compile_all()
    elif command == "check":
        issues = check()
        print("\n".join(issues) or "Translations are complete.")
        sys.exit(bool(issues))
    else:
        sys.exit(__doc__)
