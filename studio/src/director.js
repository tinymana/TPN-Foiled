// The vision mixer. Reads the script and cuts the show: who's talking, who's reacting, what's on the table. Same segment, same cuts, every time.
const hash = s => { let h = 2166136261; for (const c of String(s)) h = Math.imul(h ^ c.charCodeAt(0), 16777619); return (h >>> 0) / 4294967296 }
export const CUTS = { 1: 'two', 2: 'lenny', 3: 'hank', 4: 'EVIDENCE_BOARD', 5: 'OVERHEAD', 6: 'security', 7: 'CLOSE', 8: 'FULL' }
/** Returns shots: {s, e, cam, ev?, full?, board?, note?, inset?}. cam is one of the bunker's cameras, or 'table' for paper. */
export function direct(seg) {
  const out = [], L = seg.lines.filter(l => !l.do), ev = seg.evidence || {}; let rank = -1
  const cut = (s, cam, o = {}) => { s = Math.max(0, +s.toFixed(2)); const p = out.at(-1), pri = o.pri || 0; if (p && s - p.s < (pri > 1 ? .5 : 1.15)) { if (pri >= rank) out.pop(); else return } else if (p && p.cam === cam && !o.ev && !p.ev && !o.board && !o.note && pri < 1) return; out.push({ s, cam, ...o }); rank = pri }
  if (seg.kind === 'opening') return [{ s: 0, e: seg.drop - 4.2, cam: 'security', full: 'opening' }, { s: seg.drop - 4.2, e: seg.drop, cam: 'lenny_xcu', full: 'opening' }, { s: seg.drop, e: seg.drop + 3.6, cam: 'two_push', full: 'logo' }, { s: seg.drop + 3.6, e: seg.drop + 6.0, cam: 'lenny_in', full: 'starring', star: 'lenny' }, { s: seg.drop + 6.0, e: seg.drop + 8.4, cam: 'hank_in', full: 'starring', star: 'hank' }, { s: seg.drop + 8.4, e: seg.dur, cam: 'wide', full: 'ending' }]
  if (seg.lead > 1) cut(0, 'two_push', { full: 'card' }); cut(Math.max(0, seg.lead - .25), seg.kind === 'cold_open' ? 'two' : 'two_push', { pri: 1 })
  let shown = null, until = 0, boardOn = false, streak = 0, prev = null
  const single = (l, r) => { const w = l.who; if (shown && ev[shown] && !boardOn) return [w + '_in', { inset: shown }]; if (l.act === 'camlean') return [w + '_xcu', { pri: 1 }]; if (l.mood === 'whisper' && r < .35) return [w + '_xcu']; if (/partner/.test(l.look) && r > .8) return [w + '_side']; return [w] }
  for (const [i, l] of L.entries()) {
    if (l.who === 'announcer') continue; const r = hash(seg.id + i), d = l.e - l.s, at = l.s - .14
    if (l.note) { cut(l.s - .1, 'table', { note: l, pri: 3 }); cut(l.e, 'two', { pri: 1 }); prev = null; continue }
    if (l.board) { boardOn = true; cut(at, 'table', { board: l.board, pri: 2 }); if (d > 4.6) cut(l.s + Math.max(2.8, d * .62), l.who, { pri: 1 }); prev = l.who; continue }
    if (l.show === '') { shown = null } else if (l.show && l.show !== shown) {
      shown = l.show; const memo = ev[shown]?.form === 'memo', hold = Math.min(Math.max(memo ? 4.2 : 2.5, d * .55), memo ? 7 : 3.8), start = d > 2.6 ? l.s + Math.min(1.1, d * .3) : at; if (start !== at) cut(at, ...single({ ...l, act: '' }, .5)); cut(start, 'table', { ev: shown, pri: 2 }); until = start + hold; if (l.e - until > 1.2) cut(until, l.who + '_in', { inset: shown, pri: 1 }); prev = l.who; streak = 0; continue }
    if (at < until - .3) { if (l.e > until + .5) cut(until, l.who + '_in', { inset: shown, pri: 1 }); prev = l.who; continue }
    if (l.look === 'door' && seg.cues.some(c => c.do === 'door' && c.arg === 'on' && c.s <= l.s + .1)) { cut(at, r < .5 ? 'door' : 'security', { pri: 1 }); prev = l.who; continue }
    if (l.look === 'phone') { cut(at, 'two', { pri: 1 }); prev = l.who; continue } if (l.look === 'mug') { cut(at, 'mug', { pri: 1 }); cut(l.s + 1.6, l.who); prev = l.who; continue }
    streak = prev && prev !== l.who && d < 2.1 ? streak + 1 : 0
    if (streak >= 2 && !shown && r < .72) cut(at, r < .25 ? 'wide' : 'two'); else if (prev !== l.who || hash(i + seg.id) < .4) cut(at, ...single(l, r)); if (d > 6.5 && !shown) cut(l.s + d * .55, r < .5 ? 'two' : (l.who === 'lenny' ? 'hank' : 'lenny'))        // what does the other one think?
    if (d > 6.5 && !shown && r >= .5) cut(l.s + d * .55 + 1.7, l.who); prev = l.who }
  // silences belong to the face that has to live with them
  for (const c of seg.cues) { if (c.do === 'beat' && +c.arg >= .9) { const p = L.findLast(l => l.e <= c.s + .05), n = L.find(l => l.s >= c.s); if (!p || p.note || n?.note) continue; const o = p.who === 'lenny' ? 'hank' : 'lenny', long = +c.arg >= 1.5; insert(out, c.s + .08, c.s + +c.arg - .1, { cam: hash(c.s) < .16 && !long ? 'two' : o + (long ? '_xcu' : '') }) }
    if (c.do === 'phone' && c.arg.startsWith('ring')) insert(out, c.s, c.s + 1.5, { cam: 'phone' }, 1); if (c.do === 'sfx' && /knock|creak/.test(c.arg)) insert(out, c.s, c.s + 1.7, { cam: 'door' }, 1); if (c.do === 'redlight' && c.arg === 'on') insert(out, c.s, c.s + 1.6, { cam: 'security' }, 1); if (c.do === 'coffee') insert(out, c.s, c.s + 1.5, { cam: 'mug' }, 1) }
  const S = out.map((s, i) => ({ ...s, e: out[i + 1]?.s ?? seg.dur })); for (const s of S) if (s.cam === 'wide' && hash(seg.id + s.s) < .35) s.cam = hash(s.s) < .5 ? 'security' : 'security2'; return S
}
function insert(out, a, b, shot, force) { a = +a.toFixed(2); b = +b.toFixed(2); if (b - a < .7) return; const i = out.findLastIndex(s => s.s <= a); if (i < 0) return; const cur = out[i]; if (!force && (cur.cam === 'table' || a - cur.s < .9)) return; const next = out[i + 1]; if (next && next.s < b + .25) { if (next.s < b - .6 && !force) return; out.splice(i + 1, 0, { s: a, ...shot }); if (next.s < b) next.s = b } else { const back = { ...cur, s: b, full: undefined }; if (back.ev) { back.cam = 'two'; back.ev = undefined } out.splice(i + 1, 0, { s: a, ...shot }, back) } }
export const shotAt = (S, t) => { let a = S[0]; for (const s of S) if (s.s <= t) a = s; return a }
