"""Build the static site with Python 3.9+ and no external packages."""

import argparse
import html
import json
import re
import textwrap
from pathlib import Path

SOURCE = Path(__file__).resolve().parent
SITE = SOURCE.parent
DOMAIN = "https://benerot.com"
LANGUAGES = {
    "en": ("ENG", "English"),
    "es": ("SPA", "Español"),
    "it": ("ITA", "Italiano"),
}
NOTICE = "<!-- Generated from _source/templates and _source/translations. Run Generate.bat after editing the sources. -->"


def unique_keys(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError(f"Duplicate translation key: {key}")
        result[key] = value
    return result


def translations(lang):
    path = SOURCE / "translations" / f"{lang}.json"
    groups = json.loads(path.read_text(encoding="utf-8-sig"), object_pairs_hook=unique_keys)
    values = {}
    for group, entries in groups.items():
        for key, value in entries.items():
            name = f"{group}.{key}"
            if not isinstance(value, str) or not value.strip():
                raise ValueError(f"Empty translation: {lang} {name}")
            values[name] = html.escape(value, quote=False).replace('"', "&quot;")
    return values


def output_file(page, lang):
    return page if lang == "en" else Path(lang) / page


def page_path(page, lang):
    path = "/" + output_file(page, lang).as_posix()
    return path.removesuffix("index.html") if path.endswith("/index.html") else path


def render(template, page, lang, strings):
    url = DOMAIN + page_path(page, lang)
    head = [
        '<link rel="stylesheet" href="/Style_languages.css">',
        f'<link rel="canonical" href="{url}">',
    ]
    switcher = [f'<nav class="languages" aria-label="{strings["common.language"]}">']
    for code, (label, name) in LANGUAGES.items():
        path = page_path(page, code)
        head.append(f'<link rel="alternate" hreflang="{code}" href="{DOMAIN}{path}">')
        current = ' aria-current="page"' if code == lang else ""
        switcher.append(
            f'    <a lang="{code}" hreflang="{code}" href="{path}"'
            f' aria-label="{name}" title="{name}"{current}>{label}</a>'
        )
    head.append(f'<link rel="alternate" hreflang="x-default" href="{DOMAIN}{page_path(page, "en")}">')
    switcher.append("</nav>")

    values = dict(strings, lang=lang, url=url, head="\n    ".join(head), switcher="\n".join(switcher))

    def insert(match):
        key = match[1]
        if key not in values:
            raise ValueError(f"{page} ({lang}) missing: {key}")
        value = values[key]
        if key == "switcher":
            indent = template[:match.start()].split("\n")[-1]
            return value.replace("\n", "\n" + indent)
        # Wrap long paragraphs without breaking URLs, words or attribute values.
        if "." in key and len(value) > 100:
            prefix = template[:match.start()].split("\n")[-1]
            if "<" not in prefix or prefix.strip() == "<p>":
                indent = " " * len(prefix)
                return textwrap.fill(value, width=100, subsequent_indent=indent,
                                     break_long_words=False, break_on_hyphens=False)
        return value

    result = re.sub(r"{{\s*([\w.]+)\s*}}", insert, template)
    if "{{" in result or "}}" in result:
        raise ValueError(f"Unresolved placeholder in {page} ({lang})")
    return NOTICE + "\n" + result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="Check generated files without writing")
    args = parser.parse_args()
    catalogs = {lang: translations(lang) for lang in LANGUAGES}
    for lang, catalog in catalogs.items():
        difference = catalog.keys() ^ catalogs["en"].keys()
        if difference:
            raise ValueError(f"Translation keys differ for {lang}: {sorted(difference)}")

    # Finish checking every language before replacing any pages.
    templates = SOURCE / "templates"
    changes = {}
    count = 0
    for template in sorted(templates.rglob("*.html")):
        page = template.relative_to(templates)
        source = template.read_text(encoding="utf-8")
        for lang, strings in catalogs.items():
            target = SITE / output_file(page, lang)
            result = render(source, page, lang, strings)
            count += 1
            if target.exists():
                old = target.read_text(encoding="utf-8")
                if old == result:
                    continue
                if not old.startswith(NOTICE):
                    raise ValueError(f"Refusing to overwrite a hand-written page: {target}")
            changes[target] = result

    if not count:
        raise ValueError("No templates found")
    if args.check and changes:
        raise SystemExit("Outdated pages: " + ", ".join(str(p.relative_to(SITE)) for p in changes))
    for target, result in changes.items():
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(result, encoding="utf-8")
    print(f"Checked {count} pages. Updated {len(changes)}.")


if __name__ == "__main__":
    main()
