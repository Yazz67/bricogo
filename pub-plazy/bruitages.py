import numpy as np, wave, sys
SR = 44100
DUR = 18.6
out = np.zeros(int(SR * DUR) + SR)
rng = np.random.default_rng(7)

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

# Scène 1 : moteur + un tic par mot
add(0.0, engine(3.1), 0.10)
for i, t in enumerate([0.15, 0.45, 0.75, 1.05]):
    add(t + 0.05, tick(1500 + 150 * i), 0.35)
# Transitions
for t in [2.85, 7.05, 11.05]:
    add(t, whoosh(0.5), 0.35)
# Scène 2 : titres + épingles en gamme montante
for t in [3.3, 3.5, 3.7]: add(t + 0.05, tick(1700), 0.25)
notes = [523.3, 587.3, 659.3, 784.0, 880.0, 1046.5]
for t, f in zip([4.0, 4.25, 4.5, 4.75, 5.0, 5.25], notes): add(t + 0.04, pop(f), 0.45)
# Scène 3 : titres, carte qui monte, étiquette
for t in [7.4, 7.7, 7.9]: add(t + 0.05, tick(1700), 0.25)
add(7.55, whoosh(0.6, up=False), 0.3)
add(9.03, ding(1568.0), 0.35)
# Scène 4
for t in [11.4, 11.6]: add(t + 0.05, tick(1700), 0.25)
add(11.45, whoosh(0.7, up=False), 0.3)
add(12.63, ding(1318.5), 0.35)
add(13.33, ding(1760.0), 0.35)
# Scène 5 : logo, nom, slogan, bouton
add(15.25, whoosh(0.5), 0.35)
add(15.62, pop(392, 0.15), 0.6)
add(15.85, chord([523.3, 659.3, 784.0, 1046.5], 2.6), 0.55)
add(16.15, tick(1600), 0.25)
add(16.55, pop(880), 0.4)

out = out[: int(SR * DUR)]
fade = int(SR * 0.4); out[-fade:] *= np.linspace(1, 0, fade)
out = out / np.abs(out).max() * 0.7  # marge pour la voix / la musique
pcm = (np.repeat(out[:, None], 2, axis=1) * 32767).astype('<i2')
with wave.open(sys.argv[1], 'wb') as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes(pcm.tobytes())
