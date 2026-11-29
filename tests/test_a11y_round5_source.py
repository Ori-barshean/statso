"""Class-level accessibility checks.

The earlier rounds fixed the instances that an audit happened to find. These tests describe the *kind* of mistake
instead, and scan the whole stylesheet, the markup and the script templates for it, so that a new instance of the
same mistake fails here rather than waiting for the next audit.
"""
import json
import re
import subprocess
import unittest
from html.parser import HTMLParser
from pathlib import Path

from tests.test_i18n import dictionary_keys

ROOT = Path(__file__).resolve().parent.parent
HTML = (ROOT / "index.html").read_text(encoding="utf-8")
CSS = (ROOT / "assets/statso.css").read_text(encoding="utf-8")
ASSETS = sorted((ROOT / "assets").glob("statso-*.js"))

# arrows, geometric shapes, dingbats (check marks, crosses), misc symbols, bullets
SYMBOLS = "←-⇿⌀-⏿■-➿⬀-⯿•\u00d7"
SYMBOL = re.compile("[" + SYMBOLS + "]")


def node(script):
    result = subprocess.run(["node", "-e", script], cwd=ROOT, capture_output=True, text=True)
    if result.returncode:
        raise AssertionError(result.stderr)
    return json.loads(result.stdout)


def module(name):
    return "require(" + json.dumps(str(ROOT / "assets" / name)) + ");"


def css_rules(css=CSS):
    text = re.sub(r"/\*.*?\*/", "", css, flags=re.S)
    return [(m.group(1).strip(), m.group(2)) for m in re.finditer(r"([^{}]+)\{([^{}]*)\}", text)]


def selector_parts(selector):
    return [part.strip() for part in selector.split(",") if part.strip()]


def media_block(css, header):
    start = css.index(header)
    depth, i = 0, css.index("{", start)
    begin = i
    while True:
        if css[i] == "{":
            depth += 1
        elif css[i] == "}":
            depth -= 1
            if not depth:
                return css[begin + 1:i]
        i += 1


class NameParser(HTMLParser):
    """Text of every link and button as a screen reader would build the name: aria-hidden subtrees left out."""

    VOID = {"area", "base", "br", "col", "embed", "hr", "img", "input", "link", "meta", "source", "track", "wbr"}

    def __init__(self):
        super().__init__()
        self.stack, self.active, self.done = [], [], []

    def handle_starttag(self, tag, attrs):
        if tag in self.VOID:
            return
        attrs = dict(attrs)
        hidden = attrs.get("aria-hidden") == "true" or bool(self.stack and self.stack[-1][1])
        self.stack.append((tag, hidden))
        if tag in ("a", "button") and not hidden:
            self.active.append([tag, attrs, ""])

    def handle_endtag(self, tag):
        for i in range(len(self.stack) - 1, -1, -1):
            if self.stack[i][0] == tag:
                del self.stack[i:]
                break
        if tag in ("a", "button") and self.active:
            self.done.append(self.active.pop())

    def handle_data(self, data):
        if self.active and self.stack and not self.stack[-1][1]:
            self.active[-1][2] += data


class DecorativeSymbolTests(unittest.TestCase):
    def test_no_link_or_button_in_the_markup_has_a_symbol_in_its_name(self):
        parser = NameParser()
        parser.feed(HTML)
        self.assertGreater(len(parser.done), 40)
        offenders = [(tag, " ".join(text.split())) for tag, attrs, text in parser.done
                     if SYMBOL.search(text) or re.match(r"[^\w\"'(\[]", " ".join(text.split()), re.U)]
        self.assertEqual(offenders, [])

    def test_tool_card_marks_are_hidden_from_screen_readers(self):
        marks = re.findall(r'<span class="tool-card-mark"([^>]*)>', HTML)
        self.assertEqual(len(marks), 7)   # six history and rent tools + the accounting and tax tools card
        for attrs in marks:
            self.assertIn('aria-hidden="true"', attrs)

    def test_symbols_written_into_script_templates_are_hidden_too(self):
        # the name of a link or button is its text with the aria-hidden parts left out, nested tags included
        hidden = re.compile(r"<(\w+)\b[^>]*aria-hidden=\"true\"[^>]*>.*?</\1>", re.S)
        offenders = []
        for path in ASSETS:
            if path.name in ("statso-lang-en.js", "statso-guide-art.js"):
                continue
            source = path.read_text(encoding="utf-8")
            for match in re.finditer(r"<(a|button)\b([^>]*)>(.*?)</\1>", source, re.S):
                inner = re.sub(r"<[^>]+>", "", hidden.sub("", match.group(3)))
                if SYMBOL.search(inner):
                    offenders.append(path.name + ": " + match.group(0)[:90])
            # a symbol, multiplier or arrow in any other small element must be hidden or be real content
            for match in re.finditer(r"<(span|b|i|strong|em|label|li|h[1-6]|th|td|summary)\b([^>]*)>([^<]*["
                                     + SYMBOLS + r"][^<]*)</\1>", source):
                if 'aria-hidden="true"' not in match.group(2) and "currency-code" not in match.group(2):
                    offenders.append(path.name + ": " + match.group(0)[:90])
        self.assertEqual(offenders, [])

    def test_generated_css_symbols_carry_an_empty_spoken_alternative(self):
        checked = 0
        for selector, body in css_rules():
            decls = [(text, alt) for _, text, alt, _ in re.findall(r"""content:\s*(["'])(.*?)\1(\s*/\s*(["'])\4)?""", body)]
            spoken_empty = {text for text, alt in decls if alt}
            for text, _ in decls:
                if text.strip() and not re.fullmatch(r"[\w\s]+", text, re.U):
                    checked += 1
                    self.assertIn(text, spoken_empty, selector + " writes a symbol that a screen reader would speak")
        self.assertGreaterEqual(checked, 1)   # the collapse caret

    def test_the_language_menu_tick_is_a_hidden_element_shown_only_for_the_current_language(self):
        choices = re.findall(r'<button type="button" class="lang-choice"[^>]*>(.*?)</button>', HTML)
        self.assertEqual(len(choices), 2)
        for inner in choices:
            self.assertIn('<span class="lang-tick" aria-hidden="true"> \u2713</span>', inner)
        self.assertIn(".lang-choice:not([aria-current=\"true\"]) .lang-tick { display: none; }", CSS)

    def test_the_copy_confirmation_keeps_its_tick_out_of_the_button_name(self):
        seen = node(r"""
global.window = {setTimeout() { return 1; }, clearTimeout() {}};
const live = {textContent: ''};
function element() {
  return {attrs: {}, kids: [], _text: '', setAttribute(k, v) { this.attrs[k] = v; }, hasAttribute(k) { return k in this.attrs; },
    removeAttribute(k) { delete this.attrs[k]; }, appendChild(c) { this.kids.push(c); },
    get textContent() { return this._text + this.kids.map(k => k.textContent).join(''); },
    set textContent(v) { this._text = v; this.kids = []; }};
}
global.document = {getElementById: () => live, createElement: element};
""" + module("statso-export.js") + r"""
const withTick = element(); withTick._text = 'copy';
window.Statso.exporter.flash(withTick, 'Copied ✓');
const plain = element(); plain._text = 'copy';
window.Statso.exporter.flash(plain, 'Copy failed');
process.stdout.write(JSON.stringify({
  name: withTick._text, kids: withTick.kids.map(k => [k.attrs['aria-hidden'], k.textContent]), live: live.textContent,
  plain: plain._text, plainKids: plain.kids.length}));
""")
        self.assertEqual(seen["name"], "Copied")
        self.assertEqual(seen["kids"], [["true", " ✓"]])
        self.assertEqual(seen["plain"], "Copy failed")
        self.assertEqual(seen["plainKids"], 0)


class ForcedColorsTests(unittest.TestCase):
    def test_buttons_that_are_only_a_fill_get_a_border_when_fills_are_not_drawn(self):
        forced = media_block(CSS, "@media (forced-colors: active)")
        covered = {part for selector, _ in css_rules(forced) for part in selector_parts(selector)
                   if "border" in dict(css_rules(forced)).get(selector, "")}
        fill_only = set()
        for selector, body in css_rules():
            if not re.search(r"(?<![-\w])border:\s*(0|none)\b", body):
                continue
            fill = re.search(r"(?<![-\w])background(?:-color)?:\s*([^;]+)", body)
            if fill and not re.match(r"(none|transparent|inherit)\b", fill.group(1).strip()):
                fill_only.update(selector_parts(selector))
        self.assertGreaterEqual(len(fill_only), 5)
        self.assertEqual(sorted(fill_only - covered), [])

    def test_the_forced_colors_block_is_the_end_of_the_file_so_it_wins(self):
        header = "@media (forced-colors: active)"
        start = CSS.index(header)
        end = CSS.index("{", start) + 1 + len(media_block(CSS, header)) + 1   # opening brace, block, closing brace
        self.assertEqual(CSS[end:].strip(), "", "a rule written after the forced-colors block would beat it")
        self.assertEqual(CSS.count(header), 1)


class ContrastAndScrollTests(unittest.TestCase):
    def test_content_is_never_dimmed_with_opacity(self):
        # opacity lowers the contrast of every word inside; only controls that are really off may use it
        for selector, body in css_rules():
            for value in re.findall(r"(?<![-\w])opacity:\s*([\d.]+)", body):
                if 0 < float(value) < 1:
                    self.assertRegex(selector, r":disabled|\[aria-disabled", selector + " dims content with opacity")

    def test_the_coming_soon_card_is_plain_content_with_a_visible_difference(self):
        rule = dict(css_rules())[".guide-card-soon"]
        self.assertNotIn("opacity", rule)
        self.assertIn("dashed", rule)
        source = (ROOT / "assets/statso-guides.js").read_text(encoding="utf-8")
        card = re.search(r"guide\.soon\) \{ return '(<div[^']*)'", source).group(1)
        self.assertNotIn("aria-disabled", card)

    def test_every_scroll_box_leaves_room_for_the_focus_ring(self):
        # a focused control that the browser scrolls into a box lands flush with its edge, where the ring is cut off
        padded, scrollers = set(), set()
        for selector, body in css_rules():
            for part in selector_parts(selector):
                key = re.sub(r"\[[^\]]*\]", "", part)
                if "scroll-padding" in body:
                    padded.add(key)
                if re.search(r"overflow(-x|-y)?:\s*(auto|scroll)", body):
                    scrollers.add(key)
        self.assertGreaterEqual(len(scrollers), 4)
        self.assertEqual(sorted(scrollers - padded), [])


class DataProblemNoticeTests(unittest.TestCase):
    def test_the_notice_sits_above_every_page_and_starts_empty_and_hidden(self):
        wrap = re.search(r'<section class="shell data-problem-wrap" id="data-problem-wrap"([^>]*)>\s*'
                         r'<div class="data-problem" id="data-problem" role="alert"></div>\s*</section>', HTML)
        self.assertIsNotNone(wrap)
        self.assertIn("hidden", wrap.group(1))
        self.assertIn('aria-label="תקלה בטעינת נתונים"', wrap.group(1))
        self.assertLess(wrap.start(), HTML.index("<main"))
        self.assertGreater(wrap.start(), HTML.index("</header>"))

    def test_strings_have_english_versions(self):
        keys = dictionary_keys()
        for text in ("חלק מהנתונים לא נטענו, ולכן ייתכן שחלק מהכלים לא יפעלו. אפשר לרענן את הדף ולנסות שוב.",
                     "נתונים שלא נטענו:", "תקלה בטעינת נתונים", "מדד המחירים לצרכן", "ריבית בנק ישראל", "שערי חליפין",
                     "מדד תשומות הבנייה למגורים"):
            self.assertIn(text, keys)

    @staticmethod
    def notice_after(results, deferred=False):
        return node(r"""
const els = {};
function made(id) { return {id, hidden: true, textContent: '', kids: [], dataset: {}, style: {}, appendChild(c) { this.kids.push(c); },
  setAttribute() {}, getBoundingClientRect() { return {height: 0}; }, querySelector() { return null; }}; }
const timers = [];
global.window = {addEventListener() {}, dispatchEvent() {}, setTimeout: fn => { %s; return 1; }};
global.CustomEvent = function () {};
global.document = {addEventListener() {}, querySelectorAll() { return []; }, getElementById(id) { return els[id] || (els[id] = made(id)); },
  createElement(tag) { return made(tag); }};
const no = new Error('x');
const gone = {status: 'rejected', reason: no};
const here = value => ({status: 'fulfilled', value});
const fx = {rates: [{code: 'USD', latest: {rate: 3.3, date: '2026-10-01'}}, {code: 'EUR', latest: {rate: 3.9, date: '2026-10-01'}}]};
const results = %s;
window.Statso = {data: {loadAll: () => Promise.resolve(results), loadVersion: () => Promise.reject(no), setState() {}},
  collapse: {attach() {}}, i18n: {onChange() {}}, chart: {init() {}, showUnavailable() {}, activate() {}},
  calculator: {init() {}, initFx() {}}, fxtable: {init() {}},
  core: {buildIndexMap: () => new Map(), latestObservation: () => ({}), yearOverYear: () => ({ok: true, percent: 1}),
    monthOverMonth: () => ({ok: true, percent: 1}), formatPercent: v => String(v), shiftMonth: m => m, formatMonthHe: m => m,
    formatIsoDateHe: d => d, nextCpiPublicationDate: () => '2026-10-15', primeRate: v => v + 1.5, formatRate: v => String(v)}};
""" % ("fn()" if not deferred else "timers.push(fn)", results) + module("statso-app.js") + r"""
window.Statso.app.init();
setTimeout(() => {
  const wrap = els['data-problem-wrap'], box = els['data-problem'];
  const text = n => n.textContent + n.kids.map(text).join('|');
  const before = {hidden: wrap.hidden, parts: box.kids.length};
  timers.forEach(fn => fn());
  process.stdout.write(JSON.stringify({hidden: wrap.hidden, parts: box.kids.map(text), before}));
}, 30);
""")

    CPI = "here({observations: [], last_month: '2026-09'})"
    BOI = "here({current_rate: 4.5})"

    def test_a_failed_load_names_each_failed_dataset_once_in_the_notice(self):
        seen = self.notice_after("[gone, gone, gone, gone, gone]")
        self.assertFalse(seen["hidden"])
        self.assertEqual(seen["parts"], [
            "חלק מהנתונים לא נטענו, ולכן ייתכן שחלק מהכלים לא יפעלו. אפשר לרענן את הדף ולנסות שוב.",
            "נתונים שלא נטענו:",
            "|".join(["מדד המחירים לצרכן", "ריבית בנק ישראל", "שערי חליפין", "מדד תשומות הבנייה למגורים"])])

    def test_the_alert_is_shown_empty_first_and_filled_afterwards(self):
        seen = self.notice_after("[gone, gone, gone, gone, gone]", deferred=True)
        self.assertEqual(seen["before"], {"hidden": False, "parts": 0})
        self.assertEqual(len(seen["parts"]), 3)

    def test_only_the_dataset_that_failed_is_named(self):
        seen = self.notice_after("[%s, gone, gone, here(fx), here({observations: []})]" % self.CPI)
        self.assertFalse(seen["hidden"])
        self.assertEqual(seen["parts"][2], "ריבית בנק ישראל")

    def test_nothing_is_shown_when_everything_loaded(self):
        seen = self.notice_after("[%s, %s, here({next_decision_date: '2026-11-24'}), here(fx), here({observations: []})]"
                                 % (self.CPI, self.BOI))
        self.assertTrue(seen["hidden"])
        self.assertEqual(seen["parts"], [])

    def test_the_construction_index_missing_is_named_too(self):
        # its series silently vanishes from the chart and its options are disabled, so the notice has to say why
        seen = self.notice_after("[%s, %s, here({next_decision_date: '2026-11-24'}), here(fx), gone]" % (self.CPI, self.BOI))
        self.assertFalse(seen["hidden"])
        self.assertEqual(seen["parts"][2], "מדד תשומות הבנייה למגורים")

    def test_the_next_decision_date_has_its_own_local_message_and_does_not_raise_the_notice(self):
        seen = self.notice_after("[%s, %s, gone, here(fx), here({observations: []})]" % (self.CPI, self.BOI))
        self.assertTrue(seen["hidden"])
        self.assertEqual(seen["parts"], [])


class SilentUpdateTests(unittest.TestCase):
    """A choice that rewrites content somewhere else on the page has to be said, and said about the right tool."""

    NAV = r"""
global.window = {};
const timers = [];
window.setTimeout = (fn, ms) => { timers.push({fn, ms, live: true}); return timers.length; };
window.clearTimeout = id => { if (timers[id - 1]) { timers[id - 1].live = false; } };
window.addEventListener = () => {}; window.scrollTo = () => {}; window.requestAnimationFrame = fn => fn();
window.location = {hash: '#/'};
const listeners = {}; const live = {textContent: ''};
const note = (id, text) => ({id, textContent: text, hidden: false, querySelectorAll: () => []});
const parts = list => ({id: 'tr-summary', hidden: false, textContent: list.join(' '), querySelectorAll: () => list.map(textContent => ({textContent}))});
const els = {'result-live': live, 'th-note': note('th-note', '25 חודשים בטווח שנבחר. מדד המחירים לצרכן: הערה ארוכה.'),
  'trh-note': note('trh-note', '8 שינויים בטווח שנבחר. ריבית הפריים מחושבת בתוספת 1.5 נקודות אחוז.'), 'fxh-note': note('fxh-note', ''),
  'tr-summary': parts(['סה״כ נומינלי', '60,000.00 ₪'])};
global.document = {title: 't', addEventListener(type, fn) { listeners[type] = fn; },
 getElementById(id) { if (id in els) { return els[id]; } if (id === 'tools-trigger') { return null; } return {hidden: false, addEventListener() {}, querySelectorAll() { return []; }}; },
 querySelector() { return null; }, querySelectorAll() { return []; }};
const inside = (page, inForm = true) => ({closest: selector => selector === '.rent-form' ? {} : selector === '#tool-rent-page .rent-form' ? (page === 'tool-rent-page' && inForm ? {id: page} : null)
  : selector.includes('#tool-rent-page') ? (page === 'tool-rent-page' ? {id: page} : null)
  : selector.includes('#tool-history-page') ? (page && page !== 'tool-rent-page' ? {id: page} : null) : null});
""" 

    def announced(self, page, in_form=True):
        return node(self.NAV + module("statso-nav.js") + r"""
window.Statso.nav.init();
listeners.change({target: inside(%s, %s)});
timers.filter(t => t.live).forEach(t => { t.live = false; t.fn(); });
process.stdout.write(JSON.stringify(live.textContent));
""" % (json.dumps(page), json.dumps(in_form)))

    def test_a_change_in_the_rent_tool_says_the_rent_totals(self):
        self.assertEqual(self.announced("tool-rent-page"), "סה״כ נומינלי 60,000.00 ₪")

    def test_a_hidden_rent_output_says_nothing(self):
        # an invalid or half-filled period hides the output; its totals are stale and must not be read out after the pause
        seen = node(self.NAV + module("statso-nav.js") + r"""
const output = {hidden: true}; els['tr-output'] = output;
window.Statso.nav.init();
const run = () => timers.filter(t => t.live).forEach(t => { t.live = false; t.fn(); });
const seen = {};
listeners.input({target: inside('tool-rent-page')}); listeners.change({target: inside('tool-rent-page')});
seen.queued = timers.filter(t => t.live).length; run(); seen.hidden = live.textContent;
output.hidden = false; listeners.change({target: inside('tool-rent-page')}); run(); seen.shown = live.textContent;
live.textContent = ''; listeners.change({target: inside('tool-rent-page')}); output.hidden = true; run(); seen.hiddenDuringPause = live.textContent;
process.stdout.write(JSON.stringify(seen));
""")
        self.assertEqual(seen, {"queued": 0, "hidden": "", "shown": "סה״כ נומינלי 60,000.00 ₪", "hiddenDuringPause": ""})

    def test_the_rent_vat_rate_leaves_the_region_to_the_rent_tool(self):
        seen = node(self.NAV + module("statso-nav.js") + r"""
const vat = {closest: s => s === '#tool-rent-page .rent-form' ? {id: 'tool-rent-page'} : s === '#tr-vat' ? {id: 'tr-vat'} : null};
window.Statso.nav.init();
listeners.input({target: vat}); listeners.change({target: vat});
process.stdout.write(JSON.stringify({queued: timers.filter(t => t.live).length, text: live.textContent}));
""")
        self.assertEqual(seen['queued'], 0)
        self.assertEqual(seen['text'], '')

    def test_the_rent_tools_period_tables_and_export_controls_stay_silent_as_before(self):
        # they sit inside the rent page but outside its form; the summary there would be unrelated noise or stale
        self.assertEqual(self.announced("tool-rent-page", in_form=False), "")

    def test_a_change_in_a_historical_tool_says_its_own_row_count_never_the_rent_totals(self):
        self.assertEqual(self.announced("tool-history-page"), "הטבלה עודכנה: 25 חודשים בטווח שנבחר.")
        self.assertEqual(self.announced("tool-rate-history-page"), "הטבלה עודכנה: 8 שינויים בטווח שנבחר.")

    def test_a_table_rewritten_with_the_same_row_count_still_says_so(self):
        seen = node(self.NAV + module("statso-nav.js") + r"""
window.Statso.nav.init();
const run = () => timers.filter(t => t.live && t.ms < 1000).forEach(t => { t.live = false; t.fn(); });   // the pause, not the 5 s clearing timer
const log = [];
Object.defineProperty(live, 'textContent', {get() { return this._t || ''; }, set(v) { this._t = v; log.push(v); }});
listeners.change({target: inside('tool-fx-history-page')}); run();
els['fxh-note'].textContent = '25 שורות בטווח שנבחר. הערה.'; listeners.change({target: inside('tool-fx-history-page')}); run();
listeners.change({target: inside('tool-fx-history-page')}); run();
process.stdout.write(JSON.stringify(log));
""")
        # the first change with a note says it; the next one, with identical text, empties the region and says it afresh so a
        # screen reader notices; without the forced branch the region would be left untouched
        text = "הטבלה עודכנה: 25 שורות בטווח שנבחר."
        self.assertEqual(seen, [text, "", text])   # first change: said; the identical second: emptied, then said again

    def test_the_code_tool_announcement_really_runs(self):
        # the listener once referred to a helper that only existed inside another function, and failed silently in a browser
        seen = node(r"""
global.window = {};
const made = {};
const element = id => made[id] || (made[id] = {id, value: '', textContent: '', innerHTML: '', checked: false, hidden: false, disabled: false,
  listeners: {}, setAttribute() {}, getAttribute() { return null; }, removeAttribute() {},
  addEventListener(type, fn) { (this.listeners[type] = this.listeners[type] || []).push(fn); }});
const radio = element('series'); radio.value = 'cpi'; radio.checked = true;
const inputs = [radio];
global.document = {addEventListener(type, fn) { if (type === 'DOMContentLoaded') { global.boot = fn; } }, getElementById: element,
  querySelector() { return radio; }, querySelectorAll(selector) { return selector === '#mcode-view input' ? inputs :
    selector === 'input[name="mc-series"]:checked' ? [radio] : []; },
  createElement: () => element('x'), querySelectorAllFlag: null};
""" + module("statso-core.js") + module("statso-guide-art.js") + module("statso-guides.js") + module("statso-mcode.js") + r"""
const spoken = [];
window.Statso.exporter = {announce: text => spoken.push(text)};
window.Statso.i18n = {t: text => 'EN:' + text};
element('mc-from').value = '2024-01-01'; element('mc-to').value = '2025-01-01';
boot();
radio.listeners.change.forEach(fn => fn());
element('mc-from').value = '';   // now the choice is an error, which speaks through its own alert
radio.listeners.change.forEach(fn => fn());
process.stdout.write(JSON.stringify(spoken));
""")
        self.assertEqual(seen, ["EN:הקוד עודכן"])   # said once for the good choice, not again while an error shows

    def test_an_empty_note_says_nothing(self):
        self.assertEqual(self.announced("tool-fx-history-page"), "")

    def test_the_historical_tools_are_still_forms_the_announcer_can_tell_apart_by_page(self):
        for page, note in (("tool-history-page", "th-note"), ("tool-rate-history-page", "trh-note"),
                           ("tool-fx-history-page", "fxh-note")):
            section = re.search(r'<section[^>]*id="%s".*?</section>' % page, HTML, re.S).group(0)
            self.assertIn('id="%s"' % note, section)
            self.assertNotIn("tr-summary", section)
        self.assertEqual(len(re.findall(r'<form class="rent-form"', HTML)), 5)   # why the class cannot identify the rent tool

    def test_the_scripts_use_no_regex_lookbehind(self):
        # a lookbehind in a regex literal is a parse error on Safari before 16.4, which would take the whole script down
        offenders = [path.name for path in ASSETS if re.search(r"\(\?<[=!]", path.read_text(encoding="utf-8"))]
        self.assertEqual(offenders, [])

    def test_the_other_silent_choices_now_announce_themselves(self):
        chart = (ROOT / "assets/statso-chart.js").read_text(encoding="utf-8")
        self.assertIn("addEventListener('change', onRangePicked)", chart)
        self.assertRegex(chart, r"function onRangePicked\(\) \{\s*onRangeChange\(\);")
        self.assertIn("Statso.i18n.t('טווח התרשים עודכן')", chart)
        mcode = (ROOT / "assets/statso-mcode.js").read_text(encoding="utf-8")
        self.assertRegex(mcode, r"addEventListener\('change', function \(\) \{\s*if \(!el\('mc-error'\)\.textContent[^\n]*announce\(say\('הקוד עודכן'\)\)")
        guides = (ROOT / "assets/statso-guides.js").read_text(encoding="utf-8")
        self.assertIn("renderSteps(); announceSteps(); }", guides)
        keys = dictionary_keys()
        for text in ("טווח התרשים עודכן", "הקוד עודכן", "הטבלה עודכנה", "השלבים עודכנו לפי הבחירה"):
            self.assertIn(text, keys)

    def test_the_whole_period_box_shows_a_mixed_state_when_only_some_months_are_settled(self):
        rent = (ROOT / "assets/statso-rent.js").read_text(encoding="utf-8")
        self.assertIn("box.indeterminate = !box.checked && somePaid(period);", rent)
        # both ways the tables get written (first build and in-place patch) set it
        self.assertEqual(rent.count("syncMarkAll("), 3)   # the definition and its two uses

    def test_the_logo_card_is_decoration_not_an_unnamed_article(self):
        self.assertRegex(HTML, r'<div class="kpi-card accent-orange" id="brand-kpi" aria-hidden="true">')


class StatusAndTooltipTests(unittest.TestCase):
    def test_escape_dismisses_a_hover_tooltip_unless_the_canvas_already_used_it_for_a_selection(self):
        seen = node(r"""
global.window = {Statso: {i18n: {onChange() {}, t: text => text}}}; global.document = {addEventListener() {}};
""" + module("statso-core.js") + module("statso-chart.js") + r"""
const calls = [];
const chart = (active) => ({tooltip: {getActiveElements: () => active, setActiveElements: (a) => calls.push(['tooltip', a.length])},
  setActiveElements: (a) => calls.push(['chart', a.length]), update: mode => calls.push(['update', mode])});
const dismiss = window.Statso.chart.dismissHoverTooltip;
const out = {};
out.hovered = dismiss(chart([{}]), {key: 'Escape', defaultPrevented: false}); out.hoveredCalls = calls.splice(0);
out.noTooltip = dismiss(chart([]), {key: 'Escape', defaultPrevented: false}); out.noTooltipCalls = calls.splice(0);
out.otherKey = dismiss(chart([{}]), {key: 'ArrowRight', defaultPrevented: false});
out.handledByTheCanvas = dismiss(chart([{}]), {key: 'Escape', defaultPrevented: true});   // Escape that cleared a keyboard selection
out.noChart = dismiss(null, {key: 'Escape', defaultPrevented: false});
process.stdout.write(JSON.stringify(out));
""")
        self.assertTrue(seen["hovered"])
        self.assertEqual(seen["hoveredCalls"], [["chart", 0], ["tooltip", 0], ["update", "none"]])
        self.assertFalse(seen["noTooltip"])
        self.assertEqual(seen["noTooltipCalls"], [])
        self.assertFalse(seen["otherKey"])
        self.assertFalse(seen["handledByTheCanvas"])
        self.assertFalse(seen["noChart"])

    def test_the_escape_listener_is_registered_when_the_chart_starts(self):
        chart = (ROOT / "assets/statso-chart.js").read_text(encoding="utf-8")
        start = chart[chart.index("function start() {"):]
        self.assertIn("document.addEventListener('keydown', onEscapeDismissesTooltip)", start[:400])

    def test_choosing_a_language_says_so_in_that_language_and_picking_the_same_one_does_not(self):
        seen = node(r"""
global.window = {setTimeout: fn => 1, clearTimeout() {}, location: {search: '', href: 'http://x/'}, history: {replaceState() {}}};
const live = {textContent: ''}; const handlers = {};
const choices = ['he', 'en'].map(code => ({getAttribute: n => n === 'data-lang-choice' ? code : null, setAttribute() {}, removeAttribute() {},
  addEventListener(type, fn) { handlers[code] = fn; }}));
const menu = {hidden: true, querySelectorAll: () => choices};
const button = {addEventListener() {}, setAttribute() {}, focus() {}};
const html = {setAttribute() {}};
const body = {nodeType: 1, tagName: 'BODY', hasAttribute: () => false, firstChild: null, querySelectorAll: () => []};
global.document = {documentElement: html, body, addEventListener() {}, createTextNode: () => ({}),
  getElementById: id => id === 'result-live' ? live : id === 'lang-toggle' ? button : id === 'lang-menu' ? menu : id === 'lang-picker' ? {contains: () => false} : null,
  querySelector: () => null, querySelectorAll: selector => selector === '.lang-choice' ? choices : []};
""" + module("statso-i18n.js") + r"""
window.Statso.i18n.init();
const log = [];
log.push(live.textContent);   // loading the page announces nothing
handlers.en(); log.push(live.textContent); live.textContent = '';
handlers.en(); log.push(live.textContent);   // already English: nothing to say
handlers.he(); log.push(live.textContent);
process.stdout.write(JSON.stringify(log));
""")
        self.assertEqual(seen, ["", "Language changed to English", "", "השפה שונתה לעברית"])


class PrintSheetTests(unittest.TestCase):
    def test_a_plain_print_after_an_export_drops_the_stale_sheet(self):
        seen = node(r"""
const handlers = {beforeprint: [], afterprint: []}, seen = {}, classes = new Set();
const container = {innerHTML: '', setAttribute() {}};
global.window = {
 addEventListener(type, fn) { (handlers[type] = handlers[type] || []).push(fn); },
 removeEventListener(type, fn) { handlers[type] = handlers[type].filter(handler => handler !== fn); },
 print() {
  handlers.beforeprint.forEach(fn => fn());
  seen.during = container.innerHTML;
  handlers.afterprint.forEach(fn => fn());
 }};
global.document = {title: 'page', getElementById: id => id === 'print-root' ? container : null,
 body: {classList: {add: name => classes.add(name), remove: name => classes.delete(name),
                   contains: name => classes.has(name)}}};
""" + module("statso-export.js") + r"""
window.Statso.i18n = {current: () => 'he', t: text => text, apply() {}};
const listeners = handlers.beforeprint.length;
window.Statso.exporter.printDocument('Doc', '<p>export</p>');
const after = container.innerHTML;
handlers.beforeprint.forEach(fn => fn());
process.stdout.write(JSON.stringify({listeners, during: seen.during, after, plain: container.innerHTML,
                                    listenersAfter: handlers.beforeprint.length}));
""")
        self.assertEqual(seen, {'listeners': 1, 'during': '<p>export</p>', 'after': '<p>export</p>',
                                'plain': '', 'listenersAfter': 1})
        exporter = (ROOT / "assets/statso-export.js").read_text(encoding="utf-8")
        self.assertEqual(exporter.count("addEventListener('beforeprint'"), 1)
        self.assertIn("classList.contains('is-printing')", exporter)

    def test_the_saved_pdf_gets_the_title_in_the_page_language(self):
        seen = node(r"""
global.window = {print() { seen.title = document.title; }, addEventListener() {}, removeEventListener() {}};
const seen = {};
const container = {innerHTML: '', setAttribute() {}};
global.document = {title: 'page', getElementById: () => container, body: {classList: {add() {}, remove() {}}}};
""" + module("statso-export.js") + r"""
window.Statso.i18n = {current: () => 'en', t: text => text === 'הפרשי הצמדה — הסכם שכירות' ? 'Linkage differences — rental agreement' : text, apply() {}};
window.Statso.exporter.printDocument('הפרשי הצמדה — הסכם שכירות', '<p>x</p>');
const english = seen.title; const restored = document.title;
window.Statso.i18n = {current: () => 'he', t: text => text, apply() {}};
window.Statso.exporter.printDocument('הפרשי הצמדה — הסכם שכירות', '<p>x</p>');
process.stdout.write(JSON.stringify({english, restored, hebrew: seen.title}));
""")
        self.assertEqual(seen, {"english": "Linkage differences — rental agreement", "restored": "page",
                                "hebrew": "הפרשי הצמדה — הסכם שכירות"})

    def test_the_exported_pdf_replaces_the_browser_margins_with_its_own_page_numbers(self):
        plain = re.sub(r"/\*.*?\*/", "", CSS, flags=re.S)
        named = {}
        for name, number, language_direction in (("he", '"עמוד " counter(page) " מתוך " counter(pages)', "rtl"),
                                                 ("en", '"Page " counter(page) " of " counter(pages)', "ltr")):
            match = re.search(r"@page statso-export-" + name + r"\s*\{(.*?)\}\s*\}", plain, re.S)
            self.assertIsNotNone(match, "no named page for the " + name + " export")
            named[name] = match.group(0)
            body = match.group(0)
            self.assertRegex(body, r"@top-center\s*\{\s*content:\s*\"\";?\s*\}")
            bottom = re.search(r"@bottom-center\s*\{([^{}]*)\}", body)
            self.assertIsNotNone(bottom)
            self.assertIn("content: " + number + ";", bottom.group(1))
            self.assertIn("direction: " + language_direction + ";", bottom.group(1))
            self.assertNotIn(" / ", bottom.group(1))
        self.assertIn("body.is-printing #print-root { page: statso-export-he; }", plain)
        self.assertIn('body.is-printing #print-root[lang="en"] { page: statso-export-en; }', plain)
        self.assertIn("@page { margin: 14mm; }", plain)
        outside = plain
        for block in named.values():
            outside = outside.replace(block, "")
        self.assertNotRegex(outside, r"@(top|bottom)-")
        exporter = (ROOT / "assets/statso-export.js").read_text(encoding="utf-8")
        self.assertIn("container.setAttribute('lang', lang)", exporter)

    def test_the_rent_print_sheet_translates_its_period_headings_and_note(self):
        rent = (ROOT / "assets/statso-rent.js").read_text(encoding="utf-8")
        self.assertIn("Statso.xlsx.escapeXml(say(period.label))", rent)
        note = rent[rent.index("print-note"):rent.index("print-note") + 400]
        self.assertEqual(note.count("say('"), 2)

    def test_every_title_passed_to_the_print_sheet_has_an_english_entry(self):
        keys = dictionary_keys()
        for path in ASSETS:
            source = path.read_text(encoding="utf-8")
            for match in re.finditer(r"printDocument\('([^']+)'", source):
                self.assertIn(match.group(1), keys, path.name + " prints a Hebrew title with no English entry")


class RuntimeSentenceTranslationTests(unittest.TestCase):
    """Sentences that scripts build at run time reach the English page only if a dictionary entry or a pattern matches the
    whole built sentence; a fragment that exists in the dictionary is not enough."""

    SETUP = r"""
global.window = {}; global.document = {addEventListener() {}};
const translate = text => { const t = text.trim(); const S = window.Statso; if (S.lang.en[t] !== undefined) { return S.lang.en[t]; }
  for (const rule of S.lang.enPatterns) { if (rule[0].test(t)) { return t.replace(rule[0], rule[1]); } } return null; };
"""

    def test_every_step_of_the_excel_guide_translates_in_every_platform_and_method(self):
        missing = node(self.SETUP + module("statso-core.js") + module("statso-guide-art.js") + module("statso-guides.js")
                       + module("statso-lang-en.js") + r"""
const missing = []; let checked = 0;
for (const platform of ['win', 'mac']) for (const method of ['power', 'manual', 'webservice']) {
  for (const step of window.Statso.guides.getSteps(platform, method)) {
    for (const key of ['text', 'textAfterLink']) {
      if (!step[key]) { continue; }
      checked += 1;
      const english = translate(step[key]);
      if (english === null || /[\u0590-\u05ff]/.test(english)) { missing.push(platform + '/' + method + ': ' + step[key]); }
    }
  }
}
process.stdout.write(JSON.stringify({missing, checked}));
""")
        self.assertEqual(missing["missing"], [])
        self.assertGreaterEqual(missing["checked"], 20)

    def test_every_hebrew_literal_handed_to_a_translate_helper_has_an_english_entry(self):
        literals = []
        for path in ASSETS:
            if path.name == "statso-lang-en.js":
                continue
            source = path.read_text(encoding="utf-8")
            for match in re.finditer(r"(?<![\w.])(?:say|t|Statso\.i18n\.t|root\.Statso\.i18n\.t)\(\s*'((?:[^'\\]|\\.)*)'\s*\)", source):
                text = match.group(1).replace("\\'", "'")
                if re.search("[\u0590-\u05ff]", text):
                    literals.append(text)
        self.assertGreater(len(literals), 30)
        missing = node(self.SETUP + module("statso-lang-en.js") + "const literals = " + json.dumps(literals) + r""";
process.stdout.write(JSON.stringify(literals.filter(text => translate(text) === null)));""")
        self.assertEqual(missing, [])

    def test_the_conversion_detail_translates_with_and_without_a_publication_date(self):
        seen = node(self.SETUP + module("statso-lang-en.js") + r"""
process.stdout.write(JSON.stringify(['שער 1.00', 'שער 3.2750 · לפי השער שפורסם ל־09/10/2026'].map(translate)));
""")
        self.assertEqual(seen, ["Rate 1.00", "Rate 3.2750 \u00b7 using the rate published for 09/10/2026"])


if __name__ == "__main__":
    unittest.main()
