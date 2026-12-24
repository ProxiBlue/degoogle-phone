import React from 'react';
import {AbsoluteFill, interpolate, spring, useCurrentFrame, useVideoConfig, staticFile, delayRender, continueRender} from 'remotion';
import {C, FONT} from './brand';

// "Point your AI at your phone and say: fix it." Trailer Short, 1080x1920, 30 fps.
// Terminal output is from the real OPPO CPH2629 run (shortened, serial masked).

const MONO = 'DejaVu Sans Mono';
const monoHandle = delayRender('mono font');
Promise.all([
  new FontFace(MONO, `url(${staticFile('fonts/DejaVuSansMono.ttf')})`, {weight: '400'}).load(),
  new FontFace(MONO, `url(${staticFile('fonts/DejaVuSansMono-Bold.ttf')})`, {weight: '700'}).load(),
]).then((faces) => {faces.forEach((f) => document.fonts.add(f)); continueRender(monoHandle);})
  .catch(() => continueRender(monoHandle));

const S = (s: number) => Math.round(s * 30);
const clamp = {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'} as const;
const TERM = '#0b1d17';
const MINT = '#9be7c4';

const Mat: React.FC<{children?: React.ReactNode}> = ({children}) => (
  <AbsoluteFill style={{background: C.green, fontFamily: FONT}}>
    <AbsoluteFill style={{backgroundImage: `linear-gradient(${C.grid} 2px, transparent 2px), linear-gradient(90deg, ${C.grid} 2px, transparent 2px)`,
      backgroundSize: '60px 60px'}} />
    {children}
  </AbsoluteFill>
);

const fade = (frame: number, start: number, end: number) =>
  Math.min(interpolate(frame, [start, start + 8], [0, 1], clamp), interpolate(frame, [end - 8, end], [1, 0], clamp));

// ---------- Scene A: the old way ----------
const PKGS = ['com.google.android.apps.bard', 'com.samsung.android.bixby.agent', 'com.google.android.videos', 'com.sec.android.easyMover',
  'com.google.android.feedback', 'com.samsung.android.app.notes', 'com.google.android.keep', 'com.samsung.android.smartsuggestions',
  'com.google.android.apps.chromecast.app', 'com.samsung.android.app.moments', 'com.google.android.googlequicksearchbox',
  'com.samsung.android.dynamiclock', 'com.google.android.apps.nbu.files', 'com.samsung.android.kidsinstaller',
  'com.google.android.gms.location.history', 'com.samsung.android.app.find', 'com.google.android.setupwizard',
  'com.google.android.rkpdapp', 'com.samsung.SMT.lang_pt_br_f00', 'com.google.android.contacts'];
const OldWay: React.FC = () => {
  const frame = useCurrentFrame();
  const {fps} = useVideoConfig();
  const q = spring({frame: frame - 4, fps, config: {damping: 13}});
  const t1 = spring({frame: frame - S(1.4), fps, config: {damping: 12}});
  const t2 = spring({frame: frame - S(2.4), fps, config: {damping: 12}});
  const great = spring({frame: frame - S(6.0), fps, config: {damping: 9, stiffness: 160}});
  const ifk = interpolate(frame, [S(7.0), S(7.5)], [0, 1], clamp);
  const scroll = (frame * 3.2) % (PKGS.length * 58);
  const chip = (o: number, label: string) => (
    <div style={{background: TERM, border: `4px solid ${C.grid}`, borderRadius: 22, padding: '18px 34px', fontFamily: MONO, fontSize: 46, color: MINT,
      fontWeight: 700, opacity: o, transform: `translateY(${(1 - o) * 40}px)`, boxShadow: '0 24px 50px rgba(0,0,0,.35)', marginTop: 26}}>{label}</div>
  );
  return (
    <AbsoluteFill>
      {/* the long list you used to read through */}
      <AbsoluteFill style={{overflow: 'hidden', padding: '0 50px', opacity: 0.22}}>
        <div style={{fontFamily: MONO, fontSize: 36, lineHeight: '58px', color: MINT, transform: `translateY(${-scroll}px)`, whiteSpace: 'pre'}}>
          {[...PKGS, ...PKGS, ...PKGS, ...PKGS].map((p, i) => <div key={i}>☐ {p}</div>)}
        </div>
      </AbsoluteFill>
      <AbsoluteFill style={{justifyContent: 'center', alignItems: 'center', flexDirection: 'column', textAlign: 'center', padding: 70}}>
        <div style={{fontSize: 120, lineHeight: 0.95, fontWeight: 700, color: C.cream, textTransform: 'uppercase', transform: `scale(${q})`}}>
          De-Google<br />a phone?
        </div>
        <div style={{fontSize: 46, color: '#c9dcd3', marginTop: 30, opacity: t1}}>It used to mean</div>
        {chip(t1, 'Canta')}
        {chip(t2, 'Universal Android Debloater')}
        <div style={{fontSize: 150, fontWeight: 700, color: C.pink, marginTop: 70, transform: `scale(${great}) rotate(-5deg)`, opacity: great > 0.01 ? 1 : 0,
          border: `12px solid ${C.pink}`, borderRadius: 26, padding: '0 40px', lineHeight: 1.1, textTransform: 'uppercase', background: C.green}}>
          Great tools
        </div>
        <div style={{fontSize: 54, color: C.cream, marginTop: 34, opacity: ifk, lineHeight: 1.2}}>
          …if you know which apps<br />are safe to switch off
        </div>
      </AbsoluteFill>
    </AbsoluteFill>
  );
};

// ---------- Scene A2: the new way ----------
const NewWay: React.FC = () => {
  const frame = useCurrentFrame();
  const {fps} = useVideoConfig();
  const base = S(9.6);
  const a = spring({frame: frame - base - 4, fps, config: {damping: 12}});
  const b = spring({frame: frame - base - S(1.4), fps, config: {damping: 12}});
  const typeAt = base + S(3.2);
  const said = 'fix it.';
  const n = Math.floor(interpolate(frame, [typeAt, typeAt + S(0.7)], [0, said.length], clamp));
  const box = interpolate(frame, [typeAt - S(0.5), typeAt], [0, 1], clamp);
  const c = interpolate(frame, [typeAt + S(1.0), typeAt + S(1.5)], [0, 1], clamp);
  return (
    <AbsoluteFill style={{justifyContent: 'center', alignItems: 'center', flexDirection: 'column', textAlign: 'center', padding: 70}}>
      <div style={{fontSize: 70, fontWeight: 700, color: C.pink, textTransform: 'uppercase', letterSpacing: 4, opacity: a}}>So I made it</div>
      <div style={{fontSize: 210, lineHeight: 0.92, fontWeight: 700, color: C.cream, textTransform: 'uppercase', transform: `scale(${a})`}}>easier</div>
      <div style={{fontSize: 80, lineHeight: 1.05, fontWeight: 700, color: C.cream, textTransform: 'uppercase', marginTop: 50,
        transform: `translateY(${(1 - b) * 60}px)`, opacity: b}}>
        Point your AI<br />at your phone
      </div>
      <div style={{marginTop: 50, background: TERM, border: `4px solid ${C.grid}`, borderRadius: 24, padding: '24px 50px', minWidth: 560, textAlign: 'left',
        fontFamily: MONO, fontSize: 96, fontWeight: 700, color: '#ffffff', opacity: box, boxShadow: '0 30px 60px rgba(0,0,0,.35)'}}>
        <span style={{color: MINT}}>&gt; </span>{said.slice(0, n)}
        {n < said.length ? <span style={{display: 'inline-block', width: 46, height: 90, background: MINT, verticalAlign: 'middle', marginLeft: 6}} /> : null}
      </div>
      <div style={{fontSize: 40, marginTop: 70, opacity: c, letterSpacing: 2}}>
        <span style={{color: C.cream, fontWeight: 700}}>CRAFT </span><span style={{color: C.pink, fontWeight: 700}}>READY</span>
        <span style={{color: '#c9dcd3'}}>  ·  Privacy First</span>
      </div>
    </AbsoluteFill>
  );
};

// ---------- Scene B: the terminal ----------
type Line = {at: number; kind: 'user' | 'tool' | 'out' | 'say' | 'ok' | 'warn' | 'gap'; text: string; type?: number};
const D = 9.6; // terminal starts after the old-way and 'fix it' cards
const RAW_LINES: Line[] = [
  {at: 4.9, kind: 'user', text: 'Fix it: de-Google my phone.', type: 1.5},
  {at: 6.6, kind: 'tool', text: 'phone.py doctor'},
  {at: 7.1, kind: 'ok', text: '✓ OPPO CPH2629 ready'},
  {at: 7.7, kind: 'tool', text: 'phone.py audit  (read-only)'},
  {at: 8.3, kind: 'out', text: '488 apps on · Android 16'},
  {at: 8.9, kind: 'warn', text: 'Car key app    → protected'},
  {at: 9.5, kind: 'warn', text: 'Google Wallet  → protected'},
  {at: 10.9, kind: 'say', text: 'What must keep working?'},
  {at: 12.0, kind: 'user', text: 'Car key, Wallet, email.', type: 1.2},
  {at: 13.9, kind: 'say', text: 'Batch 1, every change undoable:'},
  {at: 14.5, kind: 'out', text: 'Gemini · Karaoke · Omoji'},
  {at: 15.0, kind: 'out', text: 'Facebook preloads ×3'},
  {at: 15.5, kind: 'out', text: 'Kids Space · Link to Windows'},
  {at: 16.3, kind: 'say', text: 'OK to go?'},
  {at: 17.2, kind: 'user', text: 'Approve all.', type: 0.8},
  {at: 18.9, kind: 'tool', text: 'phone.py disable'},
  {at: 19.2, kind: 'out', text: 'one at a time, each one checked'},
  {at: 19.7, kind: 'ok', text: '✓ User manual    verified off'},
  {at: 20.1, kind: 'ok', text: '✓ Gemini         verified off'},
  {at: 20.7, kind: 'ok', text: '✓ Facebook ×3    verified off'},
  {at: 21.3, kind: 'ok', text: '✓ Karaoke        verified off'},
  {at: 22.3, kind: 'say', text: 'Batch 2: Photos, Drive, Keep, Meet'},
  {at: 23.1, kind: 'ok', text: '✓ 7 more         verified off'},
  {at: 26.1, kind: 'warn', text: '✕ Oppo Instant Apps'},
  {at: 26.7, kind: 'warn', text: '  vendor kept it on. Moving on.'},
];
const LINES = RAW_LINES.map((l) => ({...l, at: l.at + D}));
const RAW_HEADINGS: [number, number, string, string][] = [
  [4.5, 10.8, 'Plug in. Say fix it.', 'It reads the phone first'],
  [10.8, 18.8, 'It asks first', 'What must keep working?'],
  [18.8, 25.9, 'Only what I OK', 'Switched off, never deleted'],
  [25.9, 30.2, 'Oppo said no', 'Reported, never forced'],
];
const HEADINGS = RAW_HEADINGS.map(([a, b, h, sub]) => [a + D, b + D, h, sub] as [number, number, string, string]);

const Terminal: React.FC = () => {
  const frame = useCurrentFrame();
  const t = frame / 30;
  const shown = LINES.filter((l) => t >= l.at);
  const visible = shown.slice(-17);
  const head = HEADINGS.find(([a, b]) => t >= a && t < b) ?? HEADINGS[HEADINGS.length - 1];
  const hIn = spring({frame: frame - S(head[0]), fps: 30, config: {damping: 14}});
  const color = (k: Line['kind']) => ({user: '#ffffff', tool: MINT, out: '#c9dcd3', say: C.cream, ok: MINT, warn: '#ffc27d', gap: ''}[k]);
  return (
    <AbsoluteFill style={{padding: '120px 56px 0', flexDirection: 'column'}}>
      <div style={{height: 260, transform: `translateY(${(1 - hIn) * -30}px)`, opacity: hIn}}>
        <div style={{fontSize: 104, fontWeight: 700, color: C.cream, textTransform: 'uppercase', lineHeight: 1}}>{head[2]}</div>
        <div style={{fontSize: 52, color: C.pink, marginTop: 14}}>{head[3]}</div>
      </div>
      <div style={{background: TERM, borderRadius: 30, border: `4px solid ${C.grid}`, height: 1420, overflow: 'hidden', boxShadow: '0 30px 60px rgba(0,0,0,.35)'}}>
        <div style={{height: 76, display: 'flex', alignItems: 'center', gap: 16, padding: '0 30px', background: '#12291f', fontFamily: MONO, fontSize: 30, color: '#7fa897'}}>
          <span style={{width: 22, height: 22, borderRadius: 11, background: C.pink}} />
          <span style={{width: 22, height: 22, borderRadius: 11, background: '#e7c26b'}} />
          <span style={{width: 22, height: 22, borderRadius: 11, background: MINT}} />
          <span style={{marginLeft: 14}}>claude — ~/my-phone</span>
        </div>
        <div style={{padding: '26px 34px', fontFamily: MONO, fontSize: 40, lineHeight: 1.6}}>
          {visible.map((l) => {
            let text = l.text;
            let cursor = false;
            if (l.kind === 'user' && l.type) {
              const n = Math.floor(interpolate(t, [l.at, l.at + l.type], [0, text.length], clamp));
              cursor = n < text.length;
              text = text.slice(0, n);
            }
            const pre = {user: '> ', tool: '● ', say: '● ', out: '  ', ok: '  ', warn: '  ', gap: ''}[l.kind];
            const box = l.kind === 'user' ? {background: '#16352a', borderLeft: `8px solid ${MINT}`, borderRadius: 8, padding: '4px 16px', margin: '10px 0'} : {};
            return (
              <div key={l.at} style={{color: color(l.kind), whiteSpace: 'pre', fontWeight: l.kind === 'user' || l.kind === 'say' ? 700 : 400, ...box}}>
                <span style={{color: l.kind === 'user' ? MINT : l.kind === 'say' ? C.cream : MINT}}>{pre}</span>
                {l.kind === 'tool' ? <>Bash(<span style={{color: '#ffffff'}}>{text}</span>)</> : text}
                {cursor ? <span style={{display: 'inline-block', width: 22, height: 44, background: MINT, verticalAlign: 'middle', marginLeft: 4}} /> : null}
              </div>
            );
          })}
        </div>
      </div>
    </AbsoluteFill>
  );
};

// ---------- Scene C: results and score ----------
const ROWS: [string, boolean][] = [
  ['User manual', true], ['Gemini', true], ['Facebook preloads ×3', true],
  ['Google Photos (cloud copy stays)', true], ['Bluetooth scanning', true], ['Oppo Instant Apps: vendor kept it', false],
];
const Meter: React.FC<{label: string; value: number; start: number; big?: boolean}> = ({label, value, start, big}) => {
  const frame = useCurrentFrame();
  const p = interpolate(frame, [start, start + S(1.2)], [0, value], clamp);
  return (
    <div style={{marginTop: big ? 0 : 26}}>
      <div style={{display: 'flex', justifyContent: 'space-between', color: C.cream, fontSize: big ? 64 : 46, fontWeight: 700, textTransform: 'uppercase'}}>
        <span>{label}</span><span style={{color: big ? C.pink : C.cream}}>{Math.round(p)}{big ? '/100' : ''}</span>
      </div>
      <div style={{height: big ? 52 : 30, background: '#163a2d', borderRadius: 26, marginTop: 10, overflow: 'hidden', border: `3px solid ${C.grid}`}}>
        <div style={{width: `${p}%`, height: '100%', background: big ? C.pink : MINT, borderRadius: 26}} />
      </div>
    </div>
  );
};
const Results: React.FC = () => {
  const frame = useCurrentFrame();
  const base = S(39.9);
  const card = S(43.6); // "And my daily phone?"
  const k = spring({frame: frame - card, fps: 30, config: {damping: 13}});
  const nfl = spring({frame: frame - card - S(2.6), fps: 30, config: {damping: 9, stiffness: 180}});
  return (
    <AbsoluteFill style={{padding: '120px 64px 0', flexDirection: 'column'}}>
      <div style={{fontSize: 104, fontWeight: 700, color: C.cream, textTransform: 'uppercase', lineHeight: 1}}>17 changes</div>
      <div style={{fontSize: 52, color: C.pink, marginTop: 14}}>Every one with an undo · OPPO test run</div>
      <div style={{marginTop: 40}}>
        {ROWS.map(([name, ok], i) => {
          const a = spring({frame: frame - base - 6 - i * 6, fps: 30, config: {damping: 14}});
          return (
            <div key={name} style={{display: 'flex', alignItems: 'center', gap: 26, fontSize: 48, color: ok ? C.cream : '#ffc27d', padding: '14px 0',
              borderBottom: `3px dashed ${C.grid}`, opacity: a, transform: `translateX(${(1 - a) * 60}px)`}}>
              <span style={{fontFamily: MONO, fontWeight: 700, color: ok ? MINT : '#ffc27d', width: 50}}>{ok ? '✓' : '✕'}</span>{name}
            </div>
          );
        })}
      </div>
      <div style={{marginTop: 56, background: '#173f31', borderRadius: 30, padding: '40px 44px', border: `4px solid ${C.grid}`,
        opacity: k, transform: `translateY(${(1 - k) * 80}px)`, position: 'relative'}}>
        <div style={{fontSize: 60, fontWeight: 700, color: C.cream, textTransform: 'uppercase'}}>My daily phone</div>
        <div style={{fontSize: 40, color: '#c9dcd3', marginTop: 6, marginBottom: 26}}>Samsung SM-S948B · measured today</div>
        <Meter label="De-Googled" value={76} start={card + S(1.0)} big />
        <Meter label="De-Google" value={72} start={card + S(1.6)} />
        <Meter label="De-Samsung" value={85} start={card + S(1.9)} />
        <div style={{position: 'absolute', right: 30, bottom: -70, fontSize: 84, fontWeight: 700, color: C.pink, textTransform: 'uppercase',
          border: `8px solid ${C.pink}`, borderRadius: 20, padding: '0 24px', background: C.green,
          transform: `scale(${nfl}) rotate(6deg)`, opacity: nfl > 0.01 ? 1 : 0}}>Not for long</div>
      </div>
    </AbsoluteFill>
  );
};

// ---------- Scene D: end card ----------
const End: React.FC = () => {
  const frame = useCurrentFrame();
  const base = S(48.6);
  const a = spring({frame: frame - base, fps: 30, config: {damping: 10}});
  const b = interpolate(frame, [base + S(1.0), base + S(1.6)], [0, 1], clamp);
  const c = interpolate(frame, [base + S(2.0), base + S(2.6)], [0, 1], clamp);
  return (
    <AbsoluteFill style={{justifyContent: 'center', alignItems: 'center', flexDirection: 'column', textAlign: 'center', padding: 70}}>
      <div style={{fontSize: 230, fontWeight: 700, color: C.pink, textTransform: 'uppercase', transform: `scale(${a}) rotate(-4deg)`, lineHeight: 1}}>Beat me.</div>
      <div style={{fontSize: 84, fontWeight: 700, color: C.cream, textTransform: 'uppercase', lineHeight: 1.05, marginTop: 60, opacity: b}}>
        Point your AI<br />at your phone.<br /><span style={{color: C.pink}}>Say: fix it.</span>
      </div>
      <svg width={860} height={60} style={{margin: '40px 0', opacity: b}}>
        <line x1={0} y1={30} x2={860 * b} y2={30} stroke={C.pink} strokeWidth={10} strokeDasharray="30 18" />
      </svg>
      <div style={{fontFamily: MONO, fontSize: 48, color: MINT, opacity: c}}>craftready.store/blog</div>
      <div style={{fontSize: 36, color: '#c9dcd3', marginTop: 70, opacity: c}}>Google suspend me? No. <span style={{color: C.pink}}>I suspend them.</span></div>
      <div style={{fontSize: 56, fontWeight: 700, marginTop: 90, opacity: c, letterSpacing: 2}}>
        <span style={{color: C.cream}}>CRAFT </span><span style={{color: C.pink}}>READY</span>
        <span style={{color: C.cream, fontWeight: 400, fontSize: 40}}>  ·  Privacy First</span>
      </div>
    </AbsoluteFill>
  );
};

export const TRAILER_SECONDS = 56;

export const Trailer: React.FC = () => {
  const frame = useCurrentFrame();
  return (
    <Mat>
      <AbsoluteFill style={{opacity: fade(frame, -8, S(9.7))}}><OldWay /></AbsoluteFill>
      <AbsoluteFill style={{opacity: fade(frame, S(9.5), S(14.3))}}><NewWay /></AbsoluteFill>
      <AbsoluteFill style={{opacity: fade(frame, S(14.1), S(40.0))}}><Terminal /></AbsoluteFill>
      <AbsoluteFill style={{opacity: fade(frame, S(39.8), S(48.7))}}><Results /></AbsoluteFill>
      <AbsoluteFill style={{opacity: fade(frame, S(48.5), S(TRAILER_SECONDS) + 9)}}><End /></AbsoluteFill>
    </Mat>
  );
};
