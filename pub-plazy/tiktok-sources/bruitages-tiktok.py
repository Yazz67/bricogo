# Bruitages des 3 vidéos TikTok Plazy (sons synthétisés, libres de droits).
# Usage : python3 bruitages-tiktok.py 1|2|3 sortie.wav
import numpy as np, wave, sys
SR = 44100
DUR = 14.5
VIDEO = sys.argv[1]
out = np.zeros(int(SR * DUR) + SR * 3)
rng = np.random.default_rng(7)

def add(t0, sig, gain=1.0):
    i = int(t0 * SR); out[i:i + len(sig)] += sig * gain
def env(n, attack=0.004, decay=0.08):
    t = np.arange(n) / SR
    return np.minimum(t / attack, 1) * np.exp(-t / decay)

def add(t0, sig, gain=1.0):
    i = int(t0 * SR); out[i:i + len(sig)] += sig * gain

def pop(f=520, d=0.09):  # bulle : sinus dont la hauteur monte vite
    n = int(SR * d); t = np.arange(n) / SR
    fr = f * (1 + 1.2 * (1 - np.exp(-t / 0.02)))
    return np.sin(2 * np.pi * np.cumsum(fr) / SR) * env(n, 0.002, d / 3.5)

def tick(f=1800):  # petit clic pour les mots
    n = int(SR * 0.04); t = np.arange(n) / SR
    return np.sin(2 * np.pi * f * t) * env(n, 0.001, 0.008)

def whoosh(d=0.45, up=True):  # souffle : bruit filtré qui monte puis retombe
    n = int(SR * d); noise = rng.standard_normal(n)
    t = np.linspace(0, 1, n)
    # filtre passe-bas à une pôle dont la fréquence varie
    fc = (300 + 3500 * t) if up else (3800 - 3500 * t)
    a = np.exp(-2 * np.pi * fc / SR); y = np.zeros(n); acc = 0.0
    for _ in range(3):  # trois passes : souffle doux, sans sifflement aigu
        acc = 0.0
        for i in range(n):
            acc = (1 - a[i]) * noise[i] + a[i] * acc; y[i] = acc
        noise = y.copy()
    shape = np.sin(np.pi * t) ** 2
    return y * shape / (np.abs(y).max() + 1e-9)

def ding(f=1318.5, d=1.5):  # clochette douce (deux harmoniques)
    n = int(SR * d); t = np.arange(n) / SR
    s = np.sin(2 * np.pi * f * t) + 0.35 * np.sin(2 * np.pi * f * 2.01 * t) + 0.15 * np.sin(2 * np.pi * f * 3.02 * t)
    return s * env(n, 0.003, 0.25) / 1.5

def chord(fs, d=1.8):  # accord final
    return sum(ding(f, d) for f in fs) / len(fs)

def engine(d=3.0):  # petit moteur qui tourne (scène 1)
    n = int(SR * d); t = np.arange(n) / SR
    f = 55 + 8 * np.sin(2 * np.pi * 0.6 * t)
    s = np.sin(2 * np.pi * np.cumsum(f) / SR) * 0.6 + np.sign(np.sin(2 * np.pi * np.cumsum(f) / SR)) * 0.15 + 0.5 * np.sin(2 * np.pi * np.cumsum(f * 2) / SR)
    # adoucissement par moyenne glissante
    k = 40; s = np.convolve(s, np.ones(k) / k, mode='same')
    fade = np.minimum(np.minimum(t / 0.4, 1), np.minimum((d - t) / 0.5, 1))
    return s * fade


def buzz(d=0.25):  # petit « refus » grave pour COMPLET
    n = int(SR * d); t = np.arange(n) / SR
    return np.sign(np.sin(2 * np.pi * 140 * t)) * 0.4 * env(n, 0.003, 0.08)

def notif():  # son de notification : deux notes
    return np.concatenate([ding(1318.5, 0.18), ding(1760.0, 1.0)])

def words(times, f=1700):
    for t in times: add(t + 0.05, tick(f), 0.3)

def ending(t0, cta):
    add(t0 - 0.1, whoosh(0.5), 0.35)
    add(t0 + 0.12, pop(392, 0.15), 0.6)
    add(t0 + 0.3, chord([523.3, 659.3, 784.0, 1046.5], 2.6), 0.5)
    add(cta + 0.05, pop(880), 0.4)

notes = [523.3, 659.3, 784.0]
if VIDEO == '1':
    add(0, engine(3.1), 0.10); words([0.1, 0.45, 0.9])
    add(2.85, whoosh(0.5), 0.35); words([3.15, 3.4])
    for t, f in zip([3.8, 4.4, 5.0], notes): add(t + 0.05, pop(f), 0.45)
    add(8.45, whoosh(0.5), 0.35); words([8.7]); add(8.98, ding(1568.0), 0.4); words([9.3, 9.9])
    ending(11.6, 12.7)
elif VIDEO == '2':
    add(0, engine(3.4), 0.10); words([0.1, 0.5, 0.9, 1.2])
    add(3.15, whoosh(0.5), 0.35); words([3.4]); add(3.65, whoosh(0.6, up=False), 0.3)
    add(4.35, notif(), 0.45)
    add(8.85, whoosh(0.5), 0.35); words([9.1, 9.3, 9.6, 10.0])
    add(10.25, pop(659.3), 0.4); add(10.55, tick(1200), 0.4)
    ending(11.4, 12.5)
else:
    words([0.1, 0.35, 0.7])
    for t in [1.2, 1.7, 2.2]: add(t + 0.05, pop(330), 0.35)
    for t in [1.5, 2.0, 2.5]: add(t + 0.03, buzz(), 0.25)
    add(3.45, whoosh(0.5), 0.35); words([3.7, 4.0]); add(4.35, whoosh(0.6, up=False), 0.3)
    for t, f in zip([4.8, 5.0, 5.2, 5.5], [392.0] + notes): add(t + 0.04, pop(f), 0.4)
    add(6.05, whoosh(0.5, up=False), 0.25); add(6.4, ding(1568.0), 0.35)
    add(8.45, whoosh(0.5), 0.35); words([8.7])
    for t, f in zip([8.9, 9.2, 9.5, 9.8], notes + [1046.5]): add(t + 0.04, pop(f), 0.4)
    add(10.85, whoosh(0.5), 0.35); add(11.15, pop(392, 0.15), 0.5); words([11.3])
    add(11.75, pop(784.0), 0.4); add(11.95, pop(659.3), 0.4); add(12.65, chord([523.3, 659.3, 784.0], 2.0), 0.45)

out = out[: int(SR * DUR)]
fade = int(SR * 0.4); out[-fade:] *= np.linspace(1, 0, fade)
out = out / np.abs(out).max() * 0.7
pcm = (np.repeat(out[:, None], 2, axis=1) * 32767).astype('<i2')
with wave.open(sys.argv[2], 'wb') as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes(pcm.tobytes())
