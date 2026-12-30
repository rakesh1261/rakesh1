# Ep 6 v2 (30 Dec 2026): TTSForFree Swara (hi-IN neural) voice, one MP3 per line in src/swara/l{i}.mp3.
# Replaces the robotic Kokoro take. Speech segments found by silencedetect, dead air squeezed,
# then sped up. Usage: audio_swara.py tempo
import subprocess, json, sys, re
TEMPO = float(sys.argv[1])
SR = 48000
# phrase-start segment indices per line (caption chunks), picked by listening/segment text
STARTS = [[0, 1, 3], [0, 1, 2], [0, 2, 3], [0, 2], [0, 2, 3], [0, 3, 4], [0, 2, 4, 5]]
SHORT, LONG, LG = 0.10, 0.20, 0.22          # gaps after tempo (s)
def segs(f):
    out = subprocess.run(["ffmpeg", "-i", f, "-af", "silencedetect=noise=-35dB:d=0.15", "-f", "null", "-"],
                         capture_output=True, text=True).stderr
    ev = [(m[0], float(m[1])) for m in re.findall(r"silence_(start|end): ([0-9.]+)", out)]
    d = float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", f]))
    s, res, cur = [], [], 0.0
    for k, v in ev:
        if k == "start":
            if v > cur + 0.05: res.append((max(0, cur - 0.03), v + 0.04))
        else: cur = v
    if cur < d - 0.05 and (not ev or ev[-1][0] == "end"): res.append((cur - 0.03, d))
    return res
t = 0.15; parts = []; timing = []; phr = []
for li in range(7):
    f = f"src/swara/l{li}.mp3"; sg = segs(f); ls = t; ps = []
    assert len(sg) > max(STARTS[li]), (li, sg)
    for j, (a, b) in enumerate(sg):
        if j in STARTS[li]: ps.append(round(t, 3))
        parts.append((f, a, b, t)); t += (b - a) / TEMPO
        if j < len(sg) - 1:
            gap = sg[j + 1][0] - b
            t += SHORT if gap < 0.6 else LONG
    timing.append((round(ls, 3), round(t, 3))); phr.append(ps); t += LG
total = t - LG + 1.0
inp = sum([["-i", p[0]] for p in parts], [])
fc = "".join(f"[{i}]atrim={a:.3f}:{b:.3f},asetpts=PTS-STARTPTS,atempo={TEMPO},afade=t=in:d=0.01,adelay={int(st*1000)}[d{i}];"
             for i, (_, a, b, st) in enumerate(parts))
fc += "".join(f"[d{i}]" for i in range(len(parts))) + \
      f"amix=inputs={len(parts)}:normalize=0,apad,atrim=0:{total:.3f},highpass=f=80,equalizer=f=3500:t=q:w=1:g=2,loudnorm=I=-15:TP=-1.5:LRA=9[out]"
subprocess.run(["ffmpeg", "-y", "-loglevel", "error", *inp, "-filter_complex", fc, "-map", "[out]", "-ar", str(SR), "voice.wav"], check=True)
json.dump({"timing": timing, "phrases": phr, "total": round(total, 3)}, open("timing.json", "w"))
print(timing); print(phr); print("total", round(total, 2))
