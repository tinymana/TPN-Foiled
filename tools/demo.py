"""Packs the pilot for the demo page, which needs no server: studio/?demo . Lines without a recording play silently, with captions.   python tools/demo.py"""
import json, os, subprocess, sys
R = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'); sys.path.insert(0, R); from show import schedule, script, voice
D = os.path.join(R, 'studio', 'demo'); segs = script.folder(os.path.join(R, 'episodes', 'pilot')); segs.append(schedule.bumper(["Declassified", "Big If True", "Bunker Survival"], __import__('random').Random(3))); segs += [s for s in script.folder(os.path.join(R, 'episodes', 'shelf')) if s['kind'] in ('declassified', 'big_if_true', 'survival')]
for s in segs:
    for l in s['lines']:
        if l['who'] == 'announcer': subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', voice.path(voice.name(l)), '-b:a', '96k', os.path.join(D, 'announcer.mp3')], check=True); l.update(voice='demo', url='./demo/announcer.mp3', dur=voice.length(voice.name(l)))
json.dump({'segments': segs}, open(os.path.join(D, 'show.json'), 'w'), ensure_ascii=False, separators=(',', ':')); print(len(segs), 'segments', os.path.getsize(os.path.join(D, 'show.json')) // 1000, 'KB')
