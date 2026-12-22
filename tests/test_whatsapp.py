import sys
import unittest
import tempfile
from pathlib import Path
from email import policy, message_from_bytes

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'scripts'))
import whatsapp_snapshot as snap
from whatsapp_reader import build


class WhatsAppTests(unittest.TestCase):
    def test_roundtrip(self):
        files = {'Databases/msgstore.db.crypt14': b'abc', 'Backups/test.db.crypt14': b'def'}
        def shell(cmd):
            if cmd.startswith('find '):
                return '\n'.join(files).encode()
            if cmd.startswith('stat '):
                return b'3'
            return files[cmd.split()[-1]]
        blob = snap.archive(snap.collect(shell))
        snap.verify(blob, blob, files)
        with self.assertRaises(ValueError):
            snap.verify(blob, blob[:-1], files)
        self.assertFalse(snap.valid('Backups/../escape.crypt14'))
        self.assertFalse(snap.valid('Backups/chat.txt'))
        del files['Databases/msgstore.db.crypt14']
        with self.assertRaises(ValueError):
            snap.collect(shell)

    def test_safe_exports(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            text = '🙂 </pre><script>alert(1)</script>'
            (root/'test.txt').write_text(text, encoding='utf-8')
            out = root/'reader'
            build(root, out)
            html = (out/'index.html').read_text(encoding='utf-8')
            self.assertNotIn(text, html)
            self.assertIn('&lt;script&gt;', html)
            msg = message_from_bytes((out/'chat-0001.eml').read_bytes(), policy=policy.default)
            self.assertEqual(msg.get_content().strip(), text)
            self.assertIsNone(msg['To'])
            with self.assertRaises(FileExistsError):
                build(root, out)
