"""Usage: python3 music.py <seconds> <seed> <out.wav> [em|vui]
Original royalty-free background music: pentatonic plucks (dan tranh-like slides), soft pad, chimes, reverb."""
import numpy as np, wave, sys, random
DUR = float(sys.argv[1]); SEED = int(sys.argv[2]); OUTP = sys.argv[3]
MOOD = sys.argv[4] if len(sys.argv) > 4 else 'em'
BPM_ARG = float(sys.argv[5]) if len(sys.argv) > 5 and sys.argv[5] not in ('', 'None') else None   # ĐX09
VUI = MOOD == 'vui'
SR = 44100; n = int(SR * DUR); out = np.zeros(n, np.float32)
R = random.Random(SEED)
def f(m): return 440.0 * 2 ** ((m - 69) / 12)
def add(sig, t0):
    i = int(t0 * SR); j = min(n, i + len(sig))
    if 0 <= i < n: out[i:j] += sig[:j - i]
def pluck(m, dur=2.2, amp=0.22, bend=True):
    t = np.arange(int(dur * SR)) / SR
    fr = f(m) * (1 + (0.03 * np.exp(-t * 14) if bend else 0))
    ph = 2 * np.pi * np.cumsum(fr) / SR
    env = np.exp(-t * (6.5 if VUI else 2.6)) * (1 - np.exp(-t * 300))
    s = np.sin(ph) + 0.45 * np.sin(2 * ph) * np.exp(-t * 3) + 0.2 * np.sin(3 * ph) * np.exp(-t * 6)
    return (amp * s * env * (1 + 0.004 * np.sin(2 * np.pi * 5.5 * t) * (t > 0.3))).astype(np.float32)
def pad(ms, dur, amp=0.05):
    t = np.arange(int(dur * SR)) / SR
    env = np.minimum(1, t / 1.2) * np.minimum(1, np.maximum(0, (dur - t)) / 1.2)
    s = sum(np.sin(2 * np.pi * f(m) * t) + 0.3 * np.sin(2 * np.pi * f(m) * 2.003 * t) for m in ms)
    return (amp * s * env).astype(np.float32)
def bell(m, amp=0.1):
    t = np.arange(int(2.5 * SR)) / SR
    s = np.sin(2 * np.pi * f(m) * t) + 0.5 * np.sin(2 * np.pi * f(m) * 2.76 * t) * np.exp(-t * 4)
    return (amp * s * np.exp(-t * 2.2) * (1 - np.exp(-t * 500))).astype(np.float32)
progs = [[[48, 55, 64], [45, 52, 60], [41, 48, 57], [43, 50, 59]],
         [[41, 48, 57], [43, 50, 59], [48, 55, 64], [45, 52, 60]],
         [[45, 52, 60], [41, 48, 57], [48, 55, 64], [43, 50, 59]]]
chords = progs[SEED % 3]
bpm = BPM_ARG or (120 if VUI else R.choice([68, 72, 76, 84])); beat = 60 / bpm; bar = beat * 4   # ĐX09: vui mặc định 120 (1 phách = 0,5 s)
t = 0.0; k = 0
while t < DUR - 0.5:
    d = min(bar * 2, DUR - t)
    add(pad(chords[k % 4], d + 0.6), t); add(pluck(chords[k % 4][0] - 12, 3.0, 0.16, False), t)
    t += bar * 2; k += 1
scale = [72, 74, 76, 79, 81, 84]
b = 0.0; idx = 2
while 0.4 + b * beat < DUR - 2.5:
    idx = max(0, min(len(scale) - 1, idx + R.choice([-2, -1, -1, 0, 1, 1, 2])))
    add(pluck(scale[idx]), 0.4 + b * beat)
    b += R.choice([0.5, 0.5, 1, 0.5, 1, 1.5]) if VUI else R.choice([1, 1, 1, 0.5, 1.5, 2])
end = DUR - 4.3
for j, m in enumerate([72, 76, 79, 84]):
    add(pluck(m, 4, 0.2 - j * 0.02), end + j * 0.3)
if VUI:
    def kick():
        t = np.arange(int(0.25 * SR)) / SR; fr = 50 + 90 * np.exp(-t * 30)
        return (0.55 * np.sin(2 * np.pi * np.cumsum(fr) / SR) * np.exp(-t * 16)).astype(np.float32)
    def wood(f=950):
        t = np.arange(int(0.08 * SR)) / SR
        return (0.22 * np.sin(2 * np.pi * f * t) * np.exp(-t * 70)).astype(np.float32)
    def shaker():
        t = np.arange(int(0.06 * SR)) / SR; nn = np.random.default_rng(3).normal(0, 1, len(t))
        return (0.06 * (nn - np.convolve(nn, np.ones(4) / 4, 'same')) * np.exp(-t * 60)).astype(np.float32)
    k = 0; tt = 0.0
    while tt < DUR - 1.0:            # ĐX09: trống chạy tới gần cuối (trước tụt 2 s cuối)
        if k % 4 in (0, 2): add(kick(), tt)
        if k % 2 == 1: add(wood(R.choice([900, 1100])), tt)
        add(shaker(), tt + beat / 2)
        tt += beat; k += 1
for _ in range(int(DUR / 6)):
    add(bell(R.choice([91, 93, 96])), R.uniform(2, DUR - 3))
ir_t = np.arange(int(1.8 * SR)) / SR
ir = np.random.default_rng(1).normal(0, 1, len(ir_t)) * np.exp(-ir_t * 3.2); ir[0] = 0
N = 1 << (len(out) + len(ir) - 1).bit_length()
wet = np.fft.irfft(np.fft.rfft(out, N) * np.fft.rfft(ir, N), N)[:len(out)]
mix = out / (np.max(np.abs(out)) + 1e-9) * 0.8 + wet / (np.max(np.abs(wet)) + 1e-9) * 0.35
fade = np.ones(n); fl = int(1.5 * SR); fade[-fl:] = np.linspace(1, 0, fl); fade[:int(0.3 * SR)] = np.linspace(0, 1, int(0.3 * SR))
mix = mix * fade; mix = mix / np.max(np.abs(mix)) * 0.7
d = int(0.012 * SR)
st = np.stack([mix, np.concatenate([np.zeros(d), mix[:-d]])], 1)
with wave.open(OUTP, 'wb') as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((st * 32767).astype(np.int16).tobytes())
