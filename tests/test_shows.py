import contextlib
import csv
import io
import json
import sys
import tempfile
import unittest
import zipfile
from datetime import datetime, timezone
from pathlib import Path
from xml.etree import ElementTree

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT/'scripts'))
import shows

NOW = datetime(2026, 12, 24, tzinfo=timezone.utc)
BASE = 'Takeout/YouTube and YouTube Music/'


def play(name, ident, when, **extra):
    item = dict(header='YouTube', title='Watched something', time=when, products=['YouTube'])
    if name:
        item['subtitles'] = [dict(name=name, url='https://www.youtube.com/channel/'+ident)]
    item.update(extra)
    return item


HISTORY = [
    play('Space Hour', 'UCspace', '2026-12-01T10:00:00.123Z'),
    play('Space Hour', 'UCspace', '2026-11-01T10:00:00Z'),
    play('Space Hour', 'UCspace', '2023-05-01T10:00:00.000Z'),
    play('Late Desk', 'UClate', '2024-02-01T10:00:00.000Z'),
    play('Some Advert', 'UCad', '2026-12-02T10:00:00.000Z', details=[dict(name='From Google Ads')]),
    play('A Band', 'UCband', '2026-12-03T10:00:00.000Z', header='YouTube Music', products=['YouTube Music']),
    play(None, '', '2026-12-04T10:00:00.000Z'),
]
SUBSCRIPTIONS = ('Channel Id,Channel Url,Channel Title\n'
                 'UClate,http://www.youtube.com/channel/UClate,Late Desk\n'
                 'UCquiet,http://www.youtube.com/channel/UCquiet,"Quiet & Co"\n')


def export(folder, history=HISTORY, name='history/watch-history.json'):
    path = Path(folder)/'takeout.zip'
    with zipfile.ZipFile(path, 'w') as z:
        z.writestr(BASE+name, json.dumps(history) if name.endswith('.json') else '<html></html>')
        z.writestr(BASE+'subscriptions/subscriptions.csv', SUBSCRIPTIONS)
    return path


def run(*argv):
    out, err = io.StringIO(), io.StringIO()
    with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
        code = shows.main([str(a) for a in argv])
    return code, out.getvalue(), err.getvalue()


class Shows(unittest.TestCase):
    def test_tally_counts_channels_and_leaves_out_adverts_and_music(self):
        with tempfile.TemporaryDirectory() as folder:
            result = shows.tally(*shows.load(export(folder)), months=12, now=NOW)
        rows = {r['name']: r for r in result['rows']}
        self.assertEqual((rows['Space Hour']['plays'], rows['Space Hour']['recent']), (3, 2))
        self.assertEqual((rows['Late Desk']['plays'], rows['Late Desk']['recent']), (1, 0))
        self.assertTrue(rows['Late Desk']['subscribed'])
        self.assertFalse(rows['Space Hour']['subscribed'])
        self.assertEqual(rows['Quiet & Co']['plays'], 0)
        self.assertNotIn('Some Advert', rows)
        self.assertNotIn('A Band', rows)
        self.assertEqual(result['skipped'], {'adverts': 1, 'music': 1, 'no channel': 1})
        self.assertEqual(result['rows'][0]['name'], 'Space Hour')
        self.assertEqual(result['years'], {2023: 1, 2024: 1, 2026: 3})

    def test_unpacked_folder_reads_the_same(self):
        with tempfile.TemporaryDirectory() as folder:
            with zipfile.ZipFile(export(folder)) as z:
                z.extractall(Path(folder)/'unpacked')
            result = shows.tally(*shows.load(Path(folder)/'unpacked'), now=NOW)
        self.assertEqual(len(result['rows']), 3)

    def test_writes_private_files_and_a_valid_feed_list(self):
        with tempfile.TemporaryDirectory() as folder:
            out = Path(folder)/'private'
            code, text, _ = run(export(folder), '--out', out, '--feeds')
            self.assertEqual(code, 0)
            self.assertIn('Recent history is thin', text)
            self.assertEqual(out.stat().st_mode & 0o777, 0o700)
            for name in ('channels.csv', 'feeds.opml'):
                self.assertEqual((out/name).stat().st_mode & 0o777, 0o600)
            with (out/'channels.csv').open(newline='') as f:
                table = list(csv.reader(f))
            self.assertEqual(table[0][:4], ['Channel', 'Past 12 months', 'All recorded plays', 'Subscribed at export'])
            self.assertEqual(len(table), 4)
            feeds = ElementTree.parse(out/'feeds.opml').findall('.//outline')
            self.assertEqual({o.get('text') for o in feeds}, {'Space Hour', 'Late Desk', 'Quiet & Co'})
            self.assertTrue(all(o.get('xmlUrl').startswith(shows.FEED+'UC') for o in feeds))

    def test_refuses_to_write_inside_a_repository(self):
        with tempfile.TemporaryDirectory() as folder:
            (Path(folder)/'repo'/'.git').mkdir(parents=True)
            code, _, err = run(export(folder), '--out', Path(folder)/'repo'/'data')
            self.assertEqual(code, 2)
            self.assertIn('inside a git repository', err)
            self.assertFalse((Path(folder)/'repo'/'data').exists())
        with self.assertRaises(shows.ExportError):
            shows.private_folder(ROOT/'private-data')
        self.assertFalse((ROOT/'private-data').exists())

    def test_html_history_and_missing_out_folder_explain_the_fix(self):
        with tempfile.TemporaryDirectory() as folder:
            code, _, err = run(export(folder, name='history/watch-history.html'))
            self.assertEqual(code, 2)
            self.assertIn('choose JSON', err)
            code, _, err = run(export(folder), '--feeds')
            self.assertEqual(code, 2)
            self.assertIn('--feeds needs --out', err)

    def test_script_stays_offline(self):
        source = (ROOT/'scripts'/'shows.py').read_text(encoding='utf-8')
        for module in ('urllib', 'socket', 'http.client', 'requests', 'subprocess'):
            self.assertNotIn(module, source)


if __name__ == '__main__':
    unittest.main()
