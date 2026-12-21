"""Private stock Android audit and guarded, journalled owner-profile changes."""
import argparse
import datetime
import hashlib
import html
import json
import os
from pathlib import Path
import re
import subprocess
import sys

OPTIONAL = {
    'com.google.android.apps.aiwallpapers', 'com.google.android.videos',
    'com.google.android.apps.youtube.music', 'com.samsung.android.app.tips',
    'com.samsung.android.kidsinstaller', 'com.samsung.sree',
    'com.samsung.android.app.spage', 'com.google.android.apps.bard',
    'com.samsung.android.stickercenter', 'com.samsung.android.bixby.ondevice.kokr'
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
    return dict(model=m, build=build, binding=hashlib.sha256(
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
    snap['settings']={}
    for ns,key in [('system','prevent_online_processing'),('secure','assistant'),
                   ('global','wifi_scan_always_enabled'),('global','ble_scan_always_enabled'),
                   ('global','private_dns_mode'),('system','nearby_scanning_enabled')]:
        try:
            snap['settings'][key]=shell('settings','get',ns,key)
        except ValueError:
            snap['settings'][key]='unavailable'
    require(device()=={k:snap[k] for k in ('model','build','binding')},'Target changed.')
    return snap

def status(snap,p):
    return next((k for k in ('enabled','disabled') if p in snap[k]),'absent')

def override(p):
    output=shell('dumpsys','package',p)
    hits=set(re.findall(r'(?m)^\s*User 0:.*?\benabled=(\d+)\b',output))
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
    items=sorted({a['package'] for a in state['journal']})
    esc=html.escape
    text=['<!doctype html><meta charset="utf-8"><title>Android privacy audit</title>',
          '<style>body{font:16px/1.55 sans-serif;max-width:54em;margin:3em auto;color:#183647}td,th{padding:.45em;text-align:left;border-bottom:1px solid #bbb}h1{color:#06796d}</style>',
          '<h1>Android privacy audit</h1><p>Snapshot '+esc(s['date'])+'</p>',
          '<p>Only packages addressed by the helper are listed. Verify pending actions and manual changes separately.</p>',
          '<p>Tracked packages: '+str(len(items))+'. Last observed: '+
          ', '.join(str(sum(status(s,p)==v for p in items))+' '+v for v in ('disabled','enabled','absent'))+'.</p>',
          '<table><tr><th>Package</th><th>Before</th><th>Last observed</th><th>Last action</th></tr>']
    for p in items:
        last=next(x for x in reversed(state['journal']) if x['package']==p)
        text.append('<tr>'+''.join('<td>'+esc(t)+'</td>' for t in
          [p,status(b,p),status(s,p),last['action']+' / '+last['result']])+'</tr>')
    text.append('</table><p>Review before sharing. A disabled package can retain data. No network reduction or functional test is implied.</p>')
    dest=folder/'summary.html'
    require(not dest.is_symlink(),'Unsafe report path.')
    dest.write_text(''.join(text),encoding='utf-8')
    print('Created summary.html in the private state directory.')

def operate():
    action,p=opt.action,opt.package
    if action=='report':
        return report()
    if action=='audit':
        latest=snapshot()
        state.setdefault('baseline',latest)
        state['latest']=latest
        save()
        print(latest['model'],len(latest['enabled']),'enabled,',len(latest['disabled']),'disabled')
        print('Optional matches for review:',', '.join(sorted(OPTIONAL.intersection(latest['enabled']))) or 'none')
        for x in state['journal']:
            if x['result']=='pending':print('Reconcile',x['package'])
        return
    require(p in OPTIONAL,'Outside the narrow optional list. Inspect manually.')
    base=state['baseline']
    live=snapshot()
    journal=state['journal']
    pending=[x for x in journal if x['result']=='pending']
    old=override(p)
    print(p,status(live,p),'override',old)
    if action=='reconcile':
        require(len(pending)==1 and pending[0]['package']==p,'No single matching pending change.')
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
    last=next((x for x in reversed(journal) if x['package']==p and x['result']=='verified'),None)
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
            print('Eligible only after dependency review and explicit batch approval. No change made.')
            return
    event=dict(date=now(),action=action,package=p,before=old,after=new,result='pending')
    journal.append(event)
    state['latest']=live
    save()
    require(device()=={k:live[k] for k in ('model','build','binding')} and override(p)==old,
            'Identity or package state changed. Reconcile.')
    shell('pm',MODES[new],'--user','0',p)
    check=snapshot()
    require(check['build']==live['build'] and override(p)==new and
            status(check,p)==('disabled' if new==3 else 'enabled'),'Unverified change. Reconcile.')
    event['result']='verified'
    state['latest']=check
    save()
    print('Verified',action,p)

def main():
    global opt,folder,path,state
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('action',choices=['audit','plan','disable','restore','reconcile','report'])
    parser.add_argument('--serial')
    parser.add_argument('--state',type=Path,required=True)
    parser.add_argument('--package')
    parser.add_argument('--approved',action='store_true')
    opt=parser.parse_args()
    if opt.action!='report':
        require(opt.serial and opt.serial.strip() and opt.serial!='*','Specify one serial.')
    if opt.action in ('disable','restore','reconcile'):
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
    try:main()
    except (OSError,ValueError,KeyError,TypeError) as exc:
        sys.exit('Stopped: '+str(exc))
