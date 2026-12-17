// Puts a piece of evidence on paper: photo, memo, sketch or handwritten note, with its stamp.
import { picture } from './art.js'
const STAMP = { record: ['ON THE RECORD', '#4c5b22'], claim: ['UNVERIFIED', '#1d2b4f'], folklore: ['FOLKLORE', '#6a3d12'], ours: ['WE MADE THIS UP', '#b3121d'] }
export const stampName = s => STAMP[s]?.[0] || ''
export const FONTS = ['40px "Special Elite"', '40px "Courier Prime"', '700 40px "Courier Prime"', '40px "Gochi Hand"', '40px "Patrick Hand"', '600 40px "Barlow Condensed"', '700 40px "Barlow Condensed"']
let grain; function paper(c, w, h, col, seed) {
  if (!grain) { grain = document.createElement('canvas'); grain.width = grain.height = 256; const g = grain.getContext('2d'), d = g.createImageData(256, 256); let r = 9301; for (let i = 0; i < d.data.length; i += 4) { r = (r * 49297 + 233280) % 2147483647; d.data[i] = d.data[i + 1] = d.data[i + 2] = r % 256; d.data[i + 3] = 17 } g.putImageData(d, 0, 0) }
  c.fillStyle = col; c.fillRect(0, 0, w, h); const g = c.createRadialGradient(w * .45, h * .4, h * .15, w / 2, h / 2, h * .75); g.addColorStop(0, '#fff5'); g.addColorStop(1, '#6b4a1e30'); c.fillStyle = g; c.fillRect(0, 0, w, h); c.save(); c.globalCompositeOperation = 'multiply'; c.translate(-(seed * 37 % 200), -(seed * 17 % 200)); c.fillStyle = c.createPattern(grain, 'repeat'); c.fillRect(0, 0, w + 260, h + 260); c.restore()
}
function wrap(c, t, w) { const out = []; let l = ''; for (const x of t.split(' ')) { const n = l ? l + ' ' + x : x; if (c.measureText(n).width > w && l) { out.push(l); l = x } else l = n } return [...out, l] }
function stamp(c, kind, x, y, k = 1, rot = -.12) {
  const s = STAMP[kind]; if (!s) return; c.save(); c.translate(x, y); c.rotate(rot); c.scale(k, k); c.globalAlpha = .88; c.globalCompositeOperation = 'multiply'; c.font = '700 46px "Courier Prime"'; const w = c.measureText(s[0]).width + 44; c.strokeStyle = c.fillStyle = s[1]; c.lineWidth = 6; c.strokeRect(-w / 2, -40, w, 74); c.lineWidth = 2; c.strokeRect(-w / 2 + 8, -32, w - 16, 58); c.textAlign = 'center'; c.fillText(s[0], 0, 13)
  c.globalCompositeOperation = 'destination-out'; c.restore()
}
const cache = new Map()
/** Returns {cv, w, h}. Size in paper units; the canvas is drawn once and kept. */
export function evidence(e, id) {
  const key = id + JSON.stringify(e); if (cache.has(key)) return cache.get(key); const seed = [...key].reduce((a, b) => (a * 31 + b.charCodeAt(0)) % 9973, 5), cv = document.createElement('canvas'), c = cv.getContext('2d'); let W = 900, H; c.textBaseline = 'alphabetic'
  const src = e.src?.name && e.stamp !== 'ours' ? `Source: ${e.src.name.replace(/, \d{4}$/, '')}` : ''
  if (e.form === 'memo') {
    const body = e.body || []; c.font = '34px "Special Elite"'; const rows = body.flatMap(x => x ? wrap(c, x, W - 150) : ['']); H = Math.max(720, 300 + rows.length * 52 + (e.foot ? 60 : 0) + (src ? 50 : 0) + 120); cv.width = W; cv.height = H; paper(c, W, H, '#e9e0c9', seed)
    c.fillStyle = '#1d1a16'; c.textAlign = 'center'; c.font = `700 ${e.title.length > 30 ? 38 : 46}px "Courier Prime"`; c.fillText(e.title, W / 2, 108); c.fillRect(75, 136, W - 150, 4); c.fillRect(75, 144, W - 150, 1.5); c.textAlign = 'left'; let y = 205
    if (e.date) { c.font = '30px "Special Elite"'; c.textAlign = 'right'; c.fillText(e.date, W - 75, y); c.textAlign = 'left'; y += 62 } c.font = '34px "Special Elite"'
    for (const r of rows) { let x = 75; for (const bit of r.split(/(\[BLACKED OUT\])/)) { if (bit === '[BLACKED OUT]') { c.fillStyle = '#0b0a09'; c.fillRect(x, y - 30, 190, 40); c.fillStyle = '#1d1a16'; x += 198 } else { c.globalAlpha = .9; c.fillText(bit, x, y + (seed + y) % 3 * .5); c.globalAlpha = 1; x += c.measureText(bit).width } } y += 52 }
    y = H - 120; stamp(c, e.stamp, W - 240, y - 34, .95); c.fillStyle = '#4b4436'; c.font = '25px "Courier Prime"'; if (e.foot) c.fillText(e.foot, 75, H - (src ? 78 : 46)); if (src) c.fillText(src, 75, H - 44)
  } else {
    const line = e.form === 'chart' || e.form === 'sketch'; c.font = '32px "Special Elite"'; const cap = wrap(c, e.cap || '', W - 110); H = 750 + cap.length * 42 + (src ? 46 : 8); cv.width = W; cv.height = H; paper(c, W, H, line ? '#e8e3d2' : '#efece2', seed)
    c.drawImage(picture(e.art, line), 50, 50, 800, 600); c.strokeStyle = '#0003'; c.lineWidth = 2; c.strokeRect(50, 50, 800, 600); c.fillStyle = '#1d1a16'; c.font = `700 ${e.title.length > 32 ? 34 : 40}px "Courier Prime"`; c.fillText(e.title, 55, 702); c.font = '32px "Special Elite"'; c.fillStyle = '#35302a'; cap.forEach((t, i) => c.fillText(t, 55, 750 + i * 42)); if (src) { c.font = '24px "Courier Prime"'; c.fillStyle = '#5a5243'; c.fillText(src, 55, H - 32) }
    c.save(); c.translate(650, 596); c.rotate(-.1); c.globalAlpha = .82; c.fillStyle = '#efe9d8'; c.font = '700 46px "Courier Prime"'; const sw = c.measureText(stampName(e.stamp)).width + 56; c.fillRect(-sw / 2, -46, sw, 86); c.restore(); stamp(c, e.stamp, 650, 596, 1, -.1)
  }
  const r = { cv, w: W, h: H }; cache.set(key, r); if (cache.size > 90) cache.delete(cache.keys().next().value); return r
}
/** A note held up to the camera. Lenny writes in capitals and red marker, Hank in neat blue pen. */
export function note(text, who) {
  const key = who + text; if (cache.has(key)) return cache.get(key); const cv = document.createElement('canvas'), c = cv.getContext('2d'), W = 1000, H = 640; cv.width = W; cv.height = H; paper(c, W, H, who === 'hank' ? '#f1ecd9' : '#e6dcc0', key.length * 7); if (who === 'hank') { c.strokeStyle = '#8fb0c855'; c.lineWidth = 3; for (let y = 120; y < H; y += 74) { c.beginPath(); c.moveTo(0, y); c.lineTo(W, y); c.stroke() } c.strokeStyle = '#c4666655'; c.beginPath(); c.moveTo(96, 0); c.lineTo(96, H); c.stroke() }
  let px = who === 'hank' ? 84 : 150, rows; const f = who === 'hank' ? 'Patrick Hand' : 'Gochi Hand'; do { c.font = `${px}px "${f}"`; rows = wrap(c, text, W - 190); px -= 4 } while (rows.length * px * 1.15 > H - 130 || rows.some(r => c.measureText(r).width > W - 170)); c.fillStyle = who === 'hank' ? '#1f3569' : '#a80f16'; c.textAlign = 'center'; const top = H / 2 - (rows.length - 1) * px * .6 + px * .3; rows.forEach((r, i) => { c.save(); c.translate(W / 2 + 20, top + i * px * 1.2); c.rotate(who === 'hank' ? 0 : -.025 + .02 * (i % 2)); c.fillText(r, 0, 0); if (who !== 'hank') { c.globalAlpha = .5; c.fillText(r, 2, 2) } c.restore() }); const r = { cv, w: W, h: H }; cache.set(key, r); return r
}
