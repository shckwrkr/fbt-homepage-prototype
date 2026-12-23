# Английская версия и переход на шаблоны — план работ

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Сайт www.flyingbirds.tech собирается скриптом из шаблонов и словарей и выходит на двух языках: украинский в корне, английский в `/en/`, с переключателем и `hreflang`.

**Architecture:** `build.py` (Python + Jinja2) рендерит шаблоны из `src/templates/` со строками из `src/content/uk.py` / `en.py` и общими данными моделей из `src/content/models.py`. Готовые самодостаточные страницы пишутся в корень репозитория и в `en/` и коммитятся; хостинг по-прежнему отдаёт статику без сборки. Перенос идёт под «золотым» тестом: пока шаблоны не воспроизводят нынешние украинские страницы побайтно, английский не добавляется.

**Tech Stack:** Python 3.8, Jinja2 3.1.4, `unittest` из стандартной библиотеки (pytest не установлен и не нужен).

**Spec:** `docs/superpowers/specs/2026-12-18-multilingual-design.md`

## Global Constraints

- Украинские адреса не меняются. Английские — те же имена файлов в `en/`.
- Готовые страницы самодостаточны: CSS и JS встроены, внешних файлов стилей не появляется.
- В готовые страницы не добавляется ничего служебного (никаких комментариев «собрано скриптом»).
- Домен в `canonical`, `hreflang`, Open Graph и sitemap: `https://www.flyingbirds.tech`, адреса без `.html` (главная — `/` и `/en/`).
- Английский: британская орфография, метрические единицы. Серия — «Zhnets»; модели: Zhnets 10 Ascent, Zhnets 15 Ascent, Zhnets 21 SK, Zhnets Recon, Zhnets 21 Relay.
- Запрещено в английском тексте: «Reaper» как название, «deep strike», «deep rear», «in depth», любое «deep/depth»; частоты (MHz, GHz); город производства (Odesa/Odessa); адреса; полные перечни комплектующих сверх того, что уже есть в украинской версии.
- Характеристики не выдумываются; неизвестное — «—». Цифры берутся только из `models.py`.
- Юридические страницы на английском содержат строку «In case of discrepancy, the Ukrainian version prevails».
- Переключатель: обычные ссылки, без JavaScript, cookie, localStorage и автоперенаправлений.
- Кути прямі: никаких `border-radius` в новых стилях.
- Не входят в сборку и не трогаются: `hero-*.html`, `cover-*.html`, старые скрипты `*.py` в корне (кроме нового `build.py`), `_backup/`, папки с черновиками.
- В рабочем дереве есть чужая незакоммиченная правка `assets/img/zh10.webp` и много неотслеживаемых файлов. Не трогать, не добавлять в коммиты. `git add` — только перечисленные в шаге пути, никогда `git add -A` / `git add .`.
- **Коммиты и публикация.** Правило проекта: коммитить и пушить только по прямой команде заказчика. Шаги «Commit» выполняются, только если заказчик в начале исполнения разрешил локальные коммиты; иначе пропускаются, а изменения остаются в рабочем дереве. `git push` — никогда без отдельной команды.
- Локальный просмотр: `python3 -m http.server 8771` из корня репозитория (через `preview_start`, не через Bash).

## Review Focus

1. **Длинная английская строка ломает вёрстку на 375 px** (кнопка со срезанным углом, плитка модели, таблица сравнения) — ожидается отсутствие горизонтальной прокрутки. Проверка: шаг браузерного замера `scrollWidth` в задаче 7.
2. **Цифра в английской версии отличается от украинской** — ожидается полное совпадение. Тест `test_numbers_match` в задаче 5.
3. **Запрещённое слово попало в перевод** («deep», «Reaper», «Odesa», «GHz») — ожидается отказ сборки тестом. Тест `test_banned_terms` в задаче 5.
4. **В переводе потерян или лишний встроенный тег** (`<b>`, `<a>`, `<br>`) — ожидается тот же набор тегов, что в украинской строке. Тест `test_inline_tags_match` в задаче 5.
5. **Страница 404 открыта по вложенному адресу** (`/en/foo/bar`) — ожидается, что стили, шрифты и ссылки работают: все пути абсолютные. Тест `test_404_paths_absolute` в задаче 6.
6. **Якорная ссылка ведёт на несуществующий `id`** в другой языковой версии (`index.html#line`) — ожидается ошибка сборки. Проверка фрагментов в `check_links`, тест `test_broken_fragment_detected` в задаче 1.

## File Structure

| Файл | Ответственность |
|---|---|
| `requirements.txt` | `jinja2==3.1.4` |
| `build.py` | Список страниц и языков, контекст шаблона, рендер, проверки (ключи, кириллица, ссылки), sitemap, выгрузка на вычитку |
| `src/content/__init__.py` | Пустой |
| `src/content/uk.py`, `en.py` | `T` — словарь строк: `common`, `units`, `model`, и по ключу на каждую страницу |
| `src/content/models.py` | `MODELS` — цифры, комплектующие, картинки, координаты выносок |
| `src/content/legal/<lang>/<slug>.html` | Тело политики и условий (проза, не ключи) |
| `src/templates/base.html` | Каркас страницы |
| `src/templates/partials/*.html` | `head`, `topbar`, `header`, `mobile_nav`, `footer`, `lang_switch` |
| `src/templates/partials/css/*.css`, `js/*.js` | Блоки стилей и скриптов, по одному на блок |
| `src/templates/{index,about,support,model,legal,404}.html` | Шаблоны страниц |
| `tests/test_build.py` | Все тесты |
| `tests/golden/uk/*.html` | Снимок нынешних 11 украинских страниц |

---

### Task 1: Сборка-каркас и золотой снимок

Страницы пока копируются в шаблоны как есть. Цель — рабочий `build.py` со всеми проверками и зелёный золотой тест, под которым пойдёт вся дальнейшая переделка.

**Files:**
- Create: `requirements.txt`, `build.py`, `src/content/__init__.py`, `src/content/uk.py`, `src/content/models.py`, `tests/__init__.py`, `tests/test_build.py`
- Create: `tests/golden/uk/` (11 файлов), `src/templates/` (11 файлов-копий)

**Interfaces:**
- Produces: `build.build(out_dir: str) -> None` (бросает `build.BuildError` со списком проблем); `build.PAGES`, `build.LANGS`, `build.MODEL_SLUGS`, `build.page_url(slug, lang) -> str`, `build.alt_href(slug, lang) -> str`, `build.flatten(node) -> Iterator[Tuple[str, str]]`, `build.check_links(out_dir, rel_path, html) -> List[str]`.
- Контекст шаблона: `lang`, `slug`, `locale`, `c` (общие строки), `t` (строки страницы), `root` (префикс к `assets/`), `home` (префикс к ссылкам на страницы), `url` (`{lang: абсолютный адрес}`), `alt_href`, `alt_locales`, `is_model`, `u(s)` (подстановка единиц), а для моделей ещё `m` и `ml`, для юридических — `body`.

- [ ] **Step 1: Установить Jinja2 и снять золотой снимок**

```bash
cd /Users/shockworker/Downloads/BIRDY
printf 'jinja2==3.1.4\n' > requirements.txt
python3 -m pip install --user -r requirements.txt
mkdir -p tests/golden/uk src/templates/partials/css src/templates/partials/js src/content/legal/uk src/content/legal/en
for p in index about support privacy terms 404 zhnets-10 zhnets-15 zhnets-21-sk zhnets-recon zhnets-21-relay; do git show HEAD:$p.html > tests/golden/uk/$p.html; cp tests/golden/uk/$p.html src/templates/$p.html; done
touch src/content/__init__.py tests/__init__.py
```

Снимок берётся из `HEAD`, а не из рабочего дерева. Проверка, что они совпадают: `git status --short -- '*.html' | grep -v '^??'` — пусто.

- [ ] **Step 2: Написать падающие тесты**

`tests/test_build.py`:

```python
import os, re, shutil, sys, tempfile, unittest

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, ROOT)
import build  # noqa: E402

GOLDEN = os.path.join(HERE, "golden", "uk")
# Явные, проверенные глазами выравнивания: (было в снимке, стало в сборке). Вид страницы не меняют.
NORMALIZE = []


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
        for slug in build.PAGES:
            want = read(os.path.join(GOLDEN, slug + ".html"))
            for old, new in NORMALIZE:
                self.assertIn(old, want, "устаревшая запись NORMALIZE: %r" % old)
                want = want.replace(old, new)
            self.assertEqual(self.page(slug), want, slug)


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
```

- [ ] **Step 3: Убедиться, что тесты падают**

Run: `python3 -m unittest tests.test_build -v`
Expected: `ModuleNotFoundError: No module named 'build'`.

- [ ] **Step 4: Написать `build.py` и заготовки содержимого**

`src/content/uk.py`:

```python
"""Украинские строки. Набор ключей обязан совпадать с en.py."""
T = {
    "common": {},
    "units": {},
    "model": {},
    "index": {}, "about": {}, "support": {}, "privacy": {}, "terms": {}, "404": {},
    "zhnets-10": {}, "zhnets-15": {}, "zhnets-21-sk": {}, "zhnets-recon": {}, "zhnets-21-relay": {},
}
```

`src/content/models.py`:

```python
"""Данные моделей, общие для всех языков. Слова-единицы — токены {up_to} {km} {min} {kg} из T["units"]."""
MODELS = {}
```

`build.py`:

```python
#!/usr/bin/env python3
"""Сборка сайта: src/templates + src/content -> статические страницы (uk в корне, en в en/).
Запуск: python3 build.py            собрать в корень репозитория
        python3 build.py --out DIR  собрать в другую папку
        python3 build.py --review F выгрузить пары строк uk/en на вычитку"""
import argparse
import os
import re
import sys

from jinja2 import Environment, FileSystemLoader, StrictUndefined

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(HERE, "src")
sys.path.insert(0, SRC)
from content import models, uk  # noqa: E402

BASE_URL = "https://www.flyingbirds.tech"
LASTMOD = "2026-12-18"  # обновлять при изменении содержимого
DEFAULT_LANG = "uk"
LANGS = {
    "uk": dict(prefix="", locale="uk_UA", strings=uk.T),
}
MODEL_SLUGS = ["zhnets-10", "zhnets-15", "zhnets-21-sk", "zhnets-recon", "zhnets-21-relay"]
LEGAL_SLUGS = ["privacy", "terms"]
# slug -> (шаблон, приоритет в sitemap или None, если страница туда не входит)
PAGES = {
    "index": ("index.html", "1.0"),
    "zhnets-10": ("zhnets-10.html", "0.9"),
    "zhnets-15": ("zhnets-15.html", "0.9"),
    "zhnets-21-sk": ("zhnets-21-sk.html", "0.9"),
    "zhnets-recon": ("zhnets-recon.html", "0.9"),
    "zhnets-21-relay": ("zhnets-21-relay.html", "0.9"),
    "about": ("about.html", "0.7"),
    "support": ("support.html", "0.7"),
    "privacy": ("privacy.html", "0.2"),
    "terms": ("terms.html", "0.2"),
    "404": ("404.html", None),
}
CYRILLIC = re.compile(r"[Ѐ-ӿ]")
ALLOWED_CYRILLIC = []  # точные подстроки, допустимые в английских страницах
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
        u=lambda s: s.format(**S["units"]),
    )
    if slug in MODEL_SLUGS:
        ctx["m"] = models.MODELS.get(slug, {})
        ctx["ml"] = S["model"]
    if slug in LEGAL_SLUGS:
        body = os.path.join(SRC, "content", "legal", lang, slug + ".html")
        ctx["body"] = read(body) if os.path.exists(body) else ""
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
    return ""  # задача 6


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


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default=HERE)
    args = ap.parse_args()
    try:
        build(args.out)
    except BuildError as e:
        sys.exit("Сборка не прошла:\n%s" % e)
    print("Готово: %d страниц" % (len(PAGES) * len(LANGS)))


if __name__ == "__main__":
    main()
```

- [ ] **Step 5: Убедиться, что тесты проходят**

Run: `python3 -m unittest tests.test_build -v`
Expected: 5 тестов, `OK`.

Если `test_uk_matches_golden` падает на странице-копии, значит Jinja2 что-то в ней трактует как разметку (`{{`, `{%`, `{#`). На момент написания плана таких последовательностей в страницах нет (проверено). Если появились — обернуть это место в шаблоне в `{% raw %}…{% endraw %}`.

Если `check_links` ругается на реально битую ссылку в нынешних страницах — не чинить молча: записать её, сообщить заказчику, а в тест добавить точное исключение только после его решения.

- [ ] **Step 6: Собрать в корень и убедиться, что ничего не изменилось**

Run: `python3 build.py && git status --short -- '*.html' | grep -v '^??'`
Expected: `Готово: 11 страниц`, вторая команда ничего не печатает.

- [ ] **Step 7: Commit** (если разрешены локальные коммиты)

```bash
git add requirements.txt build.py src tests docs/superpowers
git commit -m "Сборка сайта из шаблонов: каркас и золотой снимок украинских страниц"
```

---

### Task 2: Общие куски — каркас, шапка, подвал, стили, скрипты

Одиннадцать копий превращаются в страницы, которые наследуют `base.html` и подключают общие куски. Золотой тест остаётся зелёным после каждого шага.

**Files:**
- Create: `src/templates/base.html`, `src/templates/partials/{head,topbar,header,mobile_nav,footer}.html`, `src/templates/partials/css/*.css`, `src/templates/partials/js/*.js`
- Modify: все 11 файлов в `src/templates/`

**Interfaces:**
- Consumes: контекст из задачи 1 (`slug`, `root`, `home`, `is_model`).
- Produces: `base.html` с блоками `{% block head_css %}`, `{% block main %}`, `{% block page_js %}`; куски принимают только переменные контекста, без аргументов.

Известные факты о нынешних страницах (сняты при подготовке плана):

- Блоки `<style>` по страницам. Одинаковые у всех: `topbar-css`, `soc-css`, `ts-css`, `fd-css`. Общий для «простых» страниц (about, support, privacy, terms, 404): второй безымянный блок (3433 байта). `doc-css` — privacy, terms, 404. `pv-css` — index и модели. Только свои: `mc-css` (about), `sp-css` (support), `cmp-css` и два безымянных (index), `inside-v2` и два безымянных (модели), `mods-css` (zhnets-10), последний безымянный блок (404).
- Первый, главный блок `<style>` (≈29 КБ) существует в четырёх вариантах:
  - about/support/privacy/terms — базовый;
  - 404 — тот же, но пути к шрифтам абсолютные (`/assets/fonts/…`) → в шаблоне `url({{ root }}assets/fonts/…)`;
  - index — базовый плюс две строки в конце (`/* Proof — combat footage */` и пустая);
  - модели — отличаются правило `.step{…}`, правило `.about-photo img{…}`, нет пяти правил `.quote…`/`.about-more`, другое правило `.support-list li` в медиазапросе.
  Эти различия оформляются условиями `{% if slug == "index" %}` / `{% if is_model %}` внутри `partials/css/base.css`. Выравнивать их между страницами в этой задаче нельзя: это изменило бы вид.
- Блоки `<script>`: одинаковые у всех — три внешних (lucide, gsap, ScrollTrigger) и `topbar-js`. Основной инлайновый: один вариант у простых страниц (2078 байт), свой у index (2478), свой у моделей (6087). `pv-js` — index и модели. `scythe-flock` — модели. У zhnets-10 дополнительный инлайновый скрипт в начале (971 байт).
- Шапка (`<div class="topbar">` … `</header>`, 22 строки) различается только: `aria-current="page"` на активном пункте; на главной `href="#top"` у логотипа и `href="#line"` вместо `index.html#line`.
- Ссылки на страницы относительные с `.html` (`about.html`); на 404 — абсолютные (`/about.html`). Ассеты относительные (`assets/img/…`); на 404 — абсолютные.
- В комментариях CSS и JS страниц моделей есть украинский текст: `/* обкладинка: коса в полі + зграя */`, `/* сцени */`, `// лінії: найближчий сусід, один раз`.

- [ ] **Step 1: Вынести блоки CSS и JS, одинаковые у всех страниц**

Для каждого из `topbar-css`, `soc-css`, `ts-css`, `fd-css`, `topbar-js`: вырезать содержимое между тегами в `partials/css/<id>.css` (или `js/<id>.js`), в 11 шаблонах заменить на

```html
<style id="topbar-css">
{% include "partials/css/topbar.css" %}
</style>
```

Точное положение переводов строк подбирается так, чтобы золотой тест проходил; `trim_blocks` съедает перевод строки после тега `{% … %}`, `keep_trailing_newline` сохраняет последний перевод строки включаемого файла.

Run: `python3 -m unittest tests.test_build.TestGolden -v` → `OK`.

- [ ] **Step 2: Вынести остальные блоки CSS и JS**

Тем же приёмом: общий блок простых страниц → `css/plain.css`; `doc-css`, `pv-css`, `mc-css`, `sp-css`, `cmp-css`, `inside-v2`, `mods-css`; безымянные блоки index → `css/index-1.css`, `css/index-2.css`; моделей → `css/model-1.css`, `css/model-2.css`; 404 → `css/404.css`. Скрипты: `js/main-plain.js`, `js/main-index.js`, `js/main-model.js`, `js/pv.js`, `js/scythe-flock.js`, `js/z10-extra.js`.

Главный блок → `css/base.css` с условиями по вариантам из списка фактов выше и `{{ root }}` в путях шрифтов.

Run: `python3 -m unittest tests.test_build.TestGolden -v` → `OK`.

- [ ] **Step 3: Перевести комментарии в коде на английский и записать выравнивание**

В `partials/` заменить три комментария; в `tests/test_build.py`:

```python
NORMALIZE = [
    ("/* обкладинка: коса в полі + зграя */", "/* cover: scythe in the field + flock */"),
    ("/* сцени */", "/* scenes */"),
    ("// лінії: найближчий сусід, один раз", "// lines: nearest neighbour, once"),
]
```

`test_uk_matches_golden` требует, чтобы каждая запись встречалась в снимке каждой страницы; три комментария есть только на страницах моделей. Заменить в тесте проверку `assertIn` на пропуск отсутствующих и отдельную проверку, что запись встречается хотя бы в одном снимке:

```python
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
```

Run: `python3 -m unittest tests.test_build.TestGolden -v` → `OK`.

- [ ] **Step 4: Вынести шапку, мобильное меню и подвал**

`partials/topbar.html`, `partials/header.html`, `partials/mobile_nav.html`, `partials/footer.html`. Различия — условиями:

```html
<a class="brand" href="{{ '#top' if slug == 'index' else home ~ 'index.html' }}" aria-label="Flying Birds Tech — на початок">
…
<a href="{{ '' if slug == 'index' else home ~ 'index.html' }}#line">Лінійка</a>
<a href="{{ home }}about.html"{% if slug == 'about' %} aria-current="page"{% endif %}>Про нас</a>
<a href="{{ home }}support.html"{% if slug == 'support' %} aria-current="page"{% endif %}>Підтримка</a>
```

Подвал существует в нескольких вариантах (хеши различаются у about/privacy/terms/моделей, index, support, 404). Сначала сравнить варианты (`diff` попарно), затем оформить различия условиями; если подвалы 404 и остальных отличаются только абсолютными путями — это покрывается `{{ home }}` и `{{ root }}`.

Все пути к ассетам в кусках — `{{ root }}assets/…`, все ссылки на страницы — `{{ home }}<slug>.html`.

Run: `python3 -m unittest tests.test_build.TestGolden -v` → `OK`.

- [ ] **Step 5: Каркас `base.html` и `partials/head.html`**

`base.html`:

```html
<!doctype html>
<html lang="{{ lang }}">
<head>
{% include "partials/head.html" %}
{% block head_css %}{% endblock %}
</head>
{% block body_open %}<body>{% endblock %}

{% include "partials/topbar.html" %}
{% include "partials/header.html" %}
{% include "partials/mobile_nav.html" %}
{% block main %}{% endblock %}
{% include "partials/footer.html" %}
{% block page_js %}{% endblock %}
</body>
</html>
```

Это ориентир: точный порядок элементов, атрибуты `<body>` и пустые строки берутся из нынешних страниц и подгоняются под золотой тест. `partials/head.html` содержит мета-теги от `<meta charset>` до `<link rel="apple-touch-icon">`; заголовок, описание и адрес пока вписаны как `{% block %}` или переменные `{% set %}` из страницы — в строки они уйдут в задаче 4.

Каждый из 11 шаблонов превращается в `{% extends "base.html" %}` плюс свои блоки.

Run: `python3 -m unittest tests.test_build -v` → `OK`.

- [ ] **Step 6: Пересобрать корень, проверить отличия**

Run: `python3 build.py && git diff --stat -- '*.html'`
Expected: изменены только 5 страниц моделей, в каждой — по 3 строки (комментарии из `NORMALIZE`).

- [ ] **Step 7: Commit** (если разрешены)

```bash
git add build.py src tests zhnets-10.html zhnets-15.html zhnets-21-sk.html zhnets-recon.html zhnets-21-relay.html
git commit -m "Шаблоны: общий каркас, шапка, подвал, стили и скрипты вынесены в куски"
```

---

### Task 3: Один шаблон на модели, один на юридические страницы

**Files:**
- Create: `src/templates/model.html`, `src/templates/legal.html`, `src/content/legal/uk/privacy.html`, `src/content/legal/uk/terms.html`
- Delete: `src/templates/zhnets-*.html` (5), `src/templates/privacy.html`, `src/templates/terms.html`
- Modify: `build.py` (`PAGES`), `src/content/models.py`, `src/content/uk.py`

**Interfaces:**
- Consumes: `m`, `ml`, `t`, `u()`, `body` из контекста.
- Produces: структура `MODELS[slug]` и `T[slug]` / `T["model"]` / `T["units"]`, которой пользуется задача 5 при переводе.

- [ ] **Step 1: Данные моделей**

`src/content/models.py` — по образцу словаря `PAGES` из старого `build_pages.py` (там данные четырёх моделей; zhnets-10 снимается с его страницы). Числа и названия комплектующих — здесь; слова-единицы — токенами:

```python
MODELS = {
    "zhnets-15": dict(
        img="zh15.webp",
        callouts=[(50, 47), (71, 26), (37, 82)],
        stats=["{up_to} <b>30</b> {km}", "{up_to} <b>50</b> {km}", "{up_to} <b>40</b> {min}"],
        meta="8S1P · F722",
        step_rows=[
            ["Walksnail Ascent GT PRO", "AxisFlying F722 80A"],
            ["{up_to} 30 {km}", "40–50 {km}", "{up_to} 40 {min}"],
            ["VRX + ELRS (S-Bus/CRSF)", "8S1P 35 000 mAh"],
        ],
        specs=["Chimera GF15", "FlyingBirds 4320 350kv", "15×7×3", "AxisFlying F722 80A",
               "Walksnail Ascent GT PRO", "VRX + ELRS (S-Bus/CRSF)", "8S1P 35 000 mAh",
               "{up_to} 30 {km}", "40–50 {km}", "{up_to} 40 {min}"],
        has_mods=False,
    ),
    # zhnets-10, zhnets-21-sk, zhnets-recon, zhnets-21-relay — та же структура
}
```

`src/content/uk.py`:

```python
    "units": {"up_to": "до", "km": "км", "min": "хв", "kg": "кг"},
```

и в `T["zhnets-15"]` — параллельные подписи: `stat_labels` (3), `steps` (список `{"title", "text", "row_labels"}`), `spec_labels` (10), `lead`, `view`, `meta_prefix`, `title`, `description`. Значение с единицей и словами, которое не раскладывается на токены, остаётся строкой в `T[slug]` — но тогда оно обязано попасть под `test_numbers_match` (задача 5).

- [ ] **Step 2: `model.html`**

Берётся `zhnets-15.html` из шаблонов; различающиеся места (107 строк отличий между двумя сгенерированными моделями, 174 — между zhnets-10 и остальными) заменяются на `{{ m.… }}`, `{{ u(…) }}`, `{{ t.… }}`. Блоки, которые есть только у zhnets-10 (`mods-css`, секция модификаций, дополнительный скрипт), — под `{% if m.has_mods %}`.

В `build.py`:

```python
    "zhnets-10": ("model.html", "0.9"),
    "zhnets-15": ("model.html", "0.9"),
    "zhnets-21-sk": ("model.html", "0.9"),
    "zhnets-recon": ("model.html", "0.9"),
    "zhnets-21-relay": ("model.html", "0.9"),
```

Run: `python3 -m unittest tests.test_build.TestGolden -v` → `OK`. Затем удалить пять старых шаблонов моделей и запустить ещё раз.

- [ ] **Step 3: `legal.html` и тела документов**

`privacy.html` и `terms.html` различаются 108 строками из 749 — это заголовок, мета-теги и текст документа. Текст документа (всё внутри контейнера статьи) вырезается в `src/content/legal/uk/<slug>.html`; в `legal.html` на его месте `{{ body }}`. В `build.py`: `"privacy": ("legal.html", "0.2")`, `"terms": ("legal.html", "0.2")`.

Run: `python3 -m unittest tests.test_build -v` → `OK`. Удалить два старых шаблона, запустить ещё раз.

- [ ] **Step 4: Пересобрать корень**

Run: `python3 build.py && git status --short -- '*.html' | grep -v '^??'`
Expected: тот же список, что после задачи 2 (5 страниц моделей), новых отличий нет.

- [ ] **Step 5: Commit** (если разрешены)

```bash
git add -u src build.py && git add src
git commit -m "Шаблоны: одна страница модели и одна юридическая, данные моделей вынесены"
```

---

### Task 4: Все украинские строки — в `uk.py`

После этой задачи в `src/templates/` нет ни одной кириллической буквы.

**Files:**
- Modify: все файлы в `src/templates/`, `src/content/uk.py`
- Modify: `tests/test_build.py`

**Interfaces:**
- Produces: полный `uk.T`. Ключи — латиницей, `snake_case`, по смыслу места (`hero_title`, `cmp_row_range`, `contacts_call`), не по номеру. Общие для нескольких страниц строки — в `common` (шапка, подвал, блок контактов, подписи кнопок, `aria-label`).

- [ ] **Step 1: Падающий тест**

В `tests/test_build.py`:

```python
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
```

Run: `python3 -m unittest tests.test_build.TestTemplates -v`
Expected: FAIL со списком строк (несколько сотен).

- [ ] **Step 2: Перенести строки, кусок за куском**

Порядок: `partials/` → `index.html` → `about.html` → `support.html` → `model.html` → `legal.html` → `404.html`. После каждого файла — `python3 -m unittest tests.test_build.TestGolden`.

Правила:
- Строка переносится целиком вместе со встроенной разметкой и сущностями: `"hero_lead": "Ударні й розвідувальні дрони для&nbsp;Сил оборони"`. В шаблоне — `{{ t.hero_lead }}`.
- Атрибуты `alt`, `aria-label`, `title`, `content` у мета-тегов — тоже строки.
- Повторяющиеся списки (пункты меню, строки таблицы сравнения, плитки, шаги) — списком в словаре и циклом в шаблоне, если разметка пунктов одинакова; иначе отдельными ключами.
- Строки в JavaScript передаются через `{{ … }}` прямо в куске `js/*.js`:
  `menuBtn.setAttribute('aria-label',o?'{{ c.menu_close }}':'{{ c.menu_open }}')`, так же `c.video_pause`, `c.video_play`, `ml.step_prev`, `ml.step_prev_label`, `ml.step_next`, `ml.step_next_label`. Значения этих ключей не должны содержать апострофов и кавычек; для украинского это выполняется, для английского проверяется тестом в задаче 5.
- `title` и `description` каждой страницы — `t.title`, `t.description`; `partials/head.html` берёт их оттуда вместо блоков из задачи 2.
- Названия подразделений в `alt` логотипов — в `common.units_served` списком.
- Латинские названия комплектующих и брендов (`Walksnail Ascent GT PRO`, `Flying Birds Tech`) остаются в шаблоне или в `models.py` — это не строки для перевода.

- [ ] **Step 3: Тесты проходят**

Run: `python3 -m unittest tests.test_build -v`
Expected: все `OK`, включая `test_templates_have_no_cyrillic` и `test_uk_matches_golden`.

- [ ] **Step 4: Пересобрать корень**

Run: `python3 build.py && git status --short -- '*.html' | grep -v '^??'`
Expected: по-прежнему только 5 страниц моделей.

- [ ] **Step 5: Commit** (если разрешены)

```bash
git add src tests
git commit -m "Все украинские строки вынесены из шаблонов в словарь"
```

---

### Task 5: Английские строки и сборка `/en/`

Переключателя и `hreflang` ещё нет — они в задаче 6. Здесь появляются 11 английских страниц, доступных по прямому адресу.

**Files:**
- Create: `src/content/en.py`, `src/content/legal/en/privacy.html`, `src/content/legal/en/terms.html`
- Modify: `build.py` (`LANGS`, импорт), `tests/test_build.py`
- Generated: `en/*.html` (11)

**Interfaces:**
- Consumes: структура `uk.T` из задач 3–4.
- Produces: `en.T` с тем же набором ключей; `LANGS["en"] = dict(prefix="en/", locale="en_US", strings=en.T)`.

- [ ] **Step 1: Падающие тесты**

В `tests/test_build.py`:

```python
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
            self.assertEqual(NUM.findall(visible(self.page(slug, "uk"))),
                             NUM.findall(visible(self.page(slug, "en"))), slug)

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
            self.assertEqual(len(en_tags) - len(uk_tags), 1, slug)
```

Run: `python3 -m unittest tests.test_build.TestEnglish -v`
Expected: `KeyError: 'en'`.

- [ ] **Step 2: Подключить язык**

`build.py`:

```python
from content import en, models, uk  # noqa: E402
…
LANGS = {
    "uk": dict(prefix="", locale="uk_UA", strings=uk.T),
    "en": dict(prefix="en/", locale="en_US", strings=en.T),
}
```

`src/content/en.py` начинается так:

```python
"""English strings. The key set must match uk.py."""
T = {
    "common": {},
    "units": {"up_to": "up to", "km": "km", "min": "min", "kg": "kg"},
    …
}
```

- [ ] **Step 3: Перевести**

Перевести каждое значение `uk.T` в `en.T` и оба юридических документа. Правила — раздел 4 спецификации и Global Constraints этого плана. Глоссарий:

| Украинский | Английский |
|---|---|
| Жнець | Zhnets |
| Розвідувальний «Жнець» | Zhnets Recon |
| Ретранслятор «Жнець 21» | Zhnets 21 Relay |
| Сили оборони | Ukraine's Defense Forces |
| БпЛА | UAV |
| Ударний FPV | Strike FPV |
| Розвідка | Reconnaissance |
| Ретранслятор | Relay |
| Вироблено в Україні | Made in Ukraine |
| дальність до … км | range up to … km |
| на дистанцію до … | at ranges up to … |
| для далекобійних задач | for long-range missions |
| У повітрі | Flight time |
| Корисне навантаження | Payload |
| Лінійка | Line-up |
| Про нас | About |
| Підтримка | Support |
| Подзвонити / Написати | Call / Email |
| Політика конфіденційності | Privacy Policy |
| Умови використання | Terms of Use |

Встроенные теги и `&nbsp;` сохраняются; `&nbsp;` между числом и единицей обязателен. Украинские кавычки «…» в английском — ‘…’ или без кавычек у названий моделей. Названия подразделений — в принятой английской передаче, иначе транслитерация по национальному стандарту (КМУ 2010).

В конец тела каждого английского юридического документа добавить абзац:

```html
<p>This is a translation provided for convenience. In case of discrepancy, the Ukrainian version prevails.</p>
```

Во всех текстах `og:image:alt` и прочих мета — тоже английский.

- [ ] **Step 4: Тесты проходят**

Run: `python3 -m unittest tests.test_build -v`
Expected: все `OK`.

Если `test_numbers_match` падает из-за строки, где число записано словами в одном языке и цифрами в другом, — привести перевод к цифрам, а не ослаблять тест.

- [ ] **Step 5: Собрать и посмотреть**

Run: `python3 build.py`
Expected: `Готово: 22 страниц`; появилась папка `en/`; украинские страницы не изменились (`git status` — те же 5 моделей).

Открыть `http://localhost:8771/en/index.html` (сервер — через `preview_start`), убедиться, что страница со стилями, шрифтами и картинками.

- [ ] **Step 6: Commit** (если разрешены)

```bash
git add build.py src tests en
git commit -m "Английская версия: строки и сборка /en/"
```

---

### Task 6: Переключатель, `hreflang`, sitemap

**Files:**
- Create: `src/templates/partials/lang_switch.html`
- Modify: `src/templates/partials/{head,topbar,mobile_nav}.html`, `src/templates/partials/css/topbar.css`, `build.py` (`sitemap`, `ALLOWED_CYRILLIC`), `tests/test_build.py`
- Generated: все 22 страницы, `sitemap.xml`

**Interfaces:**
- Consumes: `lang`, `alt_href`, `url`, `alt_locales`, `locale` из контекста.

- [ ] **Step 1: Падающие тесты**

В `tests/test_build.py` заменить класс `TestGolden` и добавить `TestSwitcher`:

```python
ALLOWED_CHANGE = re.compile(r"hreflang|lang-sw|og:locale:alternate")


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
                    self.assertRegex(line, ALLOWED_CHANGE, "%s: %s" % (slug, line[:120]))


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
            self.assertIn('href="%sindex.html"' % home, html)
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
```

Run: `python3 -m unittest tests.test_build.TestSwitcher -v`
Expected: FAIL (нет `hreflang`, нет sitemap).

Перед написанием проверить, есть ли сейчас на 404 `<meta name="robots" content="noindex…">`: `grep -n robots 404.html`. Если нет — добавить в `head.html` под `{% if slug == "404" %}` и расширить `ALLOWED_CHANGE` словом `robots`.

- [ ] **Step 2: Переключатель**

`src/templates/partials/lang_switch.html`:

```html
<nav class="lang-sw" aria-label="Мова / Language">{% if lang == "uk" %}<span aria-current="true">UA</span><i aria-hidden="true">/</i><a href="{{ alt_href }}" hreflang="en" lang="en">EN</a>{% else %}<a href="{{ alt_href }}" hreflang="uk" lang="uk">UA</a><i aria-hidden="true">/</i><span aria-current="true">EN</span>{% endif %}</nav>
```

В `build.py`: `ALLOWED_CYRILLIC = ["Мова / Language"]`.

В `partials/topbar.html` переключатель ставится **отдельной новой строкой** сразу после строки с `<span class="tb-right">…</span>`, соседним элементом. Существующую строку не менять: тест `test_uk_changes_limited` пропускает только добавленные строки со словом `lang-sw`, а правка существующей строки дала бы в `diff` удалённую строку без него.

```html
    <span class="tb-right"><a href="mailto:info@flyingbirds.tech">info@flyingbirds.tech</a><a href="tel:+380734193736">+380 73 419 3736</a></span>
    {% include "partials/lang_switch.html" %}
```

Отступ от телефона задаётся в CSS (`margin-left:24px`). В `partials/mobile_nav.html` — последней строкой внутри `<nav class="mobile-nav">`, тоже отдельной новой строкой.

Конец `partials/css/topbar.css` (новые строки, существующие не трогаются):

```css
.lang-sw{display:inline-flex;align-items:center;gap:6px;margin-left:24px;font:400 12px/1 var(--font-mono)}
.lang-sw a{color:var(--text-muted);transition:color var(--dur-fast) var(--ease)}
.lang-sw a:hover{color:var(--phosphor)}
.lang-sw span{color:var(--green-500)}
.lang-sw i{font-style:normal;color:var(--text-muted);opacity:.5}
.mobile-nav .lang-sw{margin:24px 0 0;font-size:14px}
@media (max-width:900px){.lang-sw{margin-left:16px}.lang-sw a,.lang-sw span{padding:10px 2px}}
```

Если `.tb-right` прижат вправо через `margin-left:auto`, а переключатель идёт после него, порядок получится «почта, телефон, UA / EN» — как в спецификации. Проверить в браузере.

- [ ] **Step 3: Теги в `<head>`**

В `partials/head.html` сразу после `<link rel="canonical" …>`:

```html
{% if slug != "404" %}
<link rel="alternate" hreflang="uk" href="{{ url.uk }}">
<link rel="alternate" hreflang="en" href="{{ url.en }}">
<link rel="alternate" hreflang="x-default" href="{{ url.uk }}">
{% endif %}
```

после `<meta property="og:locale" …>`:

```html
{% for loc in alt_locales %}
<meta property="og:locale:alternate" content="{{ loc }}">
{% endfor %}
```

`canonical` и `og:url` — `{{ url[lang] }}`; `og:locale` — `{{ locale }}`. Для украинских страниц значения совпадают с нынешними (проверяется `test_uk_changes_limited`).

- [ ] **Step 4: Sitemap**

В `build.py` заменить заглушку:

```python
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
```

- [ ] **Step 5: Тесты проходят**

Run: `python3 -m unittest tests.test_build -v`
Expected: все `OK`.

- [ ] **Step 6: Собрать, проверить в браузере**

Run: `python3 build.py`

В браузере (сервер через `preview_start`, `http://localhost:8771/`):
- на `index.html` в верхней полосе справа `UA / EN`, `UA` зелёный; клик по `EN` → `/en/index.html`; там `EN` зелёный, клик по `UA` возвращает;
- то же с `zhnets-15.html` и `privacy.html`;
- на 375 px (`resize_window` preset mobile): телефон и переключатель в полосе помещаются, в мобильном меню переключатель внизу;
- прокрутить вниз: полоса сворачивается, шапка не прыгает.

- [ ] **Step 7: Commit** (если разрешены)

```bash
git add build.py src tests en sitemap.xml index.html about.html support.html privacy.html terms.html 404.html zhnets-10.html zhnets-15.html zhnets-21-sk.html zhnets-recon.html zhnets-21-relay.html
git commit -m "Переключатель языка, hreflang и sitemap для двух версий"
```

---

### Task 7: Вёрстка английской версии и файл на вычитку

**Files:**
- Modify: `src/content/en.py` (сокращение строк), при необходимости `src/templates/partials/css/*.css`
- Modify: `build.py` (`--review`), `tests/test_build.py`
- Create: `docs/en-review.md` (выгрузка)

- [ ] **Step 1: Замер переполнения на всех 22 страницах**

Сервер через `preview_start`. Для каждой страницы на ширине 375 и 1280 выполнить в `javascript_tool`:

```js
({w: innerWidth, over: document.documentElement.scrollWidth - document.documentElement.clientWidth,
  wide: [...document.querySelectorAll('body *')].filter(e => e.getBoundingClientRect().right > innerWidth + 1 && getComputedStyle(e).position !== 'fixed').slice(0, 8).map(e => e.tagName + '.' + e.className)})
```

Expected: `over: 0` на каждой странице. Украинские страницы — контроль: там должно быть 0 и до, и после.

- [ ] **Step 2: Глазами, по скриншотам (375 и 1280) — каждая английская страница**

Смотреть: заголовки не рвутся по одному слову; текст в кнопках со срезанным углом в одну строку; плитки моделей одной высоты; таблица сравнения читается; подписи выносок на схеме модели не налезают на дрон; пин-секция шагов листается и кнопки «Previous / Next» помещаются; подвал не ломается. В консоли (`read_console_messages`, `onlyErrors`) пусто.

- [ ] **Step 3: Исправить найденное**

Сначала — короче формулировка в `en.py`. Только если это невозможно — правка CSS, под селектором `:lang(en)`, чтобы украинская версия не изменилась:

```css
:lang(en) .tile h3{font-size:clamp(1.05rem,1.4vw,1.25rem)}
```

(пример формы; конкретные селекторы — по найденным местам). Такие правки добавляют строки в украинские страницы, поэтому слово `lang\(en\)` дописывается в `ALLOWED_CHANGE` теста.

Run: `python3 -m unittest tests.test_build -v` → `OK`; повторить шаги 1–2 для затронутых страниц.

- [ ] **Step 4: Текст на картинках**

Просмотреть обложки моделей и `assets/img/og-*.jpg`. Найденный украинский текст в графике — списком заказчику (файл, что написано). Не перерисовывать.

- [ ] **Step 5: Выгрузка на вычитку — тест**

```python
class TestReview(unittest.TestCase):
    def test_review_export(self):
        text = build.review()
        pairs = dict(build.flatten(build.LANGS["en"]["strings"]))
        self.assertTrue(text.startswith("# Английский текст на вычитку"))
        for key in list(pairs)[:20]:
            self.assertIn("`%s`" % key, text)
        self.assertIn("Made in Ukraine", text)
```

Run: `python3 -m unittest tests.test_build.TestReview -v` → FAIL: `module 'build' has no attribute 'review'`.

- [ ] **Step 6: Выгрузка — код**

В `build.py`:

```python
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
```

в `main()`:

```python
    ap.add_argument("--review")
    args = ap.parse_args()
    if args.review:
        write(os.path.abspath(args.review), review())
        print("Выгружено: %s" % args.review)
        return
```

Run: `python3 -m unittest tests.test_build -v` → `OK`; затем `python3 build.py --review docs/en-review.md`.

- [ ] **Step 7: Отдать на вычитку и остановиться**

Сообщить заказчику: файл `docs/en-review.md`, адрес локального просмотра английской версии, список найденного текста на картинках. Ждать правок. Правки вносятся в `en.py` / `legal/en/`, затем `python3 -m unittest tests.test_build && python3 build.py`.

- [ ] **Step 8: Commit** (если разрешены)

```bash
git add build.py src tests en docs/en-review.md
git commit -m "Английская версия: правки вёрстки и текст на вычитку"
```

---

### Task 8: Документация и публикация

**Files:**
- Modify: `HANDOFF.md`, `DEPLOY.md`

- [ ] **Step 1: `HANDOFF.md`**

Заменить разделы «Що це за сайт» и «Технології» на описание нового порядка:
- страницы в корне и в `en/` собираются командой `python3 build.py`; править нужно `src/`, ручная правка готовой страницы пропадёт при следующей сборке;
- где что лежит (таблица из раздела File Structure этого плана);
- как добавить строку: ключ в `uk.py` и в `en.py`, затем `python3 -m unittest tests.test_build && python3 build.py`;
- цифры моделей — только в `models.py`;
- старые скрипты в корне (`apply_header.py`, `build_pages.py` и другие) не применять;
- правило 6 «Мова сайту — українська» → «Языки сайта — украинский (основной) и английский; правила OPSEC и копирайта действуют в обоих; в английском запрещены deep/depth, Reaper, Odesa».
- количество страниц: 11 × 2.

- [ ] **Step 2: `DEPLOY.md`**

В шаг про индексацию добавить: sitemap теперь содержит обе версии с `hreflang`; после публикации отправить `sitemap.xml` заново в Search Console.

- [ ] **Step 3: Полный прогон**

Run: `python3 -m unittest tests.test_build -v && python3 build.py && git status --short | grep -v '^??'`
Expected: все тесты `OK`; `Готово: 22 страниц`; в изменённых — только файлы этого плана и чужой `assets/img/zh10.webp`.

- [ ] **Step 4: Commit** (если разрешены)

```bash
git add HANDOFF.md DEPLOY.md
git commit -m "Документация: сборка из шаблонов и две языковые версии"
```

- [ ] **Step 5: Публикация — только по прямой команде заказчика**

После команды: `git push`, подождать 60 с, затем:

```bash
for u in / /en/ /about /en/about /zhnets-10 /en/zhnets-10 /sitemap.xml; do curl -s -o /dev/null -w "%{http_code} $u\n" https://www.flyingbirds.tech$u; done
curl -s https://www.flyingbirds.tech/en/no-such-page | grep -o '<html lang="[a-z]*">'
curl -s https://www.flyingbirds.tech/no-such-page | grep -o '<html lang="[a-z]*">'
```

Expected: семь раз `200`; английская 404 — `<html lang="en">`, украинская — `<html lang="uk">`. Если по `/en/no-such-page` пришла украинская 404 — добавить в украинскую 404 заметную ссылку «English version» на `/en/` (строка в `uk.py`/`en.py`, тест на её наличие), пересобрать, сообщить заказчику.
