# Procedural royalty-free background bed (100% synthesized, no samples) + voice-ducked mix.
# Usage: music.py voice.wav out_mixed.wav [seed] [bpm]
# Writes music.wav (bed) and out_mixed.wav (voice + bed, bed sidechain-ducked under voice).
import sys, subprocess, numpy as np, soundfile as sf
voice, out = sys.argv[1], sys.argv[2]
seed = int(sys.argv[3]) if len(sys.argv) > 3 else 5
bpm = float(sys.argv[4]) if len(sys.argv) > 4 else 102
SR = 48000
dur = float(subprocess.check_output(["ffprobe","-v","error","-show_entries","format=duration","-of","csv=p=0",voice]))
n = int(dur * SR); t = np.arange(n) / SR
rng = np.random.default_rng(seed)
beat = 60 / bpm; bar = beat * 4
keys = [0, 2, 5, 7, 9]; root = 57 + keys[seed % len(keys)]          # A3-ish, varies by seed
progs = [[0, 7, 9, 5], [9, 5, 0, 7], [0, 9, 5, 7], [5, 7, 0, 9]]  # I-V-vi-IV family
prog = progs[seed % len(progs)]
def hz(m): return 440 * 2 ** ((m - 69) / 12)
def chord(deg):
    minor = deg in (9, 2, 4); return [deg, deg + (3 if minor else 4), deg + 7]
mix = np.zeros(n)
# warm pad
for b in range(int(dur / bar) + 2):
    s = int(b * bar * SR); e = min(n, int((b + 1) * bar * SR))
    if s >= n: break
    tt = t[s:e] - t[s]; env = np.minimum(1, tt / 0.4) * np.minimum(1, (bar - tt) / 0.3)
    for m in chord(prog[b % 4]):
        f = hz(root + m)
        for det in (-0.12, 0.12):
            mix[s:e] += 0.05 * env * np.sin(2 * np.pi * f * (1 + det / 100) * tt) 
        mix[s:e] += 0.02 * env * np.sin(2 * np.pi * f * 2 * tt)
# pluck arpeggio (8ths)
step = beat / 2
for k in range(int(dur / step) + 1):
    s = int(k * step * SR)
    if s >= n: break
    b = int(k * step / bar); notes = chord(prog[b % 4])
    m = root + 12 + notes[[0, 1, 2, 1, 0, 2, 1, 2][k % 8]]
    L = min(n - s, int(0.35 * SR)); tt = np.arange(L) / SR
    mix[s:s + L] += 0.07 * np.exp(-tt * 9) * (np.sin(2 * np.pi * hz(m) * tt) + 0.3 * np.sin(4 * np.pi * hz(m) * tt))
# soft kick on 1 & 3, clap on 2 & 4, hats on 8ths
for k in range(int(dur / beat) + 1):
    s = int(k * beat * SR)
    if s >= n: break
    L = min(n - s, int(0.25 * SR)); tt = np.arange(L) / SR
    if k % 2 == 0:
        f = 110 * np.exp(-tt * 18) + 45; mix[s:s + L] += 0.30 * np.exp(-tt * 10) * np.sin(2 * np.pi * np.cumsum(f) / SR)
    else:
        mix[s:s + L] += 0.06 * np.exp(-tt * 25) * rng.standard_normal(L)
for k in range(int(dur / step) + 1):
    s = int(k * step * SR)
    if s >= n: break
    L = min(n - s, int(0.05 * SR)); hn = rng.standard_normal(L); hn = np.diff(hn, prepend=0)
    mix[s:s + L] += 0.025 * np.exp(-np.arange(L) / SR * 60) * hn
# fade in/out
fi = int(0.6 * SR); fo = int(1.2 * SR)
mix[:fi] *= np.linspace(0, 1, fi); mix[-fo:] *= np.linspace(1, 0, fo)
mix /= np.abs(mix).max() + 1e-9
sf.write("music.wav", np.stack([mix, mix], 1) * 0.8, SR)
# bed ~ 15 dB under voice (about 10-15% volume), ducked further when voice speaks
fc = ("[1:a]loudnorm=I=-21:TP=-4,aresample=48000,apad[m];[0:a]asplit=2[v][sc];"
      "[m][sc]sidechaincompress=threshold=0.05:ratio=3:attack=20:release=350[md];"
      "[v][md]amix=inputs=2:normalize=0:duration=first,alimiter=limit=0.89[o]")
subprocess.run(["ffmpeg","-y","-loglevel","error","-i",voice,"-i","music.wav","-filter_complex",fc,"-map","[o]","-ar","48000",out], check=True)
print("music bed", round(dur, 2), "s, bpm", bpm, "seed", seed, "->", out)
