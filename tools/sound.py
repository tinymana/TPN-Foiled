"""The show's sound effects and beds, made from scratch with math, so there is nothing to license.   python tools/sound.py [theme_raw.mp3]
   theme.mp3 came from ElevenLabs Music: a ten second rise, then the groove drops at DROP seconds. The opening times the announcer so the logo lands on that drop."""
import os, subprocess, sys, wave, numpy as np
from scipy.signal import butter, sosfilt, fftconvolve
SR = 44100; R = np.random.default_rng(7); A = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'studio', 'assets', 'sfx'); os.makedirs(A, exist_ok=True)
T = lambda d: np.arange(int(d * SR)) / SR; hz = lambda m: 440 * 2 ** ((m - 69) / 12); N = lambda d: R.normal(size=int(d * SR)); tau = 2 * np.pi
flt = lambda x, f, k='low', n=2: sosfilt(butter(n, f, k, fs=SR, output='sos'), x)
def room(x, s=1.2, wet=.25, lo=3800): n = int(s * SR); ir = flt(R.normal(size=n), lo) * np.exp(-np.arange(n) / SR * 5 / s); ir /= np.sqrt((ir ** 2).sum()); y = np.concatenate([x, np.zeros(n // 2)]); return y + fftconvolve(y, ir)[:len(y)] * wet
def add(b, at, y, g=1.): i = int(at * SR); y = y[:max(0, len(b) - i)]; b[i:i + len(y)] += y * g
def save(name, y, lufs=-20, rate='96k'):
    y = y / (np.abs(y).max() + 1e-9) * .8; k = int(.01 * SR); y[:64] *= np.linspace(0, 1, 64); y[-k:] *= np.linspace(1, 0, k)
    with wave.open('/tmp/x.wav', 'wb') as w: w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((y * 32767).astype('<i2').tobytes())
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', '/tmp/x.wav', '-ar', '44100', '-b:a', rate, os.path.join(A, name + '.mp3')], check=True); print(name, round(len(y) / SR, 2))
def brass(ms, d):
    x = T(d); y = sum(2 * ((hz(m + c) * x * 1 + R.random()) % 1) - 1 for m in ms for c in (-.07, .05)); return flt(y, 1500) * np.minimum(1, x / .02) * np.exp(-x * 2.6)
def trem(m, d): x = T(d); s = sum(np.sin(tau * hz(m) * k * x) / k for k in range(1, 7)); return s * np.exp(-x * 2.2) * (.65 + .35 * np.sin(tau * 7.5 * x))
b = np.zeros(int(2.6 * SR)); [add(b, t, brass(m, 1.6), g) for t, m, g in ((0, (38, 50, 53, 56), .5), (.0, (62, 65, 68), .22))]; add(b, .02, trem(50, 2.4), .7); add(b, 0, np.sin(tau * (45 * T(1.2) + 8 * np.exp(-T(1.2) * 20))) * np.exp(-T(1.2) * 4), 2.2); save('sting', room(b, 2, .35))
x = T(1.3); save('ding', room(sum(np.sin(tau * f * x) * np.exp(-x * k) * g for f, k, g in ((1568, 4, 1), (3150, 7, .4), (4710, 10, .2))), .8, .15))
x = T(.75); save('buzz', flt(np.sign(np.sin(tau * 118 * x)) + .6 * np.sign(np.sin(tau * 121 * x)), 1500) * np.minimum(1, x / .01))
k = lambda: flt(N(.12) * np.exp(-T(.12) * 70), 900) * 3 + np.sin(tau * 92 * T(.12)) * np.exp(-T(.12) * 34) * 1.4
b = np.zeros(int(1.6 * SR)); [add(b, t, k(), g) for t, g in ((0, 1), (.26, .85), (.62, 1.1))]; save('knock', room(flt(b, 1400), 1.6, .5, 1800))
x = T(1.5); f = 210 + 90 * np.sin(x * 2.1) + 25 * np.sin(x * 23); g = (np.sin(tau * 13 * x + 3 * np.sin(x * 3)) > .1) * 1.; save('creak', room(flt(flt((2 * ((np.cumsum(f) / SR) % 1) - 1) * flt(g, 60), [260, 2600], 'band'), 2600) * np.sin(np.pi * x / 1.5) ** .6, 1.2, .4))
b = np.zeros(int(3.2 * SR)); [add(b, i * .0 + j / 5 + R.random() * .06, flt(N(.02) * np.exp(-T(.02) * 400), [2500, 9000], 'band'), .4 + R.random()) for j in range(15) for i in range(5)]; save('ticks', b)
x = T(6); save('hum', (np.sin(tau * 60 * x) + .5 * np.sin(tau * 120 * x + 1) + .25 * np.sin(tau * 180 * x) + .05 * flt(N(6), [2000, 5000], 'band')) * np.minimum(1, x / .8) * np.minimum(1, (6 - x) / .8))
x = T(9); m = .5 + .5 * np.sin(tau * x / 4.5 - 1); save('wind', sum(flt(N(9), [f, f * 1.5], 'band') * (.4 + m * g) for f, g in ((180, 1), (420, .9), (760, .5))) * np.minimum(1, x / 2) * np.minimum(1, (9 - x) / 2.5))
b = np.zeros(int(1.1 * SR))
for i in range(9): d = .05; y = T(d); add(b, i * .085 + R.random() * .02, np.sin(tau * np.cumsum(3100 + 2200 * np.sin(np.pi * y / d) * (1 - i * .05)) / SR) * np.sin(np.pi * y / d), .5 + .5 * R.random())
save('chitter', room(flt(b, 900, 'high'), .5, .15))
x = T(1.2); save('static', flt(N(1.2), [700, 7000], 'band') * (.5 + .5 * flt(R.random(len(x)), 30)) * np.minimum(1, x / .02) + .25 * np.sin(tau * np.cumsum(1400 + 900 * np.sin(x * 9)) / SR) * np.exp(-x * 3))
x = T(.35); save('track', flt(N(.35), [300, 5000], 'band') * np.exp(-x * 7) + .5 * np.sin(tau * np.cumsum(300 - 600 * x) / SR) * np.exp(-x * 9))
x = T(.35); save('stamp', room(flt(N(.35), 700) * np.exp(-x * 38) * 4 + np.sin(tau * 78 * x) * np.exp(-x * 24) * 1.6, .5, .12))
x = T(.4); save('paper', flt(N(.4), [1800, 9000], 'band') * np.sin(np.pi * x / .4) ** 2 * (.6 + .4 * np.sign(np.sin(x * 90))))
b = np.zeros(int(1.5 * SR)); t = 0
while t < 1.35: d = .07 + R.random() * .07; y = T(d); add(b, t, flt(N(d), [2200, 7000], 'band') * np.sin(np.pi * y / d), .5 + .5 * R.random()); t += d + R.random() * .05
save('scribble', b)
def bell(d): x = T(d); return (np.sin(tau * 1180 * x) + .8 * np.sin(tau * 1490 * x) + .4 * np.sin(tau * 2970 * x)) * (.55 + .45 * np.sign(np.sin(tau * 19 * x))) * np.minimum(1, x / .01) * np.minimum(1, (d - x) / .02)
b = np.zeros(int(3 * SR)); add(b, 0, bell(1.5)); x = T(1.2); add(b, 1.5, (np.sin(tau * 1180 * x) + .6 * np.sin(tau * 1490 * x)) * np.exp(-x * 5), .5); save('ring', room(b, .7, .2))
x = T(.22); save('pickup', room(flt(N(.22), [500, 4000], 'band') * np.exp(-x * 45) * 2 + np.sin(tau * 160 * x) * np.exp(-x * 40), .3, .1))
# the bunker itself: pipes, a transformer, a far-off drip. Loops every 24 seconds
x = T(24); b = .5 * np.sin(tau * 50 * x) + .3 * np.sin(tau * 100 * x) + .12 * np.sin(tau * 200 * x) + flt(N(24), [60, 300], 'band') * 1.4 + flt(N(24), [1500, 4000], 'band') * .05
for t in (3.2, 9.7, 10.1, 17.4): y = T(.12); add(b, t, np.sin(tau * np.cumsum(900 + 900 * y / .12) / SR) * np.exp(-y * 40), .35)
save('bunker', b, rate='64k')
# a quiet, suspicious bed for the darker segments. 64 beats, loops
q = 60 / 92; b = np.zeros(int(64 * q * SR)); bass = (38, 38, 45, 44, 41, 41, 40, 37)
for i in range(64):
    x = T(q * 1.6); m = bass[(i // 2) % 8] + (12 if i % 8 == 7 else 0)
    if i % 2 == 0 or i % 8 == 7: add(b, i * q, (np.sin(tau * hz(m) * x) + .35 * np.sin(tau * hz(m) * 2 * x)) * np.exp(-x * 3.2) * np.minimum(1, x / .006), .8)
    if i % 4 == 2: add(b, i * q, flt(N(.18), [2000, 8000], 'band') * np.exp(-T(.18) * 22), .12)
    if i % 2: add(b, (i + .5) * q, flt(N(.05), 6000, 'high') * np.exp(-T(.05) * 90), .07)
for t, m in ((4, 62), (7.5, 65), (12, 61), (20, 57), (23.5, 62), (28, 56), (36, 62), (39.5, 68), (44, 65), (52, 57), (55.5, 53), (60, 56)): add(b, t * q, trem(m, 2.6), .16)
save('bed', room(b, 1.8, .3)[:len(b)], rate='96k')
if len(sys.argv) > 1: subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', sys.argv[1], '-af', 'loudnorm=I=-17:TP=-1.5:LRA=14', '-ar', '44100', '-b:a', '160k', os.path.join(A, 'theme.mp3')], check=True)
