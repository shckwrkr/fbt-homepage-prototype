import html as html_mod
import os, re, shutil, sys, tempfile, unittest

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, ROOT)
import build  # noqa: E402

GOLDEN = os.path.join(HERE, "golden", "uk")
# Явные, проверенные глазами выравнивания: (было в снимке, стало в сборке). Вид страницы не меняют.
NORMALIZE = [
    # лишняя пустая строка между секциями на части страниц моделей
    ('\n\n\n  <section class="chapter" data-theme="light" id="specs"', '\n\n  <section class="chapter" data-theme="light" id="specs"'),
    ('/* обкладинка: коса в полі + зграя */', '/* cover: scythe in the field + flock */'),
    ('/* сцени */', '/* scenes */'),
    ('// лінії: найближчий сусід, один раз', '// lines: nearest neighbour, once'),
]


def read(path):
    with open(path, encoding="utf-8") as f:
        return f.read()


class BuildCase(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.out = tempfile.mkdtemp()
        build.build(cls.out)

    @classmethod
    def tearDownClass(cls):
        shutil.rmtree(cls.out)

    def page(self, slug, lang="uk"):
        return read(os.path.join(self.out, build.LANGS[lang]["prefix"], slug + ".html"))


ALLOWED_CHANGE = re.compile(r"hreflang|lang-sw|og:locale:alternate|lang\(en\)|googletagmanager|dataLayer|gtag\(|^[+-]\s*</?script>$")


# Правки украинской вёрстки вне переключателя — только перечисленные здесь дословно.
ALLOWED_LINES = {
    '@media (max-width:480px){.topbar .wrap{gap:10px}.tb-ua b{font-size:10px;letter-spacing:.04em;white-space:nowrap}.tb-right a{font-size:11px;white-space:nowrap}}',
    '@media (max-width:350px){.tb-right a[href^="tel"]{display:none}}',
}


class TestGolden(BuildCase):
    def test_uk_changes_limited(self):
        """Украинские страницы отличаются от снимка только переключателем и SEO-тегами."""
        import difflib
        for slug in build.PAGES:
            want = read(os.path.join(GOLDEN, slug + ".html"))
            for old, new in NORMALIZE:
                want = want.replace(old, new)
            diff = difflib.unified_diff(want.splitlines(), self.page(slug).splitlines(), lineterm="", n=0)
            for line in diff:
                if line[:1] in "+-" and line[:3] not in ("+++", "---"):
                    if line[1:] in ALLOWED_LINES:
                        continue
                    self.assertRegex(line, ALLOWED_CHANGE, "%s: %s" % (slug, line[:120]))
                    selectors = re.findall(r"([^{}]+)\{[^{}]*\}", re.sub(r"^.@media[^{]*\{", "", line))
                    if "lang-sw" in line and selectors:
                        for sel in selectors:
                            self.assertIn("lang-sw", sel, "%s: чужое правило в строке переключателя: %s" % (slug, sel))


class TestSwitcher(BuildCase):
    def test_hreflang(self):
        for slug in build.PAGES:
            for lang in build.LANGS:
                html = self.page(slug, lang)
                if slug == "404":
                    self.assertNotIn("hreflang=\"x-default\"", html)
                    self.assertIn('<meta name="robots" content="noindex', html)
                    continue
                uk_url, en_url = build.page_url(slug, "uk"), build.page_url(slug, "en")
                self.assertIn('<link rel="alternate" hreflang="uk" href="%s">' % uk_url, html)
                self.assertIn('<link rel="alternate" hreflang="en" href="%s">' % en_url, html)
                self.assertIn('<link rel="alternate" hreflang="x-default" href="%s">' % uk_url, html)
                self.assertIn('<link rel="canonical" href="%s">' % build.page_url(slug, lang), html)
                self.assertIn('<meta property="og:url" content="%s">' % build.page_url(slug, lang), html)

    def test_og_locale(self):
        self.assertIn('<meta property="og:locale" content="en_US">', self.page("about", "en"))
        self.assertIn('<meta property="og:locale:alternate" content="uk_UA">', self.page("about", "en"))
        self.assertIn('<meta property="og:locale:alternate" content="en_US">', self.page("about", "uk"))

    def test_switcher_links_to_pair(self):
        for slug in build.PAGES:
            if slug == "404":
                continue
            uk, en = self.page(slug, "uk"), self.page(slug, "en")
            self.assertEqual(uk.count('<a href="en/%s.html" hreflang="en" lang="en">EN</a>' % slug), 2, slug)
            self.assertEqual(en.count('<a href="../%s.html" hreflang="uk" lang="uk">UA</a>' % slug), 2, slug)
            self.assertEqual(uk.count('<span aria-current="true">UA</span>'), 2, slug)
            self.assertEqual(en.count('<span aria-current="true">EN</span>'), 2, slug)

    def test_404_paths_absolute(self):
        for lang, home in (("uk", "/"), ("en", "/en/")):
            html = self.page("404", lang)
            for m in build.REF.finditer(html):
                ref = m.group(1) or m.group(2)
                if not ref.startswith(build.SKIP + ("#",)):
                    self.assertTrue(ref.startswith("/"), "%s: %s" % (lang, ref))
            self.assertIn('<a class="brand" href="%s"' % home, html)
        self.assertIn('<a href="/en/" hreflang="en" lang="en">EN</a>', self.page("404", "uk"))
        self.assertIn('<a href="/" hreflang="uk" lang="uk">UA</a>', self.page("404", "en"))

    def test_no_radius_or_script_in_switcher(self):
        css = read(os.path.join(ROOT, "src", "templates", "partials", "css", "topbar.css"))
        rules = [r for r in css.split("}") if "lang-sw" in r]
        self.assertTrue(rules)
        for r in rules:
            self.assertNotIn("radius", r)

    def test_sitemap(self):
        sm = read(os.path.join(self.out, "sitemap.xml"))
        self.assertEqual(sm.count("<url>"), 20)
        self.assertNotIn("404", sm)
        self.assertIn("<loc>https://www.flyingbirds.tech/en/</loc>", sm)
        self.assertIn("<loc>https://www.flyingbirds.tech/en/zhnets-10</loc>", sm)
        self.assertEqual(sm.count('hreflang="x-default"'), 20)
        self.assertEqual(sm.count('hreflang="en"'), 20)


class TestChecks(unittest.TestCase):
    def test_flatten(self):
        got = list(build.flatten({"a": {"b": "x"}, "c": ["y", ("z", "w")]}))
        self.assertEqual(got, [("a.b", "x"), ("c[0]", "y"), ("c[1][0]", "z"), ("c[1][1]", "w")])

    def test_broken_link_detected(self):
        d = tempfile.mkdtemp()
        errs = build.check_links(d, "a.html", '<a href="missing.html">x</a>')
        self.assertEqual(len(errs), 1)
        self.assertIn("missing.html", errs[0])
        shutil.rmtree(d)

    def test_broken_fragment_detected(self):
        d = tempfile.mkdtemp()
        with open(os.path.join(d, "b.html"), "w") as f:
            f.write('<p id="here">x</p>')
        self.assertEqual(build.check_links(d, "a.html", '<a href="b.html#here">x</a>'), [])
        errs = build.check_links(d, "a.html", '<a href="b.html#gone">x</a>')
        self.assertEqual(len(errs), 1)
        self.assertIn("#gone", errs[0])
        shutil.rmtree(d)

    def test_external_and_asset_links_ok(self):
        d = tempfile.mkdtemp()
        html = '<a href="https://x.y/z">x</a><a href="mailto:a@b.c">m</a><img src="assets/img/favicon-32.png">'
        self.assertEqual(build.check_links(d, "a.html", html), [])
        shutil.rmtree(d)


BANNED = [r"\bdeep", r"\bdepth", r"reaper", r"odes{1,2}a", r"\b[MGk]Hz\b"]
BANNED_UK = [r"одес", r"odes{1,2}a", r"глибин", r"глибок", r"\b[МГк]Гц\b", r"\b[MGk]Hz\b"]
ATTR_TEXT = re.compile(r'\b(?:content|alt|aria-label|title)="([^"]*)"')
ATTR_REF = re.compile(r'\b(?:src|href|srcset|data-src|poster)="([^"]*)"')
TAG = re.compile(r"</?([a-zA-Z0-9]+)")
STRIP = re.compile(r"<(script|style)\b.*?</\1>|<[^>]+>", re.S)
NUM = re.compile(r"\d+(?:[.,]\d+)?")


def visible(html):
    return STRIP.sub(" ", html)


class TestEnglish(BuildCase):
    def test_en_pages_exist(self):
        for slug in build.PAGES:
            self.assertIn('<html lang="en">', self.page(slug, "en"), slug)

    def test_no_cyrillic(self):
        for slug in build.PAGES:
            self.assertEqual(build.check_cyrillic(slug, self.page(slug, "en")), [], slug)

    def test_keys_match(self):
        self.assertEqual(build.check_keys(), [])

    def test_inline_tags_match(self):
        uk = dict(build.flatten(build.LANGS["uk"]["strings"]))
        en = dict(build.flatten(build.LANGS["en"]["strings"]))
        for key, value in uk.items():
            self.assertEqual(sorted(TAG.findall(value)), sorted(TAG.findall(en[key])), key)

    def test_numbers_match(self):
        for slug in build.MODEL_SLUGS + ["index"]:
            uk_nums = [n.replace(",", ".") for n in NUM.findall(visible(self.page(slug, "uk")))]
            en_nums = [n.replace(",", ".") for n in NUM.findall(visible(self.page(slug, "en")))]
            self.assertEqual(uk_nums, en_nums, slug)

    def test_banned_terms(self):
        for slug in build.PAGES:
            text = visible(self.page(slug, "en"))
            for pat in BANNED:
                m = re.search(pat, text, re.I)
                self.assertIsNone(m, "%s: %s" % (slug, m and text[max(0, m.start() - 30):m.end() + 30]))

    def test_banned_terms_in_markup(self):
        """Запрещённое не должно попасть и в атрибуты: описание, alt, имена файлов."""
        raw = {"en": BANNED, "uk": BANNED_UK}
        for lang, pats in raw.items():
            for slug in build.PAGES:
                page = self.page(slug, lang)
                html = " | ".join(ATTR_TEXT.findall(page) + ATTR_REF.findall(page))
                for pat in pats:
                    m = re.search(pat, html, re.I)
                    self.assertIsNone(m, "%s/%s: %s" % (lang, slug, m and html[max(0, m.start() - 40):m.end() + 20]))

    def test_numbers_match_in_attributes(self):
        for slug in build.PAGES:
            got = {}
            for lang in ("uk", "en"):
                vals = ATTR_TEXT.findall(self.page(slug, lang))
                got[lang] = [n.replace(",", ".") for n in NUM.findall(html_mod.unescape(" ".join(vals)))]
            self.assertEqual(got["uk"], got["en"], slug)

    def test_js_strings_safe(self):
        en = build.LANGS["en"]["strings"]
        for key in ("menu_close", "menu_open", "video_pause", "video_play"):
            self.assertNotRegex(en["common"][key], r"['\"\\]", key)
        for key in ("step_prev", "step_prev_label", "step_next", "step_next_label"):
            self.assertNotRegex(en["model"][key], r"['\"\\]", key)

    def test_legal_precedence_line(self):
        for slug in build.LEGAL_SLUGS:
            self.assertIn("In case of discrepancy, the Ukrainian version prevails", self.page(slug, "en"))

    def test_legal_structure_matches(self):
        for slug in build.LEGAL_SLUGS:
            path = os.path.join(ROOT, "src", "content", "legal", "%s", slug + ".html")
            uk_tags = TAG.findall(read(path % "uk"))
            en_tags = TAG.findall(read(path % "en"))
            # в английской версии на один абзац больше — строка о приоритете
            self.assertEqual(en_tags, uk_tags + ["p", "p"], slug)


class TestTemplates(unittest.TestCase):
    def test_templates_have_no_cyrillic(self):
        bad = []
        base = os.path.join(ROOT, "src", "templates")
        for d, _, files in os.walk(base):
            for name in files:
                path = os.path.join(d, name)
                for n, line in enumerate(read(path).splitlines(), 1):
                    if build.CYRILLIC.search(line):
                        bad.append("%s:%d: %s" % (os.path.relpath(path, base), n, line.strip()[:80]))
        self.assertEqual(bad, [], "\n" + "\n".join(bad[:40]) + "\n… всего %d" % len(bad))


class TestResolve(unittest.TestCase):
    def test_strings_can_use_context(self):
        strings = {"a": 'x <a href="{{ home }}p.html">y</a>', "b": ["{{ root }}z", "plain"]}
        got = build.resolve(strings, {"home": "/en/", "root": "../"})
        self.assertEqual(got, {"a": 'x <a href="/en/p.html">y</a>', "b": ["../z", "plain"]})


    def test_unknown_variable_fails(self):
        with self.assertRaises(Exception):
            build.resolve({"a": "{{ hom }}about.html"}, {"home": ""})


class TestAnalytics(BuildCase):
    def test_gtm_on_every_page(self):
        for lang in build.LANGS:
            for slug in build.PAGES:
                html = self.page(slug, lang)
                head = html[:html.index("</head>")]
                self.assertEqual(head.count('<script async src="https://www.googletagmanager.com/gtm.js?id=GTM-597TH25N"></script>'), 1, (lang, slug))
                self.assertEqual(head.count("gtag('js', new Date());"), 1, (lang, slug))


class TestReview(unittest.TestCase):
    def test_review_export(self):
        text = build.review()
        pairs = dict(build.flatten(build.LANGS["en"]["strings"]))
        self.assertTrue(text.startswith("# Английский текст на вычитку"))
        uk = dict(build.flatten(build.LANGS["uk"]["strings"]))
        differ = [k for k in pairs if pairs[k] != uk[k]]
        for key in differ[:20] + differ[-20:]:
            self.assertIn("`%s`" % key, text)
        self.assertNotIn("`common.lang_label`", text)
        self.assertIn("Made in Ukraine", text)


if __name__ == "__main__":
    unittest.main()
