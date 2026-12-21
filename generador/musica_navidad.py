"""Pista navideña ORIGINAL (melodía propia, sin derechos de autor), emotiva y cálida, generada por síntesis.

Uso: python3 musica_navidad.py salida.wav segundos [semilla]
Celesta con la melodía, cuerdas suaves, piano, cascabeles y campanas. Fa mayor, ~84 bpm.
La semilla cambia el tono (0 a +2 semitonos) y la velocidad (84-88 bpm).
Se usa desde video.py con "musica": "navidad" en el guion (pedido del dueño 21/12/2026: video de donaciones
más emotivo, con música navideña).
"""
import sys
import numpy as np
from scipy.io import wavfile
from scipy.signal import butter, lfilter

SR = 44100
dur = float(sys.argv[2]); SEED = int(sys.argv[3]) if len(sys.argv) > 3 else 0
N = int(SR * dur); mix = np.zeros((N, 2)); rng = np.random.default_rng(SEED)
BPM = 84 + (SEED % 3) * 2; BEAT = 60 / BPM; BAR = 4 * BEAT; T = SEED % 3

def lp(x, f): b, a = butter(2, f / (SR / 2), "low"); return lfilter(b, a, x)
def hp(x, f): b, a = butter(2, f / (SR / 2), "high"); return lfilter(b, a, x)
def hz(m): return 440 * 2 ** ((m + T - 69) / 12)
def add(sig, t0, g=1.0, pan=0.0):
    i = int(t0 * SR)
    if i >= N or i < 0: return
    s = sig[:N - i] * g
    mix[i:i + len(s), 0] += s * (1 - pan) / 2 * 2 ** 0.5; mix[i:i + len(s), 1] += s * (1 + pan) / 2 * 2 ** 0.5

def celesta(f, d):
    n = int((d + 1.2) * SR); t = np.arange(n) / SR
    s = np.sin(2 * np.pi * f * t) + 0.35 * np.sin(2 * np.pi * 2 * f * t) * np.exp(-t * 6) + 0.15 * np.sin(2 * np.pi * 4.01 * f * t) * np.exp(-t * 9)
    return s * np.exp(-t * 2.2) * np.minimum(1, t / 0.004)
def bell(f):
    n = int(3.5 * SR); t = np.arange(n) / SR
    s = sum(a * np.sin(2 * np.pi * f * r * t) * np.exp(-t * k) for r, a, k in ((0.5, .5, 1), (1, 1, 1.4), (2.4, .45, 2.5), (3, .3, 3), (4.2, .2, 4)))
    return s * np.minimum(1, t / 0.003)
def strings(ch, d):
    n = int((d + 0.6) * SR); t = np.arange(n) / SR; s = np.zeros(n)
    for m in ch:
        for det in (-0.12, 0, 0.12):
            f = hz(m) * 2 ** (det / 12); s += 2 * ((t * f) % 1) - 1
    s = lp(lp(s / (len(ch) * 3), 1800), 2400)
    e = np.minimum(1, t / 0.7) * np.clip((d + 0.6 - t) / 0.6, 0, 1)
    return s * e
def piano(f, d):
    n = int((d + 0.8) * SR); t = np.arange(n) / SR
    s = np.sin(2 * np.pi * f * t) + 0.5 * np.sin(2 * np.pi * 2 * f * t) * np.exp(-t * 3) + 0.2 * np.sin(2 * np.pi * 3 * f * t) * np.exp(-t * 5)
    return s * np.exp(-t * 1.6) * np.minimum(1, t / 0.005)
def cascabel():
    n = int(0.18 * SR); t = np.arange(n) / SR
    s = hp(rng.standard_normal(n), 6000) * np.exp(-t * 28)
    for f in (5200, 6900, 8300): s += 0.25 * np.sin(2 * np.pi * f * t + rng.random() * 6) * np.exp(-t * 30)
    return s
def timbal(f):
    n = int(1.0 * SR); t = np.arange(n) / SR
    return np.sin(2 * np.pi * f * t * (1 + 0.3 * np.exp(-t * 20))) * np.exp(-t * 4)

# Fa mayor: F Dm Bb C | F Am Bb C | F F
CH = [[65, 69, 72], [62, 65, 69], [58, 62, 65], [60, 64, 67], [65, 69, 72], [57, 60, 64], [58, 62, 65], [60, 64, 67], [65, 69, 72], [65, 69, 72]]
ROOT = [41, 38, 46, 36, 41, 45, 46, 36, 41, 41]
MEL = [[(77, 1), (81, 1), (84, 1.5), (82, .5)], [(81, 2), (77, 1), (74, 1)], [(74, 1), (77, 1), (82, 1.5), (81, .5)],
       [(79, 3), (0, 1)], [(77, 1), (81, 1), (84, 1.5), (86, .5)], [(84, 2), (81, 1), (76, 1)],
       [(77, 1), (79, 1), (81, 1), (82, 1)], [(84, 2), (79, 2)], [(81, 1), (79, 1), (77, 2)], [(77, 4)]]
nbar = int(np.ceil(dur / BAR)) + 1
for b in range(nbar):
    t0 = b * BAR; k = b % len(CH); ch, root = CH[k], ROOT[k]; vuelta = b >= len(CH)
    add(strings(ch, BAR), t0, 0.16 if b < 4 else 0.22, 0.0)
    if b >= 4: add(strings([m + 12 for m in ch], BAR), t0, 0.07, 0.2)
    for i, m in enumerate([0, 1, 2, 1] * 2):            # arpegio de piano en corcheas
        add(piano(hz(ch[m]), BEAT / 2), t0 + i * BEAT / 2, 0.10, -0.3)
    if b >= 2:
        add(piano(hz(root), 2 * BEAT), t0, 0.22, 0); add(piano(hz(root + 7), 2 * BEAT), t0 + 2 * BEAT, 0.16, 0)
    for i in range(8):                                   # cascabeles en corcheas, acento en 2 y 4
        add(cascabel(), t0 + i * BEAT / 2, 0.16 if i in (2, 6) else 0.08, 0.4)
    if b >= 4:
        add(timbal(hz(root - 12 + 12) / 2), t0, 0.35)
    if k in (0, 4, 8): add(bell(hz(ch[0] + 12)), t0, 0.12, -0.2)
    tt = t0
    for m, d in MEL[k]:                                  # melodía (celesta + octava suave desde la 2ª mitad)
        if m:
            add(celesta(hz(m), d * BEAT), tt, 0.30, 0.15)
            if b >= 4 or vuelta: add(celesta(hz(m - 12), d * BEAT), tt, 0.12, -0.15)
        tt += d * BEAT

n = int(0.4 * SR); mix[:n] *= np.linspace(0, 1, n)[:, None]
fade = int(2.0 * SR); mix[-fade:] *= np.linspace(1, 0, fade)[:, None]
mix /= np.max(np.abs(mix)) + 1e-9
mix = np.tanh(mix * 1.2) / np.tanh(1.2) * 0.85
wavfile.write(sys.argv[1], SR, (mix * 32767).astype(np.int16))
