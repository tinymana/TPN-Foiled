"""Puts a designed voice into the show.   python tools/voices.py lenny preview.mp3
   The same for hank and announcer. The announcer's own recording is also the opening line, word for word."""
import os, subprocess, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')); from show import script, voice
who, src = sys.argv[1:3]; V = os.path.join(voice.HERE, 'voices'); out = os.path.join(V, who + '_ref.wav'); cut = 'silenceremove=start_periods=1:start_threshold=-45dB,areverse,silenceremove=start_periods=1:start_threshold=-45dB,areverse,'
subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', src, '-af', cut + 'loudnorm=I=-20:TP=-2', '-ac', '1', '-ar', '24000', '-c:a', 'pcm_s16le', out], check=True)
if who == 'announcer':
    d = os.path.join(V, 'lines'); os.makedirs(d, exist_ok=True); [os.remove(os.path.join(d, f)) for f in os.listdir(d)]
    l = next(l for l in script.load(os.path.join(voice.HERE, '..', 'episodes', 'pilot', '01-opening.txt'))['lines'] if l['who'] == 'announcer'); p = os.path.join(d, voice.name(l) + '.wav')
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', src, '-af', cut + 'loudnorm=I=-17:TP=-1.5,apad=pad_dur=0.1', '-ac', '1', '-ar', '24000', '-c:a', 'pcm_s16le', p], check=True); print(os.path.basename(p))
print(out, os.path.getsize(out))
