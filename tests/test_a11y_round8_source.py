"""Regression checks for the 1.0.75 script failures and not-found views.

Runtime checks execute the shipped JavaScript with a small DOM, while source
checks keep the bilingual markup and accessibility statement promises in sync.
"""
import json
import re
import tempfile
import unittest
from pathlib import Path

from scripts.build_offline import build
from scripts.statement_fingerprint import fingerprint
from tests.test_a11y_round5_source import module, node
from tests.test_i18n import dictionary_keys

ROOT = Path(__file__).resolve().parent.parent
HTML = (ROOT / 'index.html').read_text(encoding='utf-8')
ASSETS = sorted((ROOT / 'assets').glob('ostat-*.js'))
GUARD = re.search(r'<script id="script-guard">(.*?)</script>', HTML, re.S).group(1)
REQUIRED = re.findall(r"'([A-Za-z][A-Za-z0-9]*)'", re.search(r'var REQUIRED = \[(.*?)\]', GUARD, re.S).group(1))
EXEMPT = {'ostat-visits.js'}
GENERIC = 'אירעה שגיאה בעיבוד הנתונים. אפשר לרענן את הדף ולנסות שוב.'
GUARD_TEXTS = [
    'חלק מהאתר לא נטען, ולכן ייתכן שחלק מהעמודים והכלים לא יפעלו. אפשר לרענן את הדף ולנסות שוב.',
    'Part of the site did not load, so some pages and tools may not work. You can refresh the page and try again.',
]
STATEMENT_DATE = '2026-11-29'
STATEMENT_FINGERPRINT = '6dfb50bc7811857affcf74b0d92ba0656937a0cf54a9aa36c14976f079f97c40'


def statement_blocks():
    page = re.search(r'<article[^>]*id="accessibility-page".*?</article>', HTML, re.S).group(0)
    return dict(re.findall(r'<div class="prose-guide" data-lang="(he|en)"[^>]*>(.*?)</div>', page, re.S))


def offline_html():
    # An explicit temporary destination never invokes the Desktop build target.
    with tempfile.TemporaryDirectory() as temp:
        out = Path(temp) / 'ostat.html'
        build(out=out)
        return out.read_text(encoding='utf-8')


class ScriptGuardTests(unittest.TestCase):
    def test_notice_is_empty_hidden_and_above_every_view(self):
        wrap = re.search(r'<section class="shell data-problem-wrap" id="script-problem-wrap"([^>]*)>\s*'
                         r'<div class="data-problem" id="script-problem" role="alert" data-i18n-skip></div>\s*</section>', HTML)
        self.assertIsNotNone(wrap)
        self.assertIn('hidden', wrap.group(1))
        self.assertIn('aria-label="תקלה בטעינת האתר"', wrap.group(1))
        self.assertIn('תקלה בטעינת האתר', dictionary_keys())
        self.assertGreater(wrap.start(), HTML.index('</header>'))
        self.assertLess(wrap.start(), HTML.index('id="data-problem-wrap"'))
        self.assertLess(wrap.start(), HTML.index('<main'))

    def test_guard_is_last_and_independent_of_modern_syntax_and_translation(self):
        start = HTML.index('<script id="script-guard">')
        for script in re.finditer(r'<script\b[^>]*\bsrc=', HTML):
            self.assertLess(script.start(), start)
        for forbidden in ('=>', 'const ', 'let ', '`', 'i18n.', '.t(', ' async', ' defer', '<!--', '-->'):
            self.assertNotIn(forbidden, GUARD)
        self.assertLess(start, HTML.index('<div id="print-root">'))

    def test_required_modules_cover_every_site_script_and_exemptions_are_explicit(self):
        included = set(re.findall(r'<script src="assets/(ostat-[a-z0-9-]+\.js)"', HTML))
        self.assertEqual(included, {path.name for path in ASSETS})
        registered, exempt = set(), set()
        for path in ASSETS:
            names = re.findall(r'(?m)^\s*OStat\.([A-Za-z][A-Za-z0-9]*)\s*=\s*\{', path.read_text(encoding='utf-8'))
            registered.update(names)
            if not names:
                exempt.add(path.name)
        self.assertIn('i18n', REQUIRED)
        self.assertEqual(set(REQUIRED), registered)
        self.assertEqual(len(REQUIRED), len(registered))
        self.assertEqual(exempt, EXEMPT)

    def test_contact_script_registers_itself_and_is_checked_by_the_guard(self):
        self.assertIn('contact', REQUIRED)
        seen = node(r"""
global.window = {};
let domReady = null;
global.document = {addEventListener(type, fn) { domReady = {type, fn}; }};
require(%s);
process.stdout.write(JSON.stringify({registered: typeof window.OStat.contact.init, listener: domReady && domReady.type,
 sameFunction: domReady && domReady.fn === window.OStat.contact.init}));
""" % json.dumps(str(ROOT / 'assets' / 'ostat-contact.js')))
        self.assertEqual(seen, {'registered': 'function', 'listener': 'DOMContentLoaded', 'sameFunction': True})
        # the visit counter stays outside the guard: privacy extensions may block it and visitors must not see a warning for that
        self.assertNotIn('visits', REQUIRED)

    @staticmethod
    def run_guard(missing):
        return node(r"""
const timers = [], wrap = {hidden: true}, box = {textContent: '', kids: [], appendChild(p) { this.kids.push(p); }};
global.window = {OStat: Object.fromEntries(%s.map(name => [name, {}])), setTimeout(fn) { timers.push(fn); }};
const missing = %s;
if (missing === '*') { delete window.OStat; } else if (missing) { delete window.OStat[missing]; }
global.document = {getElementById(id) { return id === 'script-problem-wrap' ? wrap : box; },
 createElement(tag) { return {tag, attrs: {}, textContent: '', setAttribute(k, v) { this.attrs[k] = v; }}; }};
""" % (json.dumps(REQUIRED), json.dumps(missing)) + GUARD + r"""
const before = {hidden: wrap.hidden, text: box.textContent, kids: box.kids.length, timers: timers.length};
timers.forEach(fn => fn());
process.stdout.write(JSON.stringify({before, hidden: wrap.hidden, kids: box.kids}));
""")

    def test_each_missing_module_and_missing_namespace_show_both_languages_after_a_tick(self):
        for missing in REQUIRED + ['*']:
            with self.subTest(missing=missing):
                seen = self.run_guard(missing)
                self.assertEqual(seen['before'], {'hidden': False, 'text': '', 'kids': 0, 'timers': 1})
                self.assertFalse(seen['hidden'])
                self.assertEqual(seen['kids'], [
                    {'tag': 'p', 'attrs': {'lang': lang, 'dir': direction, 'data-i18n-skip': ''}, 'textContent': text}
                    for lang, direction, text in zip(('he', 'en'), ('rtl', 'ltr'), GUARD_TEXTS)])

    def test_all_modules_present_leave_the_notice_hidden(self):
        seen = self.run_guard(None)
        self.assertEqual(seen['before'], {'hidden': True, 'text': '', 'kids': 0, 'timers': 0})
        self.assertTrue(seen['hidden'])
        self.assertEqual(seen['kids'], [])

    def test_offline_transform_preserves_the_guard(self):
        artifact = offline_html()
        self.assertIn('id="script-guard"', artifact)
        self.assertIn(re.search(r'var REQUIRED = \[.*?\];', GUARD, re.S).group(0), artifact)


class UserFacingErrorTests(unittest.TestCase):
    def test_exception_text_is_only_read_by_the_local_message_filter(self):
        count = 0
        for path in ASSETS:
            source = path.read_text(encoding='utf-8')
            helper = re.search(r'function userMessage\([^)]*\)\s*\{.*?\n  \}', source, re.S)
            self.assertNotIn('.reason.message', source, path.name)
            for match in re.finditer(r'(\w+)(?:\.reason)?\.message\b', source):
                if path.name == 'ostat-contact.js' and match.group(0) == 'fields.message':
                    continue
                if path.name == 'ostat-travel.js' and match.group(0) == 'error.message':
                    # a validation result of OStat.travel.calculate (the tool's own sentence), never exception text
                    self.assertIn('model.errors.map(', source[max(0, match.start() - 80):match.start()])
                    continue
                count += 1
                self.assertEqual(path.name, 'ostat-app.js')
                self.assertIsNotNone(helper)
                self.assertTrue(helper.start() <= match.start() < helper.end())
            if helper:
                self.assertNotIn('OStat.core', helper.group(0))
                self.assertNotIn('OStat.i18n', helper.group(0))
        self.assertGreater(count, 0)
        self.assertIn(GENERIC, dictionary_keys())

    @staticmethod
    def run_app(results, missing=None):
        # Based on DataProblemNoticeTests.notice_after, recording both visible
        # card errors and setState messages, as well as the ready event.
        return node(r"""
const els = {}, states = [], events = [];
function made(id) { return {id, hidden: true, textContent: '', kids: [], dataset: {}, style: {},
 appendChild(c) { this.kids.push(c); }, setAttribute() {}, getBoundingClientRect() { return {height: 0}; },
 querySelector() { return null; }}; }
global.window = {addEventListener() {}, dispatchEvent(e) { events.push(e.type); }, setTimeout(fn) { fn(); }};
global.CustomEvent = function (type) { this.type = type; };
global.document = {addEventListener() {}, querySelectorAll() { return []; },
 getElementById(id) { return els[id] || (els[id] = made(id)); }, createElement: made};
const gone = {status: 'rejected', reason: new Error('response')};
const here = value => ({status: 'fulfilled', value});
const cpi = here({observations: [], last_month: '2026-09'}), boi = here({current_rate: 4.5});
const fx = here({rates: [{code: 'USD', latest: {rate: 3.3, date: '2026-10-01'}},
 {code: 'EUR', latest: {rate: 3.9, date: '2026-10-01'}}]});
const results = %s;
window.OStat = {data: {loadAll: () => Promise.resolve(results), loadVersion: () => Promise.reject(new Error('x')),
 setState(el, state, message) { states.push({id: el.id, state, message}); }},
 collapse: {attach() {}}, i18n: {onChange() {}}, chart: {init() {}, showUnavailable() {}, activate() {}},
 calculator: {init() {}, initFx() {}}, fxtable: {init() {}},
 core: {buildIndexMap: () => new Map(), latestObservation: () => ({}), yearOverYear: () => ({ok: true, percent: 1}),
 monthOverMonth: () => ({ok: true, percent: 1}), formatPercent: String, shiftMonth: m => m, formatMonthHe: m => m,
 formatIsoDateHe: d => d, nextCpiPublicationDate: () => '2026-10-15', primeRate: v => v + 1.5, formatRate: String}};
if (%s) { delete window.OStat[%s]; }
""" % (results, json.dumps(missing), json.dumps(missing)) + module('ostat-app.js') + r"""
const direct = [null, {}, new TypeError('x'), new Error('  הודעה בעברית  ')].map(window.OStat.app.userMessage);
window.OStat.app.init();
setTimeout(() => {
 const errors = Object.fromEntries(['cpi', 'boi', 'fx'].map(id => [id, (els['kpi-' + id + '-error'] || {}).textContent || '']));
 process.stdout.write(JSON.stringify({errors, states, events, direct}));
}, 0);
""")

    def test_runtime_failures_are_safe_and_intentional_hebrew_messages_survive(self):
        cases = [
            ('[cpi, gone, gone, gone, gone]', 'core', 'cpi', GENERIC),
            ('[cpi, boi, gone, fx, gone]', 'fxtable', 'fx', GENERIC),
            ('[gone, boi, gone, fx, gone]', None, 'cpi', GENERIC),
            ("[{status: 'rejected', reason: new Error('לא ניתן לטעון את מדד המחירים לצרכן')}, boi, gone, fx, gone]",
             None, 'cpi', 'לא ניתן לטעון את מדד המחירים לצרכן'),
            ('[cpi, here({}), gone, fx, gone]', None, 'boi', 'הריבית הנוכחית חסרה'),
            ("[{status: 'rejected', reason: undefined}, boi, gone, fx, gone]", None, 'cpi', GENERIC),
        ]
        for results, missing, card, expected in cases:
            with self.subTest(results=results, missing=missing):
                seen = self.run_app(results, missing)
                self.assertEqual(seen['errors'][card], expected)
                affected = {'cpi': ['cpi-kpi', 'chart-section', 'calculator-section'],
                            'boi': ['boi-kpi'], 'fx': ['fx-kpi', 'fx-table-section']}[card]
                for id_ in affected:
                    self.assertIn({'id': id_, 'state': 'error', 'message': expected}, seen['states'])
                self.assertEqual(seen['events'], ['ostat:app-ready'])
                self.assertEqual(seen['direct'], [GENERIC, GENERIC, GENERIC, 'הודעה בעברית'])


# The same DOM setup exercises route(), focusView(), updateTitle(), and init().
NAV_SETUP = r"""
const els = {}, focuses = [], siteTitle = 'oStat — site';
let scrolls = 0, resizes = 0, languageChanged;
function heading(textContent) { return {textContent, attrs: {}, hasAttribute(k) { return k in this.attrs; },
 setAttribute(k, v) { this.attrs[k] = v; }, focus() { focuses.push(this.textContent); }}; }
const infoIds = ['about-page', 'method-page', 'terms-page', 'privacy-page', 'accessibility-page', 'contact-page', 'sitemap-page', 'notfound-page'];
const toolIds = ['tool-index-page', 'tool-fx-page', 'tool-history-page', 'tool-rate-history-page', 'tool-fx-history-page', 'tool-rent-page'];
const accountingIds = ['tool-travel-page'];
const viewIds = ['dashboard-view', 'tools-view', 'accounting-view', 'guides-view', 'mcode-view', 'info-view'];
for (const id of infoIds.concat(toolIds, accountingIds)) {
 els[id] = {id, hidden: true, heading: heading(id === 'notfound-page' ? 'הדף לא נמצא' : id === 'sitemap-page' ? 'מפת אתר' : id)};
}
for (const id of viewIds) {
 els[id] = {id, hidden: true, heading: heading(id),
  querySelectorAll(selector) {
   const own = id === 'tools-view' ? toolIds : id === 'accounting-view' ? accountingIds : [];
   return (selector === '.info-page' ? infoIds : selector === '.tool-page' ? own : []).map(id => els[id]);
  },
  querySelector(selector) {
   if (selector === '.info-page:not([hidden]) h1' && id === 'info-view') {
    const page = infoIds.map(id => els[id]).find(p => !p.hidden); return page ? page.heading : null;
   }
   if (selector === '.tool-page:not([hidden]) h2' && (id === 'tools-view' || id === 'accounting-view')) {
    const page = (id === 'tools-view' ? toolIds : accountingIds).map(id => els[id]).find(p => !p.hidden);
    return page ? page.heading : null;
   }
   return selector === 'h1' ? this.heading : null;
  }};
}
els['tools-index'] = {hidden: true};
els['accounting-index'] = {hidden: true};
const links = ['#/', '#/guides', '#/tools', '#/accounting', '#/mcode'].map(href => ({href, attrs: {},
 getAttribute(k) { return k === 'href' ? href : this.attrs[k]; }, setAttribute(k, v) { this.attrs[k] = v; },
 removeAttribute(k) { delete this.attrs[k]; }}));
global.document = {title: siteTitle, addEventListener() {}, getElementById(id) { return els[id] || null; },
 querySelector(selector) { return selector === 'main:not([hidden])' ? viewIds.map(id => els[id]).find(v => !v.hidden) : null; },
 querySelectorAll(selector) { return selector === '.site-nav a' ? links : []; }};
global.window = {location: {hash: '#/'}, addEventListener() {}, scrollTo() { scrolls++; },
 requestAnimationFrame(fn) { fn(); }, setTimeout(fn) { fn(); },
 OStat: {guides: {guides: [{id: 'excel'}, {id: 'cpi-terms'}, {id: 'live-pull'}, {id: 'future-guide', soon: true}],
 showGuide() { return true; }, showIndex() {}}, mcode: {render() {}}, chart: {resize() { resizes++; }},
 i18n: {t: text => text, onChange(fn) { languageChanged = fn; }}}};
function go(hash) { window.location.hash = hash; window.OStat.nav.route(); }
function snapshot() { return {views: viewIds.filter(id => !els[id].hidden),
 info: infoIds.filter(id => !els[id].hidden), tools: toolIds.filter(id => !els[id].hidden),
 accounting: accountingIds.filter(id => !els[id].hidden),
 toolsIndex: !els['tools-index'].hidden, accountingIndex: !els['accounting-index'].hidden, focus: focuses[focuses.length - 1], title: document.title,
 active: links.filter(l => l.attrs['aria-current'] === 'page').map(l => l.href), scrolls, resizes}; }
"""


def nav_run(body):
    return node(NAV_SETUP + module('ostat-nav.js') + '\nwindow.OStat.nav.init();\n' + body)


class BrandLinkTests(unittest.TestCase):
    def test_returning_home_scrolls_to_the_top_but_the_first_load_does_not(self):
        seen = nav_run("""
const first = scrolls; go('#/about'); const info = scrolls; go('#/'); const home = scrolls;
go('#/guides'); const guides = scrolls; go('#/'); const homeAgain = scrolls;
process.stdout.write(JSON.stringify({first, info, home, guides, homeAgain, focus: focuses[focuses.length - 1]}));
""")
        self.assertEqual(seen, {'first': 0, 'info': 1, 'home': 2, 'guides': 2, 'homeAgain': 3,
                                'focus': 'dashboard-view'})
        nav = (ROOT / 'assets/ostat-nav.js').read_text(encoding='utf-8')
        self.assertEqual(nav.count("root.scrollTo(0, 0)"), 1)
        self.assertLess(nav.index("(home && !firstRoute)"), nav.index("if (firstRoute) { firstRoute = false;"))

    def test_brand_uses_the_same_hash_as_the_home_nav_without_a_special_listener(self):
        self.assertIn('<a class="brand" href="#/"', HTML)
        self.assertNotIn('href="index.html"', HTML)
        brand = re.search(r'<a class="brand" href="([^"]+)"', HTML).group(1)
        home = re.search(r'<a class="[^"]*\bnav-home\b[^"]*" href="([^"]+)"', HTML).group(1)
        self.assertEqual(brand, home)
        self.assertNotIn('.brand', (ROOT / 'assets/ostat-nav.js').read_text(encoding='utf-8'))

    def test_home_route_restores_dashboard_focus_title_and_current_link(self):
        seen = nav_run("go('#/about'); go('#/'); process.stdout.write(JSON.stringify(snapshot()));")
        self.assertEqual(seen['views'], ['dashboard-view'])
        self.assertEqual(seen['focus'], 'dashboard-view')
        self.assertEqual(seen['active'], ['#/'])
        self.assertEqual(seen['title'], 'oStat — site')
        self.assertEqual(seen['info'], [])


class NotFoundRouteTests(unittest.TestCase):
    def test_unknown_hashes_show_only_not_found_and_never_throw(self):
        hashes = ['#/nonexistent', '#/tools/xyz', '#/guides/xyz', '#/Guides', '#/tools/', '#/tools/index/extra',
                  '#/%E0%A4%A', '#/guides/future-guide', '#/guides/', '#/__proto__', '#/guides/constructor',
                  '#/accounting/', '#/accounting/xyz', '#/accounting/travel/extra', '#/Accounting']
        seen = nav_run(r"""
const results = %s.map(hash => {
 go('#/about'); const before = {scrolls, resizes, focuses: focuses.length}; let error = null;
 try { go(hash); } catch (e) { error = String(e); }
 return {hash, before, after: snapshot(), focusCount: focuses.length, error};
});
process.stdout.write(JSON.stringify(results));
""" % json.dumps(hashes))
        for result in seen:
            with self.subTest(hash=result['hash']):
                self.assertIsNone(result['error'])
                after = result['after']
                self.assertEqual(after['views'], ['info-view'])
                self.assertEqual(after['info'], ['notfound-page'])
                self.assertEqual(after['tools'], [])
                self.assertEqual(after['accounting'], [])
                self.assertEqual(after['focus'], 'הדף לא נמצא')
                self.assertEqual(after['title'], 'הדף לא נמצא — oStat')
                self.assertEqual(after['active'], [])
                self.assertEqual(after['scrolls'], result['before']['scrolls'] + 1)
                self.assertEqual(after['resizes'], result['before']['resizes'])
                self.assertEqual(result['focusCount'], result['before']['focuses'] + 1)

    def test_every_valid_route_keeps_its_own_view_and_page(self):
        routes = [(hash_, 'dashboard-view', None) for hash_ in ('', '#', '#/')]
        routes += [('#/tools', 'tools-view', None), ('#/accounting', 'accounting-view', None),
                   ('#/accounting/travel', 'accounting-view', 'tool-travel-page'), ('#/guides', 'guides-view', None),
                   ('#/guides/excel', 'guides-view', None), ('#/guides/cpi-terms', 'guides-view', None),
                   ('#/guides/live-pull', 'guides-view', None), ('#/mcode', 'mcode-view', None)]
        routes += [('#/tools/' + slug, 'tools-view', 'tool-' + slug + '-page')
                   for slug in ('index', 'fx', 'history', 'rate-history', 'fx-history', 'rent')]
        routes += [('#/' + slug, 'info-view', slug + '-page')
                   for slug in ('about', 'method', 'terms', 'privacy', 'accessibility', 'contact', 'sitemap')]
        seen = nav_run("const results = " + json.dumps(routes) + r""".map(([hash]) => {
 go('#/nonexistent'); go(hash); return snapshot();
}); process.stdout.write(JSON.stringify(results));
""")
        for (hash_, view, page), result in zip(routes, seen):
            with self.subTest(hash=hash_):
                self.assertEqual(result['views'], [view])
                self.assertEqual(result['info'], [page] if view == 'info-view' else [])
                self.assertEqual(result['tools'], [page] if view == 'tools-view' and page else [])
                self.assertEqual(result['accounting'], [page] if view == 'accounting-view' and page else [])
                if view == 'tools-view':
                    self.assertEqual(result['toolsIndex'], page is None)
                if view == 'accounting-view':
                    self.assertEqual(result['accountingIndex'], page is None)

    def test_accounting_routes_mark_only_their_own_nav_item_focus_the_page_heading_and_title_the_tab(self):
        seen = nav_run(r"""
const out = {};
go('#/accounting'); out.landing = snapshot();
go('#/accounting/travel'); out.travel = snapshot();
go('#/tools/rent'); out.tools = snapshot();
process.stdout.write(JSON.stringify(out));
""")
        self.assertEqual(seen['landing']['active'], ['#/accounting'])
        self.assertEqual(seen['landing']['focus'], 'accounting-view')
        self.assertEqual(seen['travel']['active'], ['#/accounting'])
        self.assertEqual(seen['travel']['focus'], 'tool-travel-page')
        self.assertEqual(seen['travel']['title'], 'tool-travel-page \u2014 oStat')
        self.assertEqual(seen['travel']['views'], ['accounting-view'])
        self.assertEqual(seen['tools']['active'], ['#/tools'])
        self.assertEqual(seen['tools']['accounting'], [])

    def test_not_found_title_follows_the_language(self):
        seen = nav_run(r"""
go('#/nonexistent'); els['notfound-page'].heading.textContent = 'Page not found'; languageChanged();
process.stdout.write(JSON.stringify(snapshot()));
""")
        self.assertEqual(seen['title'], 'Page not found — oStat')

    def test_not_found_markup_has_one_named_heading_and_translated_destinations(self):
        page = re.search(r'<article[^>]*id="notfound-page".*?</article>', HTML, re.S).group(0)
        self.assertIn('hidden aria-labelledby="notfound-title"', page)
        self.assertEqual(len(re.findall(r'<h1\b', page)), 1)
        self.assertIn('<h1 id="notfound-title">הדף לא נמצא</h1>', page)
        self.assertIn('<h2>לאן אפשר להמשיך</h2>', page)
        self.assertEqual(re.findall(r'href="([^"]+)"', page), ['#/', '#/tools', '#/guides'])
        self.assertNotIn('data-lang', page)
        keys = dictionary_keys()
        for text in re.split(r'<[^>]+>', page):
            if re.search(r'[֐-׿]', text):
                self.assertIn(text.strip(), keys)


class SiteMapTests(unittest.TestCase):
    def setUp(self):
        self.page = re.search(r'<article[^>]*id="sitemap-page".*?</article>', HTML, re.S).group(0)

    def test_route_restores_only_the_site_map_with_focus_and_title(self):
        seen = nav_run("go('#/nonexistent'); go('#/sitemap'); process.stdout.write(JSON.stringify(snapshot()));")
        self.assertEqual(seen['views'], ['info-view'])
        self.assertEqual(seen['info'], ['sitemap-page'])
        self.assertEqual(seen['tools'], [])
        self.assertEqual(seen['active'], [])
        self.assertEqual(seen['focus'], 'מפת אתר')
        self.assertEqual(seen['title'], 'מפת אתר — oStat')

    def test_title_follows_the_language(self):
        seen = nav_run("go('#/sitemap'); els['sitemap-page'].heading.textContent = 'Site map'; "
                       "languageChanged(); process.stdout.write(JSON.stringify(snapshot()));")
        self.assertEqual(seen['title'], 'Site map — oStat')

    def test_structure_and_every_hebrew_text_node_have_translations(self):
        self.assertIn('hidden aria-labelledby="sitemap-title"', self.page)
        self.assertEqual(len(re.findall(r'<h1\b', self.page)), 1)
        self.assertIn('<h1 id="sitemap-title">מפת אתר</h1>', self.page)
        self.assertEqual(re.findall(r'<h2>(.*?)</h2>', self.page),
                         ['ניווט ראשי', 'כלים ומדריכים', 'עמודי מידע'])
        self.assertEqual(re.findall(r'<h3>(.*?)</h3>', self.page), ['כלי חישוב', 'כלים חשבונאות ומיסוי', 'מדריכים'])
        sections = re.findall(r'<section>(.*?)</section>', self.page, re.S)
        self.assertEqual(len(sections), 3)
        self.assertEqual([len(re.findall(r'<li>', section)) for section in sections], [5, 10, 6])
        self.assertNotIn('<nav', self.page)
        self.assertNotIn('data-lang', self.page)
        self.assertEqual(len(re.findall(r'<li><a href="[^"]+">[^<]+</a></li>', self.page)), 21)
        keys = dictionary_keys()
        for text in re.split(r'<[^>]+>', self.page):
            if re.search(r'[֐-׿]', text):
                self.assertIn(text.strip(), keys)

    def test_links_match_real_routes_and_visible_labels_in_order(self):
        nav = (ROOT / 'assets/ostat-nav.js').read_text(encoding='utf-8')

        def routes(name):
            block = re.search(r'const ' + name + r' = \{(.*?)\};', nav, re.S).group(1)
            return re.findall(r"'([^']+)':", block)

        info_routes, tool_routes, accounting_routes = routes('infoRoutes'), routes('toolRoutes'), routes('accountingRoutes')
        self.assertIn('#/sitemap', info_routes)
        guide_source = (ROOT / 'assets/ostat-guides.js').read_text(encoding='utf-8')
        guides = [(id_, title) for id_, title, rest in re.findall(
            r"\{id: '([a-z-]+)', title: '([^']+)'([^}]*)\}", guide_source)
            if not re.search(r'\bsoon\s*:\s*true\b', rest)]
        self.assertEqual(len(guides), 3)
        main_routes = ['#/', '#/guides', '#/tools', '#/accounting', '#/mcode']
        guide_routes = ['#/guides/' + id_ for id_, _ in guides]
        self.assertEqual(re.findall(r'href="([^"]+)"', self.page),
                         main_routes + tool_routes + accounting_routes + guide_routes +
                         [route for route in info_routes if route != '#/sitemap'])
        labels = dict(re.findall(r'<a href="([^"]+)">([^<]+)</a>', self.page))
        site_nav = re.search(r'<nav class="site-nav".*?</nav>', HTML, re.S).group(0)
        main_links = re.findall(r'<a class="[^"]*\bnav-item\b[^"]*"[^>]*href="([^"]+)"([^>]*)>(.*?)</a>',
                                site_nav, re.S)
        self.assertEqual([href for href, _, _ in main_links], main_routes)
        # every submenu is compared with the route table it is generated from
        submenus = re.findall(r'<ul class="nav-submenu" id="([a-z-]+)".*?</ul>', site_nav, re.S)
        self.assertEqual(submenus, ['tools-submenu', 'accounting-submenu'])
        submenu = re.search(r'<ul class="nav-submenu" id="tools-submenu".*?</ul>', site_nav, re.S).group(0)
        accounting_menu = re.search(r'<ul class="nav-submenu" id="accounting-submenu".*?</ul>', site_nav, re.S).group(0)
        footer = re.search(r'<footer>.*?</footer>', HTML, re.S).group(0)
        for source, expected in ((submenu, tool_routes), (accounting_menu, accounting_routes), (footer, info_routes)):
            links = re.findall(r'<a[^>]*href="([^"]+)"[^>]*>(.*?)</a>', source, re.S)
            self.assertEqual([href for href, _ in links], expected)
            for href, title in links:
                if href != '#/sitemap':
                    self.assertEqual(labels[href], title)
        for href, attrs, title in main_links:
            if href == '#/':
                # The home link is an icon; its accessible name supplies the label.
                title = re.search(r'aria-label="([^"]+)"', attrs).group(1)
            self.assertEqual(labels[href], title)
        for id_, title in guides:
            self.assertEqual(labels['#/guides/' + id_], title)

    def test_statement_describes_site_map_legal_context_and_axe_date_in_both_languages(self):
        blocks = statement_blocks()
        self.assertEqual(blocks['he'].count('עמוד ״מפת אתר״'), 1)
        self.assertEqual(blocks['en'].count('A "Site map" page'), 1)
        for lang, start, markers in (
            ('he', 'המסגרת הרלוונטית בישראל', ['התשנ"ח-1998', 'התשע"ג-2013', 'ואינו ייעוץ משפטי']),
            ('en', 'The relevant framework in Israel', ['5758-1998', '5773-2013', 'is not legal advice']),
        ):
            paragraph = re.search(r'<p>' + re.escape(start) + r'.*?</p>', blocks[lang], re.S).group(0)
            for marker in markers:
                self.assertIn(marker, paragraph)
            for forbidden in ('עומד בתקן', 'כפוף', 'פטור', 'conforms', 'exempt', 'subject to'):
                self.assertNotIn(forbidden, paragraph)
        self.assertNotIn('לא הורצה סריקת', blocks['he'])
        self.assertNotIn('No <span dir="ltr">axe-core</span> scan has been run since', blocks['en'])
        self.assertIn('בגרסה 4.14.0, ב־28 בנובמבר 2026', blocks['he'])
        self.assertIn('4.14.0 scan on 28 November 2026', blocks['en'])

    def test_statement_and_readme_record_the_november_checks(self):
        blocks = statement_blocks()
        readme = (ROOT / 'README.md').read_text(encoding='utf-8')
        # the old sentences that said no real screen reader was ever run must not come back: the operator did run one
        for text in ('טרם נבדק בקורא מסך אמיתי', 'הם לא נבדקו בקורא מסך אמיתי', 'קורא מסך אמיתי'):
            self.assertNotIn(text, blocks['he'])
        for text in ('has not yet been checked with a real screen reader', 'they have not been checked with a real screen reader',
                     'real screen reader'):
            self.assertNotIn(text, blocks['en'])
        # what is recorded instead: the operator's own screen-reader check, as reported and nothing more
        self.assertIn('נבדק ידנית על ידי מפעיל האתר, בכל האתר, בקוראי מסך: <span lang="en" dir="ltr">VoiceOver</span> עם '
                      '<span lang="en" dir="ltr">Safari</span> ועם <span lang="en" dir="ltr">Chrome</span> ב־<span lang="en" dir="ltr">Mac</span>, '
                      '<span lang="en" dir="ltr">NVDA</span> או <span lang="en" dir="ltr">JAWS</span> ב־<span lang="en" dir="ltr">Windows</span>, '
                      'וקורא מסך בטלפון (<span lang="en" dir="ltr">VoiceOver</span> ב־<span lang="en" dir="ltr">iOS</span> או '
                      '<span lang="en" dir="ltr">TalkBack</span>); לפי דיווחו לא נמצאו בבדיקה זו בעיות', blocks['he'])
        self.assertIn('Checked manually by the site operator, across the whole site, with screen readers: <span dir="ltr">VoiceOver</span> with '
                      '<span dir="ltr">Safari</span> and with <span dir="ltr">Chrome</span> on a <span dir="ltr">Mac</span>, '
                      '<span dir="ltr">NVDA</span> or <span dir="ltr">JAWS</span> on <span dir="ltr">Windows</span>, '
                      'and a phone screen reader (<span dir="ltr">VoiceOver</span> on <span dir="ltr">iOS</span> or '
                      '<span dir="ltr">TalkBack</span>); by the operator\'s report, this check found no problems', blocks['en'])
        # the fixes of this version were checked with the project's tests and an automated run, not re-run in a screen reader,
        # and the statement says so; the rental-agreement tool's silence while its results are hidden is among them
        self.assertIn('ולא נבדקו מחדש בקורא מסך', blocks['he'])
        self.assertIn('were not re-checked with a screen reader', blocks['en'])
        self.assertIn('<li>כלי הצמדת הסכם שכירות אינו מכריז עוד סכומים ישנים כשהתוצאות שלו מוסתרות</li>', blocks['he'])
        self.assertIn('<li>the rental-agreement tool no longer announces old totals while its results are hidden</li>', blocks['en'])
        # the fixes added afterwards: each error directly after its row or group of fields (no claim that it is always on the
        # same screen), no passing errors while the rental tool's agreement date, base rent or VAT rate is typed, no
        # re-announcement on the first edit of the business days, the English country order, the results heading
        self.assertIn('<li>שורת השגיאה בדו״ח הנסיעה ובכלי הצמדת הסכם שכירות הועברה אל מתחת לשדות התאריכים והחודשים</li>', blocks['he'])
        self.assertIn('<li>the error line of the travel report and of the rental-agreement tool now sits under the date and month fields</li>', blocks['en'])
        for item in ('כל הודעת שגיאה בדו״ח הנסיעה לחו״ל ובכלי הצמדת הסכם שכירות מוצגת מיד אחרי השורה או קבוצת השדות שהיא עוסקת בהם',
                     'הקלדת מועד ההסכם, דמי השכירות החודשיים בתקופה הבסיסית או שיעור המע״מ אינה מציגה ואינה מכריזה שגיאות חולפות; השגיאה מוצגת כשיוצאים מהשדה',
                     'עריכה ראשונה של שדה הימים העסקיים אינה מוחקת ואינה מכריזה מחדש', 'ממוינת באנגלית לפי שמות המדינות באנגלית, והמדינה שנבחרה נשמרת',
                     '<li>כותרת ״תוצאות הדוח״ מעל התוצאות של דו״ח הנסיעה לחו״ל</li>'):
            self.assertIn(item, blocks['he'])
        for item in ('shown directly after the row or group of fields it is about',
                     'typing the agreement date, the monthly rent of the base period or the VAT rate shows and announces no passing errors; the error is shown when the field is left',
                     'editing the business days for the first time no longer clears and re-announces', 'sorted by the English country names in English, and the chosen country is kept',
                     '<li>a "Report results" heading above the results of the Foreign Travel Report</li>'):
            self.assertIn(item, blocks['en'])
        self.assertNotIn('באותו מסך', blocks['he'])
        self.assertNotIn('on the same screen', blocks['en'])
        # the limits that stay true: no certified consultant, axe covers part of WCAG
        self.assertIn('אינן ביקורת של יועץ נגישות מוסמך', blocks['he'])
        self.assertIn('is not an audit by a certified accessibility consultant', blocks['en'])
        self.assertIn('בודק רק חלק מקריטריוני <span lang="en" dir="ltr">WCAG</span>', blocks['he'])
        self.assertIn('checks only part of the <span dir="ltr">WCAG</span> success criteria', blocks['en'])
        # 2.0.9: the two axe violations were fixed and re-checked, and the 14 borderline readings were re-measured; the old
        # sentences that said "not addressed" / "not changed" must not come back
        for text in ('שלא טופלו בגרסה זו', 'לא שונו', 'פיקסל לפיקסל'):
            self.assertNotIn(text, blocks['he'])
        for text in ('which this version does not address', 'were not changed', 'pixel for pixel'):
            self.assertNotIn(text, blocks['en'])
        for text in ('שתיהן תוקנו בגרסה 2.0.9 ונבדקו מחדש', 'נמדדו מחדש בגרסה 2.0.9, לפי הצבעים המחושבים והצורות המצוירות בפועל',
                     'ב־29 בנובמבר 2026, על גרסה 2.0.9', 'ברוחב 375 על 812 פיקסלים (148 תצוגות). בשתי ההרצות <span lang="en" dir="ltr">axe</span> לא דיווח על הפרות',
                     '428 בדיקות; בגרסה 2.0.8 נכשלו 60 ובגרסה 2.0.9 לא נכשלה אף אחת', '173 רכיבי הטקסט ב־35 האיורים',
                     'אף רכיב אינו מתחת ל־4.5:1, והנמוך ביותר הוא מספרי השלבים, 5.18:1',
                     'היו טעויות מדידה (10.6:1 ומעלה)', 'הם נמדדו 4.00 עד 4.09:1, כלומר נשארו מתחת ל־4.5:1',
                     'לא נמדדו מחדש אחד אחד', 'נמדדו מחדש רק טקסט האיורים, סימני הכלים וסימן הלוגו הקודם',
                     'התיקונים בגרסה 2.0.9 נבדקו אחרי התיקון בטסטים של הפרויקט', 'ב־<span lang="en" dir="ltr">Chromium</span> בלבד, ולא נבדקו מחדש בקורא מסך',
                     'כל 12 המקרים שנבדקו שוחזרו בגרסה 2.0.8 ותוקנו בגרסה 2.0.9', 'בבדיקות של גרסה 2.0.9 לא נבדקו'):
            self.assertIn(text, blocks['he'])
        for text in ('Both were fixed in version 2.0.9 and re-checked', 'were re-measured in version 2.0.9 from the computed colours and the shapes actually drawn',
                     'On 29 November 2026, on version 2.0.9', 'at 375 by 812 pixels (148 views). In both runs <span dir="ltr">axe</span> reported no violations',
                     '428 checks; on version 2.0.8, 60 failed, and on version 2.0.9 none did', 'the 173 text elements in the 35 guide illustrations',
                     'none is below 4.5:1, and the lowest is the step numbers, at 5.18:1', 'were measurement errors (10.6:1 or more)',
                     'they measured 4.00 to 4.09:1, that is, they remain below 4.5:1',
                     'were not re-measured one by one', 'the tool-card marks and the previous logo mark were re-measured',
                     "The fixes in version 2.0.9 were checked after the fix with the project's tests",
                     'in <span dir="ltr">Chromium</span> only, and were not re-checked with a screen reader',
                     'all 12 cases tested reproduced in version 2.0.8 and were fixed in version 2.0.9', 'The checks of version 2.0.9 did not cover'):
            self.assertIn(text, blocks['en'])
        # 2.0.10: the new logo mark and what was measured on it; only measured figures, the 4.5:1 level is expressly not claimed,
        # and the old glyph-contrast figure (4.03) and any "pixel for pixel" claim must not come back
        for text in ('השינויים בגרסה 2.0.10 נבדקו ב־29 בנובמבר 2026 בטסטים של הפרויקט', 'ב־<span lang="en" dir="ltr">Chromium</span> בלבד, ולא נבדקו בקורא מסך. אלה השינויים',
                     'המצויר כתמונת רקע ב־<span lang="en" dir="ltr">CSS</span> על רכיב ריק המוסתר מקוראי מסך, בלי טקסט',
                     'שם הקישור לדף הבית, ״oStat — דף הבית״, מתחיל בטקסט הגלוי שלו', 'שלושת הסימנים אינם נחשפים בעץ הנגישות',
                     'על 466 תצוגות, בעברית ובאנגלית, ברוחב 1280 על 800, 320 על 568 ו־375 על 812 פיקסלים: אפס הפרות בסריקה הרגילה ואפס בסריקה הניסיונית',
                     'בלי גלילה אופקית ובלי שגיאות בקונסולה; שש מהתצוגות (מצב הטעינה של כלי היסטוריית שערי החליפין) לא הגיעו למצב המיועד',
                     'הצורה הלבנה מול פיקסלי הריבוע הכחול שסביבה, 3.89 עד 4.41:1, והריבוע מול הרקע שמאחוריו, 3.46 עד 4.66:1',
                     '3.73 עד 4.66 על לבן בכותרת ובכרטיס הלוגו, 3.46 עד 4.28 על אפור בהיר בתחתית העמוד); כל הערכים מעל 3:1, ואין בכך טענה ל־4.5:1',
                     'בהדמיה ב־<span lang="en" dir="ltr">Chrome</span> ללא ממשק גרפי בלבד ולא בהפעלה אמיתית של המצב',
                     'ב־16 פיקסלים שלוש העמודות מיטשטשות לשניים־שלושה פיקסלים בהירים, והטבעת והגוש ברורים',
                     'בבדיקות של גרסה 2.0.10 לא נבדקו', 'מראה הסמלים בלשונית הדפדפן ובמסך הבית של טלפון',
                     'כ־700 פריטי הניגודיות ש־<span lang="en" dir="ltr">axe</span> לא הכריע בהם (כמו בבדיקת 2.0.9)'):
            self.assertIn(text, blocks['he'])
        for text in ("The changes in version 2.0.10 were checked on 29 November 2026 with the project's tests",
                     'in <span dir="ltr">Chromium</span> only, and were not checked with a screen reader. These are the changes',
                     'drawn as a <span dir="ltr">CSS</span> background image on an empty element that is hidden from screen readers, with no text',
                     'the name of the home link, "oStat — home", starts with its visible text', 'the three marks are not exposed in',
                     'on 466 views, in Hebrew and English, at 1280 by 800, 320 by 568 and 375 by 812 pixels: no violations in the standard pass and none in the experimental pass',
                     'no horizontal scroll and no console errors; six of the views (the loading state of the exchange-rate history tool) did not reach their intended state',
                     'the white shape against the blue tile pixels around it, 3.89 to 4.41:1, and the tile against the background behind it, 3.46 to 4.66:1',
                     '3.73 to 4.66 on white in the header and the logo card, 3.46 to 4.28 on light grey in the page footer); all values are above 3:1, and this is not a claim of 4.5:1',
                     'emulated in headless <span dir="ltr">Chrome</span> only and not in a real session of the mode on',
                     'at 16 pixels the three bars blur into two or three light pixels, while the ring and the block are clear',
                     'The checks of version 2.0.10 did not cover', 'how the icons look in a browser tab or on a phone home screen',
                     'the roughly 700 contrast items that <span dir="ltr">axe</span> could not decide (as in the 2.0.9 check)'):
            self.assertIn(text, blocks['en'])
        self.assertNotIn('4.03', blocks['he'])
        self.assertNotIn('4.03', blocks['en'])
        # README
        self.assertIn('(גרסה 2.0.10)', readme)
        self.assertNotIn('(גרסה 2.0.9)', readme)
        self.assertNotIn('(גרסה 2.0.8)', readme)
        self.assertNotIn('4.03', readme)
        for text in ('- **שינויי 2.0.10**', 'אפס הפרות בסריקה הרגילה ואפס בסריקה הניסיונית', 'אפס תצוגות שנכשלו בהרצה, אפס גלילה אופקית ואפס שגיאות קונסולה',
                     'שש מהתצוגות (מצב הטעינה של כלי היסטוריית שערי החליפין) לא הגיעו למצב המיועד',
                     'הצורה הלבנה מול פיקסלי הריבוע הכחול שסביבה 3.89 עד 4.41:1, והריבוע מול הרקע שמאחוריו 3.46 עד 4.66:1',
                     'כל הערכים מעל 3:1, ואין בכך טענה ל־4.5:1', 'בהדמיה ב־Chrome ללא ממשק גרפי בלבד', 'לא נבדקו: Safari ו־Firefox, קורא מסך',
                     'שינויי 2.0.10 לא נבדקו בקורא מסך', 'על 2.0.10: 466 תצוגות'):
            self.assertIn(text, readme)
        for text in ('לא טופלו ב־2.0.8', 'שלא טופלו ב־2.0.8', 'בקירוב 3.9 עד 4.4:1) שלא שונו'):
            self.assertNotIn(text, readme)
        for text in ('**נבדק מחדש ב־29 בנובמבר 2026 על גרסה 2.0.9 (ב־Chromium בלבד):**', 'אפס הפרות בשתי ההרצות', '428 בדיקות; ב־2.0.8 נכשלו 60, ב־2.0.9 אפס',
                     'אף רכיב אינו מתחת ל־4.5:1, הנמוך ביותר 5.18:1', 'הם נשארו מתחת ל־4.5:1 וההתאמה לסף נובעת מהגודל',
                     '- **תיקוני 2.0.9**', '12 מתוך 12 המקרים שנבדקו שוחזרו ב־2.0.8 ותוקנו ב־2.0.9',
                     'לא נבדקו מחדש בקורא מסך', 'תיקוני 2.0.8 ו־2.0.9 לא נבדקו מחדש בקורא מסך'):
            self.assertIn(text, readme)
        self.assertNotIn('סריקת axe-core לא הורצה מאז', readme)
        self.assertNotIn('**לא נבדק:** קורא מסך אמיתי', readme)
        self.assertNotIn('קורא מסך אמיתי', readme)
        self.assertIn('**נבדק ידנית על ידי מפעיל האתר, בכל האתר, בקוראי מסך:**', readme)
        self.assertIn('לא נבדקו מחדש בקורא מסך', readme)
        self.assertIn('כלי השכירות אינו מכריז עוד סכומים ישנים כשהתוצאות שלו מוסתרות', readme)
        self.assertIn('כל הודעת שגיאה בשני הכלים מוצגת מיד אחרי השורה או קבוצת השדות שלה', readme)
        self.assertIn('מתחת לשדות המשכיר והשוכר', readme)  # the measured limits are named, not hidden
        self.assertIn('בלי שגיאות חולפות בהקלדת מועד ההסכם', readme)
        self.assertIn('וכותרת ״תוצאות הדוח״ מעל תוצאות דו״ח הנסיעה', readme)


class StatementDateTests(unittest.TestCase):
    def test_visible_dates_match_each_other_and_the_machine_readable_date(self):
        months = {'he': 'ינואר פברואר מרץ אפריל מאי יוני יולי אוגוסט ספטמבר אוקטובר נובמבר דצמבר'.split(),
                  'en': 'January February March April May June July August September October November December'.split()}
        dates = []
        for lang, block in statement_blocks().items():
            values = re.findall(r'<time datetime="(\d{4})-(\d{2})-(\d{2})">(.*?)</time>', block)
            self.assertEqual(len(values), 1)
            y, m, d, visible = values[0]
            prefix = 'ב' if lang == 'he' else ''
            self.assertEqual(visible, f'{int(d)} {prefix}{months[lang][int(m)-1]} {y}')
            dates.append(f'{y}-{m}-{d}')
        self.assertEqual(len(dates), 2)
        self.assertEqual(dates[0], dates[1])

    def test_statement_text_changes_require_a_date_review(self):
        dates = [re.search(r'<time datetime="([^"]+)"', block).group(1) for block in statement_blocks().values()]
        self.assertEqual(dates, [STATEMENT_DATE, STATEMENT_DATE],
                         'The statement date changed but STATEMENT_DATE did not: after re-checking the statement, run '
                         'python3 -m scripts.update_statement_date --reviewed')
        self.assertEqual(fingerprint(HTML), STATEMENT_FINGERPRINT,
                         'The accessibility statement text changed: re-check that every sentence is supported by code, '
                         'tests or a check actually performed, then run python3 -m scripts.update_statement_date --reviewed '
                         '(it sets both <time> elements to the review date and updates STATEMENT_DATE and STATEMENT_FINGERPRINT).')

    def test_statement_discloses_conformance_limits_and_all_five_new_bullets(self):
        blocks = statement_blocks()
        phrases = {
            'he': ['אינו טוען להתאמה מלאה', 'ביקורת נגישות מקצועית חיצונית',
                   'כתובת בתוך האתר שאינה מובילה לעמוד קיים', 'כתובת שאינה קיימת בשרת של האתר',
                   'כשאחד מקובצי הסקריפט של האתר אינו נטען', 'ההודעה על חלק מהאתר שלא נטען מזהה רק',
                   'חסימת הטעינה של כל אחד מקובצי הסקריפט של האתר בתורו'],
            'en': ['does not claim full conformance', 'No external professional accessibility audit',
                   'An address inside the site that does not lead to an existing page',
                   "An address that does not exist on the site's server", "When one of the site's script files does not load",
                   'The notice about part of the site not loading detects only',
                   "Blocking each of the site's script files from loading in turn"],
        }
        for lang, texts in phrases.items():
            for text in texts[:2]:
                self.assertIn(text, blocks[lang])
            bullets = re.findall(r'<li>(.*?)</li>', blocks[lang], re.S)
            for text in texts[2:]:
                self.assertEqual(sum(text in bullet for bullet in bullets), 1)
        self.assertEqual(blocks['he'].count('<li>'), blocks['en'].count('<li>'))


class NotFoundPageFileTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.html = (ROOT / '404.html').read_text(encoding='utf-8')
        cls.css = re.search(r'<style>(.*?)</style>', cls.html, re.S).group(1)

    def test_standalone_page_is_semantic_and_bilingual(self):
        self.assertTrue(self.html.startswith('<!DOCTYPE html>'))
        self.assertIn('<html lang="he" dir="rtl">', self.html)
        self.assertIn('<meta charset="utf-8">', self.html)
        self.assertIn('<meta name="viewport" content="width=device-width, initial-scale=1">', self.html)
        title = re.search(r'<title>(.*?)</title>', self.html).group(1)
        self.assertRegex(title, r'[֐-׿]')
        self.assertIn('Page not found', title)
        self.assertEqual(len(re.findall(r'<h1\b', self.html)), 1)
        self.assertIn('<main>', self.html)
        for lang, direction in (('he', 'rtl'), ('en', 'ltr')):
            block = re.search(r'<section lang="' + lang + '" dir="' + direction + r'">(.*?)</section>', self.html, re.S).group(1)
            self.assertIn('href="/statso/"', block)
            if lang == 'he':
                self.assertIn('<h1>', block)
            else:
                self.assertIn('<h2>Page not found</h2>', block)
                self.assertNotRegex(block, r'[֐-׿]')
        for forbidden in ('<script', 'src=', '<link', 'assets/', 'url('):
            self.assertNotIn(forbidden, self.html)
        self.assertEqual(re.findall(r'href="([^"]+)"', self.html), ['/statso/', '/statso/'])

    def test_focus_forced_colors_and_narrow_layout_are_supported(self):
        self.assertRegex(self.css, r'a:focus-visible\s*\{[^}]*outline:\s*3px solid')
        self.assertNotRegex(self.css, r'outline:\s*(?:none|0)\b')
        self.assertIn('@media (forced-colors: active)', self.css)
        self.assertIn('outline-color: Highlight', self.css)
        body = re.search(r'body\s*\{([^}]+)\}', self.css).group(1)
        self.assertIn('overflow-wrap: anywhere', body)
        self.assertNotRegex(self.css, r'\bwidth:\s*\d{3,}px')

    def test_text_and_link_colors_meet_normal_text_contrast(self):
        def luminance(color):
            channels = [int(color[i:i+2], 16) / 255 for i in (1, 3, 5)]
            linear = [v / 12.92 if v <= .04045 else ((v + .055) / 1.055) ** 2.4 for v in channels]
            return sum(v * weight for v, weight in zip(linear, (.2126, .7152, .0722)))

        body = re.search(r'body\s*\{([^}]+)\}', self.css).group(1)
        link = re.search(r'\ba\s*\{([^}]+)\}', self.css).group(1)
        background = re.search(r'background:\s*(#[0-9a-f]{6})', body).group(1)
        for rule in (body, link):
            color = re.search(r'\bcolor:\s*(#[0-9a-f]{6})', rule).group(1)
            light, dark = sorted((luminance(color), luminance(background)), reverse=True)
            self.assertGreaterEqual((light + .05) / (dark + .05), 4.5)

    def test_standalone_404_is_not_included_in_offline_artifact(self):
        self.assertNotIn('The address you opened does not exist on oStat', offline_html())


if __name__ == '__main__':
    unittest.main()
