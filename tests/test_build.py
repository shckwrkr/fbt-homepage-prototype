import os, re, shutil, sys, tempfile, unittest

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, ROOT)
import build  # noqa: E402

GOLDEN = os.path.join(HERE, "golden", "uk")
# Явные, проверенные глазами выравнивания: (было в снимке, стало в сборке). Вид страницы не меняют.
NORMALIZE = [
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


if __name__ == "__main__":
    unittest.main()
