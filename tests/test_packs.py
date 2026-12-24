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
            self.assertEqual(len(packs),9)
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

    def test_shows_guide_ships_with_its_script_and_no_private_detail(self):
        text = (Path(pack_skills.ROOT)/'references/apps/shows.md').read_text(encoding='utf-8')
        for need in ('## Routes', '## Home library parts', '## Where Nextcloud fits', '## Limits',
                     'https://www.youtube.com/static?template=terms', 'Only the owner cancels'):
            self.assertIn(need, text)
        self.assertNotRegex(text, r'\b(10|192\.168|172\.(1[6-9]|2\d|3[01]))\.\d+\.\d+')
        for link in re.findall(r'\]\((https://[^)]+)', text):
            self.assertNotRegex(link, r'[?&](utm_|ref=|aff|partner|via=)')
        with tempfile.TemporaryDirectory() as folder:
            output = Path(folder)
            pack_skills.build(output)
            for name in ('degoogle-phone', 'degoogle-shows'):
                with zipfile.ZipFile(output/(name+'.zip')) as z:
                    names = z.namelist()
                    self.assertEqual(names.count(name+'/scripts/shows.py'), 1)
                    self.assertEqual(len(names), len(set(names)))
            with zipfile.ZipFile(output/'degoogle-shows.zip') as z:
                self.assertIn('python3 scripts/shows.py', z.read('degoogle-shows/SKILL.md').decode())

    def test_shows_walkthrough_ships_with_its_images_and_no_private_detail(self):
        root = Path(pack_skills.ROOT)
        text = (root/'docs/setup-shows.md').read_text(encoding='utf-8')
        images = re.findall(r'!\[[^\]]+\]\((images/[^)]+)\)', text)
        self.assertEqual(len(images), 3)
        for need in ('https://www.youtube.com/static?template=terms', 'Only you cancel', '## Not checked',
                     '## Change or undo'):
            self.assertIn(need, text)
        self.assertNotRegex(text, r'\b(10|192\.168|172\.(1[6-9]|2\d|3[01]))\.\d+\.\d+')
        for link in re.findall(r'\]\((https://[^)]+)', text):
            self.assertNotRegex(link, r'[?&](utm_|ref=|aff|partner|via=)')
        for image in images:
            self.assertEqual((root/'docs'/image).read_bytes()[:8], b'\x89PNG\r\n\x1a\n')
        guide = (root/'references/apps/shows.md').read_text(encoding='utf-8')
        self.assertIn('](../../docs/setup-shows.md)', guide)
        with tempfile.TemporaryDirectory() as folder:
            output = Path(folder)
            pack_skills.build(output)
            for name in ('degoogle-phone', 'degoogle-shows'):
                with zipfile.ZipFile(output/(name+'.zip')) as z:
                    names = z.namelist()
                    for path in ['docs/setup-shows.md']+['docs/'+i for i in images]:
                        self.assertEqual(names.count(name+'/'+path), 1)
                    self.assertEqual(z.read(name+'/docs/'+images[0]), (root/'docs'/images[0]).read_bytes())
            with zipfile.ZipFile(output/'degoogle-shows.zip') as z:
                self.assertIn('](docs/setup-shows.md)', z.read('degoogle-shows/SKILL.md').decode())
