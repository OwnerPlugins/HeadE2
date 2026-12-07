#!/usr/bin/env python3
"""Hand-written translations (de, fr, es, pt) into the catalogues.

<lang>_short.py and <lang>_long.py hold TEXTS lists in the order of short_en.json /
long_en.json (the msgids of the .pot, short and long ones).  check() refuses a list
whose length or placeholders do not match, so a shifted list cannot be applied.
Only empty msgstr are filled: translations already in a .po (made by hand or by
update_translations.py online) are kept.

Run:  python3 tools/lang/apply.py <plugin folder> [--check]
"""
import importlib
import json
import re
import sys
from os.path import abspath, dirname, exists, join

HERE = dirname(abspath(__file__))
LANGS = ("de", "fr", "es", "pt")
NAMES = (
    "HeadE2",
    "TMDB",
    "OAWeather",
    "OpenATV",
    "PayPal",
    "Ko-fi",
    "MENU",
    "EPG",
    "INFO",
    "EXIT",
    "OK")
PLACEHOLDER = re.compile(r"%(?:\([a-z]+\))?[sd%]|\{[^}]*\}")


def load(lang, part):
    sys.path.insert(0, HERE)
    module = importlib.import_module(f"{lang}_{part}")
    return module.TEXTS


def check(lang):
    problems = []
    pairs = {}
    for part in ("short", "long"):
        english = json.load(
            open(
                join(
                    HERE,
                    f"{part}_en.json"),
                encoding="utf-8"))
        if not exists(join(HERE, f"{lang}_{part}.py")):
            problems.append(f"{lang}_{part}.py missing")
            continue
        texts = load(lang, part)
        if len(texts) != len(english):
            problems.append(
                f"{lang}_{part}: {len(texts)} texts for {len(english)} msgids")
            continue
        for index, (source, target) in enumerate(
                zip(english, texts, strict=True)):
            if sorted(
                    PLACEHOLDER.findall(source)) != sorted(
                    PLACEHOLDER.findall(target)):
                problems.append(
                    f"{lang}_{part}[{index}] placeholders: {source!r} -> {target!r}")
            for name in NAMES:
                if name in source and name not in target:
                    problems.append(
                        f"{lang}_{part}[{index}] lost {name}: {source[:40]!r} -> {target[:40]!r}")
            if source.count("\n") != target.count("\n"):
                problems.append(
                    f"{lang}_{part}[{index}] lines {source.count(chr(10))} -> {target.count(chr(10))}: {source[:40]!r}")
            pairs[source] = target
    return problems, pairs


def valid(source, target):
    """Same placeholders, product names and line breaks as the English text."""
    return (sorted(PLACEHOLDER.findall(source)) == sorted(PLACEHOLDER.findall(target))
            and all(name in target for name in NAMES if name in source)
            and source.count("\n") == target.count("\n"))


def extraPairs(lang):
    """Strings added after 0.1.1 (extra.py) and changed help topics (help_extra.py)."""
    sys.path.insert(0, HERE)
    from extra import EXTRA
    from help_extra import HELP
    pairs = {source: texts[lang]
             for source, texts in EXTRA.items() if lang in texts}
    helps = {
        prefix: "\n".join(
            lines[lang]) for prefix,
        lines in HELP.items() if lang in lines}
    return pairs, helps


ENTRY = re.compile(
    r'((?:#[^\n]*\n)*)msgid ("(?:[^"\\]|\\.)*"(?:\n"(?:[^"\\]|\\.)*")*)\nmsgstr ("(?:[^"\\]|\\.)*"(?:\n"(?:[^"\\]|\\.)*")*)')


def joined(literal):
    return "".join(json.loads(part) for part in literal.split("\n"))


def apply(plugin, lang, pairs):
    path = join(plugin, "locale", lang, "LC_MESSAGES", "HeadE2.po")
    text = open(path, encoding="utf-8").read()
    filled = [0]
    extras, helps = extraPairs(lang)

    def entry(match):
        comments, msgid, msgstr = match.group(1), joined(
            match.group(2)), joined(match.group(3))
        if msgid and not msgstr:
            candidate = pairs.get(msgid) or extras.get(msgid)
            if candidate is None:
                candidate = next(
                    (t for prefix, t in helps.items() if msgid.startswith(prefix)), None)
            if candidate is not None and valid(msgid, candidate):
                msgstr = candidate
                filled[0] += 1
            elif candidate is not None:
                print(
                    f"   {lang}: skipped (placeholders, names or lines differ): {msgid[:50]!r}")
        return f"{comments}msgid {json.dumps(msgid, ensure_ascii=False)}\nmsgstr {json.dumps(msgstr, ensure_ascii=False)}"
    open(path, "w", encoding="utf-8").write(ENTRY.sub(entry, text))
    return filled[0]


if __name__ == "__main__":
    plugin = sys.argv[1]
    ok = True
    for lang in LANGS:
        problems, pairs = check(lang)
        if problems:
            ok = False
            print(f"{lang}: {len(problems)} problems")
            for problem in problems[:20]:
                print("   ", problem)
        elif "--check" not in sys.argv:
            print(f"{lang}: {apply(plugin, lang, pairs)} translations filled")
        else:
            print(f"{lang}: OK ({len(pairs)} texts)")
    sys.exit(0 if ok else 1)
