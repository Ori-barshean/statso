"""Source contracts for the oStat name and brand mark: old-name guard, tile logo, favicons, export names."""
from pathlib import Path
from urllib.parse import unquote
import re
import shutil
import struct
import subprocess
import unittest

from tests.test_design_apple_source import rules, values
from tests.test_design_foundations_source import rule

ROOT = Path(__file__).resolve().parent.parent
OLD = 'stat' + 'so'  # never spelled out, so this file does not trip its own guard
FORCED = ('@media (forced-colors: active)',)
HTML = (ROOT / 'index.html').read_text(encoding='utf-8')
CSS = (ROOT / 'assets/ostat.css').read_text(encoding='utf-8')
IMAGES = ROOT / 'assets/images'
# (file, text that stays as written): the OneDrive backup folder (CLAUDE.md section 8) and the external GoatCounter site name
ALLOWED = (
    ('CLAUDE.md', 'OneDrive-אישי/projects/backup/' + OLD + '/'),
    ('assets/ostat-visits.js', "GOATCOUNTER_CODE = '" + OLD + "'"),
)
# the GitHub repository keeps its name, so the public addresses (repository slug and Pages path) stay as they were
ADDRESSES = ('Ori-barshean/' + OLD, '/' + OLD + '/')
HAS_GIT = shutil.which('git') is not None and (ROOT / '.git').exists()


def tracked():
    raw = subprocess.run(['git', 'ls-files', '-z'], cwd=ROOT, check=True, capture_output=True).stdout
    return [p for p in raw.decode('utf-8').split('\0') if p]


def mark_background():
    return values(rule('.brand-mark'), 'background')


@unittest.skipUnless(HAS_GIT, 'needs a git checkout')
class OldNameGuardTests(unittest.TestCase):
    def test_no_tracked_path_carries_the_old_name(self):
        self.assertEqual([p for p in tracked() if OLD in p.lower()], [])

    def test_no_tracked_text_file_carries_the_old_name_outside_the_allow_list(self):
        allowed = {}
        for name, text in ALLOWED:
            allowed.setdefault(name, []).append(text)
        for path in tracked():
            file = ROOT / path
            if not file.is_file():
                continue
            raw = file.read_bytes()
            if b'\0' in raw:
                continue
            text = raw.decode('utf-8', errors='replace')
            for keep in allowed.get(path, []) + list(ADDRESSES):
                text = text.replace(keep, '')
            with self.subTest(path=path):
                self.assertNotIn(OLD, text.lower())

    def test_no_tracked_text_file_points_at_a_repository_or_pages_path_that_does_not_exist(self):
        wrong = ('Ori-barshean/' + 'ostat', 'github.io/' + 'ostat', '/' + 'ostat/main/')
        for path in tracked():
            file = ROOT / path
            if not file.is_file():
                continue
            raw = file.read_bytes()
            if b'\0' in raw:
                continue
            text = raw.decode('utf-8', errors='replace')
            for bad in wrong:
                with self.subTest(path=path, bad=bad):
                    self.assertNotIn(bad, text)

    def test_each_allow_list_entry_is_still_present(self):
        for name, text in ALLOWED:
            with self.subTest(name=name):
                self.assertIn(text, (ROOT / name).read_text(encoding='utf-8'))

    def test_the_goatcounter_name_is_marked_as_an_external_account(self):
        visits = (ROOT / 'assets/ostat-visits.js').read_text(encoding='utf-8')
        self.assertRegex(visits, r"// GOATCOUNTER_CODE is the external GoatCounter site name[^\n]*\n\s*var GOATCOUNTER_CODE")


class BrandTests(unittest.TestCase):
    def test_home_link_is_the_empty_mark_then_the_visible_name_and_its_label_starts_with_it(self):
        match = re.search(r'<a class="brand" href="#/" aria-label="([^"]+)">'
                          r'<span class="brand-mark" aria-hidden="true"></span><span>oStat</span></a>', HTML)
        self.assertIsNotNone(match)
        self.assertTrue(match.group(1).startswith('oStat '))
        self.assertIn("'oStat — דף הבית': 'oStat — home'", (ROOT / 'assets/ostat-lang-en.js').read_text(encoding='utf-8'))

    def test_titles_use_the_brand_spelling(self):
        self.assertIn('<title>oStat — ', HTML)
        self.assertIn('— oStat</title>', (ROOT / '404.html').read_text(encoding='utf-8'))

    def test_the_three_marks_are_empty_decorative_spans(self):
        self.assertEqual(len(re.findall(r'<span class="brand-mark"', HTML)), 3)
        self.assertEqual(HTML.count('<span class="brand-mark" aria-hidden="true"></span>'), 3)

    def test_the_mark_is_a_tile_with_a_white_shape_and_no_generated_text(self):
        self.assertEqual([sel for sel, _, _, _ in rules(CSS) if '.brand-mark::' in sel], [])
        for selector in ('.brand-mark', '.kpi-brand .brand-mark'):
            with self.subTest(selector=selector):
                body = rule(selector)
                self.assertEqual(values(body, 'content'), [])
                self.assertEqual(values(body, 'border-radius'), ['28%'])
                self.assertNotRegex(body, r'mask|font|place-items|color:')
        self.assertEqual((values(rule('.brand-mark'), 'width'), values(rule('.brand-mark'), 'height')), (['31px'], ['31px']))
        self.assertEqual((values(rule('.kpi-brand .brand-mark'), 'width'), values(rule('.kpi-brand .brand-mark'), 'height')),
                         (['38px'], ['38px']))
        self.assertRegex(mark_background()[0],
                         r'^url\("data:image/svg\+xml,[^"]+"\) center / 100% 100% no-repeat, '
                         r'linear-gradient\(145deg, var\(--blue\), var\(--cyan\)\)$')

    def test_the_data_uri_is_plain_and_safe_for_the_offline_build(self):
        uri = re.match(r'url\("([^"]+)"\)', mark_background()[0]).group(1)
        for bad in (';', '{', '}', '#', '<', '>', 'assets/images/', '</style', '<!--', '-->'):
            with self.subTest(bad=bad):
                self.assertNotIn(bad, uri)
        svg = unquote(uri)
        self.assertIn("fill='white'", svg)
        self.assertNotRegex(svg, r'<(text|image|script)')

    def test_forced_colors_keeps_the_authored_tile_and_shape(self):
        body = rule('.brand-mark', FORCED)
        self.assertEqual(values(body, 'forced-color-adjust'), ['none'])

    def test_css_and_favicon_draw_the_same_white_shape(self):
        uri = re.match(r'url\("data:image/svg\+xml,([^"]+)"\)', mark_background()[0]).group(1)
        css_svg = unquote(uri)
        favicon = (IMAGES / 'favicon.svg').read_text(encoding='utf-8')
        css_d, ico_d = re.search(r"\bd='([^']+)'", css_svg).group(1), re.search(r'\bd="([^"]+)"', favicon).group(1)
        self.assertEqual(css_d, ico_d)
        self.assertEqual(re.search(r"transform='([^']+)'", css_svg).group(1), re.search(r'transform="([^"]+)"', favicon).group(1))
        self.assertEqual(css_d.count('M'), 5)  # ring + block, hole, three bars: even-odd needs them not to overlap

    def test_favicon_files_exist_at_their_sizes_and_are_linked(self):
        self.assertNotRegex((IMAGES / 'favicon.svg').read_text(encoding='utf-8'), r'<(text|image)')
        for name, size in (('favicon-16.png', 16), ('favicon-32.png', 32), ('apple-touch-icon.png', 180)):
            with self.subTest(name=name):
                data = (IMAGES / name).read_bytes()
                self.assertEqual(data[:8], b'\x89PNG\r\n\x1a\n')
                self.assertEqual(struct.unpack('>II', data[16:24]), (size, size))
                self.assertIn(f'href="assets/images/{name}"', HTML)
        self.assertIn('href="assets/images/favicon.svg"', HTML)

    def test_every_workbook_export_name_starts_with_the_brand(self):
        names = [n for js in sorted((ROOT / 'assets').glob('ostat-*.js'))
                 for n in re.findall(r"downloadWorkbook\('([^']*)'", js.read_text(encoding='utf-8'))]
        self.assertEqual(names, ['ostat-'] * 6)


if __name__ == '__main__':
    unittest.main()
