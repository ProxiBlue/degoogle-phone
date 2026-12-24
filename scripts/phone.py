"""Private stock Android audit and guarded, journalled owner-profile changes."""
import argparse
import csv
import datetime
import hashlib
import html
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import score as scoring

# Allowlist = 'optional after approval' rows of google.csv plus the maker's catalogue.
# A missing catalogue allows nothing. A listed package still needs owner approval.
CATALOGUES = {'samsung': 'samsung.csv', 'oppo': 'oppo.csv', 'oneplus': 'oppo.csv',
              'realme': 'oppo.csv'}
REFERENCES = Path(__file__).resolve().parents[1] / 'references'
# Journalled settings: namespace and validator for the requested value.
SETTINGS = {
    'ble_scan_always_enabled': ('global', lambda v: v in ('0', '1')),
    'wifi_scan_always_enabled': ('global', lambda v: v in ('0', '1')),
    'private_dns_mode': ('global', lambda v: v in ('off', 'opportunistic', 'hostname')),
    'private_dns_specifier': ('global', lambda v: bool(re.fullmatch(
        r'(?=.{4,253}$)([a-z0-9]([a-z0-9-]{0,61}[a-z0-9])?\.)+[a-z]{2,63}', v))),
}
MODES = {0: 'default-state', 1: 'enable', 3: 'disable-user'}
ROLES = ('HOME', 'BROWSER', 'SMS', 'DIALER', 'ASSISTANT', 'WALLET')
def require(condition, message):
    if not condition:
        raise ValueError(message)

def now():
    return datetime.datetime.now(datetime.timezone.utc).isoformat(timespec='seconds')

def shell(*args):
    try:
        r = subprocess.run(['adb', '-s', opt.serial, 'shell', *args],
                           capture_output=True, text=True, timeout=25)
    except (OSError, subprocess.TimeoutExpired):
        raise ValueError('Check adb, USB and authorisation. Audit again before retrying.')
    require(r.returncode == 0 and not re.search(
        r'(?im)^(?:error:|exception|failure|securityexception|permission denial|unknown command)',
        r.stdout + '\n' + r.stderr), 'ADB check failed. Recheck target and audit before continuing.')
    return r.stdout.strip()

def rows(maker, google=True, vendor=True):
    names = (['google.csv'] if google else []) + ([CATALOGUES.get(maker.lower())] if vendor else [])
    for name in names:
        f = REFERENCES / name if name else None
        if f and f.is_file():
            with f.open(encoding='utf-8', newline='') as handle:
                yield from csv.DictReader(handle)

def describe(maker, p):
    return next((r['description'] for r in rows(maker) if r['package']==p), '')

def catalogue(maker):
    tiers = {}
    for name in ('google.csv', CATALOGUES.get(maker.lower())):
        f = REFERENCES / name if name else None
        if f and f.is_file():
            with f.open(encoding='utf-8', newline='') as handle:
                for row in csv.DictReader(handle):
                    tiers.setdefault(row['package'], row['review_only_not_instructions'])
    return tiers

def allowlist(maker):
    return {p for p, tier in catalogue(maker).items() if tier == 'optional after approval'}

def ident(d):
    return {k: d[k] for k in ('model', 'build', 'binding')}

def usage():
    """Latest foreground use per package across all usagestats intervals."""
    try:
        text = shell('dumpsys', 'usagestats')
    except ValueError:
        return None, {}
    last = {}
    for p, *times in re.findall(r'package=(\S+) totalTimeUsed="[^"]*" lastTimeUsed="([^"]*)"'
                                r'(?: totalTimeVisible="[^"]*" lastTimeVisible="([^"]*)")?', text):
        for t in times:
            if t and not t.startswith('1970') and t > last.get(p, ''):
                last[p] = t
    # The dump covers the current yearly interval only; it starts at the newest yearly file.
    yearly = text.split('yearly stats files', 1)[-1] if 'yearly stats files' in text else ''
    window = max(re.findall(r'="(\d{4}-\d\d-\d\d) ', yearly), default=None)
    return window, last

def device():
    require(re.fullmatch(r'[A-Za-z0-9_][A-Za-z0-9_.-]*',opt.serial)
            and not opt.serial.startswith(('emulator-', 'adb-'))
            and not re.fullmatch(r'[0-9]+(?:\.[0-9]+){3}',opt.serial),
            'Use the stable USB serial from adb devices, not a port or network address.')
    hardware=shell('getprop','ro.serialno')
    require(hardware==opt.serial and hardware.lower() not in ('unknown','null','none','0'),
            'Cannot match the USB serial to this handset. Use guided review.')
    require(shell('am','get-current-user') == '0', 'Only foreground owner 0 is supported.')
    m = shell('getprop','ro.product.model')
    build = shell('getprop','ro.build.fingerprint')
    require(m and build, 'Missing device identity.')
    maker = shell('getprop','ro.product.manufacturer')
    android = shell('getprop','ro.build.version.release')
    return dict(model=m, build=build, maker=maker, android=android, binding=hashlib.sha256(
        (opt.serial+'|'+m).encode()).hexdigest())

def listed(flag):
    lines = shell('pm','list','packages',flag,'--user','0').splitlines()
    require(all(x.startswith('package:') for x in lines), 'Incomplete package listing.')
    return sorted({x[8:] for x in lines})

def roles():
    result = {}
    for role in ROLES:
        try:
            result[role] = shell('cmd','role','get-role-holders','android.app.role.'+role)
        except ValueError:
            result[role] = 'unavailable'
    return result

def snapshot():
    snap = device()
    if 'baseline' in state:
        require(snap['binding']==state['baseline']['binding'], 'Device mismatch. Use the original phone.')
    snap.update(enabled=listed('-e'), disabled=listed('-d'), roles=roles(), date=now())
    require(len(snap['enabled'])>15 and not set(snap['enabled']).intersection(snap['disabled']),
            'Incomplete or inconsistent inventory.')
    try:
        # Account types and counts only. Names are parsed in memory and never stored.
        text=shell('dumpsys','account')
        block=re.search(r'(?s)UserInfo\{0:.*?(?=\nUser UserInfo\{|\Z)',text)
        snap['accounts']={}
        for t in re.findall(r'Account \{name=.*?, type=([^}\s]+)\}',block.group(0) if block else ''):
            snap['accounts'][t]=snap['accounts'].get(t,0)+1
    except ValueError:
        snap['accounts']=None
    snap['settings']={}
    for ns,key in [('system','prevent_online_processing'),('secure','assistant'),
                   ('global','wifi_scan_always_enabled'),('global','ble_scan_always_enabled'),
                   ('global','private_dns_mode'),('system','nearby_scanning_enabled')]:
        try:
            snap['settings'][key]=shell('settings','get',ns,key)
        except ValueError:
            snap['settings'][key]='unavailable'
    require(ident(device())==ident(snap),'Target changed.')
    return snap

def status(snap,p):
    return next((k for k in ('enabled','disabled') if p in snap[k]),'absent')

def override(p):
    output=shell('dumpsys','package',p)
    # An updated system app also lists its factory copy under 'Hidden system packages:'.
    active=re.search(r'(?ms)^Packages:\n(.*?)(?=^\S|\Z)',output)
    hits=set(re.findall(r'(?m)^\s*User 0:.*?\benabled=(\d+)\b',active.group(1) if active else output))
    require(len(hits)==1,'Package override missing or ambiguous.')
    value=int(hits.pop())
    require(value in MODES,'Unsupported existing override.')
    return value

def save():
    tmp=folder/'state.tmp'
    with tmp.open('x',encoding='utf-8') as f:
        json.dump(state,f,indent=2)
        f.flush()
        os.fsync(f.fileno())
    os.replace(tmp,path)

def report():
    b,s=state['baseline'],state['latest']
    items=sorted({a['package'] for a in state['journal'] if 'package' in a})
    keys=sorted({a['setting'] for a in state['journal'] if 'setting' in a})
    esc=html.escape
    def row(cells):
        return '<tr>'+''.join('<td>'+esc(str(t))+'</td>' for t in cells)+'</tr>'
    text=['<!doctype html><meta charset="utf-8"><title>Android privacy audit</title>',
          '<style>body{font:16px/1.55 sans-serif;max-width:54em;margin:3em auto;color:#183647}td,th{padding:.45em;text-align:left;border-bottom:1px solid #bbb}h1{color:#06796d}</style>',
          '<h1>Android privacy audit</h1><p>Snapshot '+esc(s['date'])+'</p>',
          '<p>Only packages and settings addressed by the helper are listed. Verify pending actions and manual changes separately.</p>',
          '<p>Tracked packages: '+str(len(items))+'. Last observed: '+
          ', '.join(str(sum(status(s,p)==v for p in items))+' '+v for v in ('disabled','enabled','absent'))+'.</p>',
          '<table><tr><th>Package</th><th>Before</th><th>Last observed</th><th>Last action</th></tr>']
    for p in items:
        last=next(x for x in reversed(state['journal']) if x.get('package')==p)
        text.append(row([p,status(b,p),status(s,p),last['action']+' / '+last['result']]))
    text.append('</table>')
    if keys:
        text.append('<h2>Settings</h2><table><tr><th>Setting</th><th>Before</th><th>After</th><th>Last action</th></tr>')
        for k in keys:
            last=next(x for x in reversed(state['journal']) if x.get('setting')==k)
            first=next(x for x in state['journal'] if x.get('setting')==k)
            text.append(row([k,first['before'],last['after'],last['action']+' / '+last['result']]))
        text.append('</table>')
    text.append('<p>Review before sharing. A disabled package can retain data. No network reduction or functional test is implied.</p>')
    text.append(scoring.card(score_now(),esc))
    dest=folder/'summary.html'
    require(not dest.is_symlink(),'Unsafe report path.')
    dest.write_text(''.join(text),encoding='utf-8')
    print('Created summary.html in the private state directory.')

def score_now():
    snap=state['latest']
    maker=snap.get('maker','')
    google={r['package']:r['review_only_not_instructions'] for r in rows(maker,vendor=False)}
    vendor={r['package']:r['review_only_not_instructions'] for r in rows(maker,google=False)}
    return scoring.compute(snap,google,vendor,state.get('confirmed',{}))

def show_score():
    result=score_now()
    history=state.setdefault('score_history',[])
    previous=history[-1]['total'] if history else None
    print(scoring.terminal(result,previous))
    if not history or history[-1]['total']!=result['total'] or history[-1]['date']!=result['date']:
        history.append(dict(date=result['date'],total=result['total'],meters=result['meters']))
    return result

LABELS={0:'on (default)',1:'on',3:'off'}
SETTING_NAMES={'ble_scan_always_enabled':'Bluetooth scanning while Bluetooth is off',
               'wifi_scan_always_enabled':'Wi-Fi scanning while Wi-Fi is off',
               'private_dns_mode':'Private DNS mode','private_dns_specifier':'Private DNS provider'}
def value_label(key,v):
    if key.endswith('scan_always_enabled'):
        return {'0':'off','1':'on'}.get(str(v),str(v))
    return 'unset' if v=='null' else str(v)

def summary():
    journal=state['journal']
    start=0 if opt.all else state.get('summary_mark',0)
    events=journal[start:]
    maker=state['latest'].get('maker','')
    cells=[]
    for x in events:
        if 'package' in x:
            what=describe(maker,x['package']) or x['package']
            change=LABELS.get(x['before'],x['before'])+' → '+(
                LABELS.get(x['after'],x['after']) if x['result'] in ('verified','pending') else 'stays on')
            undo='restore --package '+x['package'] if x['action']=='disable' and x['result']=='verified' else ''
            name=x['package']
        else:
            what=SETTING_NAMES.get(x['setting'],'Setting')
            k=x['setting']
            change=value_label(k,x['before'])+' → '+(value_label(k,x['after'])
                                                     if x['result'] in ('verified','pending') else 'unchanged')
            undo='restore --key '+x['setting'] if x['action']=='set' and x['result']=='verified' else ''
            name=x['setting']
        result={'verified':'✅ done','refused':'⛔ vendor kept it','unchanged':'⛔ unchanged',
                'pending':'⚠️ reconcile'}.get(x['result'],x['result'])
        if x['action']=='restore' and x['result']=='verified':
            result='↩️ restored'
        cells.append([what,name,change,result,undo])
    print('## What just changed' if not opt.all else '## Everything the helper changed')
    if not cells:
        print('\nNo helper changes since the last summary.')
    else:
        print('\n| # | What | Package / setting | Change | Result | Undo (helper command) |')
        print('|---|---|---|---|---|---|')
        for i,c in enumerate(cells,1):
            print('| %d | %s |' % (i,' | '.join(t.replace('|','/') for t in c)))
        done=sum(c[3]=='✅ done' for c in cells)
        print('\n%d done, %d kept by vendor or unchanged, %d restored, %d need reconcile.' % (
            done,sum(c[3].startswith('⛔') for c in cells),sum(c[3]=='↩️ restored' for c in cells),
            sum(c[3].startswith('⚠️') for c in cells)))
    print('Manual changes made in Settings by the owner are not in this table.\n')
    show_score()
    if not opt.all:
        state['summary_mark']=len(journal)
    save()

def setting(action,key):
    require(key in SETTINGS,'Setting outside the journalled list. Use the Settings app.')
    ns,valid=SETTINGS[key]
    live=snapshot()
    journal=state['journal']
    pending=[x for x in journal if x['result']=='pending']
    current=shell('settings','get',ns,key)
    print(key,'currently',current)
    if action=='reconcile':
        require(len(pending)==1 and pending[0].get('setting')==key,'No single matching pending change.')
        event=pending[0]
        require(current in (event['before'],event['after']),'Unexpected state. Inspect manually.')
        event['result']='verified' if current==event['after'] else 'unchanged'
        event['resolved']=now()
        state['latest']=live
        save()
        print(event['result'])
        return
    require(not pending,'Reconcile the pending change before further writes.')
    last=next((x for x in reversed(journal) if x.get('setting')==key and x['result']=='verified'),None)
    if action=='restore':
        require(last and last['action']=='set' and current==last['after'],
                'No matching verified change to restore.')
        new=last['before']
    else:
        require(action in ('plan','set'),'Use plan, set, restore or reconcile with --key.')
        require(opt.value is not None and valid(opt.value),'Invalid value for this setting.')
        new=opt.value
        require(new!=current,'Already at that value. No change made.')
        if action=='plan':
            print('Would change',key,'from',current,'to',new,'after explicit approval. No change made.')
            return
    event=dict(date=now(),action=action,setting=key,before=current,after=new,result='pending')
    journal.append(event)
    state['latest']=live
    save()
    require(ident(device())==ident(live) and shell('settings','get',ns,key)==current,
            'Identity or setting changed. Reconcile.')
    if new=='null':
        shell('settings','delete',ns,key)
    else:
        shell('settings','put',ns,key,new)
    require(shell('settings','get',ns,key)==new,'Unverified change. Reconcile.')
    event['result']='verified'
    save()
    print('Verified',action,key,new)

def operate():
    action,p=opt.action,opt.package
    if action=='report':
        return report()
    if action=='summary':
        return summary()
    if action=='score':
        show_score()
        save()
        print('Share text:',scoring.share_text(score_now()))
        print('Run report for the score card with an optional leaderboard link.')
        return
    if action=='confirm':
        require(opt.item in scoring.CONFIRMABLE,'Use one of: '+', '.join(scoring.CONFIRMABLE))
        state.setdefault('confirmed',{})[opt.item]=now()
        save()
        print('Recorded as owner-confirmed:',scoring.CONFIRMABLE[opt.item])
        return
    if action=='audit':
        latest=snapshot()
        state.setdefault('baseline',latest)
        state['latest']=latest
        save()
        print(latest['model'],len(latest['enabled']),'enabled,',len(latest['disabled']),'disabled')
        matches=sorted(allowlist(latest['maker']).intersection(latest['enabled']))
        window,last=usage()
        print('Optional matches for review:','none' if not matches else '')
        refused={x.get('package') for x in state['journal'] if x['result'] in ('refused','unchanged')}
        for m in matches:
            print(' ',m,'- last foreground use',last.get(m,'none in window'),
                  '(vendor kept it enabled before)' if m in refused else '')
        print('Usage window from',window or 'unknown',
              '(foreground only; background work and cloud sync are not shown).')
        for x in state['journal']:
            if x['result']=='pending':print('Reconcile',x.get('package') or x.get('setting'))
        return
    if opt.key:
        require(not p,'Use either --package or --key.')
        return setting(action,opt.key)
    require(p,'Specify --package or --key.')
    require(action!='set','Use disable for packages.')
    base=state['baseline']
    live=snapshot()
    tier=catalogue(live['maker']).get(p,'not catalogued')
    require(p in allowlist(live['maker']),'Outside the narrow optional list ('+tier+'). Inspect manually.')
    journal=state['journal']
    pending=[x for x in journal if x['result']=='pending']
    old=override(p)
    print(p,status(live,p),'override',old)
    if action=='reconcile':
        require(len(pending)==1 and pending[0].get('package')==p,'No single matching pending change.')
        event=pending[0]
        require(old in (event['before'],event['after']), 'Unexpected state. Inspect manually.')
        require(status(live,p)==('disabled' if old==3 else 'enabled'),'Inconsistent state.')
        event['result']='verified' if old==event['after'] else 'unchanged'
        event['resolved']=now()
        state['latest']=live
        save()
        print(event['result'])
        return
    require(not pending,'Reconcile the pending change before further writes.')
    last=next((x for x in reversed(journal) if x.get('package')==p and x['result']=='verified'),None)
    if action=='restore':
        require(last and last['action']=='disable' and old==3 and status(live,p)=='disabled',
                'No matching verified disable to restore.')
        new=last['before']
        require(new in (0,1),'Invalid saved override.')
    else:
        require(base['build']==live['build'],'Build changed. Review again and start a new baseline.')
        require(old in (0,1) and status(live,p)==status(base,p)=='enabled',
                'Package missing, disabled or outside original inventory.')
        require(all(v!='unavailable' and p not in v.split() for v in live['roles'].values()),
                'Role unknown or package holds a default role.')
        require(not last or last['action']=='restore','Unexpected re-enable. Review manually.')
        new=3
        if action=='plan':
            window,used=usage()
            print('Last foreground use:',used.get(p,'none since '+str(window)))
            print('Eligible only after dependency review and explicit batch approval. No change made.')
            return
    event=dict(date=now(),action=action,package=p,before=old,after=new,result='pending')
    journal.append(event)
    state['latest']=live
    save()
    require(ident(device())==ident(live) and override(p)==old,
            'Identity or package state changed. Reconcile.')
    answer=shell('pm',MODES[new],'--user','0',p)
    check=snapshot()
    if override(p)==old and status(check,p)==status(live,p):
        # Some OEM builds (ColorOS) accept the command but keep protected packages unchanged.
        event.update(result='refused',resolved=now())
        state['latest']=check
        save()
        raise ValueError('Android kept the previous state ('+answer[-60:]+'). '
                         'The vendor protects it. Leave it or use App info.')
    require(check['build']==live['build'] and override(p)==new and
            status(check,p)==('disabled' if new==3 else 'enabled'),'Unverified change. Reconcile.')
    event['result']='verified'
    state['latest']=check
    save()
    print('Verified',action,p)

HELP = 'https://github.com/ProxiBlue/degoogle-phone/blob/main/docs/'
ADB_PLACES = ['~/Android/Sdk/platform-tools', '~/Library/Android/sdk/platform-tools',
              '~/platform-tools', '~/Downloads/platform-tools', '/opt/platform-tools',
              os.path.join(os.environ.get('LOCALAPPDATA', '~'), 'Android', 'Sdk', 'platform-tools'),
              'C:/platform-tools', 'C:/adb']
FIXES = {
    'unauthorized': 'Unlock the phone and tap Allow on "Allow USB debugging?". Tick "Always allow from this computer" only on your own computer.',
    'offline': 'Unplug and replug the cable, unlock the phone, then run doctor again.',
    'no permissions': 'Linux needs a udev rule for this phone. See the Linux section of the computer setup page.',
    'recovery': 'The phone is in recovery mode. Restart it normally.',
    'sideload': 'The phone is in sideload mode. Restart it normally.',
}

def doctor():
    """Read-only setup check. Prints what is missing and the help page to read."""
    ok=True
    print('Python',sys.version.split()[0],'OK' if sys.version_info>=(3,9) else '- too old, install 3.9 or newer')
    adb=shutil.which('adb')
    if not adb:
        found=[str(Path(d).expanduser()) for d in ADB_PLACES
               if (Path(d).expanduser()/('adb.exe' if os.name=='nt' else 'adb')).is_file()]
        print('adb: not found on PATH.')
        if found:
            print('  Found it in',found[0],'- add that folder to PATH, open a new terminal and run doctor again.')
        print('  Help:',HELP+'setup-computer.md')
        return 1
    try:
        version=subprocess.run([adb,'version'],capture_output=True,text=True,timeout=20).stdout.splitlines()[0]
        r=subprocess.run([adb,'devices','-l'],capture_output=True,text=True,timeout=30)
    except (OSError,subprocess.TimeoutExpired,IndexError):
        print('adb found at',adb,'but did not answer. Run "adb kill-server" and try again.')
        return 1
    print(version,'OK')
    phones=[l.split() for l in r.stdout.splitlines()[1:] if l.strip() and not l.startswith('*')]
    if not phones:
        print('No phone found. Use a data cable (some cables only charge), unlock the phone, turn on USB debugging')
        print('  and set the USB mode to File transfer if asked. Help:',HELP+'setup-phone.md')
        return 1
    ready=[]
    for fields in phones:
        serial=fields[0]
        state=' '.join(f for f in fields[1:] if ':' not in f) or 'unknown'
        model=next((f.split(':',1)[1] for f in fields if f.startswith('model:')),'unknown model')
        masked=serial[:4]+'…'
        if state=='device':
            ready.append((serial,model))
            print('Phone',masked,model,'- ready')
        else:
            ok=False
            key=next((k for k in FIXES if state.startswith(k)),None)
            print('Phone',masked,model,'-',state+'.',FIXES.get(key,'See troubleshooting.'))
            print('  Help:',HELP+'troubleshooting.md')
    if len(ready)>1:
        print('More than one phone is ready. Tell the assistant which model to use, or unplug the others.')
    elif ready and ok:
        print('Setup complete. The assistant can start the read-only audit on',ready[0][1]+'.')
    return 0 if ready else 1

def main():
    global opt,folder,path,state
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('action',choices=['doctor','audit','plan','disable','set','restore','reconcile',
                                          'summary','score','confirm','report'])
    parser.add_argument('--serial')
    parser.add_argument('--state',type=Path)
    parser.add_argument('--package')
    parser.add_argument('--key',help='journalled setting name')
    parser.add_argument('--item',help='owner-confirmed manual change for confirm')
    parser.add_argument('--all',action='store_true',help='summary of the whole journal')
    parser.add_argument('--value',help='new value for set or plan with --key')
    parser.add_argument('--approved',action='store_true')
    opt=parser.parse_args()
    if opt.action=='doctor':
        sys.exit(doctor())
    require(opt.state,'Specify --state with a private folder for this phone.')
    if opt.action not in ('report','summary','score','confirm'):
        require(opt.serial and opt.serial.strip() and opt.serial!='*','Specify one serial.')
    if opt.action in ('disable','set','restore','reconcile'):
        require(opt.approved,'Review and authorise this action first.')
    os.umask(0o077)
    folder=opt.state.expanduser()
    require(not folder.is_symlink(),'Use a dedicated private directory.')
    if opt.action=='audit':folder.mkdir(mode=0o700,exist_ok=True)
    require(folder.is_dir(),'Run audit first.')
    if os.name=='posix':
        require(folder.stat().st_uid==os.getuid() and not folder.stat().st_mode & 0o077,
                'Use a private directory owned by you (0700).')
    path=folder/'state.json'
    require(not path.is_symlink(),'Unsafe state file.')
    lock=folder/'.running'
    try:
        lock.mkdir()
    except FileExistsError:
        raise ValueError('Another operation or stale lock. Check for an interrupted run.')
    try:
        if path.exists():
            state=json.loads(path.read_text(encoding='utf-8'))
        else:
            require(opt.action=='audit' and not (folder/'state.tmp').exists(),'Audit required.')
            state={'journal':[]}
        operate()
    finally:
        lock.rmdir()

if __name__=='__main__':
    try:
        # Old Windows consoles cannot print the meter or emoji; never crash on output.
        sys.stdout.reconfigure(encoding='utf-8',errors='replace')
    except (AttributeError,ValueError):
        pass
    try:main()
    except (OSError,ValueError,KeyError,TypeError) as exc:
        sys.exit('Stopped: '+str(exc))
