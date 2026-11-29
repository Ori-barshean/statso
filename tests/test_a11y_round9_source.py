"""Runtime and markup checks for hover dismissal and language of parts."""
import json
import re
import unittest
from html import unescape
from html.parser import HTMLParser
from pathlib import Path

from tests.test_a11y_round5_source import module, node
from tests.test_a11y_round8_source import NAV_SETUP

ROOT = Path(__file__).resolve().parent.parent
MENU_SETUP = r"""
const docListeners = {}, focusLog = []; let active = null;
function el(name) { return {name, attrs: {}, listeners: {},
  getAttribute(k) { return k in this.attrs ? this.attrs[k] : null; }, setAttribute(k, v) { this.attrs[k] = String(v); },
  removeAttribute(k) { delete this.attrs[k]; }, addEventListener(t, fn) { (this.listeners[t] = this.listeners[t] || []).push(fn); },
  fire(t, e) { (this.listeners[t] || []).forEach(fn => fn(e || {})); }}; }
const group = el('group'), trigger = el('trigger'), link = el('link');
group.hovered = false; group.matches = sel => sel === ':hover' ? group.hovered : false;
group.contains = node => node === group || node === trigger || node === link;
trigger.closest = sel => sel === '.nav-group' ? group : null; trigger.attrs['aria-expanded'] = 'false';
trigger.focus = () => { focusLog.push('trigger'); if (active !== trigger) { active = trigger; trigger.fire('focus'); } };
els['tools-trigger'] = trigger;
document.addEventListener = (t, fn) => { (docListeners[t] = docListeners[t] || []).push(fn); };
function key(k) { const e = {key: k, prevented: false, preventDefault() { this.prevented = true; }}; (docListeners.keydown || []).forEach(fn => fn(e)); return e; }
function menu() { return {open: group.getAttribute('data-open'), closed: group.getAttribute('data-closed'), expanded: trigger.getAttribute('aria-expanded'), focusCalls: focusLog.length}; }
"""

# The accounting and tax tools menu, next to the tools menu of MENU_SETUP. Kept apart from it: FIT_SETUP expects the one-menu page.
SECOND_MENU = r"""
const group2 = el('group2'), trigger2 = el('trigger2'), link2 = el('link2');
group2.hovered = false; group2.matches = sel => sel === ':hover' ? group2.hovered : false;
group2.contains = node => node === group2 || node === trigger2 || node === link2;
trigger2.closest = sel => sel === '.nav-group' ? group2 : null; trigger2.attrs['aria-expanded'] = 'false';
trigger2.focus = () => { focusLog.push('trigger2'); if (active !== trigger2) { active = trigger2; trigger2.fire('focus'); } };
els['accounting-trigger'] = trigger2;
function docClick(target) { (docListeners.click || []).forEach(fn => fn({target})); }
function menu2() { return {open: group2.getAttribute('data-open'), closed: group2.getAttribute('data-closed'), expanded: trigger2.getAttribute('aria-expanded')}; }
"""


def nav_run(body):
    return node(NAV_SETUP + MENU_SETUP + module('statso-nav.js') + '\nwindow.Statso.nav.init();\n' + body)


def two_menu_run(body):
    return node(NAV_SETUP + MENU_SETUP + SECOND_MENU + module('statso-nav.js') + '\nwindow.Statso.nav.init();\n' + body)


class TwoMenuTests(unittest.TestCase):
    def test_a_click_outside_one_menu_closes_only_that_menu(self):
        seen = two_menu_run("""
trigger.fire('click', {button: 0}); docClick(trigger);
trigger2.fire('click', {button: 0}); docClick(trigger2);
process.stdout.write(JSON.stringify({tools: menu(), accounting: menu2()}));
""")
        # opening the accounting menu closes the tools menu it was clicked outside of, and nothing else
        self.assertEqual((seen['tools']['open'], seen['tools']['expanded']), (None, 'false'))
        self.assertEqual((seen['accounting']['open'], seen['accounting']['expanded']), ('true', 'true'))

    def test_escape_closes_the_open_menu_and_leaves_the_other_alone(self):
        seen = two_menu_run("""
trigger2.fire('click', {button: 0});
const before = {tools: menu(), accounting: menu2()};
key('Escape');
process.stdout.write(JSON.stringify({before, after: {tools: menu(), accounting: menu2()}, focus: focusLog.slice()}));
""")
        self.assertEqual((seen['before']['accounting']['open'], seen['before']['accounting']['expanded']), ('true', 'true'))
        self.assertEqual(seen['after']['tools'], dict(open=None, closed=None, expanded='false', focusCalls=1))   # focusCalls counts both triggers
        self.assertEqual(seen['after']['accounting'], dict(open=None, closed='true', expanded='false'))
        self.assertEqual(seen['focus'], ['trigger2'])         # focus goes back to the menu that was closed, not the other one

    def test_a_navigation_still_closes_both_menus(self):
        seen = two_menu_run("""
trigger.fire('click', {button: 0}); trigger2.fire('click', {button: 0});
window.location.hash = '#/about'; window.Statso.nav.route();      // the click that opened a menu may keep it open once
const kept = {tools: menu(), accounting: menu2()};
window.location.hash = '#/guides'; window.Statso.nav.route();
process.stdout.write(JSON.stringify({kept, tools: menu(), accounting: menu2()}));
""")
        self.assertEqual((seen['tools']['open'], seen['tools']['expanded']), (None, 'false'))
        self.assertEqual((seen['accounting']['open'], seen['accounting']['expanded']), (None, 'false'))


class NavEscapeTests(unittest.TestCase):
    def test_hover_escape_closes_without_focus_or_prevent_default_and_fresh_hover_resets(self):
        seen = nav_run("""
group.hovered = true; const prevented = key('Escape').prevented, closed = menu();
group.fire('mouseenter'); process.stdout.write(JSON.stringify({prevented, closed, fresh: menu()}));
""")
        self.assertFalse(seen['prevented'])
        self.assertEqual(seen['closed'], dict(open=None, closed='true', expanded='false', focusCalls=0))
        self.assertEqual(seen['fresh'], dict(open=None, closed=None, expanded='false', focusCalls=0))

    def test_unopened_escape_and_hover_non_escape_do_nothing(self):
        for setup, key in [('', 'Escape'), ('group.hovered = true;', 'Enter')]:
            with self.subTest(setup=setup, key=key):
                seen = nav_run(setup + 'const event = key(' + json.dumps(key) + ');'
                               + 'process.stdout.write(JSON.stringify({state: menu(), prevented: event.prevented}));')
                self.assertEqual(seen['state'], dict(open=None, closed=None, expanded='false', focusCalls=0))
                self.assertFalse(seen['prevented'])

    def test_keyboard_and_hover_plus_keyboard_escape_close(self):
        for hovered in (False, True):
            with self.subTest(hovered=hovered):
                seen = nav_run('group.hovered = ' + json.dumps(hovered) + """;
active = trigger; trigger.fire('focus'); const before = menu(), prevented = key('Escape').prevented;
process.stdout.write(JSON.stringify({before, after: menu(), prevented, onTrigger: active === trigger}));
""")
                self.assertEqual(seen['before'], dict(open='true', closed=None, expanded='true', focusCalls=0))
                self.assertEqual(seen['after'], dict(open=None, closed='true', expanded='false', focusCalls=1))
                self.assertTrue(seen['onTrigger'])
                self.assertFalse(seen['prevented'])

    def test_refocusing_after_submenu_or_safari_click_does_not_reopen(self):
        for setup in ("active = trigger; trigger.fire('focus'); active = link;",
                      "trigger.fire('click', {button: 0});"):
            with self.subTest(setup=setup):
                seen = nav_run(setup + """
const before = menu(), prevented = key('Escape').prevented;
const after = menu(), onTrigger = active === trigger;
active = null; trigger.focus();
process.stdout.write(JSON.stringify({before, after, onTrigger, prevented, freshFocus: menu()}));
""")
                self.assertEqual(seen['before']['open'], 'true')
                self.assertEqual(seen['after'], dict(open=None, closed='true', expanded='false', focusCalls=1))
                self.assertTrue(seen['onTrigger'])
                self.assertFalse(seen['prevented'])
                self.assertEqual(seen['freshFocus'], dict(open='true', closed=None, expanded='true', focusCalls=2))

    def test_refocusing_flag_is_reset_when_focus_throws(self):
        seen = nav_run("""
trigger.fire('focus');
trigger.focus = () => { throw new Error('focus failed'); };
let threw = false;
try { key('Escape'); } catch (e) { threw = true; }
const closed = menu();
trigger.focus = () => { focusLog.push('trigger'); active = trigger; trigger.fire('focus'); };
active = null; trigger.focus();
process.stdout.write(JSON.stringify({threw, closed, reopened: menu()}));
""")
        self.assertTrue(seen['threw'])
        self.assertIsNone(seen['closed']['open'])
        self.assertEqual(seen['reopened']['open'], 'true')



FIT_SETUP = r"""
let natural = {left: 153, right: 363}, pageLeft = 0, clientWidth = 305, applied = 0, observerCallback = null;
const observed = [], resizeListeners = [], languageListeners = [], shifts = [];
const submenu = {nodeType: 1, style: {setProperty(k, v) { if (k === '--submenu-shift') { shifts.push(v); applied = parseFloat(v); } }},
  getBoundingClientRect: () => ({left: natural.left + applied, right: natural.right + applied})};
els['tools-submenu'] = submenu; group.nodeType = 1;
document.documentElement = {get clientWidth() { return clientWidth; }, getBoundingClientRect: () => ({left: pageLeft})};
window.addEventListener = (t, fn) => { if (t === 'resize') { resizeListeners.push(fn); } };
window.Statso.i18n.onChange = fn => languageListeners.push(fn);
window.ResizeObserver = class { constructor(fn) { observerCallback = fn; } observe(node) { observed.push(node === submenu ? 'menu' : node === group ? 'group' : 'other'); } };
const last = () => shifts[shifts.length - 1];
"""


# A menu that, like the real one, is as wide as its text or as the width asked for (--submenu-min) and as tall as its list or as
# the height asked for (--submenu-min-block); an RTL menu hangs from its left edge, an LTR one from its right edge. `natural` is
# the rect it would have with no shift and no extra size, the language button is `button`.
COVER_FAKE = r"""
const props = {}; let button = {left: 116.4, right: 255, top: 112.6, bottom: 148.3}, menuBottom = 305, rtlMenu = false;
els['lang-toggle'] = {getBoundingClientRect: () => button};
submenu.style.setProperty = (k, v) => { props[k] = v; if (k === '--submenu-shift') { shifts.push(v); applied = parseFloat(v); } };
submenu.style.removeProperty = k => { delete props[k]; };
submenu.getBoundingClientRect = () => {
  const width = Math.max(natural.right - natural.left, parseFloat(props['--submenu-min']) || 0);
  const left = (rtlMenu ? natural.left : natural.right - width) + applied;
  return {left, right: left + width, top: 51.5, bottom: Math.max(menuBottom, 51.5 + (parseFloat(props['--submenu-min-block']) || 0))};
};
const seen = () => ({min: props['--submenu-min'] ?? null, block: props['--submenu-min-block'] ?? null, shift: last()});
"""


def cover_run(setup, body):
    return node(NAV_SETUP + MENU_SETUP + FIT_SETUP + COVER_FAKE + setup + module('statso-nav.js') + '\nwindow.Statso.nav.init();\n' + body)


class SubmenuPlacementTests(unittest.TestCase):
    def test_the_shift_keeps_the_menu_inside_the_page_box(self):
        cases = [
            ((153, 363, 0, 305, 8), -66),    # Hebrew at 320 (classic scrollbar): past the right edge
            ((186, 396, 0, 360, 8), -44),    # Hebrew at 375
            ((544, 754, 0, 753, 8), -9),     # Hebrew at 768: one pixel past
            ((-65, 179, 0, 305, 8), 73),     # English at 320: past the left edge
            ((-43, 201, 0, 360, 8), 51),     # English at 375
            ((-23, 221, 0, 753, 8), 31),     # English at 768
            ((1030, 1240, 0, 1265, 8), 0),   # Hebrew at 1280: already inside, placement unchanged
            ((8, 297, 0, 305, 8), 0),        # exactly on both margins
            ((70, 358, 15, 320, 8), -46),    # RTL page with the scrollbar on the left: the page box starts at 15
            ((-1, 290, 0, 305, 8), 9),       # a pixel wider than the room: the left edge wins
            ((153.25, 363.25, 0, 305, 8), -67),  # fractional rect: floored, so the right margin is never below 8px
            ((-64.5, 179.5, 0, 305, 8), 73),     # fractional rect: ceiled, so the left margin is never below 8px
            ((float('nan'), 10, 0, 305, 8), 0), ((0, 10, 0, 0, 8), 0), ((10, 10, 0, 305, 8), 0),
        ]
        seen = node(r"""
global.window = {}; global.document = {addEventListener() {}, title: ''};
""" + module('statso-nav.js') + """
const f = window.Statso.nav.submenuShift;
process.stdout.write(JSON.stringify(%s.map(args => f(...args.map(v => v === null ? NaN : v)))));
""" % json.dumps([list(args) for args, _ in cases]).replace('NaN', 'null'))
        self.assertEqual(seen, [expected for _, expected in cases])

    def test_the_menu_is_placed_on_load_open_hover_resize_and_language_change(self):
        seen = node(NAV_SETUP + MENU_SETUP + FIT_SETUP + module('statso-nav.js') + r"""
window.Statso.nav.init();
const out = {observed: observed.slice().sort(), load: last()};
observerCallback(); out.again = last(); out.writes = shifts.length;
natural = {left: -65, right: 179}; languageListeners.forEach(fn => fn('en')); out.english = last();
clientWidth = 1265; natural = {left: 1030, right: 1240}; resizeListeners.forEach(fn => fn()); out.wide = last();
pageLeft = 15; clientWidth = 305; natural = {left: 70, right: 358}; trigger.fire('focus'); out.leftScrollbar = last();
natural = {left: -43, right: 201}; pageLeft = 0; clientWidth = 360; group.fire('mouseenter'); out.hover = last();
submenu.getBoundingClientRect = undefined; natural = {left: 0, right: 500}; group.fire('mouseenter'); out.noRect = last();
out.state = menu();
process.stdout.write(JSON.stringify(out));
""")
        self.assertEqual(seen['observed'], ['group', 'menu'])
        self.assertEqual(seen['load'], '-66px')
        # the measured rect already carries the applied shift; measuring again must not move it a second time
        self.assertEqual((seen['again'], seen['writes']), ('-66px', 1))
        self.assertEqual(seen['english'], '73px')
        self.assertEqual(seen['wide'], '0px')
        self.assertEqual(seen['leftScrollbar'], '-46px')
        self.assertEqual(seen['hover'], '51px')
        self.assertEqual(seen['noRect'], '51px')
        self.assertEqual(seen['state'], dict(open='true', closed=None, expanded='true', focusCalls=0))

    def test_an_open_menu_spans_the_language_button_it_overlaps_whole_or_not_at_all(self):
        # [left, right, bottom] the menu must span, from rects measured in Chrome (pad 14 = the menu's corner radius, margin 8)
        seen = node("""
global.window = {}; global.document = {addEventListener() {}, title: ''};
""" + module('statso-nav.js') + r"""
const f = window.Statso.nav.coverSpan, r = (left, right, top, bottom) => ({left, right, top, bottom});
const cases = [
  [r(8.9, 253.2, 51.4, 305), r(116.4, 255, 112.6, 148.3), 0, 320],     // English Tools at 320: a 2px sliver of the button showed
  [r(101.5, 311.5, 51.4, 305), r(65, 203.6, 112.6, 148.3), 0, 320],    // Hebrew Tools at 320: most of the button under the menu
  [r(268.5, 478.5, 51.5, 107.1), r(343, 481.5, 55.5, 91.2), 0, 610],   // Hebrew Accounting at 610: a 4px sliver
  [r(64, 472, 100, 213), r(78, 315, 163, 218), 0, 480],                // 200% text: the menu ends inside the button
  [r(50, 300, 51, 107), r(11, 150, 55, 91), 0, 320],                   // button at the page edge: clipped to the margin
  [r(8, 300, 51.4, 108.4), r(100, 250, 112.6, 148.3), 0, 320],         // Accounting at 320: ends above the button
  [r(1030, 1240, 51.4, 305), r(600, 800, 16, 52), 0, 1265],            // desktop: beside it
  [r(NaN, 253, 51, 305), r(116, 255, 112, 148), 0, 320], [undefined, r(1, 2, 3, 4), 0, 320],
  [{left: 8, right: 250}, r(116, 255, 112, 148), 0, 320], [r(8, 250, 51, 305), null, 0, 320],
];
process.stdout.write(JSON.stringify(cases.map(c => f(c[0], c[1], c[2], c[3], 8, 14))));
""")
        self.assertEqual(seen, [[8.9, 269, 305], [51, 311.5, 305], [268.5, 495.5, 107.1], [64, 472, 219], [8, 300, 107],
                                None, None, None, None, None, None])

    def test_the_menu_is_widened_over_the_language_button_when_it_overlaps_it(self):
        seen = cover_run("natural = {left: -65, right: 179}; clientWidth = 320;", r"""
const out = {narrow: seen()};
button = {left: 50, right: 188, top: 16, bottom: 52}; clientWidth = 1265; natural = {left: 1030, right: 1240};
resizeListeners.forEach(fn => fn()); out.wide = seen();
button = {left: 78, right: 315, top: 163, bottom: 218}; clientWidth = 480; natural = {left: 64, right: 472}; menuBottom = 213;
resizeListeners.forEach(fn => fn()); out.tall = seen();
process.stdout.write(JSON.stringify(out));
""")
        # English at 320: the menu (shifted onto [8, 252]) reaches the button's [116.4, 255] edge, so it spans [8, 269]
        self.assertEqual(seen['narrow'], {'min': '261px', 'block': None, 'shift': '90px'})
        # desktop: no overlap, the properties are taken off again and the menu is placed as before
        self.assertEqual(seen['wide'], {'min': None, 'block': None, 'shift': '0px'})
        # the menu ends inside the button: it is made taller, to the pixel below the button
        self.assertEqual((seen['tall']['min'], seen['tall']['block']), ('408px', '167.5px'))

    def test_the_menu_is_spanned_onto_the_button_from_where_the_page_shift_puts_it(self):
        # Page room [0, w], margin 8, pad 14; the menu is 210 wide before it is widened, 51.5 to 305 high.
        cases = {
            # Hebrew at 320, the menu hangs from its left edge. Natural [153.5, 363.5] -> shift floor(312 - 363.5) = -52 -> [101.5, 311.5],
            # over the button [65, 203.6]. Span [max(8, min(101.5, 51)), min(312, max(311.5, 217.6))] = [51, 311.5]: 260.5 wide, so the
            # menu is [153.5, 414]; onto the span, not the page: floor(311.5 - 414) = -103 would leave 50.5, so ceil(51 - 153.5) = -102.
            # (the unshifted [153.5, 363.5] gives the span [51, 312], 261 wide, which is a different width)
            'he 320': ("rtlMenu = true; natural = {left: 153.5, right: 363.5}; clientWidth = 320; button = {left: 65, right: 203.6, top: 112.6, bottom: 148.3};",
                       {'min': '260.5px', 'block': None, 'shift': '-102px'}),
            # English at 320, button [200, 300]: natural [-65, 179] does not touch it, the shift +73 puts the menu on [8, 252], which does.
            # Span [max(8, min(8, 186)), min(312, max(252, 314))] = [8, 312]: 304 wide, [-125, 179] -> ceil(8 + 125) = 133.
            'en 320, the shift makes the overlap': ("natural = {left: -65, right: 179}; clientWidth = 320; button = {left: 200, right: 300, top: 112.6, bottom: 148.3};",
                                                    {'min': '304px', 'block': None, 'shift': '133px'}),
            # Hebrew at 600, button [100, 300] left of the menu [250, 460], nothing to shift. Span [max(8, min(250, 86)), min(592, max(460, 314))]
            # = [86, 460]: 374 wide, [250, 624] -> onto the span floor(460 - 624) = -164 (onto the page it would only be floor(592 - 624) = -32).
            'he 600, the span is narrower than the page': ("rtlMenu = true; natural = {left: 250, right: 460}; clientWidth = 600; button = {left: 100, right: 300, top: 112.6, bottom: 148.3};",
                                                           {'min': '374px', 'block': None, 'shift': '-164px'}),
        }
        for name, (setup, expected) in cases.items():
            with self.subTest(name):
                self.assertEqual(cover_run(setup, "process.stdout.write(JSON.stringify(seen()));"), expected)

    def test_submenu_and_skip_link_css(self):
        from tests.test_design_foundations_source import rule, FORCED, CSS
        from tests.test_design_apple_source import values, rules
        submenu = rule('.nav-submenu')
        for prop, value in (('width', 'max-content'), ('min-width', 'var(--submenu-min, 210px)'), ('min-height', 'var(--submenu-min-block, 0px)'),
                            ('max-width', 'calc(100vw - 40px)'),
                            ('translate', 'var(--submenu-shift, 0px)'), ('inset-inline-end', '0'),
                            ('transition', 'opacity .12s, transform .12s, visibility .12s')):
            self.assertEqual(values(submenu, prop), [value], prop)
        link = rule('.nav-submenu a')
        self.assertNotIn('nowrap', link)
        self.assertEqual(values(link, 'overflow-wrap'), ['anywhere'])
        for state in ('.nav-group[data-open="true"] .nav-submenu', '.nav-group[data-closed="true"] .nav-submenu'):
            self.assertEqual(values(rule(state), 'translate'), [], state)
        skip = rule('.skip-link')
        for prop, value in (('position', 'fixed'), ('inset-inline', '0'), ('margin-inline', 'auto'), ('width', 'fit-content'),
                            ('max-width', 'calc(100% - 24px)'), ('transform', 'translateY(-140%)'), ('transition', 'transform .15s ease')):
            self.assertEqual(values(skip, prop), [value], prop)
        self.assertEqual(values(skip, 'inset-inline-start'), [])
        self.assertNotIn('50%', skip)
        self.assertEqual(values(rule('.skip-link:focus'), 'transform'), ['translateY(0)'])
        self.assertEqual(CSS.count(FORCED[0]), 1)
        self.assertEqual(rules(CSS)[-1][2], FORCED)
        nav = (ROOT / 'assets/statso-nav.js').read_text(encoding='utf-8')
        self.assertIn("setProperty('--submenu-shift'", nav)
        self.assertNotIn('.style.transform', nav)

GUIDE_SETUP = r"""
global.window = {scrollTo() {}}; const els = {}, listeners = []; let site = 'he';
function element() { return {hidden: false, innerHTML: '', setAttribute() {}, addEventListener() {}}; }
const host = element(), stub = element();
global.document = {addEventListener() {}, getElementById: id => els[id] || (els[id] = element()),
  querySelector: s => s === '.guide-steps-host' ? host : stub, querySelectorAll: () => []};
window.Statso = {i18n: {current: () => site, onChange: fn => listeners.push(fn)}};
const translate = text => { const t = text.trim(); const S = window.Statso; if (S.lang.en[t] !== undefined) { return S.lang.en[t]; }
  for (const rule of S.lang.enPatterns) { if (rule[0].test(t)) { return t.replace(rule[0], rule[1]); } } return null; };
"""
SPAN = re.compile(r'<span lang="en" dir="ltr">([^<]*)</span>')
HEBREW = r'[\u0590-\u05ff]'
LATIN = r'[A-Za-z]'


def guide_run(body):
    return node(GUIDE_SETUP + ''.join(module(name) for name in (
        'statso-core.js', 'statso-guide-art.js', 'statso-mcode.js', 'statso-guides.js', 'statso-lang-en.js')) + body)


def paragraphs(markup):
    return re.findall(r'<p>(.*?)</p>', markup, re.S)


def guide_steps(markup):
    return re.findall(r'<li>(.*?)</li>', markup, re.S)


class GuideLanguageTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.seen = guide_run(r"""
const renders = {}, translations = [];
for (site of ['he', 'en']) for (const platform of ['mac', 'win']) for (const method of ['power', 'manual', 'webservice']) {
  Object.assign(window.Statso.guides.state, {platform, method}); window.Statso.guides.renderExcelGuide();
  renders[[site, platform, method].join('/')] = host.innerHTML;
  if (site === 'en') for (const p of host.innerHTML.matchAll(/<p>(.*?)<\/p>/gs)) {
    for (const chunk of p[1].split(/<[^>]+>/)) if (/[\u0590-\u05ff]/.test(chunk)) {
      translations.push({text: chunk, translated: translate(chunk)});
    }
  }
}
process.stdout.write(JSON.stringify({renders, translations}));
""")

    def test_every_hebrew_step_marks_all_latin_preserves_text_and_payloads(self):
        for platform in ('mac', 'win'):
            for method in ('power', 'manual', 'webservice'):
                with self.subTest(platform=platform, method=method):
                    he = self.seen['renders'][f'he/{platform}/{method}']
                    en = self.seen['renders'][f'en/{platform}/{method}']
                    count = {'power': 6 if platform == 'mac' else 7, 'manual': 4,
                             'webservice': 0 if platform == 'mac' else 3}[method]
                    self.assertEqual(len(guide_steps(he)), count)
                    self.assertEqual(len(guide_steps(en)), count)
                    he_paras = [p for step in guide_steps(he) for p in paragraphs(step)]
                    en_paras = [p for step in guide_steps(en) for p in paragraphs(step)]
                    self.assertEqual([SPAN.sub(r'\1', p) for p in he_paras], en_paras)
                    for p in he_paras:
                        for run in SPAN.findall(p):
                            self.assertNotRegex(run, HEBREW)
                        prose = re.sub(r'<code\b[^>]*>.*?</code>', '', p, flags=re.S)
                        prose = re.sub(r'<[^>]+>', '', SPAN.sub('', prose))
                        self.assertNotRegex(unescape(prose), LATIN)
                    for p in paragraphs(en):
                        self.assertNotIn('<span lang="en"', p)
                    self.assertEqual(re.findall(r'data-url="([^"]*)"', he), re.findall(r'data-url="([^"]*)"', en))
                    self.assertEqual(he.count('class="copy-url'), en.count('class="copy-url'))
                    self.assertEqual(re.findall(r'<code lang="en">(.*?)</code>', he, re.S),
                                     re.findall(r'<code lang="en">(.*?)</code>', en, re.S))

    def test_english_paragraph_text_chunks_still_translate_as_whole_nodes(self):
        self.assertGreater(len(self.seen['translations']), 20)
        for item in self.seen['translations']:
            with self.subTest(text=item['text']):
                self.assertIsNotNone(item['translated'])
                self.assertNotRegex(item['translated'], HEBREW)

    def test_worked_table_maximal_runs_in_every_step(self):
        expected = {
            'mac/power': [['Data', '(Power Query)'], ['(Choose data source)', '(Blank Query)'],
                          ['Power Query', '(Advanced Editor)', '(Power Query)', '(Power Query)', 'M'],
                          ['(Configure connection)', '(Anonymous)'], ['(Close & Load)'], ['Data', '(Refresh All)']],
            'win/power': [['(Data)', '(Get Data)', '(Get Data (Preview))'],
                          ['(Power Query)', '(Get Data (Power Query))', '(Blank Query)'], ['(Advanced Editor)'],
                          ['(Power Query)', '(Done)', '(Power Query)', 'M'],
                          ['(Edit Credentials)', '(Anonymous)', '(Connect)'], ['(Close & Load)'], ['(Data)', '(Refresh All)']],
            'mac/manual': [['CSV'], ['.csv', 'Cmd+S'], ['File ← Open'], ['UTF-8', 'BOM']],
            'win/manual': [['CSV'], ['.csv', 'Ctrl+S'], ['File ← Open'], ['UTF-8', 'BOM']],
            'win/webservice': [['WEBSERVICE', 'JSON'], [], ['Power Query']],
            'mac/webservice': [],
        }
        for variant, runs in expected.items():
            with self.subTest(variant=variant):
                steps = guide_steps(self.seen['renders']['he/' + variant])
                self.assertEqual([SPAN.findall(''.join(paragraphs(step))) for step in steps], runs)
        checks = {
            'mac/power': [(0, 'ללשונית <span lang="en" dir="ltr">Data</span> / ״נתונים״'),
                          (1, '״בחר מקור נתונים״ <span lang="en" dir="ltr">(Choose data source)</span> בוחרים ״שאילתה ריקה״ <span lang="en" dir="ltr">(Blank Query)</span>.'),
                          (2, '</a>, ולוחצים אישור/הבא.')],
            'win/power': [(0, '״נתונים״ <span lang="en" dir="ltr">(Data)</span>. לוחצים על ״יבא נתונים״ <span lang="en" dir="ltr">(Get Data)</span>, ואז על ״יבא נתונים (תצוגה מקדימה)״ <span lang="en" dir="ltr">(Get Data (Preview))</span>.'),
                          (1, '״יבא נתונים <span lang="en" dir="ltr">(Power Query)</span>״ <span lang="en" dir="ltr">(Get Data (Power Query))</span>'),
                          (3, '<a class="guide-pill" href="#/mcode">קודים לייצוא <span lang="en" dir="ltr">(Power Query)</span></a>. לאחר ההדבקה לוחצים על ״סיום״ <span lang="en" dir="ltr">(Done)</span>.'),
                          (4, '(״ציין כיצד להתחבר.״)')],
        }
        for platform, key, ending in [('mac', 'Cmd+S', 'במק.'), ('win', 'Ctrl+S', 'בווינדוס.')]:
            checks[platform + '/manual'] = [
                (1, 'כקובץ \u200e<span lang="en" dir="ltr">.csv</span> באמצעות <span lang="en" dir="ltr">' + key + '</span> ' + ending),
                (2, '<span lang="en" dir="ltr">File ← Open</span> / ״קובץ ← פתיחה״')]
        for variant, phrases in checks.items():
            steps = guide_steps(self.seen['renders']['he/' + variant])
            for index, phrase in phrases:
                with self.subTest(variant=variant, step=index + 1):
                    self.assertIn(phrase, steps[index])

    def test_language_round_trip_preserves_method_and_exact_render(self):
        seen = guide_run(r"""
const results = [];
for (const platform of ['mac', 'win']) for (const method of ['power', 'manual', 'webservice']) {
  site = 'he'; Object.assign(window.Statso.guides.state, {platform, method});
  window.Statso.guides.showGuide('excel', true); const first = host.innerHTML;
  site = 'en'; listeners.forEach(fn => fn()); const english = host.innerHTML, enMethod = window.Statso.guides.state.method;
  window.Statso.guides.renderExcelGuide(); const direct = host.innerHTML;
  site = 'he'; listeners.forEach(fn => fn());
  results.push({method, enMethod, heMethod: window.Statso.guides.state.method,
    sameHebrew: first === host.innerHTML, sameEnglish: english === direct});
}
process.stdout.write(JSON.stringify(results));
""")
        for result in seen:
            self.assertTrue(result['sameHebrew'])
            self.assertTrue(result['sameEnglish'])
            self.assertEqual(result['enMethod'], result['method'])
            self.assertEqual(result['heMethod'], result['method'])


class LanguageParser(HTMLParser):
    """Track nearest data-lang ancestors and retain ancestry for text checks."""
    VOID = set('area base br col embed hr img input link meta param source track wbr'.split())

    def __init__(self):
        super().__init__()
        self.stack, self.nodes, self.chunks, self.blocks = [], [], [], []

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        region = attrs.get('data-lang', self.stack[-1]['region'] if self.stack else None)
        item = dict(tag=tag, attrs=attrs, region=region, text='', ancestors=self.stack[:])
        self.nodes.append(item)
        if 'data-lang' in attrs:
            self.blocks.append(item)
        if tag not in self.VOID:
            self.stack.append(item)

    def handle_endtag(self, tag):
        for i in range(len(self.stack) - 1, -1, -1):
            if self.stack[i]['tag'] == tag:
                del self.stack[i:]
                break

    def handle_data(self, data):
        self.chunks.append((data, self.stack[:]))
        for item in self.stack:
            item['text'] += data


class MarkupLanguageTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.parser = LanguageParser()
        cls.parser.feed((ROOT / 'index.html').read_text(encoding='utf-8'))

    def test_ltr_spans_follow_their_nearest_language_block(self):
        for language in ('he', 'en'):
            self.assertEqual(sum(b['region'] == language for b in self.parser.blocks), 5)
        marked = 0
        for item in self.parser.nodes:
            if item['tag'] != 'span' or item['attrs'].get('dir') != 'ltr':
                continue
            with self.subTest(region=item['region'], text=item['text']):
                if item['region'] == 'he':
                    if re.search(LATIN, item['text']) and not re.search(HEBREW, item['text']):
                        self.assertEqual(item['attrs'].get('lang'), 'en')
                        marked += 1
                    else:
                        self.assertNotIn('lang', item['attrs'])
                elif item['region'] == 'en':
                    self.assertNotIn('lang', item['attrs'])
        self.assertGreaterEqual(marked, 70)

    def test_hebrew_blocks_have_no_unmarked_latin_except_documented_exclusions(self):
        for text, ancestors in self.parser.chunks:
            if not ancestors or ancestors[-1]['region'] != 'he':
                continue
            if any(n['attrs'].get('lang') == 'en' or n['tag'] in ('a', 'code', 'time')
                   or (n['tag'] == 'span' and n['attrs'].get('dir') == 'ltr' and re.search(HEBREW, n['text']))
                   for n in ancestors):
                continue
            self.assertNotRegex(re.sub(r'\bstatso\b', '', text), LATIN, text)

    def test_statement_has_three_matching_new_bullets(self):
        phrases = {
            'he': ['כשהוא פתוח רק מפני שהעכבר נח עליו',
                   'מונחים וביטויים באנגלית בתוך הטקסט העברי',
                   'בתיאורי צילומי המסך במדריכים ובשמות הנגישים של רכיבים'],
            'en': ['when it is open only because the mouse rests on it',
                   'English terms and phrases inside the Hebrew text',
                   'The descriptions of the screenshots in the guides and the accessible names of components'],
        }
        bullets = {}
        for lang, texts in phrases.items():
            bullets[lang] = [n for n in self.parser.nodes if n['tag'] == 'li' and n['region'] == lang
                             and any(a['attrs'].get('id') == 'accessibility-page' for a in n['ancestors'])]
            for text in texts:
                self.assertEqual(sum(text in n['text'] for n in bullets[lang]), 1)
        self.assertEqual(len(bullets['he']), len(bullets['en']))
