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


def node(script):
    result = subprocess.run(["node", "-e", script], cwd=ROOT, capture_output=True, text=True)
    if result.returncode:
        raise AssertionError(result.stderr)
    return json.loads(result.stdout)


def module(name):
    return "require(" + json.dumps(str(ROOT / "assets" / name)) + ");"


FIELD_DOM = r"""
global.window = {};
const fields = {};
function field(id, attrs = {}) {
  const f = {id, attrs: {...attrs}, setAttribute(k, v) { this.attrs[k] = String(v); },
    getAttribute(k) { return k in this.attrs ? this.attrs[k] : null; }, removeAttribute(k) { delete this.attrs[k]; }};
  fields[id] = f; return f;
}
global.document = {getElementById: id => fields[id] || null,
  querySelectorAll(selector) {
    const flag = selector.match(/^\[data-error-flag="(.+)"\]$/)[1];
    return Object.values(fields).filter(f => f.getAttribute('data-error-flag') === flag);
  }};
"""
GUIDE_DOM = r"""
global.window = {};
const host = {innerHTML: ''};
const stub = {setAttribute() {}, addEventListener() {}, innerHTML: ''};
global.document = {addEventListener() {}, getElementById() { return stub; },
  querySelector(s) { return s === '.guide-steps-host' ? host : stub; }, querySelectorAll() { return []; }};
"""


class FlaggedFieldTests(unittest.TestCase):
    def test_flagged_fields_say_they_are_invalid_and_point_at_the_message(self):
        seen = node(FIELD_DOM + module("statso-core.js") + r"""
field('a'); field('b', {'aria-describedby': 'hint'}); field('c');
const core = window.Statso.core;
const state = () => Object.fromEntries(Object.values(fields).map(f => [f.id, [f.getAttribute('aria-invalid'), f.getAttribute('aria-describedby'), f.getAttribute('data-error-flag')]]));
core.flagFields('err', ['a', 'b']);
const first = state();
core.flagFields('err', ['c', 'missing-id']);
const second = state();
core.flagFields('err', []);
process.stdout.write(JSON.stringify({first, second, third: state()}));
""")
        self.assertEqual(seen["first"]["a"], ["true", "err", "err"])
        self.assertEqual(seen["first"]["b"], ["true", "hint err", "err"])
        # a new call withdraws the earlier flags (and keeps the hint that was there before)
        self.assertEqual(seen["second"]["a"], [None, None, None])
        self.assertEqual(seen["second"]["b"], [None, "hint", None])
        self.assertEqual(seen["second"]["c"], ["true", "err", "err"])
        self.assertEqual(seen["third"]["c"], [None, None, None])

    def test_a_field_something_else_already_marked_invalid_is_left_alone(self):
        seen = node(FIELD_DOM + module("statso-core.js") + r"""
field('month', {'aria-invalid': 'true', 'aria-describedby': 'month-hint tr-error'});
const core = window.Statso.core;
core.flagFields('tr-error', ['month']);
const flagged = {...fields.month.attrs};
core.flagFields('tr-error', []);
process.stdout.write(JSON.stringify({flagged, after: fields.month.attrs}));
""")
        self.assertEqual(seen["flagged"], {"aria-invalid": "true", "aria-describedby": "month-hint tr-error"})
        self.assertEqual(seen["after"], {"aria-invalid": "true", "aria-describedby": "month-hint tr-error"})

    def test_elements_are_accepted_as_well_as_ids(self):
        seen = node(FIELD_DOM + module("statso-core.js") + r"""
const box = field('box');
window.Statso.core.flagFields('e', [box]);
process.stdout.write(JSON.stringify(box.attrs));
""")
        self.assertEqual(seen, {"aria-describedby": "e", "aria-invalid": "true", "data-error-flag": "e"})

    def test_every_tool_error_line_flags_the_fields_it_is_about(self):
        errors = re.findall(r'id="([A-Za-z0-9-]+-error)"[^>]*role="alert"', HTML)
        # the travel report and the rental-agreement tool have a line per group of fields (the expense rows by key)
        keys = ["flight", "insurance", "lodging7", "lodging90", "lodgingAll", "perDiem", "car", "transport", "phone", "gifts",
                "hosting", "other", "education"]
        grouped = {"tt-error", "tt-business-error", "tt-lodging-days-error"} | {"tt-%s-error" % key for key in keys} | {
            "tr-error", "tr-contract-error", "tr-base-index-error", "tr-vat-error", "tr-export-error"}
        self.assertEqual(sorted(errors), sorted([
            "chart-range-error", "calc-error", "mc-error", "ti-error", "tf-error", "th-error",
            "trh-error", "fxh-error"] + sorted(grouped)))
        sources = {path.name: path.read_text(encoding="utf-8") for path in (ROOT / "assets").glob("statso-*.js")}
        joined = "\n".join(sources.values())
        for error in errors:
            if error in grouped:
                # written by one helper per tool that flags the fields of each line; the line is named in the tool's list
                source = sources["statso-travel.js" if error.startswith("tt-") else "statso-rent.js"]
                self.assertTrue(re.search(r"Statso\.core\.flagFields\((line|id|target), ", source), error)
                self.assertTrue("'" + error + "'" in source or (re.fullmatch(r"tt-[A-Za-z0-9]+-error", error)
                                and "'tt-' + key + '-error'" in source), error + " is not in the tool's list of lines")
                continue
            wired = re.search(r"(flagFields|showError)\(\s*'" + error + "'", joined)
            self.assertTrue(wired, error + " is announced but no field is marked invalid for it")
        # the shared helpers: the tools module passes the id through, so each id above reaches flagFields
        self.assertIn("Statso.core.flagFields(errorId, fields || [])", sources["statso-tools.js"])

    def test_alert_text_is_not_written_around_the_helpers(self):
        # a message written straight to the line would leave the previous message's fields flagged
        for name, ids in {"statso-calculator.js": ["calc-error"], "statso-tools.js": ["ti-error", "tf-error", "th-error"],
                          "statso-ratehistory.js": ["trh-error"], "statso-rent.js": ["tr-error"],
                          "statso-travel.js": ["tt-error"]}.items():
            source = (ROOT / "assets" / name).read_text(encoding="utf-8")
            for error in ids:
                direct = re.findall(r"(?:el|getElementById)\('" + error + r"'\)\)?\.textContent\s*=", source)
                # one direct write per module: the helper itself
                self.assertLessEqual(len(direct), 1, name + " writes " + error + " directly")


class GuideNameTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.rendered = node(GUIDE_DOM + "".join(module(n) for n in (
            "statso-core.js", "statso-guide-art.js", "statso-guides.js", "statso-mcode.js")) + r"""
const S = window.Statso, out = {};
for (const site of ['he', 'en']) {
  S.i18n = {current: () => site, onChange() {}};
  for (const platform of ['mac', 'win']) for (const method of ['power', 'manual', 'webservice']) {
    Object.assign(S.guides.state, {platform, method});
    S.guides.renderExcelGuide();
    out[[site, platform, method].join('/')] = host.innerHTML;
  }
}
out.cpi = S.guideArt.render('timeline-publication', {lang: 'he', platform: 'win'});
out.descriptions = S.guideArt.descriptions;
process.stdout.write(JSON.stringify(out));
""")

    def test_guide_step_markers_have_readable_white_numbers(self):
        def luminance(color):
            channels = [int(color[i:i + 2], 16) / 255 for i in (1, 3, 5)]
            linear = [v / 12.92 if v <= 0.04045 else ((v + 0.055) / 1.055) ** 2.4 for v in channels]
            return sum(v * weight for v, weight in zip(linear, (0.2126, 0.7152, 0.0722)))

        count = 0
        for key, html in self.rendered.items():
            if key == "descriptions":
                continue
            for svg in re.findall(r'<svg\b.*?</svg>', html, re.S):
                if 'class="marker"' not in svg:
                    continue
                count += 1
                with self.subTest(guide=key, svg=count):
                    color = re.search(r'\.marker\{fill:(#[0-9a-f]{6})\}', svg).group(1)
                    self.assertEqual(color, "#c2410c")
                    self.assertIn('.marker-text{fill:#fff;', svg)
                    self.assertGreaterEqual((luminance("#ffffff") + 0.05) / (luminance(color) + 0.05), 4.5)
                    self.assertIn('.highlight{fill:#dbeafe;fill-opacity:.5;stroke:#f97316;stroke-width:3}', svg)
        self.assertGreater(count, 0)

    def test_column_labels_stay_in_their_cells_and_clear_of_the_step_marker(self):
        # An RTL svg ends a start-anchored label at its x, so a Latin column name hung out of its cell under the orange
        # frame, and the cell-formula marker sat on the "rate" label (both measured below 4.5:1 in 2.0.8).
        labels = 0
        for key, html in self.rendered.items():
            if key == "descriptions":
                continue
            for svg in re.findall(r'<svg\b.*?</svg>', html, re.S):
                markers = [tuple(map(int, m)) for m in re.findall(r'<circle cx="(\d+)" cy="(\d+)" r="(\d+)" class="marker"/>', svg)]
                ends_at_x = 'direction="rtl"' in svg and '.tiny{direction:ltr;unicode-bidi:embed}' not in svg
                for x, y, label in re.findall(r'<text x="(\d+)" y="(\d+)" class="tiny">([^<]*)</text>', svg):
                    x, y = int(x), int(y)
                    width = len(label) * 0.65 * 11  # a generous Arial 11px width
                    left, right = (x - width, x) if ends_at_x else (x, x + width)
                    column = (x - 34) / 92
                    labels += 1
                    with self.subTest(guide=key, label=label, x=x):
                        self.assertEqual(column, int(column))
                        self.assertGreaterEqual(left, 24 + 92 * column)
                        self.assertLessEqual(right, 116 + 92 * column)
                        for cx, cy, r in markers:
                            self.assertFalse(left < cx + r and right > cx - r and y - 9 < cy + r and y + 3 > cy - r, (cx, cy))
        self.assertGreater(labels, 0)

    def test_pictures_are_described_in_words_never_by_their_internal_id(self):
        id_like = re.compile(r"^[a-z]+(-[a-z]+)+$")
        labels = []
        for key, html in self.rendered.items():
            if key == "descriptions":
                continue
            labels += re.findall(r'<svg class="guide-svg[^>]*role="img" aria-label="([^"]*)"', html)
        self.assertTrue(labels)
        descriptions = set(self.rendered["descriptions"].values())
        for label in labels:
            self.assertFalse(id_like.match(label), label)
            self.assertIn(label.replace("&quot;", '"'), descriptions)
        self.assertNotIn("cell-formula", self.rendered["cpi"])
        self.assertIn(self.rendered["descriptions"]["timeline-publication"], self.rendered["cpi"])

    def test_every_drawn_archetype_has_a_description_with_an_english_version(self):
        art = (ROOT / "assets/statso-guide-art.js").read_text(encoding="utf-8")
        drawn = set(re.findall(r"archetype === '([a-z-]+)'", art))
        self.assertEqual(drawn, set(self.rendered["descriptions"]))
        keys = dictionary_keys()
        for text in self.rendered["descriptions"].values():
            self.assertIn(text, keys)
        self.assertIn("איור", keys)

    def test_copy_buttons_on_one_page_never_share_a_name(self):
        for key, html in self.rendered.items():
            if key in ("descriptions", "cpi"):
                continue
            names = []
            for attrs, text in re.findall(r'<button class="copy-url"([^>]*)>([^<]*)</button>', html):
                label = re.search(r' aria-label="([^"]*)"', attrs)
                name = label.group(1) if label else text
                if label:
                    self.assertTrue(name.startswith(text), name)  # label in name: the visible word comes first
                names.append((name, re.search(r'data-url="([^"]*)"', attrs).group(1) if "data-url" in attrs else None))
            # two buttons may share a name only when they copy the very same thing
            by_name = {}
            for name, url in names:
                by_name.setdefault(name, set()).add(url)
            for name, urls in by_name.items():
                self.assertEqual(len(urls), 1, key + ": '" + name + "' copies " + str(urls))

    def test_webservice_guide_tells_its_two_copy_buttons_apart(self):
        html = self.rendered["he/win/webservice"]
        labels = re.findall(r'<button class="copy-url"[^>]* aria-label="([^"]*)"', html)
        self.assertEqual(len(labels), len(set(labels)))
        self.assertGreaterEqual(len(labels), 2)
        keys = dictionary_keys()
        for label in labels:
            self.assertIn(label, keys)


class BackLinkTests(unittest.TestCase):
    def test_the_arrow_in_a_back_link_is_decoration_not_part_of_its_name(self):
        links = re.findall(r'<a class="(?:tool-back|info-back|guide-back)"[^>]*>(.*?)</a>', HTML)
        self.assertGreaterEqual(len(links), 13)
        for body in links:
            self.assertTrue(body.startswith('<span class="back-arrow" aria-hidden="true">←</span> '), body)
        # the glyph must not survive outside that span (it would be read as "left arrow")
        self.assertNotRegex(HTML, r'<a [^>]*>\s*←')
        keys = dictionary_keys()
        for text in ("לכל הכלים", "חזרה לעמוד הבית", "חזרה לכל המדריכים"):
            self.assertIn(text, keys)
        for old in ("← לכל הכלים", "← חזרה לעמוד הבית", "← חזרה לכל המדריכים"):
            self.assertNotIn(old, keys)


class TextSizeLayoutTests(unittest.TestCase):
    # Found with 200% text at 305-1024px: the header pushed the language switcher off the unreachable side of an RTL
    # page and the fourth home card left the screen. Each rule lets content move to a new row or word-break instead.
    def rule(self, selector):
        match = re.search(r"(?m)^" + re.escape(selector) + r" \{([^}]*)\}", CSS)
        self.assertTrue(match, selector)
        return match.group(1)

    def test_header_wraps_instead_of_overflowing(self):
        self.assertIn("flex-wrap: wrap", self.rule(".header-inner"))
        self.assertIn("flex-wrap: wrap", self.rule(".site-nav"))
        self.assertIn("flex-wrap: wrap", self.rule(".brand-group"))
        self.assertNotIn("nowrap", self.rule(".lang-button"))

    def test_nav_item_widths_grow_with_the_text(self):
        self.assertIn("width: 8rem", self.rule(".nav-item-stacked"))
        self.assertIn("width: 7rem", CSS)
        self.assertIn("width: 6.5rem", CSS)
        self.assertNotRegex(CSS, r"\.nav-item-stacked \{[^}]*width: \d+px")

    def test_home_cards_wrap_by_the_room_their_text_needs(self):
        self.assertIn("display: flex; flex-wrap: wrap", self.rule(".kpi-grid"))
        self.assertRegex(self.rule(".kpi-grid > .kpi-card"), r"flex: 1 1 max\(12\.5rem, calc\(25% - 11px\)\)")
        self.assertIn("min-width: 0", self.rule(".kpi-grid > .kpi-card"))
        self.assertIn("flex-wrap: wrap", self.rule(".kpi-pair"))
        self.assertIn("flex-basis: max(12.5rem, calc(50% - 8px))", re.search(r"@media \(max-width: 900px\) \{[^@]*\}", CSS).group(0))
        self.assertIn(".kpi-grid > .kpi-card { flex-basis: 100%; }", re.search(r"@media \(max-width: 600px\) \{.*", CSS).group(0))

    def test_long_words_and_links_break_instead_of_widening_the_page(self):
        self.assertIn("overflow-wrap: break-word", self.rule("h1, h2, h3, h4"))
        self.assertIn("overflow-wrap: anywhere", self.rule(".calc-result strong"))
        self.assertNotIn("nowrap", self.rule(".footer-links a"))
        self.assertNotIn(".fxh-currency { white-space: nowrap", CSS)
        self.assertIn("overflow-wrap: anywhere", self.rule(".prose-guide"))
        self.assertNotRegex(self.rule(".guide-pill"), "nowrap")


if __name__ == "__main__":
    unittest.main()
