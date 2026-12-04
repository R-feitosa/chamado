# Trilha de 20 s a 120 BPM, sintetizada (pad, baixo, bateria leve, pluck) + efeitos na mesma grade.
import numpy as np, wave
SR = 44100; DUR = 20.0; N = int(SR * DUR); BEAT = 0.5
t = np.arange(N) / SR
mix = np.zeros((N, 2))
rng = np.random.default_rng(7)
nota = lambda m: 440.0 * 2 ** ((m - 69) / 12)

def lowpass(x, fc):
    a = np.exp(-2 * np.pi * fc / SR); y = np.empty_like(x); acc = 0.0
    for i, v in enumerate(x): acc = (1 - a) * v + a * acc; y[i] = acc
    return y

def soma(sinal, inicio, ganho=1.0, pan=0.0):
    i0 = int(inicio * SR); i1 = min(N, i0 + len(sinal))
    if i1 <= i0: return
    s = sinal[: i1 - i0] * ganho
    mix[i0:i1, 0] += s * (1 - pan) / 2 * 2 ** .5 if pan else s
    mix[i0:i1, 1] += s * (1 + pan) / 2 * 2 ** .5 if pan else s

# Acordes por compasso (2 s): Cmaj7, Am7, Fmaj7, G6 ... e Cmaj9 no fecho (16 s).
acordes = [[48, 55, 59, 64], [45, 52, 55, 60], [41, 48, 52, 57], [43, 50, 52, 59]]
fecho = [48, 55, 59, 62, 64]
def pad(notas, dur):
    n = int(dur * SR); tt = np.arange(n) / SR; s = np.zeros(n)
    for m in notas:
        for d in (-0.08, 0.08):
            f = nota(m) * 2 ** (d / 12)
            s += 2 * (tt * f % 1) - 1                       # serra
    s = lowpass(s / (len(notas) * 2), 1100)
    env = np.minimum(1, tt / 0.35) * np.minimum(1, (dur - tt) / 0.25)
    return s * env
for b in range(8):
    soma(pad([m + 12 for m in acordes[b % 4]], 2.0), b * 2.0, 0.16)
soma(pad([m + 12 for m in fecho], 4.0) * np.linspace(1, 0.6, int(4 * SR)), 16.0, 0.2)

# Baixo: tempos 1 e 3 de cada compasso, a partir de 2 s.
def baixo(f, dur=0.45):
    n = int(dur * SR); tt = np.arange(n) / SR
    return (np.sin(2 * np.pi * f * tt) + 0.3 * np.sin(4 * np.pi * f * tt)) * np.exp(-tt * 5) * np.minimum(1, tt / .01)
for b in range(1, 8):
    for k in (0, 2):
        soma(baixo(nota(acordes[b % 4][0] - 12)), b * 2 + k * BEAT, 0.32)
soma(baixo(nota(36), 3.5) , 16.0, 0.34)

# Bumbo em todos os tempos (2–16 s), chimbal nos contratempos (4–16 s).
def bumbo():
    n = int(.28 * SR); tt = np.arange(n) / SR
    f = 45 + 75 * np.exp(-tt * 30); fase = 2 * np.pi * np.cumsum(f) / SR
    return np.sin(fase) * np.exp(-tt * 14)
def chimbal():
    n = int(.05 * SR); tt = np.arange(n) / SR
    x = rng.standard_normal(n); x = x - lowpass(x, 6000)
    return x * np.exp(-tt * 70)
for k in range(int(2 / BEAT), int(16 / BEAT)):
    soma(bumbo(), k * BEAT, 0.5)
for k in range(int(4 / BEAT), int(16 / BEAT)):
    soma(chimbal(), k * BEAT + BEAT / 2, 0.10, pan=0.3)

# Pluck melódico discreto (pentatônica de Dó), colcheias a partir de 4 s.
def pluck(f, dur=0.35):
    n = int(dur * SR); tt = np.arange(n) / SR
    return (np.sin(2 * np.pi * f * tt) + 0.25 * np.sin(6 * np.pi * f * tt)) * np.exp(-tt * 9) * np.minimum(1, tt / .004)
motivo = [72, 76, 79, 76, 74, 79, 76, None, 72, 74, 76, 79, 81, 79, 76, None]
for b in range(2, 8):
    for i, m in enumerate(motivo):
        if m is None or (b % 2 and i % 2): continue
        soma(pluck(nota(m - (0 if b % 4 != 2 else 3))), b * 2 + i * BEAT / 2, 0.07, pan=-0.25)

# ---- Efeitos, na mesma grade ----
def tecla():
    n = int(.03 * SR); tt = np.arange(n) / SR
    x = rng.standard_normal(n); x = lowpass(x, 3500) - lowpass(x, 900)
    return x * np.exp(-tt * 160)
for k in range(int(0.625 / 0.125), int(2.625 / 0.125)):           # digitação 0,6–2,6 s em semicolcheias
    soma(tecla(), k * 0.125, 0.22, pan=-0.1)
def sino(f, dur=0.9):
    n = int(dur * SR); tt = np.arange(n) / SR
    return (np.sin(2 * np.pi * f * tt) + 0.4 * np.sin(2 * np.pi * 2.01 * f * tt)) * np.exp(-tt * 5) * np.minimum(1, tt / .003)
soma(sino(nota(84)) + 0.6 * sino(nota(91)), 5.0, 0.07)            # protocolo
def clique():
    n = int(.06 * SR); tt = np.arange(n) / SR
    return (np.sin(2 * np.pi * 1800 * tt) * np.exp(-tt * 120) + 0.3 * lowpass(rng.standard_normal(n), 2500) * np.exp(-tt * 200))
soma(clique(), 9.5, 0.16); soma(clique(), 10.5, 0.16)              # Assumir / Assumir junto
soma(sino(nota(79)) , 9.5, 0.04); soma(sino(nota(84)), 10.5, 0.04)
def sopro(dur=0.5):
    n = int(dur * SR); tt = np.arange(n) / SR
    x = lowpass(rng.standard_normal(n), 1200)
    return x * (tt / dur) ** 2 * np.minimum(1, (dur - tt) / .03)
for c in (4, 8, 12, 16):
    soma(sopro(), c - 0.5, 0.18)                                    # termina exatamente no corte
soma(sino(nota(72)) + sino(nota(79)) * .7 + sino(nota(88)) * .4, 16.0, 0.08)

# Mix: fade-in curto, fade-out nos últimos 0,6 s, saturação suave e normalização.
mix *= np.minimum(1, t / 0.05)[:, None] * np.minimum(1, (DUR - t) / 0.6)[:, None]
mix = np.tanh(mix * 1.1)
mix /= np.max(np.abs(mix)) / 0.89
with wave.open('trilha.wav', 'wb') as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
    w.writeframes((mix * 32767).astype('<i2').tobytes())
print('ok', mix.shape)
