import json
import re
import subprocess
import unittest
from pathlib import Path

ROOT = Path(__file__).parent.parent


class A11ySourceTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.html = (ROOT / "index.html").read_text(encoding="utf-8")
        cls.css = (ROOT / "assets/statso.css").read_text(encoding="utf-8")
        cls.nav = (ROOT / "assets/statso-nav.js").read_text(encoding="utf-8")
        cls.guides = (ROOT / "assets/statso-guides.js").read_text(encoding="utf-8")

    # ---------- skip link ---------------------------------------------------

    def test_skip_link_is_a_button_before_the_header(self):
        body_start = self.html.index("<body>")
        header_start = self.html.index('<header class="site-header">')
        skip_pos = self.html.index('id="skip-link"')
        self.assertLess(body_start, skip_pos)
        self.assertLess(skip_pos, header_start)
        self.assertRegex(self.html, r'<button[^>]*id="skip-link"[^>]*>')
        self.assertNotIn('<a href="#main"', self.html)
        self.assertNotIn('<a href="#skip-link"', self.html)

    def test_skip_link_is_wired_to_focus_the_view(self):
        self.assertIn("initSkipLink", self.nav)
        self.assertIn("getElementById('skip-link')", self.nav)

    # ---------- route focus management --------------------------------------

    def test_route_focus_and_announcement(self):
        self.assertIn("function focusView", self.nav)
        self.assertIn("function currentHeading", self.nav)
        self.assertIn("tabindex", self.nav)
        self.assertIn(".focus(", self.nav)
        self.assertEqual(self.nav.count("root.scrollTo(0, 0)"), 1)
        self.assertEqual(self.guides.count("root.scrollTo(0, 0)"), 2)
        self.assertIn("Statso.nav = {route: route, init: init, toolRoutes: toolRoutes, focusView: focusView}", self.nav)

    def test_guides_call_into_nav_focus(self):
        self.assertEqual(self.guides.count("Statso.nav.focusView"), 4)  # guard + call, in both showGuide and showIndex
        self.assertIn("function showGuide(guideId, fromRoute)", self.guides)
        self.assertIn("function showIndex(fromRoute)", self.guides)
        self.assertNotIn("addEventListener('click', showIndex)", self.guides)
        self.assertNotIn("addEventListener('click', showGuide)", self.guides)
        self.assertIn(r"/^#\/guides\/([a-z0-9-]+)$/", self.nav)
        self.assertIn('<a class="guide-back" id="guide-back" href="#/guides">', self.html)

    # ---------- page titles --------------------------------------------------
    # A hash route never reloads the page, so without this every view of the
    # site kept the same tab title (WCAG 2.4.2, page titled).

    def test_document_title_follows_the_view_and_the_language(self):
        script = """
global.window = {};
let languageListener = null;
const els = {};
const heading = {textContent: '  about  ', hasAttribute() { return false; }, setAttribute() {}, focus() {}};
global.document = {title: 'site-title-he', addEventListener() {},
 getElementById(id) { if (id === 'tools-trigger') { return null; }
  return els[id] || (els[id] = {hidden: false, addEventListener() {}, querySelectorAll() { return []; }}); },
 querySelector() { return {querySelector() { return heading; }}; }, querySelectorAll() { return []; }};
window.location = {hash: '#/'};
window.addEventListener = () => {};
window.scrollTo = () => {};
window.requestAnimationFrame = fn => fn();
window.setTimeout = fn => fn();
window.Statso = {i18n: {t: text => 'shown:' + text, onChange(fn) { languageListener = fn; }}};
require(%s);
const S = window.Statso, seen = {};
S.nav.init();
seen.home = document.title;
window.location.hash = '#/about'; S.nav.route();
seen.about = document.title;
heading.textContent = 'renamed'; languageListener();
seen.afterLanguageChange = document.title;
window.location.hash = '#/'; S.nav.route();
seen.homeAgain = document.title;
process.stdout.write(JSON.stringify(seen));
""" % json.dumps(str(ROOT / "assets/statso-nav.js"))
        seen = json.loads(subprocess.run(
            ["node", "-e", script], check=True, capture_output=True, text=True, encoding="utf-8"
        ).stdout)
        self.assertEqual(seen["home"], "shown:site-title-he")
        self.assertEqual(seen["about"], "about \u2014 statso")
        self.assertEqual(seen["afterLanguageChange"], "renamed \u2014 statso")
        self.assertEqual(seen["homeAgain"], "shown:site-title-he")

    def test_exchange_rate_table_cells_carry_no_title_attribute(self):
        # the cells once carried a native title (dates, rate counts) that no browser showed; it must not come back as
        # information that only a hover could reveal
        script = """
global.window = {};
require(%s); require(%s);
const S = window.Statso;
const doc = {years: [2025, 2024], rates: [
  {code: 'USD', unit: 1, latest: {rate: 3.078, date: '2026-10-12'}, years: [
    {year_end: {rate: 3.19, date: '2025-12-31'}, average: 3.4529, count: 246},
    {year_end: {rate: 3.647, date: '2024-12-31'}, average: 3.699, count: 244}]},
  {code: 'JPY', unit: 100, latest: null, years: [null, {year_end: null, average: 2.1, count: 5}]}]};
const rows = doc.rates.map(row => S.fxtable.buildRow(row, doc.years.length));
process.stdout.write(JSON.stringify({rows}));
""" % (json.dumps(str(ROOT / "assets/statso-core.js")), json.dumps(str(ROOT / "assets/statso-fxtable.js")))
        rows = json.loads(subprocess.run(
            ["node", "-e", script], check=True, capture_output=True, text=True, encoding="utf-8"
        ).stdout)["rows"]
        for html in rows:
            self.assertNotIn("title=", html)
            self.assertNotIn("שערים שפורסמו", html)
        # the values themselves are still there, and a missing value is a dash
        self.assertEqual(rows[0].count("<td"), 5)
        self.assertIn("3.078", rows[0])
        self.assertIn("3.4529", rows[0])
        self.assertEqual(rows[1].count("<td"), 5)
        self.assertIn("\u2014", rows[1])
        self.assertIn("2.1", rows[1])

    # ---------- spoken results and counters ------------------------------------
    # The calculators recompute silently as the visitor types, and the contact
    # form's character counter used to be a live region, which a screen reader
    # reads out on every single keystroke.

    def test_results_are_spoken_once_after_a_pause_and_never_with_the_disclaimer(self):
        script = """
global.window = {};
const timers = []; let listeners = {};
window.setTimeout = (fn, ms) => { timers.push({fn, ms, live: true}); return timers.length; };
window.clearTimeout = id => { if (timers[id - 1]) { timers[id - 1].live = false; } };
window.addEventListener = () => {};
window.scrollTo = () => {};
window.requestAnimationFrame = fn => fn();
window.location = {hash: '#/'};
const live = {textContent: ''};
const block = (hidden, parts) => ({hidden, querySelectorAll: () => parts.map(text => ({textContent: ' ' + text + ' '}))});
const blocks = [block(false, ['indexed', '1,234', 'NIS', 'difference', '234', 'NIS']), block(true, ['hidden', '9'])];
const scope = {querySelectorAll: () => blocks};
const field = {closest: selector => selector.includes('.calc-layout') ? scope : null};
const elsewhere = {closest: () => null};
global.document = {title: 't', addEventListener(type, fn) { listeners[type] = fn; },
 getElementById(id) { if (id === 'result-live') { return live; } if (id === 'tools-trigger') { return null; }
  return {hidden: false, addEventListener() {}, querySelectorAll() { return []; }}; },
 querySelector() { return null; }, querySelectorAll() { return []; }};
require(%s);
window.Statso.nav.init();
const seen = {};
const runLive = () => timers.filter(t => t.live).forEach(t => { t.live = false; t.fn(); });
listeners.input({target: elsewhere}); runLive(); seen.unrelated = live.textContent;
listeners.input({target: field}); listeners.input({target: field}); listeners.change({target: field});
seen.beforePause = live.textContent;
seen.scheduled = timers.filter(t => t.live).length;
runLive(); seen.afterPause = live.textContent;
timers.length = 0;
listeners.change({target: field}); runLive(); seen.repeatedChangeKeepsSameText = live.textContent;
process.stdout.write(JSON.stringify(seen));
""" % json.dumps(str(ROOT / "assets/statso-nav.js"))
        seen = json.loads(subprocess.run(
            ["node", "-e", script], check=True, capture_output=True, text=True, encoding="utf-8"
        ).stdout)
        self.assertEqual(seen["unrelated"], "")
        self.assertEqual(seen["beforePause"], "")
        self.assertEqual(seen["scheduled"], 1)  # three rapid events collapse into one announcement
        self.assertEqual(seen["afterPause"], "indexed 1,234 NIS difference 234 NIS")
        self.assertEqual(seen["repeatedChangeKeepsSameText"], "indexed 1,234 NIS difference 234 NIS")

    def test_copy_feedback_keeps_keyboard_focus_and_is_spoken(self):
        # flash() used to disable the button it was called from; disabling the
        # element that holds keyboard focus drops focus to <body>.
        script = """
global.window = {};
const timers = [];
window.setTimeout = fn => { timers.push(fn); return timers.length; };
window.clearTimeout = () => {};
const live = {textContent: ''};
global.document = {getElementById: id => id === 'result-live' ? live : null,
 createElement: () => { const attrs = {}; return {attrs, textContent: '', setAttribute: (name, value) => { attrs[name] = value; }}; }};
require(%s);
const attributes = {};
const kids = [];
const button = {textContent: 'copy to excel', disabled: false, appendChild: kid => { kids.push(kid); },
 hasAttribute: name => name in attributes, setAttribute: (name, value) => { attributes[name] = value; },
 removeAttribute: name => { delete attributes[name]; }};
const shown = () => button.textContent + kids.map(kid => kid.textContent).join('');
const seen = {};
const flash = window.Statso.exporter.flash;
flash(button, 'copied \u2713');
seen.label = shown(); seen.name = button.textContent; seen.tickHidden = kids.length === 1 && kids[0].attrs['aria-hidden'] === 'true'; seen.disabled = button.disabled; seen.spoken = live.textContent;
flash(button, 'again');                      // ignored while the first is showing
seen.secondPressIgnored = shown() === 'copied \u2713' && timers.length === 2;
timers.forEach(fn => fn());
seen.restored = button.textContent; seen.flashingCleared = !('data-flashing' in attributes); seen.cleared = live.textContent;
process.stdout.write(JSON.stringify(seen));
""" % json.dumps(str(ROOT / "assets/statso-export.js"))
        seen = json.loads(subprocess.run(
            ["node", "-e", script], check=True, capture_output=True, text=True, encoding="utf-8"
        ).stdout)
        self.assertEqual(seen["label"], "copied \u2713")
        self.assertEqual(seen["name"], "copied")      # the tick is decoration, kept out of the button's name
        self.assertTrue(seen["tickHidden"])
        self.assertFalse(seen["disabled"])
        self.assertEqual(seen["spoken"], "copied")
        self.assertTrue(seen["secondPressIgnored"])
        self.assertEqual(seen["restored"], "copy to excel")
        self.assertTrue(seen["flashingCleared"])
        self.assertEqual(seen["cleared"], "")

    def test_rent_periods_name_themselves_and_keep_keyboard_focus(self):
        rent = (ROOT / "assets/statso-rent.js").read_text(encoding="utf-8")
        language = (ROOT / "assets/statso-lang-en.js").read_text(encoding="utf-8")
        # each period is a named group, and its remove button is named from its
        # own visible text plus the period title (WCAG 2.5.3 label in name)
        self.assertIn('role="group" aria-labelledby="', rent)
        self.assertIn('class="rent-option-title sr-only"', rent)  # hidden: a visible title broke the row's grid
        self.assertIn("aria-labelledby=\"' + removeId + ' ' + titleId", rent)
        self.assertNotIn('aria-label="הסרת תקופה"', rent)
        self.assertIn("'תקופה':", language)
        # focus is never left on a node that no longer exists
        self.assertIn("el('tr-add-option').focus()", rent)
        self.assertIn("addOptionRow({}).querySelector('input').focus()", rent)
        self.assertIn("renumberOptionRows();", rent)

    def test_rent_edits_patch_the_tables_in_place_so_focus_and_clicks_survive(self):
        rent = (ROOT / "assets/statso-rent.js").read_text(encoding="utf-8")
        render = rent[rent.index("  function render() {"):rent.index("  // One listener on the container")]
        # the tables are rebuilt only when their shape changed, never on an edit that only changes numbers
        self.assertEqual(render.count("host.innerHTML = periods.map(periodHtml).join('')"), 1)
        self.assertIn("if (renderedShape === shape && host.firstElementChild) {", render)
        self.assertIn("patchPeriods(host);", render)
        self.assertNotIn("el('tr-periods').innerHTML", rent)
        patch = rent[rent.index("  function patchPeriods(host) {"):rent.index("  function render() {")]
        self.assertNotIn("innerHTML", patch)
        self.assertIn("'<div class=\"table-wrap rent-scroll\" tabindex=\"0\" role=\"region\" aria-labelledby=\"tr-p' + period.index + '-title\">'", rent)
        self.assertNotIn('rent-scroll', patch)
        self.assertNotIn('table-wrap', patch)
        for cell in ("cells[1]", "cells[4]", "cells[6]", "cells[7]", "foot[7]"):
            self.assertIn(cell, patch)
        self.assertIn("input.value = String(row.actual)", patch)
        self.assertIn("cells[8].firstElementChild.checked = row.paid", patch)
        self.assertIn("syncMarkAll(section.querySelector('.tr-period-paid'), period)", patch)
        # the listeners live on the container that is never replaced, so nothing is re-bound per render
        self.assertIn("on('tr-periods', 'change', onPeriodsChange);", rent)
        self.assertNotIn("bindRows", rent)
        # a freshly built period box mirrors its rows instead of always starting unticked
        self.assertIn("(allPaid(period) ? ' checked' : '')", rent)
        self.assertIn('<caption class="sr-only">\' + period.label', rent)

    def test_chart_events_are_named_in_text_for_the_current_range(self):
        # The five event markers are drawn on the canvas only; a screen reader
        # needs them in the chart's description, limited to what is on screen.
        script = """
global.window = {};
const holder = {children: [{text: 'old'}], hidden: true, appendChild(node) { this.children.push(node); }, setAttribute() {},
 set textContent(value) { this.children = []; }};
global.document = {getElementById: id => id === 'chart-alt-events' ? holder : null,
 createTextNode: text => ({text}), createElement: () => ({attrs: {}, setAttribute(k, v) { this.attrs[k] = v; }, textContent: ''})};
window.Statso = {i18n: {onChange() {}, t: text => text}};
require(%s);
require(%s);
const S = window.Statso, seen = {};
const flat = () => holder.children.map(node => node.text !== undefined ? node.text : node.textContent).join('');
S.chart.describeEvents([{month: '2008-09'}, {month: '2010-01'}, {month: '2020-03'}]);
seen.some = flat(); seen.someHidden = holder.hidden;
S.chart.describeEvents([{month: '2012-01'}]);
seen.none = flat(); seen.noneHidden = holder.hidden;
S.chart.describeEvents(S.chart.EVENTS.map(event => ({month: event.month})));
seen.all = flat();
process.stdout.write(JSON.stringify(seen));
""" % (json.dumps(str(ROOT / "assets/statso-core.js")), json.dumps(str(ROOT / "assets/statso-chart.js")))
        seen = json.loads(subprocess.run(
            ["node", "-e", script], check=True, capture_output=True, text=True, encoding="utf-8"
        ).stdout)
        self.assertEqual(seen["some"], "אירועים המסומנים בתרשים: 09/2008 \u2014 משבר הסאב־פריים; 03/2020 \u2014 קורונה.")
        self.assertFalse(seen["someHidden"])
        self.assertEqual(seen["none"], "")
        self.assertTrue(seen["noneHidden"])
        self.assertEqual(seen["all"].count("\u2014"), 5)
        self.assertRegex(self.html, r'role="img" aria-describedby="chart-alt-text chart-alt-summary chart-alt-events chart-keys-help"')
        canvas = re.search(r'<canvas id="cpi-chart"[^>]*>', self.html).group(0)
        self.assertIn('tabindex="0"', canvas)
        self.assertRegex(self.html, r'<p class="sr-only" id="chart-alt-events" hidden></p>')
        language = (ROOT / "assets/statso-lang-en.js").read_text(encoding="utf-8")
        self.assertIn("'אירועים המסומנים בתרשים:':", language)

    def test_guide_copy_buttons_cannot_get_stuck_on_their_confirmation(self):
        copy = self.guides[self.guides.index("function copy(button)"):]
        copy = copy[:copy.index("\n  }\n")]
        self.assertIn("button.hasAttribute('data-flashing')", copy)
        self.assertIn("button.removeAttribute('data-flashing')", copy)

    def test_result_live_region_sits_outside_every_main_view(self):
        match = re.search(r'<div class="sr-only" id="result-live" role="status" aria-live="polite" aria-atomic="true"></div>', self.html)
        self.assertIsNotNone(match)
        self.assertGreater(match.start(), self.html.rindex("</main>"))
        self.assertIn("initResultAnnouncements();", self.nav)

    def test_message_counter_is_not_a_live_region_but_the_limit_is_spoken(self):
        counter = re.search(r'<span id="contact-message-count"[^>]*>', self.html).group(0)
        self.assertNotIn("aria-live", counter)
        self.assertNotIn("role=", counter)
        self.assertRegex(self.html, r'id="contact-message-limit" role="status" aria-live="polite"')
        contact = (ROOT / "assets/statso-contact.js").read_text(encoding="utf-8")
        language = (ROOT / "assets/statso-lang-en.js").read_text(encoding="utf-8")
        for message in re.findall(r"const LIMIT_(?:NEAR|REACHED) = '([^']+)'", contact):
            self.assertIn("'" + message + "':", language)
        self.assertEqual(len(re.findall(r"const LIMIT_(?:NEAR|REACHED) =", contact)), 2)

    # ---------- accessible tools disclosure ----------------------------------

    def test_tools_trigger_starts_collapsed_and_wired(self):
        # both navigation menus (tools, accounting and tax tools) are the same disclosure pattern
        for trigger, submenu in [('tools-trigger', 'tools-submenu'), ('accounting-trigger', 'accounting-submenu')]:
            tag = re.search(r'<a [^>]*id="' + trigger + r'"[^>]*>', self.html).group(0)
            self.assertIn('aria-expanded="false"', tag)
            self.assertIn('aria-controls="' + submenu + '"', tag)
            submenu_tag = re.search(r'<ul class="nav-submenu"[^>]*id="' + submenu + r'"[^>]*>', self.html).group(0)
            self.assertLess(submenu_tag.index('class="nav-submenu"'), submenu_tag.index('id="' + submenu + '"'))
        self.assertEqual(len(re.findall(r'<ul class="nav-submenu"', self.html)), 2)
        self.assertIn("aria-expanded", self.nav)
        self.assertIn("Escape", self.nav)
        # mouse-hover convenience must survive the accessibility layer
        self.assertIn(".nav-group:hover .nav-submenu", self.css)
        # focus-within was deliberately dropped in favor of a JS-tracked
        # data-open state, so aria-expanded can never lie about it (see
        # test_tab_focus_alone_opens_the_menu_and_keeps_it_escapable)
        self.assertNotIn(":focus-within", self.css)

    def test_tab_focus_alone_opens_the_menu_and_keeps_it_escapable(self):
        # Tabbing onto the trigger (no click) must itself set data-open, or a
        # keyboard user who never clicks can open the menu (via the old
        # :focus-within convenience) into a state Escape doesn't recognize.
        self.assertIn("trigger.addEventListener('focus', open)", self.nav)
        # Escape must be document-level: a click-opened menu doesn't
        # necessarily leave focus inside .nav-group (Safari doesn't focus
        # links on click), so a group-scoped listener could miss it there.
        escape_block = re.search(r"document\.addEventListener\('keydown'.*?\}\);", self.nav, re.DOTALL)
        self.assertIsNotNone(escape_block)
        self.assertIn("Escape", escape_block.group(0))
        self.assertIn("data-open", escape_block.group(0))

    def test_forced_closed_state_cannot_get_stuck(self):
        # data-closed overrides :hover too (same !important rule) — it must
        # be clearable by something other than focus leaving the group, or a
        # mouse-hover attempt right after an Escape would find the menu
        # permanently unresponsive.
        self.assertIn('.nav-group[data-closed="true"] .nav-submenu', self.css)
        self.assertIn("!important", self.css.split('[data-closed="true"] .nav-submenu {')[1].split('}')[0])
        self.assertIn("mouseenter", self.nav)
        self.assertIn("focusout", self.nav)

    def test_tools_menu_flag_cannot_leak_into_an_unrelated_navigation(self):
        # The flag must only be armed when the hash is actually about to
        # change (a same-hash click fires no hashchange, so nothing would
        # ever consume the flag, and a later, unrelated navigation could
        # wrongly find it still set and skip closing the menu).
        click_handler = re.search(r"trigger\.addEventListener\('click'.*?\n    \}\);", self.nav, re.DOTALL)
        self.assertIsNotNone(click_handler)
        # the landing hash is the menu's own (#/tools or #/accounting), not a fixed one
        self.assertIn("location.hash !== spec.landing", click_handler.group(0))
        self.assertIn("landing: '#/tools'", self.nav)
        self.assertIn("landing: '#/accounting'", self.nav)
        # a modifier/middle click opens a new tab without changing this
        # page's hash at all — must not arm the flag either
        self.assertIn("metaKey", click_handler.group(0))

    # ---------- table captions ------------------------------------------------

    def test_every_data_table_has_a_caption(self):
        for table_id in ("fx-table", "th-table", "fxh-table", "trh-table"):
            match = re.search(r'<table class="data-table" id="' + table_id + r'">(.*?)<thead', self.html, re.DOTALL)
            self.assertIsNotNone(match, f"{table_id} not found")
            self.assertIn("<caption", match.group(1))

    # ---------- keyboard-scrollable regions -------------------------------------
    # axe-core flagged every horizontally-scrolling container (wide tables, guide
    # screenshots, sample-code blocks) as unreachable by keyboard: a div/pre that
    # scrolls but carries no tabindex is simply skipped by Tab, so a keyboard user
    # can never reach its hidden content at all.

    def test_every_table_wrap_is_a_focusable_labeled_region(self):
        wraps = re.findall(r'<div class="table-wrap"[^>]*>', self.html)
        self.assertEqual(len(wraps), 5)  # dashboard fx-table + 3 tool history tables + the foreign travel report table
        for wrap in wraps:
            self.assertIn('tabindex="0"', wrap)
            self.assertIn('role="region"', wrap)
            self.assertIn('aria-label="', wrap)

    def test_guide_illustrations_and_code_blocks_are_focusable_regions(self):
        for name in ("codeBlock", "oneArtSlot"):
            self.assertIn(f"function {name}", self.guides)
        # A focusable scroll container needs a role that permits a name AND that axe's scrollable-semantics
        # check accepts (a group is flagged by focus-order-semantics, a region is not). Mark only the code as English.
        self.assertEqual(self.guides.count('tabindex="0" aria-label="'), 3)
        self.assertEqual(self.guides.count('role="region" tabindex="0" aria-label="'), 3)
        self.assertNotIn('tabindex="0" role="region"', self.guides)
        # the standalone Power Query export-code tab has its own static <pre>
        static_pre = re.search(r'<div class="code-block mcode-output"><pre dir="ltr"[^>]*>', self.html)
        self.assertIsNotNone(static_pre)
        self.assertIn('role="region" tabindex="0" aria-label="', static_pre.group(0))
        self.assertIn('<code id="mc-code" lang="en">', self.html)
        for source in (self.html, self.guides):
            self.assertNotRegex(source, r'<pre\b[^>]*\blang=')

    # ---------- form fields, focus ring, target size ---------------------------
    # 1.4.11: the border is the only thing that marks a text field out from the
    # page, so it must clear 3:1 (the old #cbd5e1 sat near 1.5:1). 2.4.7 and
    # 2.5.8 are covered by one shared focus ring and a 24px minimum target.

    @staticmethod
    def _contrast(hex1, hex2):
        def luminance(hex_color):
            channels = [int(hex_color[i:i + 2], 16) / 255 for i in (1, 3, 5)]
            linear = [c / 12.92 if c <= 0.03928 else ((c + 0.055) / 1.055) ** 2.4 for c in channels]
            return 0.2126 * linear[0] + 0.7152 * linear[1] + 0.0722 * linear[2]
        l1, l2 = luminance(hex1), luminance(hex2)
        return (max(l1, l2) + 0.05) / (min(l1, l2) + 0.05)

    def test_form_field_border_clears_non_text_contrast(self):
        border = re.search(r'--field-border:\s*(#[0-9a-fA-F]{6});', self.css).group(1)
        wash = re.search(r'--wash:\s*(#[0-9a-fA-F]{6});', self.css).group(1)
        for background in ('#ffffff', wash):
            self.assertGreaterEqual(self._contrast(border, background), 3.0, f"{border} on {background}")
        rule = re.search(r'\ninput, select, textarea \{([^}]*)\}', self.css).group(1)
        self.assertIn('var(--field-border)', rule)
        self.assertNotIn('outline', rule)

    def test_one_focus_visible_ring_covers_every_operable_control(self):
        match = re.search(r':is\(([^)]*\)?[^)]*)\):focus-visible \{([^}]*)\}', self.css)
        self.assertIsNotNone(match)
        selector, body = match.groups()
        for tag in ("a", "button", "input", "select", "textarea", "summary"):
            self.assertRegex(selector, r'(^|, )' + tag + r'(,|$)')
        self.assertIn('[tabindex]:not([tabindex="-1"])', selector)
        self.assertRegex(body, r'outline:\s*3px solid')
        ring = re.search(r'outline:\s*3px solid\s+([^;]+);', body).group(1).strip()
        variable = re.fullmatch(r'var\((--[\w-]+)\)', ring)
        if variable:
            ring = re.search(re.escape(variable.group(1)) + r':\s*(#[0-9a-fA-F]{6});', self.css).group(1)
        self.assertNotEqual(ring.lower(), '#1d4ed8')
        backgrounds = ['#ffffff'] + [
            re.search(re.escape(token) + r':\s*(#[0-9a-fA-F]{6});', self.css).group(1)
            for token in ('--wash', '--blue-tint')]
        for background in backgrounds:
            self.assertGreaterEqual(self._contrast(ring, background), 3.0, f"{ring} on {background}")

    def test_standalone_links_meet_the_minimum_target_size(self):
        for selector in (r'\.footer-links a', r'\.tool-back'):
            rule = re.search(selector + r' \{([^}]*)\}', self.css).group(1)
            self.assertIn('min-height: 24px', rule)

    def test_language_picker_names_each_language_in_that_language(self):
        self.assertRegex(self.html, r'<button[^>]*id="lang-toggle"[^>]* lang="en"')
        self.assertRegex(self.html, r'data-lang-choice="he" lang="he">עברית<')
        self.assertRegex(self.html, r'data-lang-choice="en" lang="en">English<')

    # ---------- reduced motion -------------------------------------------------

    def test_prefers_reduced_motion_disables_the_existing_transitions(self):
        match = re.search(r'@media \(prefers-reduced-motion: reduce\) \{(.*?)\}\s*\}', self.css, re.DOTALL)
        self.assertIsNotNone(match)
        block = match.group(1)
        self.assertIn(".toggle-caret", block)
        self.assertIn(".nav-submenu", block)

    def test_chart_skips_its_draw_in_animation_under_reduced_motion(self):
        chart = (ROOT / "assets/statso-chart.js").read_text(encoding="utf-8")
        self.assertIn("(prefers-reduced-motion: reduce)", chart)
        self.assertIn("config.options.animation = false", chart)

    def test_chart_draws_in_over_200ms_unless_motion_is_reduced(self):
        script = """
global.window = {};
window.Statso = {i18n: {onChange() {}, t: text => text}};
global.document = {getElementById: () => null};
require(%s); require(%s);
const rows = [{year: 2020, month: '2020-01', chained_1951_09: 100}, {year: 2020, month: '2020-02', chained_1951_09: 101}];
const normal = window.Statso.chart.buildConfig(rows, null).options.animation;
window.matchMedia = q => ({matches: q === '(prefers-reduced-motion: reduce)'});
const reduced = window.Statso.chart.buildConfig(rows, null).options.animation;
process.stdout.write(JSON.stringify([normal, reduced]));
""" % (json.dumps(str(ROOT / "assets/statso-core.js")), json.dumps(str(ROOT / "assets/statso-chart.js")))
        animations = json.loads(subprocess.run(
            ["node", "-e", script], check=True, capture_output=True, text=True, encoding="utf-8"
        ).stdout)
        self.assertEqual(animations, [{"duration": 200}, False])

    def test_focused_controls_clear_the_sticky_header(self):
        rule = re.search(r'\nhtml \{([^}]*)\}', self.css).group(1)
        self.assertIn('scroll-padding-top: calc(var(--header-height, 72px) + 12px)', rule)
        script = """
global.window = {};
let height = 68.4, observerCallback, observed;
const props = {}, listeners = {}, els = {};
const header = {nodeType: 1, getBoundingClientRect: () => ({height})};
const heading = {textContent: 'about', hasAttribute() { return false; }, setAttribute() {}, focus() {}};
const docListeners = {};
global.document = {title: 'site', addEventListener(type, fn, capture) { docListeners[type] = {fn, capture}; },
 documentElement: {style: {setProperty(k, v) { props[k] = v; }}},
 getElementById(id) { if (id === 'tools-trigger') { return null; }
  return els[id] || (els[id] = {hidden: false, addEventListener() {}, querySelectorAll() { return []; }}); },
 querySelector(selector) { return selector === '.site-header' ? header : {querySelector: () => heading}; },
 querySelectorAll() { return []; }};
window.location = {hash: '#/'};
window.addEventListener = (type, fn) => { listeners[type] = fn; };
window.scrollTo = () => {};
window.requestAnimationFrame = fn => fn();
window.setTimeout = fn => fn();
window.Statso = {i18n: {t: s => s, onChange() {}}};
window.ResizeObserver = class { constructor(fn) { observerCallback = fn; } observe(el) { observed = el; } };
require(%s);
window.Statso.nav.init();
const seen = {initial: props['--header-height'], observedHeader: observed === header};
height = 131.2; observerCallback(); seen.resized = props['--header-height'];
height = 90.1; docListeners.keydown.fn({key: 'a'}); seen.otherKeyIgnored = props['--header-height'];
docListeners.keydown.fn({key: 'Tab'}); seen.measuredBeforeTab = props['--header-height'];
seen.tabCapture = docListeners.keydown.capture === true; seen.resizeAlways = typeof listeners.resize === 'function';
delete window.ResizeObserver; height = 68.4;
window.Statso.nav.init(); seen.fallbackInitial = props['--header-height'];
seen.resizeListener = typeof listeners.resize === 'function';
height = 131.2; listeners.resize(); seen.fallbackResized = props['--header-height'];
process.stdout.write(JSON.stringify(seen));
""" % json.dumps(str(ROOT / "assets/statso-nav.js"))
        seen = json.loads(subprocess.run(
            ["node", "-e", script], check=True, capture_output=True, text=True, encoding="utf-8"
        ).stdout)
        self.assertEqual(seen, {"initial": "69px", "observedHeader": True, "resized": "132px",
                                "otherKeyIgnored": "132px", "measuredBeforeTab": "91px", "tabCapture": True,
                                "resizeAlways": True,
                                "fallbackInitial": "69px", "resizeListener": True, "fallbackResized": "132px"})

    def test_a_tall_header_scrolls_away_instead_of_sticking(self):
        script = """
global.window = {};
let height = 109, viewport = 800, observerCallback;
const props = {}, listeners = {}, els = {}, docListeners = {}, classes = new Set();
const header = {nodeType: 1, getBoundingClientRect: () => ({height}),
 classList: {toggle(name, force) { if (force) { classes.add(name); } else { classes.delete(name); } return Boolean(force); }}};
const heading = {textContent: 'about', hasAttribute() { return false; }, setAttribute() {}, focus() {}};
const html = {style: {setProperty(k, v) { props[k] = v; }}};
Object.defineProperty(html, 'clientHeight', {get: () => viewport});
global.document = {title: 'site', addEventListener(type, fn, capture) { docListeners[type] = {fn, capture}; },
 documentElement: html,
 getElementById(id) { if (id === 'tools-trigger') { return null; }
  return els[id] || (els[id] = {hidden: false, addEventListener() {}, querySelectorAll() { return []; }}); },
 querySelector(selector) { return selector === '.site-header' ? header : {querySelector: () => heading}; },
 querySelectorAll() { return []; }};
window.location = {hash: '#/'};
window.addEventListener = (type, fn) => { listeners[type] = fn; };
window.scrollTo = () => {}; window.requestAnimationFrame = fn => fn(); window.setTimeout = fn => fn();
window.Statso = {i18n: {t: s => s, onChange() {}}};
window.ResizeObserver = class { constructor(fn) { observerCallback = fn; } observe() {} };
require(%s);
window.Statso.nav.init();
const state = () => [classes.has('is-tall'), props['--header-height']];
const seen = {normal: state()};
height = 282.8; observerCallback(); seen.tall = state();
observerCallback(); seen.tallAgain = state();
height = 144; observerCallback(); seen.exactlyTheShare = state();
height = 145; observerCallback(); seen.justOverTheShare = state();
height = 120; observerCallback(); seen.fifteenPercent = state();
height = 159.3; viewport = 812; listeners.resize(); seen.portraitPhone = state();
height = 282.8; viewport = 1600; listeners.resize(); seen.windowGrew = state();
viewport = 1000; height = 260; docListeners.keydown.fn({key: 'Tab'}); seen.beforeTab = state();
viewport = 0; window.innerHeight = 1000; listeners.resize(); seen.innerHeightFallback = state();
window.innerHeight = undefined; listeners.resize(); seen.noWindowHeight = state();
viewport = 800; height = 0; listeners.resize(); seen.hiddenHeader = state();
delete header.classList; height = 400; listeners.resize(); seen.noClassList = state();
process.stdout.write(JSON.stringify(seen));
""" % json.dumps(str(ROOT / "assets/statso-nav.js"))
        seen = json.loads(subprocess.run(
            ["node", "-e", script], check=True, capture_output=True, text=True, encoding="utf-8"
        ).stdout)
        self.assertEqual(seen, {"normal": [False, "109px"], "tall": [True, "0px"], "tallAgain": [True, "0px"],
            "exactlyTheShare": [False, "144px"], "justOverTheShare": [True, "0px"], "fifteenPercent": [False, "120px"],
            "portraitPhone": [True, "0px"], "windowGrew": [False, "283px"], "beforeTab": [True, "0px"],
            "innerHeightFallback": [True, "0px"], "noWindowHeight": [False, "260px"], "hiddenHeader": [False, "260px"],
            "noClassList": [False, "400px"]})

    def test_a_tall_header_rule_is_relative_and_precedes_forced_colors(self):
        plain = re.sub(r'/\*.*?\*/', '', self.css, flags=re.S)
        match = re.search(r'^\.site-header\.is-tall \{([^}]*)\}', plain, re.M)
        self.assertIsNotNone(match)
        self.assertEqual(match.group(1).strip(), 'position: relative;')
        self.assertLess(match.start(), plain.index('@media (forced-colors: active)'))
        self.assertIn("header.classList.toggle('is-tall', tall)", self.nav)
        self.assertIn('const TALL_HEADER_SHARE = 0.18;', self.nav)

    def test_large_text_with_wide_spacing_does_not_widen_the_page(self):
        def body(selector):
            m = re.search(r'(?m)^' + re.escape(selector) + r' \{([^}]*)\}', self.css)
            self.assertIsNotNone(m, selector)
            return m.group(1)
        for selector in ('.section-toggle', '.fxh-currency, .tool-checkbox', '.radio-options label'):
            self.assertIn('max-width: 100%', body(selector))
            self.assertIn('overflow-wrap: anywhere', body(selector))
        # wrapping would drop a label's text under its radio/checkbox, in Hebrew too (measured in Chrome)
        self.assertNotIn('flex-wrap', body('.radio-options label'))
        self.assertNotIn('flex-wrap', body('.fxh-currency, .tool-checkbox'))
        self.assertIn('flex-shrink: 0', body('.fxh-currency .currency-code'))
        self.assertIn('grid-template-columns: repeat(auto-fit, minmax(min(100%, 10.5rem), 1fr))', body('.rent-summary-grid'))
        self.assertIn('overflow-wrap: anywhere', body('.rent-summary-grid strong'))

    def test_disclosure_buttons_do_not_claim_a_popup(self):
        self.assertNotIn('aria-haspopup', self.html)
        for id_, controls in [('tools-trigger', 'tools-submenu'), ('accounting-trigger', 'accounting-submenu'),
                              ('lang-toggle', 'lang-menu')]:
            tag = re.search(r'<[^>]+id="' + id_ + r'"[^>]*>', self.html).group(0)
            self.assertIn('aria-expanded="false"', tag)
            self.assertIn('aria-controls="' + controls + '"', tag)

    def test_language_menu_hands_focus_back_to_its_toggle(self):
        script = """
global.window = {location: {search: '', href: 'https://x.test/'},
 history: {replaceState() {}}, localStorage: {getItem() { return null; }, setItem() {}}};
const listeners = {};
function element(attrs = {}) { return {attrs, handlers: {},
 addEventListener(type, fn) { this.handlers[type] = fn; },
 getAttribute(k) { return this.attrs[k]; }, setAttribute(k, v) { this.attrs[k] = v; },
 removeAttribute(k) { delete this.attrs[k]; }, focus() { document.activeElement = this; }}; }
const button = element(), menu = element(), outside = element();
const choices = ['he', 'en'].map(lang => element({'data-lang-choice': lang}));
menu.hidden = true; menu.querySelectorAll = () => choices;
const picker = {contains: el => [button, menu, ...choices].includes(el)};
const els = {'lang-toggle': button, 'lang-menu': menu, 'lang-picker': picker};
global.document = {activeElement: outside, getElementById: id => els[id],
 addEventListener(type, fn) { listeners[type] = fn; },
 querySelectorAll: () => choices, querySelector: () => null,
 documentElement: {setAttribute() {}},
 body: {nodeType: 1, tagName: 'BODY', hasAttribute: () => false, firstChild: null, querySelectorAll: () => []}};
require(%s);
const S = window.Statso; S.i18n.init();
const open = () => button.handlers.click({stopPropagation() {}});
const seen = {};
open(); choices[0].focus(); listeners.keydown({key: 'Escape'});
seen.inside = menu.hidden && document.activeElement === button && button.attrs['aria-expanded'] === 'false';
open(); outside.focus(); listeners.keydown({key: 'Escape'});
seen.outside = menu.hidden && document.activeElement === outside;
open(); choices[1].focus(); choices[1].handlers.click();
seen.choice = menu.hidden && document.activeElement === button;
seen.language = S.i18n.current();
process.stdout.write(JSON.stringify(seen));
""" % json.dumps(str(ROOT / "assets/statso-i18n.js"))
        seen = json.loads(subprocess.run(
            ["node", "-e", script], check=True, capture_output=True, text=True, encoding="utf-8"
        ).stdout)
        self.assertEqual(seen, {"inside": True, "outside": True, "choice": True, "language": "en"})

    def test_contact_validation_focuses_the_first_invalid_field(self):
        script = """
global.window = {location: {protocol: 'https:'}};
let init, fetchCalls = 0;
function element() { return {attrs: {}, handlers: {}, value: '', validity: {typeMismatch: false},
 textContent: '', children: [],
 setAttribute(k, v) { this.attrs[k] = v; }, getAttribute(k) { return this.attrs[k]; },
 removeAttribute(k) { delete this.attrs[k]; }, addEventListener(type, fn) { this.handlers[type] = fn; },
 appendChild(el) { this.children.push(el); }, focus() { document.activeElement = this; }}; }
const els = {};
global.document = {activeElement: null, addEventListener(type, fn) { init = fn; },
 getElementById: id => els[id] || (els[id] = element()), createElement: () => element()};
global.FormData = class { set() {} };
global.fetch = () => { fetchCalls++; return new Promise(() => {}); };
require(%s); init();
const ids = ['contact-name', 'contact-email', 'contact-message'];
const form = els['contact-form'];
function submit() {
 document.activeElement = null;
 form.handlers.submit({preventDefault() {}, currentTarget: form});
 return {focus: ids.find(id => els[id] === document.activeElement), fetchCalls,
  invalid: ids.map(id => els[id].getAttribute('aria-invalid') || null),
  errors: ids.map(id => els[id + '-error'].textContent)};
}
const empty = submit();
els['contact-name'].value = 'שם מלא';
els['contact-name'].handlers.input.call(els['contact-name']);
const corrected = {invalid: els['contact-name'].getAttribute('aria-invalid') || null,
 error: els['contact-name-error'].textContent};
const missingEmail = submit();
els['contact-email'].value = 'invalid';
els['contact-email'].validity.typeMismatch = true;
const malformedEmail = submit();
els['contact-email'].value = 'person@example.test';
els['contact-email'].validity.typeMismatch = false;
const missingMessage = submit();
process.stdout.write(JSON.stringify({empty, corrected, missingEmail, malformedEmail, missingMessage}));
""" % json.dumps(str(ROOT / 'assets/statso-contact.js'))
        seen = json.loads(subprocess.run(
            ['node', '-e', script], check=True, capture_output=True, text=True, encoding='utf-8'
        ).stdout)
        for case, field, invalid in (
            ('empty', 'contact-name', ['true', 'true', 'true']),
            ('missingEmail', 'contact-email', [None, 'true', 'true']),
            ('malformedEmail', 'contact-email', [None, 'true', 'true']),
            ('missingMessage', 'contact-message', [None, None, 'true']),
        ):
            with self.subTest(case=case):
                self.assertEqual(seen[case]['focus'], field)
                self.assertEqual(seen[case]['invalid'], invalid)
                self.assertEqual(seen[case]['fetchCalls'], 0)
        self.assertEqual(seen['missingEmail']['errors'][1], 'יש להזין אימייל לחזרה.')
        self.assertEqual(seen['malformedEmail']['errors'][1], 'יש להזין כתובת אימייל תקינה.')
        self.assertEqual(seen['corrected'], {'invalid': None, 'error': ''})

    def test_contact_submit_keeps_focus_while_sending_and_focuses_the_confirmation(self):
        script = """
(async function () {
const path = %s;
async function run(fail) {
 global.window = {location: {protocol: 'https:'}};
 let init, resolveFetch, rejectFetch, fetchCalls = 0, everDisabled = false;
 function element() { return {attrs: {}, handlers: {}, value: 'valid', validity: {typeMismatch: false},
  textContent: '', children: [],
  set disabled(value) { if (value) { everDisabled = true; } }, get disabled() { return false; },
  setAttribute(k, v) { this.attrs[k] = v; }, getAttribute(k) { return this.attrs[k]; },
  removeAttribute(k) { delete this.attrs[k]; }, addEventListener(type, fn) { this.handlers[type] = fn; },
  appendChild(el) { this.children.push(el); }, focus() { document.activeElement = this; }}; }
 const els = {};
 global.document = {activeElement: null, addEventListener(type, fn) { init = fn; },
  getElementById: id => els[id] || (els[id] = element()), createElement(tag) {
   if (tag !== 'p') { throw new Error('unexpected tag'); } return element(); }};
 global.FormData = class { set() {} };
 global.fetch = () => { fetchCalls++; return new Promise((resolve, reject) => { resolveFetch = resolve; rejectFetch = reject; }); };
 delete require.cache[require.resolve(path)]; require(path); init();
 const form = els['contact-form'], button = document.getElementById('contact-submit');
 button.focus();
 const event = {preventDefault() {}, currentTarget: form};
 form.handlers.submit(event);
 const result = {pending: button.attrs['aria-disabled'], label: button.textContent,
  focusedWhileSending: document.activeElement === button};
 form.handlers.submit(event); result.fetchCalls = fetchCalls;
 if (fail) { rejectFetch(new Error('network')); }
 else { resolveFetch({ok: true, json: () => ({success: true})}); }
 await new Promise(resolve => setImmediate(resolve));
 result.everDisabled = everDisabled;
 if (fail) {
  result.failure = els['contact-status'].textContent;
  result.disabledRemoved = !('aria-disabled' in button.attrs); result.restored = button.textContent;
 } else {
  const success = els['contact-form-area'].children[0];
  result.success = {className: success.className, role: success.attrs.role, tabindex: success.attrs.tabindex,
   focused: document.activeElement === success, text: success.textContent};
 }
 return result;
}
process.stdout.write(JSON.stringify({success: await run(false), failure: await run(true)}));
})().catch(error => { console.error(error); process.exit(1); });
""" % json.dumps(str(ROOT / "assets/statso-contact.js"))
        seen = json.loads(subprocess.run(
            ["node", "-e", script], check=True, capture_output=True, text=True, encoding="utf-8"
        ).stdout)
        for run in seen.values():
            self.assertEqual(run['pending'], 'true')
            self.assertEqual(run['label'], 'שולח…')
            self.assertTrue(run['focusedWhileSending'])
            self.assertFalse(run['everDisabled'])
            self.assertEqual(run['fetchCalls'], 1)
        self.assertEqual(seen['success']['success'], {
            'className': 'contact-success', 'role': 'status', 'tabindex': '-1', 'focused': True,
            'text': 'ההודעה נשלחה ותענה בהקדם האפשרי לתיבת המייל שציינת לחזרה.'})
        self.assertEqual(seen['failure']['failure'], 'לא ניתן היה לשלוח את ההודעה כרגע. התוכן נשמר בטופס ואפשר לנסות שוב.')
        self.assertTrue(seen['failure']['disabledRemoved'])
        self.assertEqual(seen['failure']['restored'], 'שלח')
        self.assertIn('.contact-submit[aria-disabled="true"]', self.css)
        self.assertNotIn('button.disabled', (ROOT / 'assets/statso-contact.js').read_text(encoding='utf-8'))

    def test_current_page_is_marked_without_color_in_forced_colors(self):
        block = re.search(r'@media \(forced-colors: active\) \{(.*?)\}\s*\}', self.css, re.DOTALL).group(1)
        self.assertIn('.nav-item[aria-current="page"]', block)
        self.assertIn('border-block-end: 3px solid CanvasText', block)

    def test_month_inputs_show_their_format(self):
        rent = (ROOT / 'assets/statso-rent.js').read_text(encoding='utf-8')
        for source, count in [(self.html, 4), (rent, 2)]:
            self.assertNotIn('type="month"', source)
            tags = re.findall(r'<input[^>]*(?:id="tr-(?:base-start|base-end|export-from|export-to)"|class="tr-opt-(?:start|end)")[^>]*>', source)
            self.assertEqual(len(tags), count)
            for tag in tags:
                for attribute in ('type="text"', 'inputmode="numeric"', 'dir="ltr"', 'placeholder="M/YYYY"',
                                  'maxlength="7"', 'autocomplete="off"', 'spellcheck="false"'):
                    self.assertIn(attribute, tag)

    def test_chart_slider_and_summary_helpers_are_pure(self):
        script = """
global.document = new Proxy({}, {get() { throw new Error('DOM access'); }});
const translations = {'סיכום הנתונים בטווח שנבחר:': 'Data summary for the selected range:',
 'ציר שמאלי': 'left axis', 'ציר ימני': 'right axis', 'ערך ראשון': 'first value', 'ערך אחרון': 'last value',
 'ערך נמוך ביותר': 'lowest value', 'ערך גבוה ביותר': 'highest value', 'אין נתונים בטווח שנבחר': 'no data in the selected range'};
global.window = {setTimeout() { throw new Error('timer'); },
 Statso: {i18n: {onChange() {}, t: s => translations[s] || s}}};
require(%s); require(%s);
const C = window.Statso.chart;
const rows = ['2019-01','2019-02','2019-03','2019-04','2019-05'].map(month => ({month}));
const series = [{label: 'CPI', data: [40962585.6, 5, 3], axis: 'left', visible: true},
 {label: 'Build', data: [null, 8, 9], axis: 'right', visible: false}];
const cases = [['End',2],['ArrowRight',2],['ArrowUp',2],['PageUp',2],['ArrowLeft',2],['Home',2],
 ['Home',0],['ArrowLeft',0],['ArrowDown',0],['PageDown',0],['a',0],['toString',0],['Escape',0]];
process.stdout.write(JSON.stringify({neutral: C.sliderState(rows.slice(0,3),series,null,'none'),
 selected: C.sliderState(rows.slice(0,3),series,1,'none'), announcement: C.announcementText(rows,series,1),
 empty: C.sliderState([],[],null,'none'), keys: cases.map(([key,value]) => C.sliderKeyIsInert(key,value,2)),
 extremes: C.seriesExtremes(rows,[null,5,3,5,null]), nulls: C.seriesExtremes(rows,[null,null]),
 nonfinite: C.seriesExtremes(rows,[Infinity,NaN]),
 summary: C.summaryText(rows.slice(0,3),series), emptySeries: C.summaryText(rows,[{label:'Empty',data:[],axis:'right'}]),
 noRows: C.summaryText([],series), noSeries: C.summaryText(rows,[])}));
""" % (json.dumps(str(ROOT / 'assets/statso-core.js')), json.dumps(str(ROOT / 'assets/statso-chart.js')))
        seen = json.loads(subprocess.run(['node', '-e', script], check=True, capture_output=True, text=True).stdout)
        self.assertEqual(seen['neutral'], dict(min=0, max=2, value=2, valuetext='none', disabled=False))
        self.assertEqual(seen['selected'], dict(min=0, max=2, value=1, valuetext=seen['announcement'], disabled=False))
        self.assertEqual(seen['empty'], dict(min=0, max=0, value=0, valuetext='none', disabled=True))
        self.assertEqual(seen['keys'], [True]*4 + [False]*2 + [True]*4 + [False]*3)
        self.assertEqual(seen['extremes'], {
            'first': dict(index=1, month='2019-02', value=5), 'last': dict(index=3, month='2019-04', value=5),
            'min': dict(index=2, month='2019-03', value=3), 'max': dict(index=1, month='2019-02', value=5)})
        self.assertIsNone(seen['nulls'])
        self.assertIsNone(seen['nonfinite'])
        self.assertEqual(seen['summary'], 'Data summary for the selected range: left axis — CPI; right axis — Build. '
                         'CPI: first value 40,962,585.6 (01/2019); last value 3.0 (03/2019); lowest value 3.0 (03/2019); '
                         'highest value 40,962,585.6 (01/2019). Build: first value 8.0 (02/2019); last value 9.0 (03/2019); '
                         'lowest value 8.0 (02/2019); highest value 9.0 (03/2019).')
        self.assertEqual(seen['emptySeries'], 'Data summary for the selected range: right axis — Empty. Empty: no data in the selected range.')
        self.assertEqual(seen['noRows'], '')
        self.assertEqual(seen['noSeries'], '')

    def test_chart_month_slider_stays_in_step_with_the_canvas(self):
        script = """
let languageListener, language = 'he';
global.window = {Statso: {i18n: {onChange(fn) { languageListener = fn; },
 t: s => ({'מדד המחירים לצרכן': 'CPI', 'מדד תשומות הבנייה למגורים': 'Build', 'קורונה': 'Covid'})[s] || (language === 'en' ? window.Statso.lang.en[s] : s) || s}}};
const timers = [];
window.setTimeout = (fn, ms) => { timers.push({fn, ms, live: true}); return timers.length; };
window.clearTimeout = id => { if (timers[id - 1]) { timers[id - 1].live = false; } };
const flush = () => timers.filter(t => t.live).forEach(t => { t.live = false; t.fn(); });
function element() { return {textContent: '', value: '', min: '', max: '', disabled: true, attrs: {},
 setAttribute(k,v) { this.attrs[k] = v; }, getAttribute(k) { return this.attrs[k]; }, checked: true, label: {hidden: false}, handlers: {},
 addEventListener(type, fn) { this.handlers[type] = fn; }, closest() { return this.label; }, getContext() { return {}; }}; }
const els = {};
['cpi-chart', 'chart-start-year', 'chart-end-year', 'chart-range-error', 'chart-live',
 'chart-series-cpi', 'chart-series-construction', 'chart-month', 'chart-alt-summary'].forEach(id => { els[id] = element(); });
global.document = {getElementById: id => els[id] || null, querySelectorAll: () => []};
const charts = [];
window.Chart = class {
 constructor(ctx, config) {
  this.data = config.data; this.options = config.options;
  this.meta = this.data.datasets.map(d => ({hidden: null, data: d.data.map((v, i) => ({x: i, y: v}))}));
  this.active = []; this.updates = [];
  this.tooltip = {active: [], setActiveElements(active, position) { this.active = active; this.position = position; }};
  charts.push(this);
 }
 isDatasetVisible(i) { return !(this.meta[i].hidden === null ? this.data.datasets[i].hidden : this.meta[i].hidden); }
 setDatasetVisibility(i, visible) { this.meta[i].hidden = !visible; }
 getDatasetMeta(i) { return this.meta[i]; }
 setActiveElements(active) { this.active = active; }
 update(mode) { this.updates.push(mode); }
 destroy() { this.destroyed = true; }
};
require(%s); require(%s); require(%s);
const S = window.Statso;
const rows = Array.from({length: 24}, (_, i) => ({year: 2019 + Math.floor(i / 12),
 month: String(2019 + Math.floor(i / 12)) + '-' + String(i %% 12 + 1).padStart(2, '0'), chained_1951_09: 100 + i}));
const construction = rows.slice(12).map((row, i) => ({...row, chained_1950_07: 2000 + i}));
S.chart.init(rows, construction); S.chart.activate();
let chart = charts[0];
const slider = els['chart-month'], summary = els['chart-alt-summary'], live = els['chart-live'];
const snapshot = () => ({min:slider.min,max:slider.max,value:slider.value,disabled:slider.disabled,
 text:slider.getAttribute('aria-valuetext'),hidden:slider.label.hidden,summary:summary.textContent,summaryHidden:summary.hidden});
const seen = {initial:snapshot()};
function key(id, name, modifiers = {}) {
 let prevented = false;
 els[id].handlers.keydown({key:name,...modifiers,preventDefault() { prevented = true; }});
 return prevented;
}
const canvasKey = name => key('cpi-chart',name), sliderKey = (name,modifiers) => key('chart-month',name,modifiers);
seen.focusSelects = !!slider.handlers.focus;
canvasKey('End'); seen.end = snapshot(); flush();
seen.liveBeforeInput = live.textContent;
canvasKey('Home');
slider.value = '5'; slider.handlers.input();
seen.input = {state:snapshot(),active:chart.tooltip.active,pending:timers.filter(t => t.live).length,live:live.textContent};
canvasKey('ArrowRight'); seen.canvasAfterInput = snapshot();
canvasKey('End');
const construct = els['chart-series-construction'];
construct.checked = false; construct.handlers.change(); seen.hiddenSeries = snapshot();
construct.checked = true; construct.handlers.change(); seen.shownSeries = snapshot();
canvasKey('Escape'); seen.escape = {state:snapshot(),active:chart.tooltip.active};
const timerCount = timers.length;
seen.neutralEndPrevented = sliderKey('End');
seen.neutralEnd = {state:snapshot(),active:chart.tooltip.active,pending:timers.filter(t => t.live).length,
 newTimers:timers.length-timerCount};
seen.sliderEscapePrevented = sliderKey('Escape'); seen.sliderEscape = snapshot();
seen.neutralLeftPrevented = sliderKey('ArrowLeft'); seen.neutralLeft = {state:snapshot(),active:chart.tooltip.active};
seen.modified = ['altKey','ctrlKey','metaKey'].map(m => sliderKey('End',{[m]:true}));
seen.modifiedActive = chart.tooltip.active;
slider.handlers.click(); seen.click = {state:snapshot(),active:chart.tooltip.active};
sliderKey('Escape');
els['chart-start-year'].value = '2019'; els['chart-end-year'].value = '2019'; S.chart.onRangeChange();
chart = charts[charts.length-1]; seen.range = snapshot();
els['chart-start-year'].value = '2020';
language = 'en'; languageListener(); seen.english = snapshot(); seen.invalidKeptChart = charts[charts.length-1] === chart;
S.chart.render([],[]); seen.empty = snapshot();
process.stdout.write(JSON.stringify(seen));
""" % tuple(json.dumps(str(ROOT / ('assets/statso-' + name + '.js'))) for name in ('core','chart','lang-en'))
        seen = json.loads(subprocess.run(['node', '-e', script], check=True, capture_output=True, text=True).stdout)
        initial = seen['initial']
        self.assertEqual((initial['min'], initial['max'], initial['value']), ('0', '23', '23'))
        self.assertFalse(initial['disabled'])
        self.assertFalse(initial['hidden'])
        self.assertFalse(initial['summaryHidden'])
        self.assertIn('סיכום הנתונים בטווח שנבחר:', initial['summary'])
        self.assertIn('ציר ימני — Build', initial['summary'])
        self.assertEqual(initial['text'], 'לא נבחר חודש.')
        self.assertFalse(seen['focusSelects'])
        self.assertEqual(seen['end']['value'], '23')
        self.assertEqual(seen['end']['text'], '12/2020: CPI 123.0; Build 2,011.0')
        self.assertEqual(seen['input']['active'], [{'datasetIndex': 0, 'index': 5}])
        self.assertEqual(seen['input']['pending'], 0)
        self.assertEqual(seen['input']['live'], seen['liveBeforeInput'])
        self.assertEqual(seen['input']['state']['text'], '06/2019: CPI 105.0')
        self.assertEqual(seen['canvasAfterInput']['value'], '6')
        self.assertEqual(seen['hiddenSeries']['text'], '12/2020: CPI 123.0')
        self.assertEqual(seen['shownSeries']['text'], '12/2020: CPI 123.0; Build 2,011.0')
        self.assertIn('Build:', seen['hiddenSeries']['summary'])
        self.assertEqual(seen['escape']['state']['value'], '23')
        self.assertEqual(seen['escape']['state']['text'], 'לא נבחר חודש.')
        self.assertEqual(seen['escape']['active'], [])
        self.assertTrue(seen['neutralEndPrevented'])
        self.assertEqual(seen['neutralEnd']['state']['text'], seen['end']['text'])
        self.assertEqual(seen['neutralEnd']['pending'], 0)
        self.assertEqual(seen['neutralEnd']['newTimers'], 0)
        self.assertTrue(seen['sliderEscapePrevented'])
        self.assertEqual(seen['sliderEscape']['text'], 'לא נבחר חודש.')
        self.assertFalse(seen['neutralLeftPrevented'])
        self.assertEqual(seen['neutralLeft']['active'], [])
        self.assertEqual(seen['neutralLeft']['state']['text'], 'לא נבחר חודש.')
        self.assertEqual(seen['modified'], [False]*3)
        self.assertEqual(seen['modifiedActive'], [])
        self.assertEqual(seen['click']['state']['text'], seen['end']['text'])
        self.assertEqual(seen['click']['active'], seen['neutralEnd']['active'])
        self.assertEqual(seen['range']['max'], '11')
        self.assertEqual(seen['range']['value'], '11')
        self.assertEqual(seen['range']['text'], 'לא נבחר חודש.')
        self.assertTrue(seen['invalidKeptChart'])
        self.assertEqual(seen['english']['text'], 'No month selected.')
        self.assertIn('Data summary for the selected range: left axis — CPI.', seen['english']['summary'])
        self.assertNotRegex(seen['english']['summary'], r'[֐-׿]')
        self.assertTrue(seen['empty']['disabled'])
        self.assertTrue(seen['empty']['hidden'])
        self.assertTrue(seen['empty']['summaryHidden'])
        self.assertEqual(seen['empty']['summary'], '')

    def test_chart_month_slider_markup_and_strings(self):
        self.assertIn('<label for="chart-month">בחירת חודש בתרשים</label>', self.html)
        self.assertIn('<div class="chart-month-track" dir="ltr">', self.html)
        self.assertIn('<input id="chart-month" type="range" min="0" max="0" step="1" value="0" disabled>', self.html)
        self.assertIn('<p class="sr-only" id="chart-alt-summary" hidden></p>', self.html)
        chart = (ROOT / 'assets/statso-chart.js').read_text(encoding='utf-8')
        language = (ROOT / 'assets/statso-lang-en.js').read_text(encoding='utf-8')
        for literal in re.findall(r"'([^'\n]*)'", chart):
            if re.search(r'[֐-׿]', literal):
                self.assertIn("'" + literal.strip() + "':", language)
        rule = re.search(r'\.chart-month input\[type="range"\] \{([^}]+)\}', self.css).group(1)
        self.assertIn('border: 0;', rule)
        self.assertIn('min-height: 24px;', rule)
        self.assertNotIn('outline', rule)

    def test_tall_tables_scroll_in_a_bounded_box_with_a_sticky_header(self):
        bounded = '.table-wrap[role="region"]:not(.rent-scroll)'
        wrap = re.search(r'^' + re.escape(bounded) + r' \{([^}]+)\}', self.css, re.M).group(1)
        # the rent tool's period tables are regions too (.rent-scroll) but stay unbounded, with a normal header
        base = re.search(r'^\.table-wrap \{([^}]+)\}', self.css, re.M).group(1)
        self.assertIn('overflow-x: auto', base)
        self.assertIn('scroll-padding-inline: 12px', base)
        self.assertNotIn('max-height', base)
        for declaration in ('max-height: min(70vh, 640px)', 'overflow: auto', 'scroll-padding-top: 3rem'):
            self.assertIn(declaration, wrap)
        header = re.search(r'^' + re.escape(bounded) + r' thead th \{([^}]+)\}', self.css, re.M).group(1)
        for declaration in ('position: sticky', 'top: 0', 'background: var(--wash)', 'z-index: 1'):
            self.assertIn(declaration, header)
        global_header = re.search(r'^th \{([^}]+)\}', self.css, re.M).group(1)
        self.assertNotIn('sticky', global_header)
        self.assertNotIn('z-index', global_header)
        printing = re.search(r'^@media print \{.*$', self.css, re.M).group(0)
        self.assertIn(bounded + ' { max-height: none; overflow: visible; }', printing)
        self.assertIn(bounded + ' thead th { position: static; box-shadow: none; }', printing)

    def test_rent_period_regions_keep_full_height_and_a_normal_header(self):
        plain = re.sub(r'/\*.*?\*/', '', self.css, flags=re.S)
        selectors = re.findall(r'([^{}]+)\{[^{}]*\}', plain)
        regions = [selector for selector in selectors if '.table-wrap[role="region"]' in selector]
        self.assertEqual(len(regions), 4)
        for selector in regions:
            self.assertIn('.table-wrap[role="region"]:not(.rent-scroll)', selector)
        self.assertEqual(plain.count('rent-scroll'), plain.count(':not(.rent-scroll)'))
        for selector, body in re.findall(r'([^{}]+)\{([^{}]*)\}', plain):
            if 'rent-' in selector.replace(':not(.rent-scroll)', ''):
                self.assertNotIn('max-height', body)
                self.assertNotIn('sticky', body)
        for selector in ('.data-table thead th', '.rent-table td, .rent-table th'):
            body = re.search(r'^' + re.escape(selector) + r' \{([^}]+)\}', plain, re.M).group(1)
            self.assertNotIn('sticky', body)
        for selector in ('.rent-period', '.tool-page', '.kpi-card, .panel', '.panel'):
            for body in re.findall(r'^' + re.escape(selector) + r' \{([^}]+)\}', plain, re.M):
                self.assertNotIn('overflow', body)

    def test_noscript_notice_is_bilingual_and_first(self):
        self.assertLess(self.html.index('<body>'), self.html.index('<noscript>'))
        self.assertLess(self.html.index('</noscript>'), self.html.index('id="skip-link"'))
        notice = re.search(r'<noscript>(.*?)</noscript>', self.html, re.S).group(1)
        he = re.search(r'<p lang="he" dir="rtl">([^<]+)</p>', notice).group(1)
        en = re.search(r'<p lang="en" dir="ltr">([^<]+)</p>', notice).group(1)
        self.assertEqual(he, 'כל האתר דורש JavaScript — לטעינת הנתונים ולמעבר בין העמודים. כדי להשתמש בו יש להפעיל JavaScript בדפדפן.')
        self.assertEqual(en, 'The whole site needs JavaScript — to load the data and to move between pages. To use it, turn on JavaScript in your browser.')
        self.assertNotRegex(en, r'[֐-׿]')
        self.assertNotIn('data-lang', notice)
        self.assertIn('.noscript-notice', self.css)
        self.assertIn('NOSCRIPT: true', (ROOT / 'assets/statso-i18n.js').read_text())

    def test_print_sheet_tables_have_captions_and_column_scope(self):
        script = """
global.window = {addEventListener(type, fn) { this.afterprint = fn; }, removeEventListener() { this.afterprint = null; }};
const container = {innerHTML: '', attrs: {}, setAttribute(k,v) { this.attrs[k] = v; }};
const classes = new Set();
global.document = {title: 'Original', getElementById: () => container,
 body: {classList: {add(s) { classes.add(s); }, remove(s) { classes.delete(s); }}}};
require(%s); require(%s); require(%s);
const S = window.Statso, seen = {prints: []};
seen.table = S.exporter.tableHtml(['a','b'], [['x',1.5]], 'Cap & <b>');
seen.noCaption = S.exporter.tableHtml(['a'], [['x']]);
let lang = 'en';
S.i18n = {current: () => lang, apply(c) { c.innerHTML += ':translated'; }};
window.print = () => { seen.prints.push({lang:container.attrs.lang,dir:container.attrs.dir,
 printing:classes.has('is-printing'),title:document.title,html:container.innerHTML}); window.afterprint(); };
S.exporter.printDocument('Doc', 'Content');
seen.restored = {title:document.title,printing:classes.has('is-printing'),listener:window.afterprint};
lang = 'he'; S.exporter.printDocument('Doc', 'Content');
process.stdout.write(JSON.stringify(seen));
""" % tuple(json.dumps(str(ROOT / ('assets/statso-' + name + '.js'))) for name in ('core', 'xlsx', 'export'))
        seen = json.loads(subprocess.run(['node', '-e', script], check=True, capture_output=True, text=True).stdout)
        self.assertEqual(seen['table'], '<table><caption class="sr-only">Cap &amp; &lt;b&gt;</caption><thead><tr>'
                         '<th scope="col">a</th><th scope="col">b</th></tr></thead><tbody><tr><td>x</td>'
                         '<td dir="ltr">1.50</td></tr></tbody></table>')
        self.assertNotIn('<caption', seen['noCaption'])
        self.assertEqual(seen['prints'], [dict(lang=lang, dir=direction, printing=True, title='Doc', html='Content:translated')
                                         for lang, direction in [('en','ltr'),('he','rtl')]])
        self.assertEqual(seen['restored'], dict(title='Original', printing=False, listener=None))
        self.assertIn('<div id="print-root"></div>', self.html)

    def test_chart_keyboard_helpers_are_pure(self):
        script = """
global.window = {Statso: {i18n: {onChange() {}, t: s => ({'קורונה': 'Covid'})[s] || s}}};
global.document = {getElementById: () => null};
require(%s); require(%s);
const {nextIndex, announcementText} = window.Statso.chart;
// Calling the helpers must never need a document or schedule a timer.
global.document = new Proxy({}, {get() { throw new Error('DOM access'); }});
window.setTimeout = () => { throw new Error('timer'); };
const cases = [[null, 'ArrowRight', 10], [null, 'ArrowLeft', 10], [null, 'Home', 10],
 [null, 'PageUp', 10], [5, 'ArrowRight', 10], [9, 'ArrowRight', 10], [0, 'ArrowLeft', 10],
 [20, 'PageUp', 30], [5, 'PageUp', 30], [20, 'PageDown', 30], [2, 'PageDown', 30],
 [5, 'End', 10], [5, 'Escape', 10], [null, 'ArrowRight', 0]];
const rows = [{month: '2020-03'}];
const cpi = {label: 'CPI', data: [101.3], visible: true};
const build = {label: 'Build', data: [2000], visible: true};
const text = series => announcementText(rows, series, 0);
process.stdout.write(JSON.stringify({indices: cases.map(c => nextIndex(...c)),
 unhandled: ['ArrowUp', 'a', 'toString'].map(key => nextIndex(5, key, 10) === undefined),
 both: text([cpi, build]), nullValue: text([cpi, {...build, data: [null]}]),
 hidden: text([cpi, {...build, visible: false}]),
 noParts: text([{...cpi, visible: false}, {...build, data: [Infinity]}]),
 undefinedValue: text([{...build, data: []}]), nanValue: text([{...build, data: [NaN]}]),
 missing: announcementText(rows, [cpi, build], 10)}));
""" % (json.dumps(str(ROOT / 'assets/statso-core.js')), json.dumps(str(ROOT / 'assets/statso-chart.js')))
        seen = json.loads(subprocess.run(
            ["node", "-e", script], check=True, capture_output=True, text=True, encoding="utf-8"
        ).stdout)
        self.assertEqual(seen['indices'], [9, 9, 0, 9, 6, 9, 0, 8, 0, 29, 14, 9, None, None])
        self.assertEqual(seen['unhandled'], [True, True, True])
        self.assertEqual(seen['both'], '03/2020: CPI 101.3; Build 2,000.0 — Covid')
        for key in ('nullValue', 'hidden'):
            self.assertEqual(seen[key], '03/2020: CPI 101.3 — Covid')
        for key in ('noParts', 'undefinedValue', 'nanValue'):
            self.assertEqual(seen[key], '03/2020 — Covid')
        self.assertEqual(seen['missing'], '')

    def test_chart_keys_tooltip_announcement_and_series_toggle(self):
        script = """
let languageListener;
global.window = {Statso: {i18n: {onChange(fn) { languageListener = fn; },
 t: s => ({'מדד המחירים לצרכן': 'CPI', 'מדד תשומות הבנייה למגורים': 'Build', 'קורונה': 'Covid'})[s] || s}}};
const timers = [];
window.setTimeout = (fn, ms) => { timers.push({fn, ms, live: true}); return timers.length; };
window.clearTimeout = id => { if (timers[id - 1]) { timers[id - 1].live = false; } };
const flush = () => timers.filter(t => t.live).forEach(t => { t.live = false; t.fn(); });
function element() { return {textContent: '', value: '', checked: true, label: {hidden: false}, handlers: {},
 addEventListener(type, fn) { this.handlers[type] = fn; }, closest() { return this.label; }, getContext() { return {}; }}; }
const els = {};
['cpi-chart', 'chart-start-year', 'chart-end-year', 'chart-range-error', 'chart-live',
 'chart-series-cpi', 'chart-series-construction'].forEach(id => { els[id] = element(); });
global.document = {getElementById: id => els[id] || null, querySelectorAll: () => []};
const charts = [];
window.Chart = class {
 constructor(ctx, config) {
  this.data = config.data; this.options = config.options;
  this.meta = this.data.datasets.map(d => ({hidden: null, data: d.data.map((v, i) => ({x: i, y: v}))}));
  this.active = []; this.updates = [];
  this.tooltip = {active: [], setActiveElements(active, position) { this.active = active; this.position = position; }};
  charts.push(this);
 }
 isDatasetVisible(i) { return !(this.meta[i].hidden === null ? this.data.datasets[i].hidden : this.meta[i].hidden); }
 setDatasetVisibility(i, visible) { this.meta[i].hidden = !visible; }
 getDatasetMeta(i) { return this.meta[i]; }
 setActiveElements(active) { this.active = active; }
 update(mode) { this.updates.push(mode); }
 destroy() { this.destroyed = true; }
};
require(%s); require(%s);
const S = window.Statso;
const rows = Array.from({length: 24}, (_, i) => ({year: 2019 + Math.floor(i / 12),
 month: String(2019 + Math.floor(i / 12)) + '-' + String(i %% 12 + 1).padStart(2, '0'), chained_1951_09: 100 + i}));
const construction = rows.slice(12).map((row, i) => ({...row, chained_1950_07: 2000 + i}));
S.chart.init(rows, construction);
const seen = {lazy: charts.length === 0};
S.chart.activate();
let chart = charts[0];
function key(name, modifiers = {}) {
 let prevented = false;
 els['cpi-chart'].handlers.keydown({key: name, ...modifiers, preventDefault() { prevented = true; }});
 return prevented;
}
seen.rightPrevented = key('ArrowRight'); seen.latest = chart.tooltip.active;
seen.anchor = chart.tooltip.position;
seen.activeMatches = JSON.stringify(chart.active) === JSON.stringify(chart.tooltip.active);
seen.delay = timers.filter(t => t.live).map(t => t.ms);
seen.beforePause = els['chart-live'].textContent;
flush(); seen.latestSpoken = els['chart-live'].textContent;
key('Home'); seen.earliest = chart.tooltip.active;
key('ArrowRight'); key('ArrowRight'); seen.pendingTimers = timers.filter(t => t.live).length;
flush(); seen.rapidSpoken = els['chart-live'].textContent;
seen.upPrevented = key('ArrowUp');
seen.modifiers = ['metaKey', 'altKey', 'ctrlKey', 'shiftKey'].map(modifier => key('ArrowLeft', {[modifier]: true}));
seen.escapePrevented = key('Escape'); seen.cleared = chart.tooltip.active;
seen.clearSpoken = els['chart-live'].textContent;
seen.emptyEscapePrevented = key('Escape');
key('End'); flush();
const input = els['chart-series-construction'];
input.checked = false; input.handlers.change();
seen.hidden = !chart.isDatasetVisible(1); seen.hiddenActive = chart.tooltip.active;
chart.options.plugins.legend.onClick({}, {datasetIndex: 1});
seen.legendRestored = chart.isDatasetVisible(1) && input.checked;
seen.legendActive = chart.tooltip.active;
input.checked = false; input.handlers.change();
const cpi = els['chart-series-cpi']; cpi.checked = false; cpi.handlers.change();
seen.allHiddenActive = chart.tooltip.active; seen.allHiddenAnchor = chart.tooltip.position;
cpi.checked = true; cpi.handlers.change();
key('ArrowLeft');
S.chart.onRangeChange(); chart = charts[charts.length - 1];
flush(); seen.range = {newChart: charts.length === 2 && charts[0].destroyed,
 hidden: chart.data.datasets[1].hidden, active: chart.tooltip.active, spoken: els['chart-live'].textContent};
languageListener(); chart = charts[charts.length - 1];
seen.languageKeepsHidden = chart.data.datasets[1].hidden && !input.checked;
els['chart-start-year'].value = '2019'; els['chart-end-year'].value = '2019'; S.chart.onRangeChange();
seen.onlyCpi = !cpi.label.hidden && input.label.hidden;
els['chart-end-year'].value = '2020'; S.chart.onRangeChange();
seen.bothControls = !cpi.label.hidden && !input.label.hidden && !input.checked;
process.stdout.write(JSON.stringify(seen));
""" % (json.dumps(str(ROOT / 'assets/statso-core.js')), json.dumps(str(ROOT / 'assets/statso-chart.js')))
        seen = json.loads(subprocess.run(
            ["node", "-e", script], check=True, capture_output=True, text=True, encoding="utf-8"
        ).stdout)
        both = [{'datasetIndex': 0, 'index': 23}, {'datasetIndex': 1, 'index': 23}]
        self.assertTrue(seen['lazy'])
        self.assertTrue(seen['rightPrevented'])
        self.assertEqual(seen['latest'], both)
        self.assertEqual(seen['anchor'], {'x': 23, 'y': 123})
        self.assertTrue(seen['activeMatches'])
        self.assertEqual(seen['delay'], [250])
        self.assertEqual(seen['beforePause'], '')
        self.assertEqual(seen['latestSpoken'], '12/2020: CPI 123.0; Build 2,011.0')
        self.assertEqual(seen['earliest'], [{'datasetIndex': 0, 'index': 0}])
        self.assertEqual(seen['pendingTimers'], 1)
        self.assertEqual(seen['rapidSpoken'], '03/2019: CPI 102.0')
        self.assertFalse(seen['upPrevented'])
        self.assertEqual(seen['modifiers'], [False] * 4)
        self.assertTrue(seen['escapePrevented'])
        self.assertEqual(seen['cleared'], [])
        self.assertEqual(seen['clearSpoken'], '')
        self.assertFalse(seen['emptyEscapePrevented'])
        self.assertTrue(seen['hidden'])
        self.assertEqual(seen['hiddenActive'], [{'datasetIndex': 0, 'index': 23}])
        self.assertTrue(seen['legendRestored'])
        self.assertEqual(seen['legendActive'], both)
        self.assertEqual(seen['allHiddenActive'], [])
        self.assertEqual(seen['allHiddenAnchor'], {'x': 0, 'y': 0})
        self.assertEqual(seen['range'], {'newChart': True, 'hidden': True, 'active': [], 'spoken': ''})
        self.assertTrue(seen['languageKeepsHidden'])
        self.assertTrue(seen['onlyCpi'])
        self.assertTrue(seen['bothControls'])

    def test_chart_announcements_stay_honest_when_the_series_or_language_change(self):
        # Found in review: a queued announcement survived hiding a series, the series names came from
        # the last built chart (stale after a language switch with an invalid range), and a boundary
        # key could not bring back a tooltip that the mouse leaving the canvas had removed.
        script = """
let language = 'he';
const labels = {he: {a: 'CPI-he', b: 'Build-he'}, en: {a: 'CPI-en', b: 'Build-en'}};
global.window = {Statso: {i18n: {onChange() {},
 t: s => ({'מדד המחירים לצרכן': labels[language].a, 'מדד תשומות הבנייה למגורים': labels[language].b})[s] || s}}};
const timers = [];
window.setTimeout = (fn, ms) => { timers.push({fn, ms, live: true}); return timers.length; };
window.clearTimeout = id => { if (timers[id - 1]) { timers[id - 1].live = false; } };
const flush = () => timers.filter(t => t.live).forEach(t => { t.live = false; t.fn(); });
function element() { return {textContent: '', value: '', checked: true, label: {hidden: false}, handlers: {},
 addEventListener(type, fn) { this.handlers[type] = fn; }, closest() { return this.label; }, getContext() { return {}; }}; }
const els = {};
['cpi-chart', 'chart-start-year', 'chart-end-year', 'chart-range-error', 'chart-live',
 'chart-series-cpi', 'chart-series-construction'].forEach(id => { els[id] = element(); });
global.document = {getElementById: id => els[id] || null, querySelectorAll: () => []};
const charts = [];
window.Chart = class {
 constructor(ctx, config) {
  this.data = config.data; this.options = config.options;
  this.meta = this.data.datasets.map(d => ({hidden: null, data: d.data.map((v, i) => ({x: i, y: v}))}));
  this.active = []; this.tooltip = {active: [], setActiveElements(active, position) { this.active = active; this.position = position; }};
  charts.push(this);
 }
 isDatasetVisible(i) { return !(this.meta[i].hidden === null ? this.data.datasets[i].hidden : this.meta[i].hidden); }
 setDatasetVisibility(i, visible) { this.meta[i].hidden = !visible; }
 getDatasetMeta(i) { return this.meta[i]; }
 setActiveElements(active) { this.active = active; }
 update() {}
 destroy() {}
};
require(%s); require(%s);
const S = window.Statso;
const rows = Array.from({length: 24}, (_, i) => ({year: 2019 + Math.floor(i / 12),
 month: String(2019 + Math.floor(i / 12)) + '-' + String(i %% 12 + 1).padStart(2, '0'), chained_1951_09: 100 + i}));
const construction = rows.slice(12).map((row, i) => ({...row, chained_1950_07: 2000 + i}));
S.chart.init(rows, construction); S.chart.activate();
const chart = charts[0], live = els['chart-live'], seen = {};
function key(name) { let prevented = false; els['cpi-chart'].handlers.keydown({key: name, preventDefault() { prevented = true; }}); return prevented; }
// 1) hiding a series cancels the announcement that is still queued for it
key('End');
const construct = els['chart-series-construction']; construct.checked = false; construct.handlers.change();
seen.pendingAfterHide = timers.filter(t => t.live).length; flush(); seen.spokenAfterHide = live.textContent;
construct.checked = true; construct.handlers.change();
// 2) the names follow the language of the key press, not the language the chart was built in
language = 'en'; key('ArrowLeft'); flush(); seen.english = live.textContent;
language = 'he'; key('ArrowLeft'); flush(); seen.hebrew = live.textContent;
// 3) a boundary key restores a tooltip removed by the mouse, without speaking again
key('End'); flush(); live.textContent = '';
chart.tooltip.setActiveElements([], {x: 0, y: 0}); chart.setActiveElements([]);
seen.boundaryPrevented = key('End');
seen.restored = chart.tooltip.active.length; seen.restoredQuiet = timers.filter(t => t.live).length === 0 && live.textContent === '';
process.stdout.write(JSON.stringify(seen));
""" % (json.dumps(str(ROOT / 'assets/statso-core.js')), json.dumps(str(ROOT / 'assets/statso-chart.js')))
        seen = json.loads(subprocess.run(
            ["node", "-e", script], check=True, capture_output=True, text=True, encoding="utf-8"
        ).stdout)
        self.assertEqual(seen['pendingAfterHide'], 0)
        self.assertEqual(seen['spokenAfterHide'], '')
        self.assertEqual(seen['english'], '11/2020: CPI-en 122.0; Build-en 2,010.0')
        self.assertEqual(seen['hebrew'], '10/2020: CPI-he 121.0; Build-he 2,009.0')
        self.assertTrue(seen['boundaryPrevented'])
        self.assertEqual(seen['restored'], 2)
        self.assertTrue(seen['restoredQuiet'])

    def test_skipped_content_still_gets_its_attributes_translated(self):
        # data-i18n-skip protects the content of code blocks from translation, but the aria-label on
        # the <pre> is read aloud, so it must follow the language (it used to stay Hebrew in English).
        script = """
const attrs = {'aria-label': 'קוד לדוגמה'};
const text = {nodeType: 3, nodeValue: 'קורונה', nextSibling: null};   // translatable, so a stray traversal would show
const pre = {nodeType: 1, tagName: 'PRE', firstChild: text, nextSibling: null,
 hasAttribute: name => name === 'data-i18n-skip' || name in attrs, getAttribute: name => attrs[name],
 setAttribute(name, value) { attrs[name] = value; }};
const body = {nodeType: 1, tagName: 'BODY', firstChild: pre, nextSibling: null, hasAttribute: () => false};
pre.parent = body;
global.window = {location: {search: '', href: 'https://x.test/'}, history: {replaceState() {}},
 localStorage: {getItem() { return null; }, setItem() {}}};
global.document = {body, addEventListener() {}, getElementById: () => null, querySelector: () => null,
 querySelectorAll: () => [], documentElement: {setAttribute() {}}};
require(%s); require(%s);
const S = window.Statso, seen = {};
S.i18n.init();
S.i18n.set('en'); seen.english = attrs['aria-label']; seen.contentUntouched = text.nodeValue;
S.i18n.set('he'); seen.hebrewAgain = attrs['aria-label'];
process.stdout.write(JSON.stringify(seen));
""" % (json.dumps(str(ROOT / "assets/statso-lang-en.js")), json.dumps(str(ROOT / "assets/statso-i18n.js")))
        seen = json.loads(subprocess.run(
            ["node", "-e", script], check=True, capture_output=True, text=True, encoding="utf-8"
        ).stdout)
        self.assertEqual(seen, {"english": "Sample code", "contentUntouched": "קורונה", "hebrewAgain": "קוד לדוגמה"})

    def test_missing_rate_messages_translate_the_currency_name_too(self):
        script = """
global.window = {};
require(%s);
const L = window.Statso.lang;
const t = s => { for (const rule of L.enPatterns) { if (rule[0].test(s)) { return s.replace(rule[0], rule[1]); } } return s; };
process.stdout.write(JSON.stringify([t('אין שער לדולר ארה״ב לפני 15/05/1948.'), t('אין נתוני שער עבור אירו.'),
 t('אין נתוני שער עבור XYZ.')]));
""" % json.dumps(str(ROOT / "assets/statso-lang-en.js"))
        seen = json.loads(subprocess.run(
            ["node", "-e", script], check=True, capture_output=True, text=True, encoding="utf-8"
        ).stdout)
        self.assertEqual(seen, ["No rate for US dollar before 15/05/1948.", "No rate data for Euro.", "No rate data for XYZ."])

    def test_chart_event_labels_and_series_do_not_rely_on_low_contrast_or_color_alone(self):
        # The event chips are canvas text, which axe cannot see: white 11px labels on the chip colour
        # need 4.5:1, and the line in that colour needs 3:1. The second series is also dashed.
        chart = (ROOT / "assets/statso-chart.js").read_text(encoding="utf-8")
        color = re.search(r"const EVENT_COLOR = '(#[0-9a-fA-F]{6})'", chart).group(1)
        self.assertGreaterEqual(self._contrast('#ffffff', color), 4.5, f"white on {color}")
        script = """
global.window = {};
window.Statso = {i18n: {onChange() {}, t: text => text}};
global.document = {getElementById: () => null};
require(%s); require(%s);
const rows = [{year: 2020, month: '2020-01', chained_1951_09: 100}, {year: 2020, month: '2020-02', chained_1951_09: 101}];
const construction = rows.map(row => ({...row, chained_1950_07: 2000}));
const datasets = window.Statso.chart.buildConfig(rows, construction).data.datasets;
process.stdout.write(JSON.stringify(datasets.map(d => ({dash: d.borderDash || null, color: d.borderColor}))));
""" % (json.dumps(str(ROOT / "assets/statso-core.js")), json.dumps(str(ROOT / "assets/statso-chart.js")))
        datasets = json.loads(subprocess.run(
            ["node", "-e", script], check=True, capture_output=True, text=True, encoding="utf-8"
        ).stdout)
        self.assertIsNone(datasets[0]["dash"])
        self.assertEqual(datasets[1]["dash"], [7, 4])
        self.assertGreaterEqual(self._contrast(datasets[1]["color"], '#ffffff'), 3.0)
        self.assertIn("dashed line", self.html)
        self.assertIn("בקו מקווקו", self.html)

    def test_data_errors_announce_themselves(self):
        script = """
global.window = {};
require(%s);
const target = {attrs: {}, textContent: '', setAttribute(name, value) { this.attrs[name] = value; this.order = (this.order || []).concat(name + (this.textContent === '' ? '@empty' : '@filled')); }};
const section = {dataset: {}, querySelector: selector => selector === '.state-error' ? target : null};
window.Statso.data.setState(section, 'ready');
const before = {role: target.attrs.role || null, state: section.dataset.state};
window.Statso.data.setState(section, 'error', 'message');
const after = {role: target.attrs.role, text: target.textContent, state: section.dataset.state, roleSetBeforeText: target.order[0] === 'role@empty'};
window.Statso.data.setState(section, 'error');
process.stdout.write(JSON.stringify({before, after, fallback: target.textContent}));
""" % json.dumps(str(ROOT / "assets/statso-data.js"))
        seen = json.loads(subprocess.run(
            ["node", "-e", script], check=True, capture_output=True, text=True, encoding="utf-8"
        ).stdout)
        self.assertEqual(seen["before"], {"role": None, "state": "ready"})
        self.assertEqual(seen["after"], {"role": "alert", "text": "message", "state": "error", "roleSetBeforeText": True})
        self.assertEqual(seen["fallback"], "הנתונים אינם זמינים כרגע")

    def test_chart_markup_and_strings(self):
        section = re.search(r'<section[^>]*id="chart-section".*?</section>', self.html, re.DOTALL).group(0)
        self.assertIn('<div class="sr-only" id="chart-live" role="status" aria-live="polite" aria-atomic="true"></div>', section)
        help_text = re.search(r'<p class="sr-only" id="chart-keys-help">([^<]+)</p>', section).group(1)
        language = (ROOT / 'assets/statso-lang-en.js').read_text(encoding='utf-8')
        self.assertIn("'" + help_text + "':", language)
        self.assertIn("'סדרות בתרשים':", language)
        fieldset = re.search(r'<fieldset class="chart-series">.*?</fieldset>', section).group(0)
        for id_ in ('chart-series-cpi', 'chart-series-construction'):
            self.assertIn('<input id="' + id_ + '" type="checkbox" checked>', fieldset)
        chart = (ROOT / 'assets/statso-chart.js').read_text(encoding='utf-8')
        for text in ('preventDefault', 'metaKey', 'setActiveElements', 'setDatasetVisibility',
                     'onClick: onLegendClick', 'nextIndex: nextIndex', 'announcementText: announcementText'):
            self.assertIn(text, chart)

    def test_accessibility_statement_lists_the_new_accommodations(self):
        page = re.search(r'<article[^>]*id="accessibility-page".*?</article>', self.html, re.DOTALL).group(0)
        he = re.search(r'data-lang="he">(.*?)</div>\s*<div class="prose-guide" data-lang="en"', page, re.DOTALL).group(1)
        en = re.search(r'data-lang="en" hidden>(.*?)</div>', page, re.DOTALL).group(1)
        self.assertRegex(he, r'<time datetime="\d{4}-\d{2}-\d{2}">')
        self.assertRegex(en, r'<time datetime="\d{4}-\d{2}-\d{2}">')
        for block in (he, en):
            self.assertIn('forced colors', block)
            self.assertIn('Page Up/Page Down', block)
            self.assertIn('Home/End', block)
            self.assertIn('NVDA/JAWS', block)
        # the testing limits are stated plainly: the screen-reader check is the operator's own report, not a professional audit;
        # one browser for the automated checks, no user testing
        self.assertNotIn('לא כללו קורא מסך', he)
        self.assertIn('<span lang="en" dir="ltr">VoiceOver</span> עם <span lang="en" dir="ltr">Safari</span>', he)
        self.assertIn('ואינן ביקורת נגישות מקצועית', he)
        self.assertNotIn('did not include a screen reader', en)
        self.assertIn('<span dir="ltr">VoiceOver</span> with <span dir="ltr">Safari</span>', en)
        self.assertIn('not a professional accessibility audit', en)
        self.assertNotIn('are not tagged for screen readers', en)   # not verified either way, so not claimed
        # the rules live in the README and the statement says so; the export checks that were really run are listed
        # freeze + AutoFilter exist only on the three historical exports (statso-tools/ratehistory/fxhistory), so the claim names them
        self.assertIn('בקובצי הייצוא של נתוני המדד, הריבית ושערי החליפין ההיסטוריים', he)
        self.assertIn('in the historical index, interest-rate and exchange-rate exports', en)
        self.assertNotIn('שהם טבלה אחת', he)
        self.assertNotIn('sheets that hold a single table', en)
        # touch use was never tried on a real device, so the slider claim stops at keyboard and mouse
        self.assertIn('שפועל במקלדת ובעכבר', he)
        self.assertIn('works with the keyboard and the mouse', en)
        self.assertIn('כללי הנגישות מתועדים בקובץ <span lang="en" dir="ltr">README</span>', he)
        self.assertIn('accessibility rules are documented in the project\'s <span dir="ltr">README</span>', en)
        self.assertIn('נבדקו גם קובצי הייצוא', he)
        self.assertIn('The export files were checked too', en)
        # the month-field limitation (simulation only, no browser without a month picker) was removed on the owner's word
        self.assertNotIn('נבדקה רק בהדמיה', he)
        self.assertNotIn('tested only by simulation', en)
        # the exchange-rate table has no hover tooltip in any browser (checked by the owner), so the statement does not claim one
        self.assertNotIn('מוצגים כהסבר קופץ', he)
        self.assertNotIn('appear only as a hover tooltip', en)
        # the PDF tagging limitation was removed on the owner's word after a manual check in three browsers; the statement
        # keeps only the Chrome check in the export paragraph above and must not claim more or less than that
        self.assertNotIn('יצא מתויג', he)
        self.assertNotIn('came out tagged', en)
        self.assertNotIn('לא אומת, ובדפדפנים אחרים לא נבדק', he)
        self.assertNotIn('other browsers were not tested', en)
        # the rent tool patches its tables in place (verified in a browser with real key presses: focus, scroll and
        # the click that follows an edit survive) and names each table with a caption
        self.assertIn('כיתוב לכל טבלת תקופה בכלי הצמדת הסכם שכירות, ועדכון הטבלה במקומה בעריכת סכום ששולם או בסימון "שולם", כך שהמיקוד ומקום הגלילה נשמרים', he)
        self.assertIn('A caption on each period table in the rental-agreement tool, and the table updating in place when a paid amount is edited or "paid" is ticked, so keyboard focus and scroll position are kept', en)
        self.assertIn('של טבלאות הנתונים ההיסטוריות וטבלת שערי המטבע, איורי המדריכים', he)
        self.assertIn('for the historical data tables, the exchange-rate table, guide illustrations', en)
        # each period table now scrolls inside its own named region with a keyboard stop (statso-rent.js periodHtml,
        # runtime-tested in tests/test_a11y_controls_source.py, checked in a browser at 320px),
        # so the limitation is gone and must not come back
        self.assertNotIn('אין עצירת מקלדת משלו', he)
        self.assertNotIn('לאזור הגלילה האופקי של הטבלאות', he)
        self.assertNotIn('no keyboard stop of its own', en)
        self.assertNotIn('horizontal scroll area has no keyboard stop', en)
        self.assertNotIn('אין עצירת מקלדת משלו', (ROOT / 'README.md').read_text(encoding='utf-8'))
        # 1.0.86 (threshold 18% since 2.0.7): a tall header scrolls with the page, and the label/summary rules remove
        # the overflow at 200% text with wider spacing (checked in a browser), so both limitations and the pointer to them are gone
        for stale in ('הכותרת הדביקה גבוהה', 'ומכסה חלק ניכר מהמסך', 'נותרה בכמה עמודים גלילה אופקית קלה', 'מפורטות במגבלות'):
            self.assertNotIn(stale, he)
        for stale in ('the sticky header is tall', 'covers a large part of the screen', 'a slight horizontal scroll remains', 'listed under limitations'):
            self.assertNotIn(stale, en)
        # what replaced them was checked in a real browser (header at 42 width/zoom/language combinations, overflow on 17 routes
        # at 5 widths in both languages at normal, 200% and 200% + spacing), so the statement now says it
        self.assertIn('גבוהה מ־18% מגובה החלון', he)
        self.assertIn("taller than 18% of the window's height", en)
        self.assertIn('יחד עם ריווח טקסט מוגדל: אין גלילה אופקית של העמוד', he)
        self.assertIn('together with increased text spacing: no horizontal page scroll', en)
        for stale in ('בונה אותן מחדש', 'מעבירה את המיקוד לראש הדף', 'אינן כוללות כיתוב',
                      'כותרות משנה ורשימות של ממש בדפי המידע', 'סוגר את המדריך הפתוח'):
            self.assertNotIn(stale, he)
        for stale in ('rebuilds them', 'moves keyboard focus to the top of the page', 'have no caption',
                      'Section headings and real lists on the information pages', 'Back button closes an open guide'):
            self.assertNotIn(stale, en)
        for text in ('לכל מדריך כתובת משלו', 'כותרות משנה בדפי המידע',
                     'ורשימות של ממש במקומות שבהם הטקסט מונה פריטים (מדיניות הפרטיות והצהרה זו)',
                     'במדריך שנפתח מרשימת המדריכים', 'למדריך שנפתח מקישור ישיר',
                     'שם לכל צמד של שנה וחודש', 'סמל הלוגו הדקורטיבי, וכרטיס הלוגו בין כרטיסי הנתונים בדף הבית, מוסתרים מקוראי מסך',
                     'שני הקישורים לממשק הלמ״ס', 'קטעי הקוד לדוגמה ואיורי המדריכים מסומנים כאזור בעל שם',
                     'הקוד עצמו מסומן כטקסט באנגלית', 'הערה גלויה שכל השדות חובה, המקושרת לכל שדה',
                     'השם הנגיש של כל שדה "שולם בפועל"', 'כולל את חודש השורה', 'כולל את שם התקופה',
                     'שדות החודש בכלי הצמדת הסכם שכירות', 'YYYY-MM', 'MM/YYYY', 'גם עם חודש בספרה אחת',
                     'הנחיית פורמט גלויה המקושרת לשדה', 'הודעת שגיאה מוכרזת במקום טבלה ריקה',
                     'מדריך פתוח', 'בדיקת עץ הנגישות',
                     'לאיתור רכיבים ללא שם ורכיבים בעלי שם זהה באותו הקשר'):
            self.assertIn(text, he)
        for text in ("Each guide has its own address", "browser's Back button", 'moves focus to the page heading',
                     'Section headings on the information pages (about, terms, privacy and this statement)', 'three data cards',
                     'real lists where the text enumerates items (the privacy policy and this statement)',
                     'for a guide opened from the guide list', 'a guide opened from a direct link',
                     'A name for every year-and-month pair', 'The decorative logo mark, and the logo card among the data cards on the home page, are hidden from screen readers',
                     'two links to the CBS interface', 'Sample-code blocks and guide illustrations are marked as named regions',
                     'code itself is marked as English text', 'all fields are required, linked to each field',
                     'accessible name of every "Actually paid" field and every "Settled" box',
                     "includes the row's month", "includes the period's name", 'Month fields in the rental-agreement tool',
                     'YYYY-MM', 'MM/YYYY', 'single-digit month', 'visible format hint is linked to the field',
                     'announced error instead of an empty table',
                     'an open guide', 'accessibility tree for unnamed controls',
                     'controls sharing a name in the same context'):
            self.assertIn(text, en)
        self.assertNotRegex(en, r'[֐-׿]')
        self.assertNotIn('כרטיס המדריך ״בקרוב״', he)
        self.assertNotIn('"coming soon" guide card', en)
        # round 5: each new claim is backed by a class-level test (tests/test_a11y_round5_source.py) or a browser check
        for text in ('ואינו נחתך בקצה אזורי הגלילה', 'במצב צבעים כפויים, כפתורי הפעולה', 'מוצגים עם מסגרת',
                     'סמלי הכרטיסים בעמוד הכלים', 'מוצגת ומוכרזת הודעה מעל כל עמוד שמציינת איזה מהם חסר',
                     'סריקת שמות הרכיבים בכל הנתיבים והמצבים', 'הדמיית מצב צבעים כפויים',
                     'חסימת טעינת קובצי הנתונים', 'כשמדד תשומות הבנייה חסר, הסדרה שלו חסרה בתרשים', 'רשימת הבדיקות חלקית', 'אין לראות בה אישור שכל הליקויים אותרו'):
            self.assertIn(text, he)
        for text in ('is not cut off at the edge of the scroll areas', 'in forced colors mode, the action buttons',
                     'drawn with a border', 'The symbols on the cards on the tools page',
                     'a notice above every page says which of them is missing',
                     'scan of component names on every route and state',
                     'A simulation of forced colors mode', 'Blocking the data files from loading', 'when the construction-inputs index is missing, its series is left out of the chart',
                     'This list of tests is partial', 'should not be read as confirmation that every defect has been found'):
            self.assertIn(text, en)
        for text in ('הבחירות הבאות מוכרזות לקורא מסך, משום שהן משנות תוכן במקום אחר בעמוד', 'נאמר שהטבלה עודכנה ומספר השורות שבה',
                     'מציגה מצב ביניים', 'וכרטיס הלוגו בין כרטיסי הנתונים בדף הבית, מוסתרים'):
            self.assertIn(text, he)
        for text in ('These choices are announced to screen readers, because they rewrite content elsewhere on the page', 'the table update and its row count',
                     'shows a mixed state when only some of the months are marked', 'and the logo card among the data cards'):
            self.assertIn(text, en)
        for text in ('וכותרת הקובץ שנשמר היא בשפת הדף', 'נסגר במקש <span lang="en" dir="ltr">Escape</span> בלי להזיז את העכבר',
                     'הודעה בשפה החדשה כשמחליפים שפה', 'ברשימות ארוכות, כמו שנים, נבדקו דגימות'):
            self.assertIn(text, he)
        for text in ("with the saved file's title in the page language", 'closes with the <span dir="ltr">Escape</span> key without moving the mouse',
                     'a notice in the new language when the language is changed', 'long lists such as years were sampled'):
            self.assertIn(text, en)
        # the old claim that loading failures are announced was true only on the home page; it is no longer worded that way
        self.assertNotIn('(כולל כשטעינת נתונים נכשלת)', he)
        self.assertNotIn('(including when data fails to load)', en)
        # the narrow-screen claims were checked in a browser (overlap scan at 320/375/600/768, scrollWidth at 320 and 305)
        self.assertIn('במסכים צרים (עד 900 פיקסלים) כלי החישוב מוצגים בעמודה אחת', he)
        self.assertIn('on narrow screens (up to 900 pixels) the calculation tools lay out in a single column', en)
        self.assertIn('וגם ב־305 פיקסלים', he)
        self.assertIn('and 305 pixels', en)
        self.assertIn('וללא רכיבים החופפים זה לזה', he)
        self.assertIn('no overlapping components', en)
        for text in ('מחוון לבחירת חודש', 'סיכום נתונים', 'שורת כותרות שנשארת גלויה', 'מסנן אוטומטי', 'ללא תאים ממוזגים',
                     'כיתוב (<span lang="en" dir="ltr">caption</span>)', 'כל האתר דורש <span lang="en" dir="ltr">JavaScript</span>',
                     'בודק הנגישות של <span lang="en" dir="ltr">Excel</span> לא הורץ'):
            self.assertIn(text, he)
        for text in ('month slider', 'data summary', 'header row that stays visible', 'AutoFilter', 'no merged cells',
                     'tables with a caption', 'whole site requires <span dir="ltr">JavaScript</span>',
                     "Excel's accessibility checker has not been run"):
            self.assertIn(text, en)
        for text in ('החלק העליון של הטבלה עשוי להיות מחוץ לתצוגה', 'the top of the table may sit out of view',
                     'מעבר בין השפות דורש', 'switching languages requires', 'לא נבדקה נגישותם של קובצי',
                     'has not been checked'):
            self.assertNotIn(text, page)
        for old in ('11/10/2026', '11 October 2026', '10/10/2026', '10 October 2026', '09/10/2026', '9 October 2026', 'לא מתוך הגרף עצמו', 'not from the chart itself'):
            self.assertNotIn(old, page)

    def test_contact_hebrew_messages_have_english_entries(self):
        contact = (ROOT / 'assets/statso-contact.js').read_text(encoding='utf-8')
        language = (ROOT / 'assets/statso-lang-en.js').read_text(encoding='utf-8')
        # The email subject is service metadata, not a message shown in the UI.
        contact = re.sub(r"payload\.set\('subject', '[^']*'\);", '', contact)
        messages = [text for text in re.findall(r"'([^'\n]*)'", contact) if re.search(r'[֐-׿]', text)]
        self.assertEqual(len(set(messages)), 12)
        for message in messages:
            self.assertIn("'" + message + "':", language)

    # ---------- escaping --------------------------------------------------------

    def test_escape_html_round_trip(self):
        script = """
global.window = {};
require(%s);
const escapeHtml = window.Statso.core.escapeHtml;
process.stdout.write(JSON.stringify(escapeHtml('<a "x" \\'y\\' & b>')));
""" % json.dumps(str(ROOT / "assets/statso-core.js"))
        out = json.loads(subprocess.run(
            ["node", "-e", script], check=True, capture_output=True, text=True, encoding="utf-8"
        ).stdout)
        self.assertEqual(out, "&lt;a &quot;x&quot; &#39;y&#39; &amp; b&gt;")

    def test_consumers_call_escape_html(self):
        consumers = ["statso-fxtable.js", "statso-fxhistory.js", "statso-calculator.js", "statso-tools.js", "statso-rent.js"]
        for name in consumers:
            text = (ROOT / "assets" / name).read_text(encoding="utf-8")
            self.assertIn("Statso.core.escapeHtml(", text, f"{name} does not call escapeHtml")

    def test_core_loads_before_its_escaping_consumers(self):
        scripts = re.findall(r'<script src="assets/([a-z0-9-]+\.js)"', self.html)
        core_index = scripts.index("statso-core.js")
        for name in ("statso-fxtable.js", "statso-fxhistory.js", "statso-calculator.js", "statso-tools.js"):
            self.assertLess(core_index, scripts.index(name), f"statso-core.js must load before {name}")

    # ---------- color contrast ---------------------------------------------------
    # axe-core found that --muted text, when the layout direction flips to ltr
    # (switching to English, or forcing dir="ltr"), drops to a 4.46:1 contrast
    # ratio against the page's --wash background — just under the 4.5:1 AA
    # minimum for normal text. #6e6e73 is 5.07:1 on white and 4.66:1 on
    # --wash (#f5f5f7), in either direction, so the fix doesn't depend
    # on understanding exactly why the ratio moves with direction.

    def test_muted_text_color_clears_aa_contrast_with_margin(self):
        match = re.search(r'--muted:\s*(#[0-9a-fA-F]{6});', self.css)
        self.assertIsNotNone(match)
        muted = match.group(1)
        self.assertNotEqual(muted.lower(), '#64748b')

        def luminance(hex_color):
            channels = [int(hex_color[i:i + 2], 16) / 255 for i in (1, 3, 5)]
            linear = [c / 12.92 if c <= 0.03928 else ((c + 0.055) / 1.055) ** 2.4 for c in channels]
            return 0.2126 * linear[0] + 0.7152 * linear[1] + 0.0722 * linear[2]

        def ratio(hex1, hex2):
            l1, l2 = luminance(hex1), luminance(hex2)
            lighter, darker = max(l1, l2), min(l1, l2)
            return (lighter + 0.05) / (darker + 0.05)

        wash = re.search(r'--wash:\s*(#[0-9a-fA-F]{6});', self.css).group(1)
        for background in (wash, '#ffffff'):
            self.assertGreaterEqual(ratio(muted, background), 4.5,
                                     f"{muted} on {background} must clear WCAG AA (4.5:1) for normal text")

    def test_kpi_footnote_sub_no_longer_dims_with_opacity(self):
        match = re.search(r'\.kpi-footnote-sub \{([^}]*)\}', self.css)
        self.assertIsNotNone(match)
        self.assertNotIn('opacity', match.group(1))
        match = re.search(r'\.kpi-meta \+ \.kpi-meta \{([^}]*)\}', self.css)
        self.assertIsNotNone(match)
        self.assertNotIn('opacity', match.group(1))


if __name__ == "__main__": unittest.main()
