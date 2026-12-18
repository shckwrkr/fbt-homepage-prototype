#!/usr/bin/env python3
"""Сборка сайта: src/templates + src/content -> статические страницы (uk в корне, en в en/).
Запуск: python3 build.py            собрать в корень репозитория
        python3 build.py --out DIR  собрать в другую папку
        python3 build.py --review F выгрузить пары строк uk/en на вычитку"""
import argparse
import os
import re
import sys

from jinja2 import Environment, FileSystemLoader, StrictUndefined, Template

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(HERE, "src")
sys.path.insert(0, SRC)
from content import en, models, uk  # noqa: E402

BASE_URL = "https://www.flyingbirds.tech"
LASTMOD = "2026-12-18"  # обновлять при изменении содержимого
DEFAULT_LANG = "uk"
LANGS = {
    "uk": dict(prefix="", locale="uk_UA", strings=uk.T),
    "en": dict(prefix="en/", locale="en_US", strings=en.T),
}
MODEL_SLUGS = ["zhnets-10", "zhnets-15", "zhnets-21-sk", "zhnets-recon", "zhnets-21-relay"]
LEGAL_SLUGS = ["privacy", "terms"]
# slug -> (шаблон, приоритет в sitemap или None, если страница туда не входит)
PAGES = {
    "index": ("index.html", "1.0"),
    "zhnets-10": ("model.html", "0.9"),
    "zhnets-15": ("model.html", "0.9"),
    "zhnets-21-sk": ("model.html", "0.9"),
    "zhnets-recon": ("model.html", "0.9"),
    "zhnets-21-relay": ("model.html", "0.9"),
    "about": ("about.html", "0.7"),
    "support": ("support.html", "0.7"),
    "privacy": ("legal.html", "0.2"),
    "terms": ("legal.html", "0.2"),
    "404": ("404.html", None),
}
OG_IMAGE = {
    "index": "og-home.jpg",
    "about": "og-home.jpg",
    "support": "og-home.jpg",
    "privacy": "og-home.jpg",
    "terms": "og-home.jpg",
    "zhnets-10": "og-zh10.jpg",
    "zhnets-15": "og-zh15.jpg",
    "zhnets-21-sk": "og-zh21sk.jpg",
    "zhnets-recon": "og-recon.jpg",
    "zhnets-21-relay": "og-relay.jpg"
}
CYRILLIC = re.compile(r"[Ѐ-ӿ]")
ALLOWED_CYRILLIC = ["Мова / Language"]  # точные подстроки, допустимые в английских страницах
REF = re.compile(r'(?:href|src|poster)="([^"]+)"|url\(["\']?([^)"\']+)["\']?\)')
SKIP = ("http:", "https:", "mailto:", "tel:", "data:", "//")


class BuildError(Exception):
    pass


def read(path):
    with open(path, encoding="utf-8") as f:
        return f.read()


def write(path, text):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8", newline="") as f:
        f.write(text)


def flatten(node, path=""):
    """Словарь/список строк -> пары (путь, строка) в порядке обхода."""
    if isinstance(node, dict):
        for k, v in node.items():
            yield from flatten(v, "%s.%s" % (path, k) if path else k)
    elif isinstance(node, (list, tuple)):
        for i, v in enumerate(node):
            yield from flatten(v, "%s[%d]" % (path, i))
    else:
        yield path, node


def page_url(slug, lang):
    return "%s/%s%s" % (BASE_URL, LANGS[lang]["prefix"], "" if slug == "index" else slug)


def alt_href(slug, lang):
    """Ссылка переключателя на парную страницу (для двух языков: uk <-> en)."""
    if slug == "404":
        return "/" if lang != DEFAULT_LANG else "/en/"
    return ("../" if lang != DEFAULT_LANG else "en/") + slug + ".html"


def resolve(node, ctx):
    """Строки могут ссылаться на контекст ({{ home }}, {{ root }}): подставить значения."""
    if isinstance(node, dict):
        return {k: resolve(v, ctx) for k, v in node.items()}
    if isinstance(node, (list, tuple)):
        return [resolve(v, ctx) for v in node]
    if isinstance(node, str) and "{{" in node:
        return Template(node, keep_trailing_newline=True, undefined=StrictUndefined).render(**ctx)
    return node


def context(slug, lang):
    L = LANGS[lang]
    S = L["strings"]
    is404 = slug == "404"
    ctx = dict(
        lang=lang, slug=slug, locale=L["locale"],
        c=S["common"], t=S[slug],
        root="/" if is404 else ("../" if L["prefix"] else ""),
        home="/" + L["prefix"] if is404 else "",
        url={code: page_url(slug, code) for code in LANGS},
        alt_href=alt_href(slug, lang),
        alt_locales=[LANGS[code]["locale"] for code in LANGS if code != lang],
        is_model=slug in MODEL_SLUGS,
        og_image=OG_IMAGE.get(slug, ""),
        u=lambda s: s.format(**S["units"], **S[slug].get("values", {})),
        models=models.MODELS,
    )
    index = "" if is404 else "index.html"
    ctx["home_href"] = "#top" if slug == "index" else ctx["home"] + index
    ctx["line_href"] = ("" if slug == "index" else ctx["home"] + index) + "#line"
    if slug in MODEL_SLUGS:
        ctx["m"] = models.MODELS[slug]
        ctx["ml"] = S["model"]
    for name in ("c", "t", "ml"):
        if name in ctx:
            ctx[name] = resolve(ctx[name], ctx)
    if slug in LEGAL_SLUGS:
        body = os.path.join(SRC, "content", "legal", lang, slug + ".html")
        ctx["body"] = resolve(read(body), ctx)
    return ctx


def check_keys():
    base = [p for p, _ in flatten(LANGS[DEFAULT_LANG]["strings"])]
    errs = []
    for code, L in LANGS.items():
        other = [p for p, _ in flatten(L["strings"])]
        for p in sorted(set(base) - set(other)):
            errs.append("%s: нет ключа %s" % (code, p))
        for p in sorted(set(other) - set(base)):
            errs.append("%s: лишний ключ %s" % (code, p))
    return errs


def check_cyrillic(rel_path, html):
    text = html
    for ok in ALLOWED_CYRILLIC:
        text = text.replace(ok, "")
    errs = []
    for m in list(CYRILLIC.finditer(text))[:5]:
        a, b = max(0, m.start() - 30), m.start() + 40
        errs.append("%s: кириллица: …%s…" % (rel_path, text[a:b].replace("\n", " ")))
    return errs


def check_links(out_dir, rel_path, html):
    errs = []
    for m in REF.finditer(html):
        ref = m.group(1) or m.group(2)
        if ref.startswith(SKIP):
            continue
        path, _, frag = ref.partition("#")
        path = path.split("?")[0]
        if not path:
            target = rel_path
        else:
            if path.endswith("/"):
                path += "index.html"
            if path.startswith("/"):
                target = path.lstrip("/")
            else:
                target = os.path.normpath(os.path.join(os.path.dirname(rel_path), path))
        found = [d for d in (out_dir, HERE) if os.path.isfile(os.path.join(d, target))]
        if not found:
            errs.append("%s: нет файла %s" % (rel_path, ref))
            continue
        if frag and target.endswith(".html"):
            body = html if target == rel_path else read(os.path.join(found[0], target))
            if 'id="%s"' % frag not in body:
                errs.append("%s: нет якоря %s" % (rel_path, ref))
    return errs


def sitemap():
    out = ['<?xml version="1.0" encoding="UTF-8"?>',
           '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" xmlns:xhtml="http://www.w3.org/1999/xhtml">']
    for lang in LANGS:
        for slug, (_, priority) in PAGES.items():
            if priority is None:
                continue
            links = "".join('<xhtml:link rel="alternate" hreflang="%s" href="%s"/>' % (code, page_url(slug, code))
                            for code in LANGS)
            links += '<xhtml:link rel="alternate" hreflang="x-default" href="%s"/>' % page_url(slug, DEFAULT_LANG)
            out.append("  <url><loc>%s</loc><lastmod>%s</lastmod><priority>%s</priority>%s</url>"
                       % (page_url(slug, lang), LASTMOD, priority, links))
    out.append("</urlset>")
    return "\n".join(out) + "\n"


def build(out_dir):
    errs = check_keys()
    env = Environment(
        loader=FileSystemLoader(os.path.join(SRC, "templates")),
        undefined=StrictUndefined, autoescape=False,
        trim_blocks=True, lstrip_blocks=True, keep_trailing_newline=True,
    )
    pages = {}
    for lang, L in LANGS.items():
        for slug, (template, _) in PAGES.items():
            rel = L["prefix"] + slug + ".html"
            pages[rel] = (lang, env.get_template(template).render(**context(slug, lang)))
    for rel, (lang, html) in pages.items():
        write(os.path.join(out_dir, rel), html)
    for rel, (lang, html) in pages.items():
        errs += check_links(out_dir, rel, html)
        if lang != DEFAULT_LANG:
            errs += check_cyrillic(rel, html)
    sm = sitemap()
    if sm:
        write(os.path.join(out_dir, "sitemap.xml"), sm)
    if errs:
        raise BuildError("\n".join(errs))


def review():
    uk_s = dict(flatten(LANGS["uk"]["strings"]))
    en_s = dict(flatten(LANGS["en"]["strings"]))
    out = ["# Английский текст на вычитку", ""]
    section = None
    for key, uk_v in uk_s.items():
        top = key.split(".")[0].split("[")[0]
        if top != section:
            section = top
            out += ["## %s" % section, ""]
        if uk_v == en_s[key]:
            continue  # не переводится (например, название бренда)
        out += ["`%s`" % key, "", "- UA: %s" % uk_v, "- EN: %s" % en_s[key], ""]
    for slug in LEGAL_SLUGS:
        out += ["## %s (документ целиком)" % slug, "",
                "См. `src/content/legal/en/%s.html` рядом с `src/content/legal/uk/%s.html`." % (slug, slug), ""]
    return "\n".join(out)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default=HERE)
    ap.add_argument("--review")
    args = ap.parse_args()
    if args.review:
        write(os.path.abspath(args.review), review())
        print("Выгружено: %s" % args.review)
        return
    try:
        build(args.out)
    except BuildError as e:
        sys.exit("Сборка не прошла:\n%s" % e)
    print("Готово: %d страниц" % (len(PAGES) * len(LANGS)))


if __name__ == "__main__":
    main()
