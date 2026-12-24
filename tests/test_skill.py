"""Offline tests. Never invoke an installed adb."""
import contextlib
import io
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'scripts'))
import phone
from check_export import inspect


class DeviceTests(unittest.TestCase):
    package = 'com.samsung.android.app.tips'

    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.folder = Path(tmp.name) / 'device'
        self.serial = 'DUMMY-A'
        self.owner = '0'
        self.role = ''
        self.build = 'demo'
        self.mode = 0
        self.maker = 'samsung'
        self.settings = {'ble_scan_always_enabled': '1'}
        self.writes = []
        self.disconnect = False
        self.refuse = False
        self.hidden = False
        original_umask = phone.os.umask(0o077)
        self.addCleanup(phone.os.umask, original_umask)
        mock = patch.object(phone, 'shell', self.shell)
        mock.start()
        self.addCleanup(mock.stop)
        self.invoke('audit')

    def shell(self, *args):
        cmd = ' '.join(args)
        fields = {'getprop ro.serialno': self.serial, 'am get-current-user': self.owner,
                  'getprop ro.product.model': 'Demo', 'getprop ro.build.fingerprint': self.build,
                  'getprop ro.product.manufacturer': self.maker,
                  'getprop ro.build.version.release': '16'}
        if cmd == 'dumpsys account':
            return ('User UserInfo{0:Owner Name:13}:\n  Accounts: 2\n'
                    '    Account {name=secret@example.com, type=com.google}\n'
                    '    Account {name=Owner, type=com.osp.app.signin}\n'
                    'User UserInfo{10:Work:30}:\n    Account {name=w, type=com.work}\n')
        if cmd in fields:
            return fields[cmd]
        if cmd.startswith('cmd role'):
            return self.role
        if cmd.startswith('settings get'):
            return self.settings.get(args[3], 'null')
        if cmd.startswith(('settings put', 'settings delete')):
            self.writes.append(cmd)
            if args[1] == 'put':
                self.settings[args[3]] = args[4]
            else:
                self.settings.pop(args[3], None)
            return ''
        if cmd == 'dumpsys usagestats':
            return ('package=%s totalTimeUsed="00:05" lastTimeUsed="2026-12-01 10:00:00"\n'
                    'package=%s totalTimeUsed="00:00" lastTimeUsed="1970-01-01 08:00:00" '
                    'totalTimeVisible="00:09" lastTimeVisible="2026-12-19 09:20:21"\n'
                    '    yearly stats files: 2\n      1="2025-09-25 17:44:18"\n'
                    '      2="2026-09-26 01:20:54"\n') % (self.package, self.package)
        if cmd.startswith('dumpsys package'):
            text = f'Packages:\n  Package [x]:\n    User 0: installed=true enabled={self.mode} extra\n'
            if self.hidden:
                text += 'Hidden system packages:\n  Package [x]:\n    User 0: installed=true enabled=0\n'
            return text + 'Queries:\n'
        if cmd.startswith('pm list packages'):
            enabled = args[3] == '-e'
            items = ['com.example.app'+str(i) for i in range(20)] if enabled else []
            if (self.mode in (0, 1)) == enabled:
                items.append(self.package)
            return '\n'.join('package:'+p for p in items)
        self.assertEqual(args[0], 'pm')
        self.assertEqual(args[2:], ('--user', '0', self.package))
        self.writes.append(args[1])
        if self.refuse:
            return f'Package {self.package} new state: default'
        self.mode = {'disable-user': 3, 'enable': 1, 'default-state': 0}[args[1]]
        if self.disconnect:
            raise ValueError('offline')
        return ''

    def invoke(self, action, approved=False, package=None, serial=None, key=None, value=None):
        argv = ['phone', action, '--serial', serial or self.serial, '--state', str(self.folder)]
        argv += ['--key', key] if key else ['--package', package or self.package]
        if value is not None:
            argv += ['--value', value]
        if approved:
            argv.append('--approved')
        with patch.object(sys, 'argv', argv), contextlib.redirect_stdout(io.StringIO()):
            phone.main()

    def test_target_and_consent(self):
        self.invoke('plan')
        with self.assertRaises(ValueError):
            self.invoke('disable')
        for target in ['usb:1-3', '192.0.2.1:5555', 'DUMMY-B']:
            with self.assertRaises(ValueError):
                self.invoke('disable', True, serial=target)
        self.serial = 'DUMMY-B'
        with self.assertRaisesRegex(ValueError, 'mismatch'):
            self.invoke('disable', True)
        self.assertFalse(self.writes)

    def test_protected(self):
        with self.assertRaises(ValueError):
            self.invoke('disable', True, 'com.google.android.gms')
        with self.assertRaises(ValueError):
            self.invoke('restore', True)
        for attr, value in [('owner', '10'), ('role', self.package), ('build', 'OTA'), ('mode', 3)]:
            with patch.object(self, attr, value), self.assertRaises(ValueError):
                self.invoke('disable', True)
        self.assertFalse(self.writes)

    def test_rollback_and_report(self):
        self.invoke('disable', True)
        self.invoke('audit')
        self.invoke('restore', True)
        self.assertEqual(self.writes, ['disable-user', 'default-state'])
        self.invoke('report')
        report = (self.folder / 'summary.html').read_text()
        self.assertIn('restore / verified', report)
        self.assertNotIn('DUMMY', report)
        self.assertNotIn('com.example', report)

    def test_disconnect(self):
        self.mode = 1
        self.disconnect = True
        with self.assertRaisesRegex(ValueError, 'offline'):
            self.invoke('disable', True)
        self.disconnect = False
        with self.assertRaisesRegex(ValueError, 'pending'):
            self.invoke('restore', True)
        self.invoke('audit')
        self.invoke('reconcile', True)
        self.invoke('restore', True)
        self.assertEqual(self.writes, ['disable-user', 'enable'])


    def test_vendor_refusal_and_updated_system_app(self):
        self.hidden = True
        self.mode = 1
        self.refuse = True
        with self.assertRaisesRegex(ValueError, 'vendor protects'):
            self.invoke('disable', True)
        self.refuse = False
        self.invoke('disable', True)
        self.invoke('restore', True)
        self.assertEqual(self.writes, ['disable-user', 'disable-user', 'enable'])

    def test_usage_takes_latest_across_intervals(self):
        window, last = phone.usage()
        self.assertEqual(window, '2026-09-26')
        self.assertEqual(last[self.package], '2026-12-19 09:20:21')

    def test_settings_journal_and_restore(self):
        key = 'ble_scan_always_enabled'
        self.invoke('plan', key=key, value='0')
        with self.assertRaises(ValueError):
            self.invoke('set', key=key, value='0')
        for bad_key, bad_value in [(key, '2'), ('adb_enabled', '0'),
                                   ('private_dns_specifier', 'bad host;rm')]:
            with self.assertRaises(ValueError):
                self.invoke('set', True, key=bad_key, value=bad_value)
        self.assertFalse(self.writes)
        self.invoke('set', True, key=key, value='0')
        self.assertEqual(self.settings[key], '0')
        with self.assertRaisesRegex(ValueError, 'Already'):
            self.invoke('set', True, key=key, value='0')
        self.invoke('set', True, key='private_dns_specifier', value='dns.example.org')
        self.invoke('restore', True, key='private_dns_specifier')
        self.assertNotIn('private_dns_specifier', self.settings)
        self.invoke('restore', True, key=key)
        self.assertEqual(self.settings[key], '1')
        self.invoke('report')
        self.assertIn(key, (self.folder / 'summary.html').read_text())


    def run_cmd(self, *argv):
        out = io.StringIO()
        with patch.object(sys, 'argv', ['phone', *argv, '--state', str(self.folder)]), \
                contextlib.redirect_stdout(out):
            phone.main()
        return out.getvalue()

    def test_accounts_types_only_and_summary_score(self):
        state = (self.folder / 'state.json').read_text()
        self.assertNotIn('secret@example.com', state)
        self.assertNotIn('Owner', state)
        self.assertNotIn('com.work', state)
        self.assertIn('com.osp.app.signin', state)
        self.invoke('disable', True)
        self.refuse = True
        self.mode = 0
        self.invoke('audit')
        out = self.run_cmd('summary')
        self.assertIn('| 1 | Samsung Tips | com.samsung.android.app.tips | on (default) → off | ✅ done |', out)
        self.assertIn('How de-Googled are you?', out)
        self.assertIn('De-Samsung', out)
        self.assertIn('No helper changes since the last summary', self.run_cmd('summary'))
        self.assertIn('✅ done', self.run_cmd('summary', '--all'))
        before = self.run_cmd('score')
        self.run_cmd('confirm', '--item', 'maker_diagnostics')
        after = self.run_cmd('score')
        self.assertIn('(+', after)
        self.assertNotIn('DUMMY', before + after)
        self.invoke('report')
        html = (self.folder / 'summary.html').read_text()
        self.assertIn('How de-Googled are you?', html)
        self.assertIn('craftready.store', html)
        self.assertNotIn('secret', html)


class ScoreTests(unittest.TestCase):
    def snap(self, **kw):
        base = dict(enabled=['com.google.android.apps.photos', 'com.samsung.android.app.tips',
                             'org.fdroid.fdroid'], disabled=[], maker='samsung', android='16',
                    date='2026-12-24T00:00:00', accounts={'com.google': 1},
                    roles={r: 'com.google.android.gms' for r in phone.scoring.GOOGLE_ROLES},
                    settings={})
        base.update(kw)
        return base

    def compute(self, snap, confirmed=()):
        google = {r['package']: r['review_only_not_instructions'] for r in phone.rows('samsung', vendor=False)}
        vendor = {r['package']: r['review_only_not_instructions'] for r in phone.rows('samsung', google=False)}
        return phone.scoring.compute(snap, google, vendor, dict.fromkeys(confirmed, 'x'))

    def test_bounds_and_progress(self):
        low = self.compute(self.snap())
        high = self.compute(self.snap(
            enabled=['org.fdroid.fdroid'], disabled=['com.google.android.apps.photos',
                                                     'com.samsung.android.app.tips'],
            accounts={}, roles={r: '' for r in phone.scoring.GOOGLE_ROLES},
            settings={'ble_scan_always_enabled': '0', 'wifi_scan_always_enabled': '0',
                      'private_dns_mode': 'hostname'}), phone.scoring.CONFIRMABLE)
        self.assertLess(low['total'], 20)
        self.assertEqual(low['badge'], 'Google Native')
        self.assertGreater(high['total'], 80)
        for r in (low, high):
            self.assertTrue(0 <= r['total'] <= 100)
            for meter in r['parts'].values():
                self.assertTrue(all(0 <= got <= most for got, most in meter.values()))
        unknown = self.compute(self.snap(accounts=None))
        self.assertEqual(unknown['parts']['google']['Google account removed'][0], 0)

    def test_share_is_anonymous(self):
        result = self.compute(self.snap())
        payload = phone.scoring.share_payload(result)
        self.assertEqual(set(payload), {'v', 'score', 'badge', 'meters', 'maker', 'android', 'date'})
        self.assertIn('template=leaderboard.md', phone.scoring.issue_link(result))


class DoctorTests(unittest.TestCase):
    def run_doctor(self, which, devices):
        class R:
            def __init__(self, out): self.stdout = out
        def fake_run(cmd, **kw):
            return R('Android Debug Bridge version 1.0.41\n' if cmd[1] == 'version' else devices)
        out = io.StringIO()
        with patch.object(phone.shutil, 'which', return_value=which), \
                patch.object(phone.subprocess, 'run', fake_run), \
                patch.object(phone, 'ADB_PLACES', []), contextlib.redirect_stdout(out):
            code = phone.doctor()
        return code, out.getvalue()

    def test_missing_adb(self):
        code, out = self.run_doctor(None, '')
        self.assertEqual(code, 1)
        self.assertIn('setup-computer.md', out)

    def test_states(self):
        code, out = self.run_doctor('/x/adb', 'List of devices attached\n')
        self.assertEqual(code, 1)
        self.assertIn('data cable', out)
        code, out = self.run_doctor('/x/adb', 'List of devices attached\nABCDEF123 unauthorized usb:1-1 transport_id:3\n')
        self.assertEqual(code, 1)
        self.assertIn('Allow', out)
        self.assertNotIn('ABCDEF123', out)
        code, out = self.run_doctor('/x/adb', 'List of devices attached\nABCDEF123 device usb:1-1 model:Pixel_9 transport_id:3\n')
        self.assertEqual(code, 0)
        self.assertIn('Setup complete', out)
        self.assertIn('ABCD…', out)


class CatalogueTests(unittest.TestCase):
    def test_vendor_allowlists(self):
        samsung, oppo = phone.allowlist('samsung'), phone.allowlist('OPPO')
        self.assertIn('com.samsung.android.app.tips', samsung)
        self.assertNotIn('com.samsung.android.app.tips', oppo)
        self.assertIn('com.nearme.instant.platform', oppo)
        self.assertIn('com.google.android.apps.bard', oppo & samsung)
        self.assertEqual(phone.allowlist('unknown'), phone.allowlist('google'))
        for maker in ('samsung', 'oppo'):
            tiers = phone.catalogue(maker)
            for p in ('com.google.android.gms', 'com.android.vending', 'com.google.android.webview'):
                self.assertNotIn(p, phone.allowlist(maker))
            self.assertTrue(set(tiers.values()) <= {'optional after approval',
                            'manual dependency review', 'protect'})


class ExportTests(unittest.TestCase):
    def test_counts_and_truncation(self):
        with tempfile.TemporaryDirectory() as folder:
            file = Path(folder) / 'export'
            file.write_text('BEGIN:VCARD\nFN:Test\nitem1.TEL;TYPE=CELL:000\nEND:VCARD\n')
            self.assertEqual(inspect(file)['TEL'], 1)
            file.write_text('BEGIN:VCALENDAR\nBEGIN:VEVENT\nUID:test\nDTSTART:20261201\n'
                            'RRULE:FREQ=YEARLY\nEND:VEVENT\nEND:VCALENDAR\n')
            self.assertEqual(inspect(file)['recurring'], 1)
            file.write_text('BEGIN:VCARD\n')
            with self.assertRaises(ValueError):
                inspect(file)
