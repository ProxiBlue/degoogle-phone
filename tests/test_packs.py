import sys
import tempfile
import unittest
import zipfile
import re
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]/'scripts'))
import pack_skills


class Packages(unittest.TestCase):
    def test_standalone_archives(self):
        with tempfile.TemporaryDirectory() as folder:
            output = Path(folder)
            pack_skills.build(output)
            packs = list(output.glob('*.zip'))
            self.assertEqual(len(packs),8)
            for path in packs:
                with zipfile.ZipFile(path) as z:
                    self.assertIsNone(z.testzip())
                    self.assertTrue(all(n.startswith(path.stem+'/') and '..' not in n for n in z.namelist()))
                    z.extractall(output)
                base = output/path.stem
                self.assertIn('name: '+path.stem+'\n',(base/'SKILL.md').read_text())
                for md in base.rglob('*.md'):
                    for ref in re.findall(r'\]\(([^)#]+)',md.read_text()):
                        if not ref.startswith('https://'):
                            self.assertTrue((md.parent/ref).is_file(),ref)

    def test_hosted_options_ship_without_tracking(self):
        text = (Path(pack_skills.ROOT)/'references/services.md').read_text(encoding='utf-8')
        for need in ('## Photos', '## Files', '## Contacts and calendar', '## Mail'):
            self.assertIn(need, text)
        self.assertIn('Never create an account', text)
        for link in re.findall(r'\]\((https://[^)]+)', text):
            self.assertNotRegex(link, r'[?&](utm_|ref=|aff|partner|via=)')
        with tempfile.TemporaryDirectory() as folder:
            output = Path(folder)
            pack_skills.build(output)
            for name in ('degoogle-phone', 'degoogle-immich', 'degoogle-nextcloud'):
                with zipfile.ZipFile(output/(name+'.zip')) as z:
                    names = z.namelist()
                    self.assertEqual(names.count(name+'/references/services.md'), 1)
                    self.assertEqual(len(names), len(set(names)))
