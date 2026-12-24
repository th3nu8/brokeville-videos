"""Dark story bed for Leo's Town thrillers: slow minor pad, a held high drone, a soft piano ostinato and a quiet clock tick.

    python tse/make_music.py <out.wav> [seconds] [--seed N] [--no-tick]

Mood follows the reference Shorts the channel copies (sustained dark pad under a fast calm narrator). Each seed picks
a different minor key, chord loop and ostinato, so daily videos don't all share one track. mix.py ducks it under the
voice; style.json "music_db" sets how far under (13 suits this bed).
"""
import sys
import numpy as np
import soundfile as sf

SR = 44100
args = [a for a in sys.argv[1:] if not a.startswith("--")]
out = args[0]
dur = float(args[1]) if len(args) > 1 else 120.0
seed = int(sys.argv[sys.argv.index("--seed") + 1]) if "--seed" in sys.argv else 7
tick = "--no-tick" not in sys.argv
rs = np.random.RandomState(seed)
N = int(dur * SR)
t = np.arange(N) / SR


def hz(m):
    return 440.0 * 2 ** ((m - 69) / 12)


root = 50 + rs.choice([0, -2, 2, -5, 3])                 # D3-ish, varied per seed
LOOPS = [[0, -4, -7, -5], [0, -4, 3, -2], [0, 5, -4, -5], [0, -2, -4, -5]]   # i, VI, iv/III, v/VII (in semitones)
loop = LOOPS[rs.randint(len(LOOPS))]
BAR = 60 / 55.0 * 4                                       # 55 bpm bars (= 110 bpm in eighths)
mix = np.zeros(N)

# ---- pad: three detuned voices per chord tone, slow swell per bar pair, gentle low-pass via few harmonics
seg = BAR * 2
for k in range(int(dur / seg) + 2):
    c = loop[k % len(loop)]
    s0 = k * seg
    i0, i1 = int(max(0, s0 - 1.0) * SR), int(min(dur, s0 + seg + 1.5) * SR)
    if i0 >= N:
        break
    tt = t[i0:i1] - (s0 - 1.0)
    L = tt[-1] if len(tt) else 1
    env = np.clip(tt / 2.5, 0, 1) * np.clip((L - tt) / 2.5, 0, 1)
    minor = [0, 3, 7] if c in (0, 5, -7) else ([0, 4, 7] if c in (-4, 3, -2) else [0, 3, 7])
    for iv in minor:
        f = hz(root + c + iv + (12 if iv else 0))     # root low, third and fifth an octave up (open voicing)
        for det in (-0.12, 0.0, 0.13):
            ff = f * 2 ** (det / 12)
            ph = rs.rand() * 6.28
            v = np.sin(2 * np.pi * ff * tt + ph) + 0.28 * np.sin(4 * np.pi * ff * tt + ph) + 0.08 * np.sin(6 * np.pi * ff * tt)
            mix[i0:i1] += v * env * (0.03 if iv == 0 else 0.045)

# ---- held high drone (the thin sustained tone heard in the reference), slow tremolo
f_hi = hz(root + 24 + 7)                                   # the fifth, two octaves up
mix += 0.05 * np.sin(2 * np.pi * f_hi * t) * (0.7 + 0.3 * np.sin(2 * np.pi * 0.13 * t)) * np.clip(t / 6, 0, 1)

# ---- soft piano-ish ostinato in eighths (110 bpm), notes from the current chord
eighth = 60 / 110.0
PATS = [[0, 7, 12, 7, 3, 7, 12, 7], [0, 3, 7, 12, 7, 3, 0, 3], [12, 7, 3, 7, 12, 7, 3, 0]]
pat = PATS[rs.randint(len(PATS))]
dec = np.exp(-np.arange(int(1.2 * SR)) / SR * 4.5)
na = np.arange(len(dec)) / SR
start = BAR * 2                                            # enter after the first chord pair
k = 0
while start + k * eighth < dur - 1:
    tm = start + k * eighth
    c = loop[int(tm / seg) % len(loop)]
    third = 3 if c in (0, 5, -7) else 4
    note = root + 12 + c + [0, third, 7, 12][[0, 3, 7, 12].index(pat[k % 8])] if pat[k % 8] in (0, 3, 7, 12) else root + 12 + c
    f = hz(note)
    tone = (np.sin(2 * np.pi * f * na) + 0.35 * np.sin(4 * np.pi * f * na) + 0.12 * np.sin(6 * np.pi * f * na)) * dec
    tone *= np.minimum(1, na / 0.004)
    g = 0.07 * (1.0 if k % 8 == 0 else 0.7)
    i = int(tm * SR)
    n = min(len(tone), N - i)
    mix[i:i + n] += tone[:n] * g
    k += 1

# ---- sub pulse on each bar (a dull heartbeat) and an optional clock tick every second
kick = np.sin(2 * np.pi * np.cumsum(55 + 40 * np.exp(-na[:int(0.35 * SR)] * 18)) / SR) * np.exp(-na[:int(0.35 * SR)] * 9)
b = BAR * 2
while b < dur:
    for off in (0, 0.28):
        i = int((b + off) * SR); n = min(len(kick), N - i)
        if n > 0:
            mix[i:i + n] += kick[:n] * (0.10 if off == 0 else 0.06)
    b += BAR
if tick:
    clk = rs.randn(int(0.012 * SR)) * np.exp(-np.arange(int(0.012 * SR)) / SR * 500)
    clk = np.convolve(clk, [1, -0.9], "same")
    s = 1.0
    while s < dur:
        i = int(s * SR); mix[i:i + len(clk)] += clk[:max(0, min(len(clk), N - i))] * (0.05 if int(s) % 2 else 0.035)
        s += 1.0

from scipy.signal import butter, sosfilt
mix = sosfilt(butter(2, 70, 'highpass', fs=SR, output='sos'), mix)   # keep the low end out of the voice's way
# fade in/out, gentle saturation, normalise to -16 dBFS RMS
f = int(2.0 * SR)
mix[:f] *= np.linspace(0, 1, f)
mix[-f:] *= np.linspace(1, 0, f)
mix = np.tanh(mix * 1.4) / 1.4
mix *= 10 ** (-16 / 20) / (np.sqrt(np.mean(mix ** 2)) + 1e-9)
mix = np.clip(mix, -0.98, 0.98)
sf.write(out, np.stack([mix, mix], 1).astype(np.float32), SR, subtype="PCM_16")
print("music: %s %.0fs seed %d root %d loop %s" % (out, dur, seed, root, loop))
