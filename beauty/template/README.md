Reel template for Beautywali Didi (approved format, 11 Dec 2026).
- audio.py: cuts voice lines from src/raw.wav using silencedetect segments (edit `segs`), speeds 1.15x, pause 0.28s, loudnorm -> voice.wav + timing.json
- render.py: 1080x1920 30fps cairo renderer; pink-black gradient, gold frame, bokeh, logo pill top, follow bar bottom, synced captions (CAPS), one scene per voice line (edit CAPS and scene()). Needs `pip install cairocffi`, Poppins font, ffmpeg. Run from the episode folder with out/ created.
