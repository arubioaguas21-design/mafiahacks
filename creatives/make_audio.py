"""Música original + efectos para los vídeos de anuncios (sin licencias de terceros).

Uso: python3 creatives/make_audio.py           -> genera creatives/export/videos/audio/*.wav
Después, creatives/add_audio.sh los une a los MP4.
Requiere numpy.
"""
import os
import wave
import numpy as np

SR = 44100
OUT = os.path.join(os.path.dirname(__file__), "export", "videos", "audio")
os.makedirs(OUT, exist_ok=True)
rng = np.random.default_rng(7)


def f(m):  # nota MIDI -> Hz
    return 440.0 * 2 ** ((m - 69) / 12)


def buf(dur):
    return np.zeros(int(SR * dur) + SR * 3)


def add(b, sig, t0):
    i = int(t0 * SR)
    n = min(len(sig), len(b) - i)
    if n > 0:
        b[i:i + n] += sig[:n]


def env_adsr(n, a, r):
    e = np.ones(n)
    na, nr = int(a * SR), int(r * SR)
    e[:na] = np.linspace(0, 1, na) ** 1.5
    e[-nr:] *= np.linspace(1, 0, nr) ** 1.5
    return e


def pad(notes, dur, amp=0.05, a=1.4, r=1.8):
    n = int((dur + r) * SR)
    t = np.arange(n) / SR
    s = np.zeros(n)
    for m in notes:
        for det in (-0.12, 0.0, 0.13):  # desafinado suave = pad cálido
            fr = f(m) * 2 ** (det / 12)
            s += np.sin(2 * np.pi * fr * t + rng.random() * 6) + 0.18 * np.sin(4 * np.pi * fr * t)
    s *= env_adsr(n, a, r) * (1 + 0.08 * np.sin(2 * np.pi * 0.25 * t))
    return amp * s / len(notes)


def pluck(m, amp=0.10, dec=1.4, bell=False):
    n = int(dec * 3 * SR)
    t = np.arange(n) / SR
    fr = f(m)
    if bell:  # parciales inarmónicos tipo campanilla / glockenspiel
        s = np.sin(2 * np.pi * fr * t) + 0.5 * np.sin(2 * np.pi * fr * 2.76 * t) * np.exp(-t * 4) + 0.25 * np.sin(2 * np.pi * fr * 5.4 * t) * np.exp(-t * 7)
    else:  # piano eléctrico suave
        s = np.sin(2 * np.pi * fr * t) + 0.3 * np.sin(4 * np.pi * fr * t) * np.exp(-t * 3) + 0.08 * np.sin(6 * np.pi * fr * t) * np.exp(-t * 5)
    e = np.exp(-t / dec * 2.2)
    e[: int(0.004 * SR)] *= np.linspace(0, 1, int(0.004 * SR))
    return amp * s * e


def noise_sweep(dur, amp=0.12, rise=True):
    """'Whoosh': ruido filtrado con un paso bajo que se abre/cierra."""
    n = int(dur * SR)
    x = rng.standard_normal(n)
    y = np.zeros(n)
    k = np.linspace(0.01, 0.25, n) if rise else np.linspace(0.25, 0.01, n)
    acc = 0.0
    for i in range(n):
        acc += k[i] * (x[i] - acc)
        y[i] = acc
    e = np.sin(np.linspace(0, np.pi, n)) ** 2
    return amp * y / (np.abs(y).max() + 1e-9) * e


def boom(amp=0.35, dec=1.0):
    n = int(dec * 2 * SR)
    t = np.arange(n) / SR
    fr = 55 * np.exp(-t * 1.5) + 38
    return amp * np.sin(2 * np.pi * np.cumsum(fr) / SR) * np.exp(-t / dec * 2.5)


def tick(amp=0.05, fr=2400):
    n = int(0.04 * SR)
    t = np.arange(n) / SR
    return amp * np.sin(2 * np.pi * fr * t) * np.exp(-t * 160)


def shimmer(b, t0, dur, notes, amp=0.06, bell=True):
    """Arpegio ascendente rápido (los LED encendiéndose / magia)."""
    steps = max(6, int(dur / 0.09))
    for i in range(steps):
        m = notes[i % len(notes)] + 12 * (i // len(notes))
        add(b, pluck(min(m, 100), amp * (0.6 + 0.4 * i / steps), dec=0.9, bell=bell), t0 + i * dur / steps)


# Progresión en Re mayor: Dmaj7 – Bm7 – Gmaj7 – A6
CH = [[50, 54, 57, 61], [47, 50, 54, 57], [43, 47, 50, 54], [45, 49, 52, 54]]
SCALE_HI = [74, 76, 78, 81, 83, 86]  # notas agudas para brillos


def bed(b, start, end, chord_len=3.5, pad_amp=0.05, arp=True, arp_amp=0.07, bass=True):
    t, k = start, 0
    while t < end:
        c = CH[k % 4]
        L = min(chord_len, end - t + 0.5)
        add(b, pad(c, L, pad_amp), t)
        if bass:
            add(b, pad([c[0] - 12], L, pad_amp * 0.9, a=0.6), t)
        if arp:  # arpegio suave en corcheas a ~70 bpm
            pat = [0, 2, 1, 3, 2, None, 1, None]
            for j, p in enumerate(pat):
                tt = t + j * (chord_len / len(pat))
                if p is not None and tt < end:
                    add(b, pluck(c[p] + 24, arp_amp), tt)
        t += chord_len
        k += 1


def finish(b, dur, name):
    n = int(dur * SR)
    y = b[:n].copy()
    fo = int(0.9 * SR)
    y[-fo:] *= np.linspace(1, 0, fo) ** 2
    y[: int(0.05 * SR)] *= np.linspace(0, 1, int(0.05 * SR))
    y /= np.abs(y).max() + 1e-9
    y *= 0.89
    st = np.stack([y, np.roll(y, int(0.011 * SR)) * 0.96], axis=1)  # estéreo con leve ancho
    pcm = (st * 32767).astype(np.int16)
    path = os.path.join(OUT, name + ".wav")
    with wave.open(path, "wb") as w:
        w.setnchannels(2)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes(pcm.tobytes())
    print("✓", path)


# ---------- 1 · El ritual (14 s) ----------
def ritual():
    D = 14
    b = buf(D)
    bed(b, 0.0, D, arp=False, pad_amp=0.045)
    bed(b, 3.0, D, pad_amp=0.0, bass=False, arp_amp=0.06)  # el arpegio entra con "10 minutos"
    shimmer(b, 0.4, 2.4, [62, 66, 69, 73], amp=0.05)          # LED encendiéndose
    add(b, pluck(74, 0.11, bell=True), 3.1)                   # "10 minutos."
    add(b, pluck(78, 0.10, bell=True), 3.8)                   # "Cada noche."
    for t0, m in ((6.2, 81), (7.6, 78), (9.0, 86)):           # cambio de color de luz
        add(b, pluck(m, 0.10, bell=True), t0)
        add(b, noise_sweep(0.7, 0.04), t0 - 0.35)
    add(b, pad([62, 66, 69, 74], 3.6, 0.06, a=0.3), 10.3)     # resolución final
    shimmer(b, 10.3, 0.8, [74, 78, 81], amp=0.045)
    add(b, pluck(86, 0.08, bell=True), 11.9)                  # botón
    finish(b, D, "ritual")


# ---------- 2 · Hice cuentas (14 s) ----------
def cuentas():
    D = 14
    b = buf(D)
    # Parte clara (0–5.2 s): solo piano ligero + tics del contador
    for j, m in enumerate([74, 78, 81, 78, 76, 79, 83, 79, 74, 78]):
        add(b, pluck(m, 0.06), 0.2 + j * 0.5)
    for i in range(26):  # contador 80 € → 960 €: tics que se aceleran
        tt = 2.2 + 2.2 * (i / 26) ** 0.7
        add(b, tick(0.05, 2200 + i * 30), tt)
    add(b, pluck(86, 0.10, bell=True), 4.45)
    # Transición a oscuro (5.2 s): whoosh + golpe grave, entra la música completa
    add(b, noise_sweep(0.9, 0.10), 4.5)
    add(b, boom(0.32), 5.25)
    bed(b, 5.25, D, pad_amp=0.05, arp_amp=0.065)
    shimmer(b, 6.0, 1.6, [62, 66, 69, 73], amp=0.05)          # LED
    add(b, pluck(81, 0.12, bell=True), 8.0)                   # 129 €
    add(b, pluck(86, 0.09, bell=True), 8.25)
    add(b, pluck(78, 0.08, bell=True), 9.6)
    add(b, pluck(86, 0.08, bell=True), 10.6)                  # botón
    finish(b, D, "cuentas")


# ---------- 3 · Reyes (13 s) ----------
def reyes():
    D = 13
    b = buf(D)
    bed(b, 0.0, D, pad_amp=0.045, arp=False)
    for j, m in enumerate([81, 78, 74, 78, 81, 83]):          # campanillas de intriga
        add(b, pluck(m, 0.05, bell=True), 0.3 + j * 0.42)
    add(b, noise_sweep(1.0, 0.11), 2.6)                       # tapa que se abre
    shimmer(b, 3.4, 1.8, [74, 78, 81, 85], amp=0.07, bell=True)  # sale la máscara: "magia"
    add(b, boom(0.18, 0.8), 3.5)
    bed(b, 5.0, D, pad_amp=0.0, bass=False, arp_amp=0.06)
    add(b, pad([62, 66, 69, 74], 3.0, 0.05, a=0.2), 5.0)
    add(b, pluck(86, 0.10, bell=True), 7.2)                   # fecha límite
    add(b, pluck(83, 0.07, bell=True), 8.6)
    shimmer(b, 10.6, 0.6, [74, 78, 81, 86], amp=0.05)         # botón
    finish(b, D, "reyes")


if __name__ == "__main__":
    ritual()
    cuentas()
    reyes()
