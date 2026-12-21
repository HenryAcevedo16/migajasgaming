"""Montaje: fotogramas + subtítulos + voz + efectos y música sintetizados aquí -> Entrega/Creeper_Short.mp4

    python Scripts/montar.py sonido     solo Audio/mezcla.wav
    python Scripts/montar.py            todo
"""
import json, os, subprocess, sys, wave
from pathlib import Path
import numpy as np
from PIL import Image, ImageChops, ImageDraw, ImageFilter, ImageFont

os.chdir(Path(__file__).resolve().parents[1])
PAL = json.loads(Path("Audio/palabras.json").read_text(encoding="utf-8"))
FPS, R = 30, 44100
FIN = 30 * FPS
rng = np.random.default_rng(7)


def t(palabra, n=0):
    return [p["ini"] for p in PAL if p["texto"].lower().strip(".,:¿?") == palabra][n]


# ---------- sonido ----------
def sonido():
    n = round(FIN / FPS * R)
    efectos, musica = np.zeros(n), np.zeros(n)

    def suma(pista, s, onda, vol):
        i = max(0, round(s * R))
        onda = onda[:max(0, n - i)]
        pista[i:i + len(onda)] += vol * onda

    def tono(h0, h1, dur, cae=5, ruido=0):
        a = np.arange(round(dur * R)) / R
        onda = (1 - ruido) * np.sin(2 * np.pi * np.cumsum(h0 * (h1 / h0) ** (a / dur)) / R) + ruido * rng.normal(size=len(a)) * .5
        return onda * np.minimum(1, a * 400) * np.exp(-cae * a / dur) * np.minimum(1, (dur - a) * 200)

    def soplo(dur, grave=24):
        x = np.convolve(rng.normal(size=round(dur * R)), np.ones(grave) / grave, "same") * grave ** .5
        return x * np.sin(np.linspace(0, np.pi, len(x))) ** 2 * .5

    pop = lambda s, v=.35, h=320: suma(efectos, s, tono(h, h * 2.6, .11, 3), v)
    snif = lambda s: (suma(efectos, s, tono(300, 120, .3, 2.5), .26), suma(efectos, s + .2, tono(130, 330, .22, 2.5), .2))

    def mecha(s, fin):                                                            # el mismo parpadeo que a_punto() en escena.py
        suma(efectos, s, soplo(fin - s, 2) * np.linspace(.2, 1, round((fin - s) * R)), .13)
        f, i = s, 0
        while f < fin:
            p = (f - s) / (fin - s)
            if i % 2: suma(efectos, f, tono(620 + 620 * p, 620 + 620 * p, .06, 2), .16)
            f, i = f + round(8 - 3 * p) / FPS, i + 1

    def bum(s, v=1):
        suma(efectos, s, tono(120, 32, 1.1, 5), .9 * v); suma(efectos, s, tono(90, 40, .9, 6, .85), .8 * v)
        for _ in range(12): suma(efectos, s + .25 + rng.random() * .6, tono(rng.uniform(300, 900), 160, .06, 5, .4), .1 * v)

    # 1. la casa vuela y queda un cerdo
    cerdo = t("cerdo")
    mecha(0, cerdo); bum(cerdo, .9); pop(cerdo + .12, .45); snif(cerdo + .2)
    # 2. 2009, las medidas se cruzan y el error no se borra
    cruz, borra, error, que = t("cruzó"), t("nunca"), t("error"), t("qué")
    suma(efectos, t("2009"), tono(95, 45, .5, 4), .5); pop(t("2009") + .3, .22, 420); pop(t("2009") + .43, .22, 520)
    suma(efectos, cruz, soplo(.4, 14), .4)
    for h in (1318, 1976, 2793): suma(efectos, cruz + .26, tono(h, h * .99, .5, 6), .07)
    for i in range(4): suma(efectos, borra - .16 + i * .3, soplo(.26, 5), .3)
    for i in range(3): suma(efectos, error + i * .13, tono(140, 110, .1, 2, .2), .25)
    pop(que, .45, 200)
    # 3. el cerdo se estira
    alto = t("alto")
    pop(t("iba") + .03, .2, 420); pop(t("iba") + .13, .2, 520); suma(efectos, t("cerdo", 1) + .06, soplo(.5, 14), .4)
    suma(efectos, alto - .05, tono(170, 760, .42, 1.2), .24)
    for i in range(6): suma(efectos, t("largo") + i * .07, tono(150, 120, .05, 3, .3), .16)
    # 4. aparece, cambia de piel y lo sueltan
    caja, aparece, suelta = t("y"), t("bicho"), t("soltó")
    for i in range(int((aparece - caja) / .067)): suma(efectos, caja + i * .067, tono(190 + i * 14, 110, .06, 4, .45), .2)
    suma(efectos, aparece, soplo(.5, 10), .5); pop(aparece, .5, 260)
    for i, h in enumerate((440, 523, 622)): suma(efectos, aparece + .12 + i * .09, tono(h, h, .4), .11)
    for i in range(9): suma(efectos, t("cambió") - .05 + i * .06, tono(350 * 1.122 ** i, 350 * 1.122 ** i, .3), .1)
    suma(efectos, suelta, tono(160, 420, .3, 2), .22); suma(efectos, suelta + .4, tono(110, 40, .4, 5, .25), .6)
    # 5. corre como un zombi y solo explota si lo matas
    corre, llega, mata = t("corría"), t("zombi") + .13, t("matabas")
    for i in range(int((corre - t("pero", 2)) / .233)): suma(efectos, t("pero", 2) + i * .233, tono(260 - 60 * (i % 2), 200, .12, 3), .13)
    for i in range(int((llega - corre) / .267) + 1): suma(efectos, corre + i * .267, tono(130, 70, .1, 5, .35), .15 + .07 * i)
    suma(efectos, llega, tono(420, 130, .18, 4), .4)
    suma(efectos, mata - .1, soplo(.2, 8), .4); suma(efectos, mata + .1, tono(200, 70, .12, 5, .5), .6); bum(mata + .2, .45)
    # 6. le dio la vuelta
    suma(efectos, t("poco"), tono(300, 110, .4, 2), .24); suma(efectos, t("dio"), soplo(.55, 10), .6)
    suma(efectos, t("dio") + .3, tono(75, 38, 1.1, 3, .25), .7)
    # 7. de puntillas, y silencio
    a, quieto, x = t("ahora"), t("espera"), t("y", 3)
    for i in range(6): suma(efectos, a + i * (quieto + .1 - a) / 5, tono(330 * 1.06 ** i, 300 * 1.06 ** i, .09, 6), .2)
    for i in range(1, int((x - a) / .2), 2): suma(efectos, a + i * .2, tono(1500, 900, .05, 5, .25), .1)
    # 8. explota
    pumba, peor = t("casa", 1), t("y", 4)
    mecha(x, pumba); bum(pumba)
    # 9. no fue un monstruo
    suma(efectos, peor, tono(50, 90, .5, 2, .5), .4)
    for i in range(3): suma(efectos, t("no", 1) + i * .167, soplo(.2, 16), .35)
    suma(efectos, t("cerdo", 2) - .05, soplo(.35), .3); pop(t("cerdo", 2), .5); snif(t("mal"))

    # cama: pulso grave y notas sueltas en menor; calla en las explosiones y mientras la criatura espera
    hz = lambda m: 440 * 2 ** ((m - 69) / 12)
    callan = [(cerdo - .05, cerdo + .45), (quieto, x + .1), (pumba - .1, peor - .05)]
    zumbido = sum(tono(hz(m), hz(m), n / R, 0) for m in (33, 40, 45.08)) * (1 + .4 * np.sin(np.arange(n) / R * 2.1)) / 3
    for a, b in callan: zumbido *= 1 - np.interp(np.arange(n) / R, [a - .05, a + .05, b, b + .3], [0, 1, 1, 0])
    suma(musica, 0, zumbido, .55)
    for c in range(int(FIN / FPS / .5)):
        s = c * .5
        if any(a < s < b for a, b in callan): continue
        suma(musica, s, tono(62, 41, .22, 5), .8)                                  # latido
        if c % 2: suma(musica, s, tono(hz((69, 72, 68, 71)[c // 2 % 4]), hz((69, 72, 68, 71)[c // 2 % 4]), .9, 5), .17)
    with wave.open("Audio/voz.wav") as w:
        assert w.getframerate() == R and w.getnchannels() == 1
        voz = np.frombuffer(w.readframes(w.getnframes()), "<i2") / 32768
    v = np.zeros(n); v[:min(n, len(voz))] = voz[:n]
    v /= np.abs(v).max()
    nivel = np.convolve(np.abs(v), np.ones(4410) / 4410, "same")
    baja = 1 - .45 * np.clip(nivel / .08, 0, 1)                                   # música y efectos ceden ante la voz
    mezcla = .8 * v + efectos * (.35 + .65 * baja) * .75 + musica * baja * .26
    mezcla[-2205:] *= np.linspace(1, 0, 2205)
    mezcla = np.tanh(mezcla * .95)
    with wave.open("Audio/mezcla.wav", "wb") as w:
        w.setparams((1, 2, R, 0, "NONE", ""))
        w.writeframes((mezcla * 32000).astype("<i2").tobytes())
    print("mezcla", round(n / R, 2), "s, pico", round(float(np.abs(mezcla).max()), 2))


# ---------- subtítulos ----------
GRUPOS = [3, 2, 3, 2, 2, 2, 2, 3, 2, 3, 2, 4, 4, 3, 2, 2, 4, 3, 3, 2, 3, 3, 3, 3, 3, 2, 3, 2, 4, 3, 3, 3, 2, 2, 2, 3, 3, 3, 4, 2, 2, 2, 3]
TINTA, CREMA, ORO = "#301b29", "#fff9e8", "#ffbf40"
fuente = lambda tam: ImageFont.truetype("C:/Windows/Fonts/impact.ttf", tam)


def rotulo(i0, i1, activa):
    palabras = [p["texto"].upper().strip(".,:") for p in PAL[i0:i1]]
    tam = 124
    while True:
        fu = fuente(tam)
        hueco = tam * .26
        anchos = [fu.getlength(p) for p in palabras]
        total = sum(anchos) + hueco * (len(palabras) - 1)
        if total <= 900: break
        tam -= 4
    im = Image.new("RGBA", (1080, 260))
    d = ImageDraw.Draw(im)
    for capa in (0, 1):                  # primero todo el contorno y la sombra; luego las letras
        x = 540 - total / 2
        for j, (p, an) in enumerate(zip(palabras, anchos)):
            if capa == 0:
                for dy in (10, 0): d.text((x, 130 + dy), p, font=fu, anchor="lm", fill=TINTA, stroke_width=11, stroke_fill=TINTA)
            else: d.text((x, 130), p, font=fu, anchor="lm", fill=ORO if i0 + j == activa else CREMA)
            x += an + hueco
    return im


def video():
    assert sum(GRUPOS) == len(PAL), (sum(GRUPOS), len(PAL))
    cortes = np.cumsum([0] + GRUPOS)
    faltan = [f for f in range(1, FIN + 1) if not Path(f"Render/f_{f:04d}.png").is_file()]
    assert not faltan, f"faltan fotogramas: {faltan[:5]}…"
    Path("Entrega").mkdir(exist_ok=True)
    ff = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", "1080x1920", "-r", str(FPS), "-i", "-",
                           "-i", "Audio/mezcla.wav", "-af", "loudnorm=I=-14:TP=-1.2:LRA=9", "-ar", "48000", "-c:a", "aac", "-b:a", "192k",
                           "-vf", "scale=out_color_matrix=bt709:out_range=tv", "-c:v", "libx264", "-crf", "16", "-preset", "medium", "-pix_fmt", "yuv420p",
                           "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", "-movflags", "+faststart",
                           "Entrega/Creeper_Short.mp4"], stdin=subprocess.PIPE)
    cache = {}
    aviso = Image.new("RGBA", (1080, 60))
    ImageDraw.Draw(aviso).text((540, 30), "Recreación con criatura original", font=ImageFont.truetype("C:/Windows/Fonts/arialbd.ttf", 34),
                               anchor="mm", fill=CREMA, stroke_width=3, stroke_fill=TINTA)
    for f in range(1, FIN + 1):
        im = Image.open(f"Render/f_{f:04d}.png").convert("RGB")
        brillo = im.resize((270, 480)).point(lambda v: max(0, v - 170) * 2).filter(ImageFilter.GaussianBlur(9)).resize(im.size)
        im = ImageChops.screen(im, brillo)
        s = (f - 1) / FPS
        activa = max([j for j, p in enumerate(PAL) if p["ini"] <= s + .02], default=0)
        g = int(np.searchsorted(cortes, activa, "right")) - 1
        if s <= PAL[-1]["fin"] + .35:
            clave = (int(cortes[g]), int(cortes[g + 1]), activa)
            if clave not in cache: cache[clave] = rotulo(*clave)
            im.paste(cache[clave], (0, 1290), cache[clave])
        if s < 2.1: im.paste(aviso, (0, 1560), aviso)
        ff.stdin.write(im.tobytes())
    ff.stdin.close()
    assert ff.wait() == 0
    print("Entrega/Creeper_Short.mp4")


sonido()
if "sonido" not in sys.argv:
    video()
