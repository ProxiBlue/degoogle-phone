"""'How de-Googled are you?' score from an observed snapshot. No device access, no private data out.

The score measures device configuration only. It is not a measure of network traffic, and a
perfect score does not mean the phone never contacts Google or its maker.
"""
import csv
import json
from pathlib import Path
from urllib.parse import quote

REFERENCES = Path(__file__).resolve().parents[1] / 'references'
REPO = 'https://github.com/ProxiBlue/degoogle-phone'
LEADERBOARD = REPO + '/issues?q=is%3Aissue+is%3Aopen+label%3Aleaderboard'
CAMPAIGN = 'i-suspend-google'


def craft_link(medium, content=None):
    """Craft Ready link tagged with where the visitor came from. Only the link carries the tag;
    the skill itself never contacts any server."""
    tags = 'utm_source=degoogle-phone&utm_medium=%s&utm_campaign=%s' % (medium, CAMPAIGN)
    return 'https://craftready.store/?' + tags + ('&utm_content=' + content if content else '')


MADE_BY = ('Made by ProxiBlue', 'https://github.com/ProxiBlue',
           'Also from us: Craft Ready cut-file converters', craft_link('score-card'))
GOOGLE_ROLES = ('BROWSER', 'SMS', 'DIALER', 'ASSISTANT', 'WALLET')
MAKER_ACCOUNTS = {'samsung': ('com.osp.app.signin', 'com.samsung.android.mobileservice',
                              'com.samsung.android.coreapps', 'com.samsung.account.business'),
                  'oppo': ('com.oplus.account', 'com.heytap.account', 'com.oppo.usercenter'),
                  'oneplus': ('com.oplus.account', 'com.heytap.account', 'com.oneplus.account'),
                  'realme': ('com.oplus.account', 'com.heytap.account')}
MAKER_NAMES = {'samsung': 'Samsung', 'oppo': 'OPPO', 'oneplus': 'OnePlus', 'realme': 'realme'}
CONFIRMABLE = {'ads_privacy': 'Google ads privacy: ad ID deleted, topics and measurement off',
               'google_diagnostics': 'Google usage and diagnostics off',
               'maker_diagnostics': 'Maker diagnostics / experience programme off'}
BADGES = [(95, 'Off the Grid'), (80, 'Ghost Mode'), (60, 'De-Googled'), (40, 'Privacy Aware'),
          (20, 'First Steps'), (0, 'Google Native')]


def alternatives():
    with (REFERENCES / 'alternatives.csv').open(encoding='utf-8', newline='') as f:
        return {row['package']: row['category'] for row in csv.DictReader(f)}


def _ratio(installed, disabled, points):
    return points if not installed else points * len(disabled) / len(installed)


def compute(snap, google_tiers, maker_tiers, confirmed):
    """google_tiers / maker_tiers: package -> tier for google.csv and the maker's catalogue."""
    enabled, disabled = set(snap['enabled']), set(snap['disabled'])
    installed = enabled | disabled
    accounts = snap.get('accounts')
    roles = snap.get('roles', {})
    settings = snap.get('settings', {})
    maker = (snap.get('maker') or '').lower()
    parts = {}

    apps = {p for p, t in google_tiers.items() if t != 'protect'} & installed
    google_off = apps & disabled
    is_google = lambda h: any(x.startswith('com.google.') or x == 'com.android.chrome'
                              for x in h.split())
    alt = alternatives()
    categories = sorted({c for p, c in alt.items() if p in enabled})
    free_roles = sum(roles.get(r, 'unavailable') != 'unavailable' and not is_google(roles[r])
                     for r in GOOGLE_ROLES)
    parts['google'] = {
        'Google account removed': (30 if accounts is not None and not accounts.get('com.google') else 0, 30),
        'Google apps disabled (%d of %d)' % (len(google_off), len(apps)): (_ratio(apps, google_off, 25), 25),
        'Default apps not Google (%d of 5)' % free_roles: (4 * free_roles, 20),
        'Privacy settings': (2 * sum([settings.get('ble_scan_always_enabled') == '0',
                                      settings.get('wifi_scan_always_enabled') == '0',
                                      settings.get('private_dns_mode') == 'hostname',
                                      'ads_privacy' in confirmed,
                                      'google_diagnostics' in confirmed]), 10),
        'Replacement apps (%d categories)' % len(categories): (min(15, 1.5 * len(categories)), 15),
    }
    if maker_tiers:
        bloat = {p for p, t in maker_tiers.items() if t == 'optional after approval'
                 and not p.startswith('com.google.')} & installed
        bloat_off = bloat & disabled
        maker_accounts = [t for t in (accounts or {}) if t in MAKER_ACCOUNTS.get(maker, ())]
        parts['maker'] = {
            'Maker extras disabled (%d of %d)' % (len(bloat_off), len(bloat)): (_ratio(bloat, bloat_off, 60), 60),
            'Maker account removed': (25 if accounts is not None and not maker_accounts else 0, 25),
            'Maker diagnostics off': (15 if 'maker_diagnostics' in confirmed else 0, 15),
        }
    meters = {k: round(sum(v[0] for v in p.values())) for k, p in parts.items()}
    total = round((2 * meters['google'] + meters['maker']) / 3) if 'maker' in meters else meters['google']
    return dict(total=total, badge=next(b for n, b in BADGES if total >= n), meters=meters,
                parts={k: {n: [round(a, 1), m] for n, (a, m) in p.items()} for k, p in parts.items()},
                maker=MAKER_NAMES.get(maker, maker.title() or 'Unknown'),
                android=snap.get('android', '?'), date=snap['date'][:10],
                categories=categories, confirmed=sorted(confirmed))


def bar(value, width=20):
    full = round(width * value / 100)
    return '[' + '█' * full + '░' * (width - full) + '] %3d/100' % value


def terminal(result, previous=None):
    lines = ['How de-Googled are you?  %s  %s' % (bar(result['total']), result['badge'])]
    if previous is not None:
        delta = result['total'] - previous
        lines[0] += '  (%+d since last check)' % delta if delta else '  (no change)'
    lines.append('  De-Google        %s' % bar(result['meters']['google']))
    if 'maker' in result['meters']:
        lines.append('  De-%-13s %s' % (result['maker'], bar(result['meters']['maker'])))
    for meter, parts in result['parts'].items():
        for name, (got, most) in parts.items():
            lines.append('    %-40s %5s / %s' % (name, ('%g' % got), most))
    lines.append('Configuration score only. Play services kept by design never cost points. '
                 'It does not measure network traffic.')
    return '\n'.join(lines)


def share_payload(result):
    """Anonymous: score, maker, Android version, meter values and date. No model, serial or apps."""
    return {'v': 1, 'score': result['total'], 'badge': result['badge'], 'meters': result['meters'],
            'maker': result['maker'], 'android': result['android'], 'date': result['date']}


def share_text(result):
    meters = ' · '.join(['De-Google %d' % result['meters']['google']] +
                        (['De-%s %d' % (result['maker'], result['meters']['maker'])]
                         if 'maker' in result['meters'] else []))
    return ('My %s phone scores %d/100 on "How de-Googled are you?" (%s). %s. '
            'Point your AI at %s and try it.' % (result['maker'], result['total'], result['badge'],
                                                 meters, REPO))


def issue_link(result):
    body = ('Score submitted from the degoogle-phone skill. Posting this shows your GitHub username '
            'on the public leaderboard.\n\n```json degoogle-score\n%s\n```\n'
            % json.dumps(share_payload(result), sort_keys=True))
    title = '[score] %d/100 %s on %s' % (result['total'], result['badge'], result['maker'])
    return '%s/issues/new?template=leaderboard.md&title=%s&body=%s' % (REPO, quote(title), quote(body))


def card(result, esc):
    """HTML section for the local report. esc = html.escape."""
    def meter(label, value):
        return ('<div class="m"><div class="ml">%s <b>%d</b>/100</div><div class="mb"><i style="width:%d%%">'
                '</i></div></div>' % (esc(label), value, value))
    rows = ''.join('<tr><td>%s</td><td>%g / %d</td></tr>' % (esc(n), g, m)
                   for p in result['parts'].values() for n, (g, m) in p.items())
    meters = meter('De-Google', result['meters']['google'])
    if 'maker' in result['meters']:
        meters += meter('De-' + result['maker'], result['meters']['maker'])
    return ('<style>.score{border:2px solid #06796d;border-radius:12px;padding:1em 1.4em;margin:1.5em 0}'
            '.big{font-size:3em;font-weight:700;color:#06796d;line-height:1}.badge{font-size:1.3em;font-weight:600}'
            '.mb{background:#dfe9ec;border-radius:6px;height:14px;overflow:hidden}.mb i{display:block;height:100%%;'
            'background:#06796d}.m{margin:.6em 0}.share{background:#f2f6f7;padding:.8em;border-radius:8px;'
            'word-break:break-word}small{color:#4a6170}</style>'
            '<section class="score"><h2>How de-Googled are you?</h2>'
            '<div class="big">%d<span style="font-size:.4em">/100</span></div><div class="badge">%s</div>%s'
            '<table>%s</table><p><small>Configuration score only. Play services kept by design never cost '
            'points. It does not measure network traffic.</small></p>'
            '<h3>Share (optional)</h3><p class="share">%s</p>'
            '<p><a href="%s">Post to the public leaderboard</a> (opens GitHub; shows your username) · '
            '<a href="%s">View leaderboard</a></p>'
            '<p><small><a href="%s">%s</a> · <a href="%s">%s</a></small></p></section>'
            % (result['total'], esc(result['badge']), meters, rows, esc(share_text(result)),
               esc(issue_link(result)), LEADERBOARD, MADE_BY[1], MADE_BY[0], esc(MADE_BY[3]), MADE_BY[2]))
