Three short recordings decide how everybody sounds: `lenny_ref.wav`, `hank_ref.wav` and `announcer_ref.wav`. 10 to 15 seconds of clean speech each.
Only use voices designed for these characters. Swap one with `python tools/voices.py lenny new.mp3`, then `npm run build`. The PC records every line again in the new voice.
`lines/` holds recordings that ship with the show: the opening announcement.
