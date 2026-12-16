"""Hiệu ứng âm thanh tự tổng hợp (không bản quyền) và trộn vào nhạc nền.

Trong file tập khai báo:  SFX = [(giây, 'pop'), (giây, 'boing'), ...]
Âm có sẵn: pop, boing, whoosh, click, crack, plink, clink, ding, fanfare, sizzle, snore, slide, thud, cheer
"""
import numpy as np, wave

SR = 44100
rng = np.random.default_rng(5)

def _t(d):
    return np.arange(int(d * SR)) / SR

def _lp(x, k):
    k = max(1, int(k))
    return np.convolve(x, np.ones(k) / k, mode='same')

def pop():
    t = _t(0.12); f = 380 + 1400 * (t / 0.12)
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 38) * 0.9

def boing():
    t = _t(0.7); f = 170 * (1 + 0.45 * np.sin(2 * np.pi * 13 * t) * np.exp(-t * 4)) * (1 + 0.6 * np.exp(-t * 9))
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 4.5) * 0.85

def whoosh():
    t = _t(0.42); n = rng.normal(0, 1, len(t))
    env = np.sin(np.pi * t / 0.42) ** 2
    return (_lp(n, 6) - _lp(n, 40)) * env * 0.9

def click():
    t = _t(0.05)
    return (np.sin(2 * np.pi * 2200 * t) * 0.6 + rng.normal(0, 0.4, len(t))) * np.exp(-t * 120)

def crack():
    t = _t(0.18); n = rng.normal(0, 1, len(t))
    return (n - _lp(n, 3)) * np.exp(-t * 35) * 1.2

def plink():
    t = _t(0.25); f = 1300 - 500 * (t / 0.25)
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 18) * 0.6

def clink():
    t = _t(0.9)
    s = sum(np.sin(2 * np.pi * f * t) * a for f, a in ((2637, 0.5), (3951, 0.3), (5274, 0.2)))
    return s * np.exp(-t * 7) * (1 - np.exp(-t * 900)) * 0.55

def ding():
    t = _t(1.4)
    s = np.sin(2 * np.pi * 1568 * t) + 0.4 * np.sin(2 * np.pi * 1568 * 2.76 * t) * np.exp(-t * 5)
    return s * np.exp(-t * 3) * (1 - np.exp(-t * 800)) * 0.5

def fanfare():
    out = np.zeros(int(1.4 * SR))
    for k, (f, st) in enumerate(((523, 0.0), (659, 0.11), (784, 0.22), (1047, 0.36))):
        t = _t(1.0); s = (np.sin(2 * np.pi * f * t) + 0.5 * np.sin(4 * np.pi * f * t)) * np.exp(-t * (6 if k < 3 else 2.5))
        i = int(st * SR); out[i:i + len(s)] += s[:len(out) - i] * 0.42
    return out

def sizzle(d=2.0):
    t = _t(d); n = rng.normal(0, 1, len(t))
    hp = n - _lp(n, 4)
    crackle = (rng.random(len(t)) > 0.9993) * rng.normal(0, 3, len(t))
    env = np.minimum(1, t / 0.3) * np.minimum(1, (d - t) / 0.4)
    return (hp * 0.25 + _lp(crackle, 3)) * env * 0.7

def snore():
    t = _t(1.1); n = rng.normal(0, 1, len(t))
    body = _lp(n, 60) * 6 * (0.6 + 0.4 * np.sin(2 * np.pi * 38 * t))
    env = np.sin(np.pi * t / 1.1) ** 1.5
    return body * env * 0.8

def slide():
    t = _t(0.5); f = 500 + 1200 * (t / 0.5) ** 1.5
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.sin(np.pi * t / 0.5) * 0.45

def thud():
    t = _t(0.3); f = 110 * np.exp(-t * 6) + 45
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 14) * 1.1

def cheer():
    t = _t(1.6); n = rng.normal(0, 1, len(t))
    s = (_lp(n, 8) - _lp(n, 60)) * (0.6 + 0.4 * np.sin(2 * np.pi * 7 * t))
    return s * np.sin(np.pi * t / 1.6) * 0.9

BANK = dict(pop=pop, boing=boing, whoosh=whoosh, click=click, crack=crack, plink=plink, clink=clink, ding=ding,
            fanfare=fanfare, sizzle=sizzle, snore=snore, slide=slide, thud=thud, cheer=cheer)

def mix_into(wav_path, events, music_gain=0.72, sfx_gain=0.55):
    with wave.open(wav_path, 'rb') as w:
        ch, sr, n = w.getnchannels(), w.getframerate(), w.getnframes()
        data = np.frombuffer(w.readframes(n), np.int16).astype(np.float32).reshape(-1, ch) / 32767
    out = data * music_gain
    for ev in events:
        at, name = ev[0], ev[1]
        gain = ev[2] if len(ev) > 2 else 1.0
        s = BANK[name]() * sfx_gain * gain
        i = int(at * SR)
        if i >= len(out):
            continue
        j = min(len(out), i + len(s))
        out[i:j, 0] += s[:j - i]
        out[i:j, 1] += s[:j - i]
    peak = np.max(np.abs(out))
    if peak > 0.95:
        out *= 0.95 / peak
    with wave.open(wav_path, 'wb') as w:
        w.setnchannels(ch); w.setsampwidth(2); w.setframerate(sr)
        w.writeframes((out * 32767).astype(np.int16).tobytes())
