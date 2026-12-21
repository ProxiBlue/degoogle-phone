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
        self.writes = []
        self.disconnect = False
        original_umask = phone.os.umask(0o077)
        self.addCleanup(phone.os.umask, original_umask)
        mock = patch.object(phone, 'shell', self.shell)
        mock.start()
        self.addCleanup(mock.stop)
        self.invoke('audit')

    def shell(self, *args):
        cmd = ' '.join(args)
        fields = {'getprop ro.serialno': self.serial, 'am get-current-user': self.owner,
                  'getprop ro.product.model': 'Demo', 'getprop ro.build.fingerprint': self.build}
        if cmd in fields:
            return fields[cmd]
        if cmd.startswith('cmd role'):
            return self.role
        if cmd.startswith('settings get'):
            return 'null'
        if cmd.startswith('dumpsys package'):
            return f'    User 0: installed=true enabled={self.mode} extra'
        if cmd.startswith('pm list packages'):
            enabled = args[3] == '-e'
            items = ['com.example.app'+str(i) for i in range(20)] if enabled else []
            if (self.mode in (0, 1)) == enabled:
                items.append(self.package)
            return '\n'.join('package:'+p for p in items)
        self.assertEqual(args[0], 'pm')
        self.assertEqual(args[2:], ('--user', '0', self.package))
        self.writes.append(args[1])
        self.mode = {'disable-user': 3, 'enable': 1, 'default-state': 0}[args[1]]
        if self.disconnect:
            raise ValueError('offline')
        return ''

    def invoke(self, action, approved=False, package=None, serial=None):
        argv = ['phone', action, '--serial', serial or self.serial,
                '--state', str(self.folder), '--package', package or self.package]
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
