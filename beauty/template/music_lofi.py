# Warm lo-fi background bed v2 (28 Dec 2026): 100% synthesized, no samples, royalty-free.
# Replaces the beepy pluck bed (music.py) after Rakesh said it sounded cheap and too quiet.
# Electric-piano 7th chords (FM "Rhodes"), soft sub bass, swung brushed drums, warm low-passed pad,
# vinyl hiss/crackle, tape saturation, gentle stereo. Bed sits ~6 dB under the voice in gaps
# and ducks ~6 dB more while she speaks.
# Usage: music_lofi.py voice.wav out_mixed.wav [seed] [bpm] [gap_lufs]
import sys, subprocess, numpy as np, soundfile as sf
from scipy.signal import butter, sosfilt
voice, out = sys.argv[1], sys.argv[2]
seed = int(sys.argv[3]) if len(sys.argv) > 3 else 6
bpm = float(sys.argv[4]) if len(sys.argv) > 4 else 86
gap_lufs = float(sys.argv[5]) if len(sys.argv) > 5 else -13
SR = 48000
dur = float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", voice]))
n = int(dur * SR); rng = np.random.default_rng(seed)
beat = 60 / bpm; bar = beat * 4
def hz(m): return 440 * 2 ** ((m - 69) / 12)
def lp(x, f, o=2): return sosfilt(butter(o, f, "low", fs=SR, output="sos"), x)
def hp(x, f, o=2): return sosfilt(butter(o, f, "high", fs=SR, output="sos"), x)
def bp(x, lo, hi): return sosfilt(butter(2, [lo, hi], "band", fs=SR, output="sos"), x)
root = 50 + [0, 2, 3, 5, 7][seed % 5]                     # D3-ish, varies by seed
# lush 7th-chord progressions (semitones from root): Imaj7 - vi7 - ii7 - V7sus etc.
PROGS = [[(0, 4, 7, 11), (9, 12, 16, 19), (2, 5, 9, 12), (7, 11, 14, 17)],
         [(5, 9, 12, 16), (4, 7, 11, 14), (2, 5, 9, 12), (0, 4, 7, 11)],
         [(0, 4, 7, 11), (5, 9, 12, 16), (9, 12, 16, 19), (7, 10, 14, 17)]]
prog = PROGS[seed % len(PROGS)]
L = np.zeros(n); R = np.zeros(n)
def add(sig, s, gl=1.0, gr=1.0):
    if s >= n: return
    e = min(n, s + len(sig)); L[s:e] += gl * sig[:e - s]; R[s:e] += gr * sig[:e - s]
def rhodes(f, length, vel):
    tt = np.arange(int(length * SR)) / SR
    idx = 1.6 * vel * np.exp(-tt * 3.5)                    # FM index decays -> bright attack, mellow tail
    mod = np.sin(2 * np.pi * f * tt)
    car = np.sin(2 * np.pi * f * tt + idx * mod)
    tine = 0.06 * vel * np.sin(2 * np.pi * f * 7.1 * tt) * np.exp(-tt * 18)
    env = np.exp(-tt * 1.1) * np.minimum(1, tt / 0.004) * np.minimum(1, (length - tt) / 0.15)
    trem = 1 + 0.12 * np.sin(2 * np.pi * 4.5 * tt)
    return (car + tine) * env * trem * vel
nb = int(dur / bar) + 2
for b in range(nb):
    ch = prog[b % 4]; s0 = b * bar
    # chord stabs: beat 1 (long) and the swung "and" of 3 (short), soft humanised velocity
    for (off, ln, v) in [(0.0, bar * 0.72, 0.9), (beat * 2.62, bar * 0.36, 0.6)]:
        for i, m in enumerate(ch):
            st = int((s0 + off + i * 0.012 + rng.uniform(0, 0.008)) * SR)  # tiny strum
            pan = 0.35 * (i - 1.5) / 1.5
            add(0.12 * rhodes(hz(root + m), ln, v * rng.uniform(0.85, 1)), st, 1 - pan, 1 + pan)
    # sub bass: root on 1, fifth/root on the swung and-of-2
    for (off, ln, m) in [(0, beat * 1.4, ch[0]), (beat * 1.62, beat * 0.9, ch[0] + (7 if b % 2 else 0)), (beat * 3, beat * 0.9, ch[0])]:
        tt = np.arange(int(ln * SR)) / SR; f = hz(root - 12 + m)
        sig = (np.sin(2 * np.pi * f * tt) + 0.15 * np.sin(4 * np.pi * f * tt)) * np.minimum(1, tt / 0.01) * np.exp(-tt * 1.6) * np.minimum(1, (ln - tt) / 0.05)
        add(0.08 * sig, int((s0 + off) * SR))
    # warm pad (detuned saws, heavily low-passed), very low
    tt = np.arange(int(bar * SR)) / SR
    pad = np.zeros(len(tt))
    for m in ch:
        for det in (-0.18, 0.18):
            ph = (hz(root + m) * (1 + det / 100) * tt) % 1; pad += 2 * ph - 1
    pad *= np.minimum(1, tt / 0.6) * np.minimum(1, (bar - tt) / 0.5)
    add(0.018 * lp(pad, 1200), int(s0 * SR), 0.9, 1.1)
# drums: soft round kick, brushed snare, swung shaker
swing = 0.62
for k in range(int(dur / beat) + 1):
    s = k * beat
    if k % 4 in (0, 2) or (k % 8 == 7):
        tt = np.arange(int(0.3 * SR)) / SR; f = 60 + 70 * np.exp(-tt * 30)
        kick = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-tt * 9)
        add(0.2 * lp(kick, 180), int((s + (beat * 0.5 if k % 8 == 7 else 0)) * SR))
    if k % 4 in (1, 3):
        tt = np.arange(int(0.22 * SR)) / SR
        sn = bp(rng.standard_normal(len(tt)), 900, 5000) * np.exp(-tt * 16) + 0.3 * np.sin(2 * np.pi * 190 * tt) * np.exp(-tt * 30)
        add(0.07 * sn, int(s * SR), 0.9, 1.1)
    for (o, v) in [(0, 0.5), (swing, 0.85)]:
        tt = np.arange(int(0.06 * SR)) / SR
        sh = hp(rng.standard_normal(len(tt)), 6000) * np.exp(-tt * 55) * np.minimum(1, tt / 0.004)
        add(0.03 * v * sh, int((s + o * beat) * SR), 1.15, 0.85)
# vinyl: hiss + sparse crackle
hiss = lp(hp(rng.standard_normal(n), 2000), 7000) * 0.004
cr = np.zeros(n); pos = rng.integers(0, n, int(dur * 6)); cr[pos] = rng.uniform(-1, 1, len(pos)) * 0.08
cr = lp(cr, 4000)
L += hiss + cr; R += hiss + np.roll(cr, 37)
# lo-fi bus: gentle low-pass, tape saturation, fades
def bus(x):
    x = hp(lp(x, 5200), 35); x = np.tanh(x * 1.6) / 1.6; return x
L, R = bus(L), bus(R)
fi = int(0.8 * SR); fo = int(0.9 * SR); env = np.ones(n); env[:fi] = np.linspace(0, 1, fi); env[-fo:] = np.linspace(1, 0, fo)
L *= env; R *= env
pk = max(np.abs(L).max(), np.abs(R).max()) + 1e-9
sf.write("music.wav", np.stack([L, R], 1) / pk * 0.85, SR)
# voice on top: bed loudness set for the gaps, sidechain ducks it while she speaks
fc = (f"[1:a]loudnorm=I={gap_lufs}:TP=-3,aresample=48000,apad[m];[0:a]aresample=48000,pan=stereo|c0=c0|c1=c0,asplit=2[v][sc];"
      "[m][sc]sidechaincompress=threshold=0.03:ratio=2.5:attack=15:release=400:makeup=1[md];"
      "[v][md]amix=inputs=2:normalize=0:duration=first,alimiter=limit=0.89[o]")
subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", voice, "-i", "music.wav", "-filter_complex", fc, "-map", "[o]", "-ar", "48000", out], check=True)
print("lofi bed", round(dur, 2), "s, bpm", bpm, "seed", seed, "gap", gap_lufs, "LUFS ->", out)
