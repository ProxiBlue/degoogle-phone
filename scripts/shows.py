"""Offline tally of the channels in a Google Takeout YouTube export. No network, no account."""
import argparse
import csv
import io
import json
import os
import sys
import zipfile
from collections import Counter
from datetime import datetime, timedelta, timezone
from pathlib import Path
from xml.sax.saxutils import quoteattr

FEED = 'https://www.youtube.com/feeds/videos.xml?channel_id='
HISTORY, SUBSCRIPTIONS = 'watch-history.json', 'subscriptions.csv'
THIN = 50


class ExportError(Exception):
    pass


def load(source):
    """Return (history records, subscription rows) from a Takeout zip or an unpacked folder."""
    source = Path(source).expanduser()
    if source.is_dir():
        files = {p.name: p for p in source.rglob('*') if p.is_file()}
        read = lambda name: files[name].read_bytes()
        names = set(files)
    elif zipfile.is_zipfile(source):
        archive = zipfile.ZipFile(source)
        members = {n.rsplit('/', 1)[-1]: n for n in archive.namelist()}
        read = lambda name: archive.read(members[name])
        names = set(members)
    else:
        raise ExportError('Give the Takeout zip file or the folder it was unpacked into.')
    if HISTORY not in names:
        if 'watch-history.html' in names:
            raise ExportError('This export holds the history as HTML. Export again and choose JSON '
                              'for the history format.')
        raise ExportError('No %s found. Export YouTube history from Google Takeout as JSON. '
                          'Takeout must be set to English for the file names to match.' % HISTORY)
    history = json.loads(read(HISTORY).decode('utf-8-sig'))
    rows = []
    if SUBSCRIPTIONS in names:
        rows = list(csv.reader(io.StringIO(read(SUBSCRIPTIONS).decode('utf-8-sig'))))[1:]
    return history, rows


def _when(value):
    try:
        return datetime.fromisoformat(value[:19]).replace(tzinfo=timezone.utc)
    except (TypeError, ValueError):
        return None


def tally(history, subscriptions, months=12, now=None):
    """Count plays per channel. Advert plays, YouTube Music and videos with no channel are left out."""
    now = now or datetime.now(timezone.utc)
    since = now - timedelta(days=round(months * 30.44))
    channels, years = {}, Counter()
    skipped = Counter()
    for item in history:
        if any(d.get('name') == 'From Google Ads' for d in item.get('details', [])):
            skipped['adverts'] += 1
            continue
        if 'YouTube Music' in item.get('products', []) or item.get('header') == 'YouTube Music':
            skipped['music'] += 1
            continue
        when = _when(item.get('time'))
        if when:
            years[when.year] += 1
        maker = (item.get('subtitles') or [{}])[0]
        name, url = maker.get('name'), maker.get('url', '')
        if not name:
            skipped['no channel'] += 1
            continue
        ident = url.rsplit('/channel/', 1)[1] if '/channel/' in url else ''
        row = channels.setdefault(ident or name, dict(name=name, id=ident, plays=0, recent=0,
                                                      last=None, subscribed=False))
        row['plays'] += 1
        if when:
            row['recent'] += when >= since
            row['last'] = max(row['last'] or when, when)
    for line in subscriptions:
        if len(line) < 3 or not line[0]:
            continue
        row = channels.setdefault(line[0], dict(name=line[2], id=line[0], plays=0, recent=0,
                                                last=None, subscribed=False))
        row['subscribed'] = True
    rows = sorted(channels.values(), key=lambda r: (-r['recent'], -r['plays'], r['name'].lower()))
    return dict(rows=rows, years=dict(sorted(years.items())), skipped=dict(skipped),
                recent=sum(r['recent'] for r in rows), months=months)


def feed_rows(rows, top):
    """Channels worth following: subscribed, watched twice or more lately, or in the all-time top."""
    leaders = {id(r) for r in sorted(rows, key=lambda r: -r['plays'])[:top]}
    return [r for r in rows if r['id'] and (r['subscribed'] or r['recent'] >= 2 or id(r) in leaders)]


def opml(rows):
    lines = ['<?xml version="1.0" encoding="UTF-8"?>', '<opml version="2.0">',
             '<head><title>Channels</title></head>', '<body>']
    for r in rows:
        lines.append('<outline type="rss" text=%s title=%s xmlUrl=%s htmlUrl=%s/>' % (
            quoteattr(r['name']), quoteattr(r['name']), quoteattr(FEED + r['id']),
            quoteattr('https://www.youtube.com/channel/' + r['id'])))
    return '\n'.join(lines + ['</body>', '</opml>', ''])


def private_folder(path):
    """Viewing habits are private. Refuse a folder inside a project repository.

    A repository at the home folder itself (dotfiles) is allowed: it does not track new files by default.
    """
    folder = Path(path).expanduser().resolve()
    for parent in [folder, *folder.parents]:
        if (parent / '.git').exists():
            if parent == Path.home().resolve():
                break
            raise ExportError('%s is inside a git repository. Choose a private folder outside it.' % folder)
    folder.mkdir(parents=True, exist_ok=True)
    os.chmod(folder, 0o700)
    return folder


def _write(path, text):
    with open(os.open(path, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o600), 'w',
              encoding='utf-8', newline='') as f:
        f.write(text)


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('export', help='Takeout zip or unpacked folder')
    parser.add_argument('--months', type=int, default=12, help='what counts as recent (default 12)')
    parser.add_argument('--top', type=int, default=25, help='channels to print (default 25)')
    parser.add_argument('--out', help='private folder for channels.csv, outside any repository')
    parser.add_argument('--feeds', action='store_true', help='also write feeds.opml (needs --out)')
    args = parser.parse_args(argv)
    try:
        if args.feeds and not args.out:
            raise ExportError('--feeds needs --out FOLDER.')
        result = tally(*load(args.export), months=args.months)
        folder = private_folder(args.out) if args.out else None
    except (ExportError, json.JSONDecodeError, zipfile.BadZipFile) as error:
        print('Error:', error, file=sys.stderr)
        return 2
    rows = result['rows']
    print('Channels: %d. Plays in the last %d months: %d. Plays by year: %s.' % (
        len(rows), args.months, result['recent'],
        ', '.join('%s %d' % kv for kv in result['years'].items()) or 'none'))
    if result['skipped']:
        print('Left out: ' + ', '.join('%d %s' % (n, k) for k, n in sorted(result['skipped'].items())) + '.')
    if result['recent'] < THIN:
        print('Recent history is thin. Watch history may be paused, or the TV may use another '
              'account. Ask the owner before trusting this list.')
    print('\n%-42s %6s %6s  %s' % ('Channel', 'Recent', 'All', 'Subscribed'))
    for r in rows[:args.top]:
        print('%-42s %6d %6d  %s' % (r['name'][:42], r['recent'], r['plays'], 'yes' if r['subscribed'] else ''))
    if folder:
        out = io.StringIO()
        sheet = csv.writer(out)
        sheet.writerow(['Channel', 'Past %d months' % args.months, 'All recorded plays',
                        'Subscribed at export', 'Last watched', 'Channel ID'])
        for r in rows:
            sheet.writerow([r['name'], r['recent'], r['plays'], r['subscribed'],
                            r['last'].date().isoformat() if r['last'] else '', r['id']])
        _write(folder / 'channels.csv', out.getvalue())
        print('\nWrote %s' % (folder / 'channels.csv'))
        if args.feeds:
            chosen = feed_rows(rows, args.top)
            _write(folder / 'feeds.opml', opml(chosen))
            print('Wrote %s (%d channels)' % (folder / 'feeds.opml', len(chosen)))
    return 0


if __name__ == '__main__':
    sys.exit(main())
