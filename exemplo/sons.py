#!/usr/bin/env python3
"""Sons e música do exemplo, feitos por cálculo: nenhum arquivo de terceiros. Só biblioteca padrão."""
import math
import random
import struct
import wave
from pathlib import Path

R = 48000
SOM = Path(__file__).resolve().parent / "som"
random.seed(7)


def grava(nome, x):
    pico = max(map(abs, x)) or 1
    with wave.open(str(SOM / f"{nome}.wav"), "wb") as w:
        w.setparams((1, 2, R, 0, "NONE", ""))
        w.writeframes(b"".join(struct.pack("<h", int(v / pico * 26000)) for v in x))


def soma(base, y, em, vol=1.0):
    i = int(em * R)
    base.extend([0.0] * max(0, i + len(y) - len(base)))
    for k, v in enumerate(y):
        base[i + k] += v * vol


def tom(f, d, cai=6.0, sobe=0.0, forma=1):
    fase, y = 0.0, []
    for k in range(int(d * R)):
        t = k / R
        fase += 2 * math.pi * (f + sobe * t) / R
        v = math.sin(fase) + (0.4 * math.sin(2 * fase) + 0.2 * math.sin(3 * fase) if forma else 0)
        y.append(v * math.exp(-cai * t) * min(1, t * 200))
    return y


def ruido(d, cai=20.0, grave=0.0):
    y, a = [], 0.0
    for k in range(int(d * R)):
        a = grave * a + (1 - grave) * random.uniform(-1, 1)
        y.append(a * math.exp(-cai * k / R))
    return y


def musica(seg=24, bpm=112):
    x, b = [], 60 / bpm
    baixo = [55, 55, 82.4, 55, 73.4, 73.4, 98, 82.4]
    for n in range(int(seg / b)):
        t = n * b
        soma(x, tom(120, .16, 22, -500, 0), t, 1.0)
        if n % 2:
            soma(x, ruido(.12, 32), t, .45)
        soma(x, ruido(.04, 90), t + b / 2, .25)
        f = baixo[(n // 1) % 8]
        soma(x, tom(f, b * .55, 5), t, .55)
        soma(x, tom(f * 2, b * .2, 12), t + b * .75, .3)
        if n % 4 == 1:
            for g in (4, 5, 6):
                soma(x, tom(f * g, .18, 14), t + b / 2, .14)
    return x[:int(seg * R)]


def main():
    SOM.mkdir(exist_ok=True)
    x = []; soma(x, ruido(3, .2, .97), 0, .5); soma(x, ruido(.8, 3, .8), 2.4, .5); grava("cena-01", x)
    x = []; soma(x, ruido(.5, 12, .9), .05, 2.5); soma(x, tom(80, .4, 10, -60), .05, 1)
    for i in range(6): soma(x, tom(190 + 25 * i, .08, 40), .3 + i * .11, .35)
    grava("cena-02", x)
    x = []; soma(x, ruido(.02, 200), 0, 1)
    for i, f in enumerate((262, 330, 392, 523)): soma(x, tom(f, 1.6, 1.5), .5 + i * .16, .4)
    grava("cena-03", x)
    x = []; soma(x, ruido(.04, 120, .4), .7, 1.6); soma(x, tom(140, .07, 50), .7, 1); grava("cena-04", x)
    x = []; soma(x, tom(300, .22, 9, 1800, 0), .1); soma(x, tom(380, .22, 9, 2000, 0), 1.5); grava("cena-05", x)
    x = []
    for i in range(3): soma(x, ruido(.12, 45, .75), .2 + i * .9, 2); soma(x, tom(900, .3, 14), .24 + i * .9, .35)
    grava("cena-06", x)
    x = []
    for i in range(26): soma(x, ruido(.02, 180), 1.5 + random.random() * .7, random.uniform(.3, 1))
    grava("cena-07", x)
    x = []; soma(x, ruido(.05, 80), 0, 1); soma(x, ruido(2.4, 1.2, .55), .15, .5)
    for f in (392, 494, 587, 784): soma(x, tom(f, 1.5, 2), .15, .35)
    grava("cena-08", x)
    grava("musica", musica())


if __name__ == "__main__":
    main()
