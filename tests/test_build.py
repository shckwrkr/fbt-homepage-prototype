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


class TestGolden(BuildCase):
    def test_uk_matches_golden(self):
        used = set()
        for slug in build.PAGES:
            want = read(os.path.join(GOLDEN, slug + ".html"))
            for old, new in NORMALIZE:
                if old in want:
                    used.add(old)
                    want = want.replace(old, new)
            self.assertEqual(self.page(slug), want, slug)
        self.assertEqual(used, {old for old, _ in NORMALIZE}, "устаревшие записи NORMALIZE")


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


BANNED = [r"\bdeep", r"\bdepth", r"reaper", r"odes{1,2}a", r"\b[MG]Hz\b"]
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


if __name__ == "__main__":
    unittest.main()
