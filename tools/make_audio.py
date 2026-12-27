"""All of the game's music and sound effects, made from scratch with numpy. usage: python3 make_audio.py <assets folder>"""
import numpy as np, sys, os, subprocess, wave
SR = 44100; OUT = sys.argv[1]; rng = np.random.default_rng(7)
def T(d): return np.arange(int(d * SR)) / SR
def hz(m): return 440 * 2 ** ((m - 69) / 12)
N = {n: i for i, n in enumerate("C C# D D# E F F# G G# A A# B".split())}; N.update({"Db": 1, "Eb": 3, "Gb": 6, "Ab": 8, "Bb": 10})
def note(s): return N[s[:-1]] + 12 * (int(s[-1]) + 1)
def lp(x, fc):
    X = np.fft.rfft(x); f = np.fft.rfftfreq(len(x), 1 / SR); return np.fft.irfft(X / (1 + (f / fc) ** 4) ** .5, len(x))
def bp(x, a, b):
    X = np.fft.rfft(x); f = np.fft.rfftfreq(len(x), 1 / SR) + 1e-9; return np.fft.irfft(X / (1 + (a / f) ** 4) ** .5 / (1 + (f / b) ** 4) ** .5, len(x))
def piano(m, d, v=.6):
    f = hz(m); t = T(min(d + 1.6, 6)); y = 0
    for k in range(1, 13):
        fk = f * k * (1 + .00035 * k * k) ** .5
        if fk > 12000: break
        y = y + np.sin(2 * np.pi * fk * t + k) * (1 / k ** 1.35) * np.exp(-t * (.7 + .33 * k + f / 900)) * (.6 + .4 * v if k > 3 else 1)
    y *= np.minimum(1, t / .004) * np.where(t > d, np.exp(-(t - d) * 5), 1); th = lp(rng.normal(0, 1, len(t)), 700) * np.exp(-t * 60) * .25
    return (y + th) * v * .42
def musicbox(m, d, v=.5):
    f = hz(m); t = T(3.2); y = sum(a * np.sin(2 * np.pi * f * r * t) * np.exp(-t * q) for r, a, q in ((1, 1, 2.1), (2.0, .28, 3.2), (5.4, .2, 7), (8.9, .08, 14))); return y * np.minimum(1, t / .0015) * v * .4
def strings(m, d, v=.4):
    t = T(d + 1.4); f = hz(m); y = 0
    for det in (-.0035, -.0012, .001, .0038):
        vib = 1 + .0025 * np.sin(2 * np.pi * (4.7 + det * 80) * t + det * 900) * np.minimum(1, t / 1.); ph = 2 * np.pi * np.cumsum(f * (1 + det) * vib) / SR
        for k in range(1, 9): y = y + np.sin(k * ph + det * 1e4 * k) / k ** 1.5 * (1 if k < 5 else .6)
    e = np.minimum(1, t / .7) ** 1.5 * np.where(t > d, np.exp(-(t - d) * 2.6), 1); return lp(y, 2600) * e * v * .1
def cello(m, d, v=.5):
    t = T(d + .5); f = hz(m); vib = 1 + .004 * np.sin(2 * np.pi * 5.1 * t) * np.clip((t - .25) * 2, 0, 1); ph = 2 * np.pi * np.cumsum(f * vib) / SR; y = sum(np.sin(k * ph) * a for k, a in enumerate((1, .7, .55, .35, .28, .16, .1, .07), 1)); y += bp(rng.normal(0, 1, len(t)), 900, 3500) * .06
    return lp(y, 2200) * np.minimum(1, t / .12) * np.where(t > d, np.exp(-(t - d) * 9), 1) * v * .16
def bell(m, d=5, v=.6):
    f = hz(m); t = T(d); y = sum(a * np.sin(2 * np.pi * f * r * t * (1 + s) + p) * np.exp(-t * q) for r, a, q, p in ((.5, .55, .55, 0), (1, 1, .8, 1), (1.19, .55, 1.1, 2), (1.5, .3, 1.5, 0), (2, .7, 1.6, 1), (2.52, .22, 2.6, 3), (3.01, .2, 3.4, 1), (4.1, .12, 5, 2), (5.4, .07, 8, 0)) for s in (0, .0011)); y += bp(rng.normal(0, 1, len(t)), 1500, 7000) * np.exp(-t * 50) * .5; return y * np.minimum(1, t / .002) * v * .2
def harp(m, d, v=.5):
    f = hz(m); t = T(2.6); y = sum(np.sin(2 * np.pi * f * k * t) / k ** 1.9 * np.exp(-t * (1.6 + .8 * k)) for k in range(1, 8)); return y * np.minimum(1, t / .003) * v * .5
def verb(x, d=2.8, mix=.3, bright=4500):
    n = int(d * SR); t = np.arange(n) / SR; out = []
    for ch in range(2):
        ir = lp(rng.normal(0, 1, n), bright) * np.exp(-t * 6.2 / d) * np.minimum(1, t / .012); ir /= np.sqrt((ir ** 2).sum()); L = len(x[ch]) + n; F = 1 << int(np.ceil(np.log2(L))); w = np.fft.irfft(np.fft.rfft(x[ch], F) * np.fft.rfft(ir, F), F)[:L]; w[:len(x[ch])] = w[:len(x[ch])] * mix + x[ch]; w[len(x[ch]):] *= mix; out.append(w)
    return np.array(out)
class Song:
    def __init__(s, bpm, beats): s.b = 60 / bpm; s.n = int(beats * s.b * SR); s.x = np.zeros((2, s.n + 9 * SR))
    def add(s, y, beat, pan=0., g=1.):
        i = int((beat * s.b + rng.normal(0, .006)) * SR); i = max(0, i); s.x[0, i:i + len(y)] += y * g * np.cos((pan + 1) * np.pi / 4) * 1.41; s.x[1, i:i + len(y)] += y * g * np.sin((pan + 1) * np.pi / 4) * 1.41
    def play(s, ins, line, start=0, pan=0., v=.5, g=1., tr=0):
        """line: 'E4:2 G4:1 -:1 ...' in beats; C4+E4 for chords"""
        t = start
        for w in line.split():
            p, d = w.split(":"); d = float(d)
            if p != "-":
                for q in p.split("+"): s.add(ins(note(q) + tr, d * s.b, v * rng.uniform(.88, 1.08)), t, pan, g)
            t += d
        return t
    def done(s, mix=.32, d=3., loop=True):
        x = verb(s.x, d, mix)
        if loop: tail = x[:, s.n:]; x = x[:, :s.n].copy(); k = min(tail.shape[1], s.n); x[:, :k] += tail[:, :k]      # the ringing-out carries over the loop
        return x
def write(name, x, peak=.8, q=5):
    x = np.atleast_2d(x); x = np.vstack([x, x]) if len(x) == 1 else x; x = x - x.mean(1, keepdims=True); x = np.tanh(x / np.abs(x).max() * 1.15) / np.tanh(1.15) * peak
    p = "/tmp/_a.wav"; w = wave.open(p, "wb"); w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((x.T * 32767).astype("<i2").tobytes()); w.close()
    o = os.path.join(OUT, name + ".ogg"); os.makedirs(os.path.dirname(o), exist_ok=True); subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", p, "-c:a", "libvorbis", "-q:a", str(q), o], check=True)

def arp(s, ins, chords, start, per=6, step=.5, v=.32, pan=-.3, pat=None):
    for i, c in enumerate(chords):
        ns = [note(x) for x in c.split("+")]
        pt = pat or [0, 1, 2, 3, 2, 1]
        for j in range(int(per / step)): s.add(ins(ns[pt[j % len(pt)] % len(ns)], step * s.b * 1.8, v * rng.uniform(.8, 1.05)), start + i * per + j * step, pan + .1 * (j % 3))
def pad(s, chords, start, per, v=.32):
    for i, c in enumerate(chords):
        for k, n in enumerate(c.split("+")): s.add(strings(note(n), per * s.b, v), start + i * per, (-.5, .5, -.2, .3)[k % 4])

def menu():        # "Snow on Frosted Lane", D minor, 3/4
    s = Song(76, 32 * 3); A = ["D3+A3+D4+F4", "D3+A3+D4+F4", "Bb2+F3+Bb3+D4", "Bb2+F3+Bb3+D4", "G2+D3+G3+Bb3", "G2+D3+G3+Bb3", "A2+E3+A3+C#4", "A2+E3+A3+C#4"]; B = ["F2+C3+F3+A3", "C3+G3+C4+E4", "D3+A3+D4+F4", "Bb2+F3+Bb3+D4", "G2+D3+G3+Bb3", "D3+A3+D4+F4", "A2+E3+A3+C#4", "D3+A3+D4+F4"]
    for st, ch in ((0, A), (24, A), (48, B), (72, A)): arp(s, harp, ch, st, 3, .5, .3, -.35)
    pad(s, A, 24, 3, .28); pad(s, B, 48, 3, .36); pad(s, A, 72, 3, .3)
    m1 = "A5:2 F5:1 D5:3 F5:2 E5:1 D5:3 Bb5:2 A5:1 G5:2 F5:1 E5:3 -:3"; m2 = "A5:2 F5:1 D6:3 C6:2 Bb5:1 A5:3 G5:1 A5:1 Bb5:1 A5:2 G5:1 E5:2 C#5:1 D5:3"
    s.play(musicbox, m1, 0, .25, .5); s.play(piano, m2, 24, .1, .5, 1, -12); s.play(musicbox, "A5:2 C6:1 G5:3 F5:2 A5:1 D5:3 Bb5:2 G5:1 A5:2 F5:1 E5:3 D5:3", 48, .25, .45); s.play(cello, "F3:3 E3:3 D3:3 D3:2 F3:1 G3:3 A3:3 A3:2 G3:1 D3:3", 48, -.15, .55); s.play(musicbox, m1, 72, .25, .4); s.play(piano, m1, 72, .1, .35, 1, -12); return s.done(.36)
def hunt():        # "Small Things", G major 6/8 feel, unhurried
    s = Song(84, 32 * 4); A = ["G2+D3+B3+D4", "E2+B2+G3+B3", "C3+G3+E4+G4", "D3+A3+F#4+A4"]; B = ["E3+B3+E4+G4", "C3+G3+C4+E4", "G2+D3+G3+B3", "D3+A3+D4+F#4"]; C = ["C3+G3+E4", "D3+A3+F#4", "B2+F#3+D4", "E3+B3+G4"]
    k = 0
    for ch in (A, A, B, A, C, B, A, A): arp(s, piano, ch, k, 4, .5, .26, -.25, [0, 2, 1, 3, 2, 1, 3, 2]); k += 16
    pad(s, A + B, 16, 4, .2); pad(s, C + B, 64, 4, .26); pad(s, A, 112, 4, .18)
    s.play(harp, "-:4 D5:1.5 B4:.5 G4:2 -:2 G4:.5 A4:.5 B4:1 A4:4", 16, .3, .42); s.play(piano, "B4:2 G4:1 E4:1 G4:3 -:1 D5:2 B4:1 G4:1 A4:4", 32, .2, .42); s.play(harp, "D5:1.5 E5:.5 D5:2 B4:4 C5:1.5 B4:.5 A4:1 G4:1 F#4:4", 48, .3, .42)
    s.play(cello, "E3:4 F#3:4 F#3:2 D3:2 G3:4 G3:3 F#3:1 E3:4 D3:4 D3:2 F#3:2", 64, -.1, .5); s.play(musicbox, "G5:2 E5:2 F#5:2 D5:2 D5:2 F#5:2 B5:4", 64, .35, .3); s.play(harp, "D5:1.5 B4:.5 G4:2 E4:2 G4:2 G4:1 A4:1 B4:1 G4:1 A4:4", 96, .3, .4); return s.done(.3)
def mystery():     # "Half of It Since 1962", E minor, sparse
    s = Song(62, 24 * 4); ch = ["E2+B2+G3+B3", "C3+G3+E4", "A2+E3+C4+E4", "B2+F#3+D#4", "E2+B2+G3+B3", "G2+D3+B3", "F#2+C3+A3+E4", "B2+F#3+D#4"]
    for r in range(3): pad(s, ch, r * 32, 4, .34); arp(s, harp, ch, r * 32, 4, 1, .28, -.3, [0, 2, 1, 2])
    s.play(piano, "B4:3 G4:1 E4:4 C5:3 B4:1 F#4:4 G4:2 B4:2 D5:3 B4:1 A4:2 E4:2 D#4:4", 0, .15, .42); s.play(cello, "E3:4 G3:3 E3:1 A3:4 F#3:4 G3:3 F#3:1 D3:4 E3:4 D#3:4", 32, -.1, .6); s.play(musicbox, "-:4 E5:2 G5:2 -:4 F#5:4 -:4 D5:2 B5:2 -:4 A5:2 F#5:2", 32, .4, .28); s.play(piano, "E5:3 D5:1 B4:4 C5:2 A4:2 B4:4 G4:3 A4:1 B4:4 A4:2 C5:2 B4:4", 64, .15, .4); s.play(cello, "E2:8 A2:4 B2:4 E3:4 D3:4 C3:4 B2:4", 64, -.2, .5); return s.done(.42, 3.6)
def puzzle():      # "The Regulator", ticking, A minor
    s = Song(96, 32 * 4); ch = ["A2+E3+C4+E4", "F2+C3+A3+C4", "D3+A3+D4+F4", "E3+B3+E4+G#4"]; c2 = ["F2+C3+A3+C4", "G2+D3+B3+D4", "C3+G3+E4+G4", "A2+E3+C4+E4"]
    k = 0
    for c in (ch, ch, c2, ch, c2, c2, ch, ch): arp(s, harp, c, k, 4, .5, .32, -.2, [0, 1, 2, 3, 1, 2, 3, 2]); k += 16
    for i in range(128): y = bp(rng.normal(0, 1, 1800), 1800 if i % 2 else 1300, 5200) * np.exp(-np.arange(1800) / 160) * .16; s.add(y, i, .4 if i % 2 else -.4)
    s.play(piano, "E4:1 A4:1 C5:2 B4:1 A4:1 F4:2 -:1 D4:1 F4:1 A4:1 G#4:4", 16, .2, .4); s.play(musicbox, "A5:2 C6:2 B5:2 G5:2 G5:2 E5:2 E5:4", 32, .3, .34); s.play(piano, "A4:1 B4:1 C5:1 E5:1 D5:1 C5:1 A4:2 D5:2 F5:1 D5:1 E5:4", 48, .2, .4); s.play(cello, "F3:4 G3:4 E3:4 A3:4 A3:2 F3:2 B3:2 G3:2 G3:4 E3:4", 64, -.1, .5); s.play(musicbox, "E5:1 A5:1 C6:2 B5:1 A5:1 F5:2 -:1 D5:1 F5:1 A5:1 G#5:4", 96, .3, .34); return s.done(.24, 2.4)
def story():       # "Pages", F major, slow piano
    s = Song(66, 16 * 4 + 32); ch = ["F2+C3+A3+C4", "D3+A3+D4+F4", "Bb2+F3+Bb3+D4", "C3+G3+Bb3+E4", "A2+E3+C4+E4", "D3+A3+D4+F4", "G2+D3+Bb3+D4", "C3+G3+C4+E4"]
    for r in range(3): arp(s, piano, ch, r * 32, 4, 1, .28, -.2, [0, 2, 3, 1]); pad(s, ch, r * 32, 4, .2 + .06 * (r == 1))
    s.play(piano, "-:1 C5:1 A4:1 F4:1 A4:3 G4:1 F4:2 D4:2 E4:4 -:1 E4:1 G4:1 C5:1 A4:3 F4:1 D4:2 G4:2 G4:4", 0, .15, .42); s.play(cello, "A3:3 G3:1 F3:4 D3:2 F3:2 E3:4 E3:4 F3:3 D3:1 G3:4 C3:4", 32, -.1, .52); s.play(musicbox, "C6:2 A5:2 F5:4 -:4 G5:4 C6:2 E5:2 F5:4 D5:2 Bb5:2 G5:4", 64, .3, .3); return s.done(.36)
def finale():      # Silent Night (F. X. Gruber, 1818), then the bells
    s = Song(66, 24 * 3); mel = "G4:1.5 A4:.5 G4:1 E4:3 G4:1.5 A4:.5 G4:1 E4:3 D5:2 D5:1 B4:3 C5:2 C5:1 G4:3 A4:2 A4:1 C5:1.5 B4:.5 A4:1 G4:1.5 A4:.5 G4:1 E4:3 A4:2 A4:1 C5:1.5 B4:.5 A4:1 G4:1.5 A4:.5 G4:1 E4:3 D5:2 D5:1 F5:1.5 D5:.5 B4:1 C5:3 E5:3 C5:1.5 G4:.5 E4:1 G4:1.5 F4:.5 D4:1 C4:3 -:3"
    C, G, F = "C3+G3+C4+E4", "G2+D3+B3+D4", "F2+C3+A3+C4"; ch = [C, C, C, C, G, G, C, C, F, F, C, C, F, F, C, C, G, G, C, C, C, G, C, C]
    arp(s, harp, ch, 0, 3, .5, .3, -.3); pad(s, ch, 0, 3, .3); s.play(piano, mel, 0, .1, .5); s.play(musicbox, mel, 0, .3, .24, 1, 12); s.play(cello, "C3:6 C3:6 G2:6 C3:6 F3:6 C3:6 F3:6 E3:6 G3:6 C3:6 C3:3 G2:3 C3:6", 0, -.15, .5)
    for b, n in ((0, "C3"), (12, "G3"), (24, "F3"), (36, "C4"), (48, "G3"), (54, "C4"), (66, "C3")): s.add(bell(note(n), 6, .5), b, -.4)
    return s.done(.4, 3.8)
for f in (menu, hunt, mystery, puzzle, story, finale): write("music/" + f.__name__, f(), .72, 4)

# ------------------------------------------------------------------ effects
def pad0(y, d): return np.concatenate([y, np.zeros(max(0, int(d * SR) - len(y)))])
def nz(d, a, b, dec): t = T(d); return bp(rng.normal(0, 1, len(t)), a, b) * np.exp(-t * dec)
def mix(*p):
    n = max(int(o * SR) + len(y) for o, y in p); x = np.zeros(n)
    for o, y in p: i = int(o * SR); x[i:i + len(y)] += y
    return x
def rv(y, m=.25, d=1.4): return verb(np.vstack([y, y]), d, m)
def fx(n, y, p=.6): write("sfx/" + n, y, p, 4)
t = T(.5)
fx("hover", nz(.05, 2500, 7000, 120), .1); fx("click", mix((0, nz(.05, 900, 4000, 110)), (.0, np.sin(2 * np.pi * 320 * T(.08)) * np.exp(-T(.08) * 60) * .4)), .4); fx("tick", nz(.05, 1500, 6000, 140), .3)
fx("find", rv(mix(*[(i * .07, musicbox(note(n), 1, .6)) for i, n in enumerate(("G5", "B5", "D6", "G6"))]), .3), .5); fx("miss", mix((0, nz(.16, 300, 1600, 38)), (.0, np.sin(2 * np.pi * 130 * T(.2)) * np.exp(-T(.2) * 22) * .6)), .35)
fx("no", mix((0, cello(note("D3"), .12, .8)), (.13, cello(note("C#3"), .2, .8))), .4); fx("hint", rv(mix(*[(i * .05, harp(note(n), 1, .5)) for i, n in enumerate(("D5", "F#5", "A5", "D6", "F#6", "A6"))]), .4), .45)
fx("win", rv(mix(*[(o, piano(note(n), 1.2, .6)) for o, n in ((0, "D4"), (0, "F#4"), (.16, "A4"), (.32, "D5"), (.55, "F#5"), (.55, "A4"), (.55, "D3"))], *[(.55 + i * .06, musicbox(note(n), 1, .4)) for i, n in enumerate(("D6", "F#6", "A6"))]), .35, 2.2), .6)
fx("frost", rv(mix(*[(rng.uniform(0, .5), nz(.12, 3500, 11000, 45) * rng.uniform(.3, 1)) for _ in range(34)], (0, nz(.9, 5000, 12000, 4) * .4)), .3), .4); fx("chime", rv(mix((0, bell(note("A5"), 2.5, .5)), (.14, bell(note("D6"), 2.8, .5))), .3), .4)
fx("pickup", nz(.07, 700, 3000, 60), .3); fx("gear", mix((0, nz(.06, 1200, 7000, 70)), (.0, np.sin(2 * np.pi * 1320 * T(.25)) * np.exp(-T(.25) * 24) * .4), (.05, nz(.05, 900, 4000, 80) * .6)), .4)
fx("pipe", mix((0, nz(.12, 400, 2600, 36)), (0, (np.sin(2 * np.pi * 540 * T(.35)) + .6 * np.sin(2 * np.pi * 1273 * T(.35))) * np.exp(-T(.35) * 17) * .4)), .4); fx("steam", nz(.6, 2500, 9000, 6) * np.minimum(1, T(.6) / .05), .16); fx("ring", mix((0, bp(rng.normal(0, 1, int(.3 * SR)), 300, 1400) * np.hanning(int(.3 * SR))), (.24, nz(.05, 1500, 5000, 90))), .35); fx("page", bp(rng.normal(0, 1, int(.36 * SR)), 1400, 7000) * np.hanning(int(.36 * SR)) * (1 + .7 * np.sin(2 * np.pi * 17 * T(.36))), .22)
for i, n in enumerate(("G4", "E4", "D4", "C4", "B3", "G3")): fx("bell%d" % (i + 1), rv(bell(note(n), 3.6 + i * .3, .6), .25, 2.2), .55)
