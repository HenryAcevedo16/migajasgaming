"""Montaje del ghast: fotogramas + subtítulos + voz + efectos y música sintetizados aquí -> Ghast/Entrega/Ghast_Short.mp4
   (y Ghast_Short_con_miniatura.mp4 si ya existe Entrega/Miniatura.png)

    python Ghast/Scripts/montar.py sonido     solo Ghast/Audio/mezcla.wav
    python Ghast/Scripts/montar.py            todo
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
    return [p["ini"] for p in PAL if p["texto"].lower().strip(".,:¿?¡!") == palabra][n]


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

    def miau(s, h=520, dur=.55, v=.3):                                           # vocal "i-a-u": tono que sube y cae con armónicos
        a = np.arange(round(dur * R)) / R
        f = h * (1 + .7 * np.sin(np.pi * np.minimum(1, a / dur * 1.15)) - .25 * a / dur)
        fase = 2 * np.pi * np.cumsum(f) / R
        onda = sum(np.sin(q * fase) / q ** (1.2 - .6 * np.sin(np.pi * a / dur)) for q in range(1, 7))
        suma(efectos, s, onda * np.sin(np.pi * a / dur) ** .7 * .4, v)

    def ronroneo(s, dur, v=.12):
        a = np.arange(round(dur * R)) / R
        x = soplo(dur, 60) * (.55 + .45 * np.sin(2 * np.pi * 24 * a)) * (1 + .5 * np.sin(2 * np.pi * .9 * a))
        suma(efectos, s, x, v)

    def llanto(s, dur, v=.2):                                                     # zumbido grave de Llorona, con vibrato
        a = np.arange(round(dur * R)) / R
        f = 72 * (1 + .03 * np.sin(2 * np.pi * 5 * a)) * (1 - .08 * np.sin(2 * np.pi * a / 2.6))
        fase = 2 * np.pi * np.cumsum(f) / R
        onda = (np.sin(fase) + .5 * np.sin(2 * fase) + .25 * np.sin(3.01 * fase)) * np.minimum(1, a / .4) * np.minimum(1, (dur - a) / .4)
        suma(efectos, s, onda / 1.75, v)

    def bola_fuego(s, fin):
        d = fin - s
        suma(efectos, s, soplo(d, 6) * np.linspace(.3, 1.4, round(d * R)), .4)
        suma(efectos, s, tono(180, 520, d, .5, .4), .15)
        for _ in range(int(d * 25)): suma(efectos, s + rng.random() * d, tono(rng.uniform(1500, 3500), 900, .02, 4, .6), .05)

    bip = lambda s: suma(efectos, s, tono(1000, 1000, .14, .5), .12)

    # 1. Llorona flota, se abre y dentro duerme la gata
    abre1 = t("1") + .2
    llanto(0, t("porque") + .1)
    pop(abre1, .45, 240); suma(efectos, abre1 - .05, soplo(.35, 12), .3)
    ronroneo(abre1 + .2, t("porque") - abre1 - .2)
    # 2. el compositor la despierta, ella se queja junto al micro
    suma(efectos, t("despertó") + .1, tono(220, 160, .08, 4, .3), .25)
    miau(t("quejó") - .05, 560, .6, .42)
    suma(efectos, t("micrófono"), soplo(.6, 10), .25)
    # 3. graba la queja
    bip(t("qué", 1) + .1); bip(t("qué", 1) + .4)
    pop(t("c418"), .3, 400); pop(t("2011"), .3, 330)
    for i in range(3): miau(t("guardar") + .2 + i * .02, 540, .5, .06)          # la queja grabada, de fondo
    # 4. el fantasma del Nether se abre: dentro, la gata con sueño
    llanto(t("así") - .1, t("antes", 1) - t("así") + .2, .24)
    pop(t("voz") + .15, .45, 240); suma(efectos, t("voz") + .1, soplo(.35, 12), .3)
    ronroneo(t("voz") + .3, t("antes", 1) - t("voz") - .2, .16)
    # 5. bola de fuego, el puente salta y la gata despierta
    rompe = t("rompa") + .1
    llanto(t("antes", 1), t("nunca") - t("antes", 1), .16)
    bola_fuego(t("bola") - .05, rompe)
    bum(rompe, .9)
    miau(t("siesta"), 430, .45, .3)
    pop(t("otro"), .35, 300)
    # 6. vuelta al principio: se cierra
    llanto(t("nunca"), FIN / FPS - t("nunca"), .2)
    ronroneo(t("nunca"), t("1", 1) - t("nunca") - .3, .1)
    pop(t("1", 1) - .15, .35, 190)

    # cama: pulso grave y notas sueltas en menor; calla en la explosión
    hz = lambda m: 440 * 2 ** ((m - 69) / 12)
    callan = [(rompe - .05, rompe + .7)]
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
GRUPOS = [3, 3, 2, 2, 3, 3,  3, 4, 3, 2, 3, 2,  3, 3, 2, 2, 2,  3, 2, 2, 3, 4, 3, 3, 2,  3, 3, 3, 3, 2, 3, 3,  3, 3, 3,  3, 3, 2, 2, 3, 2, 2]   # una fila por frase del guion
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
                           "Entrega/Ghast_Short.mp4"], stdin=subprocess.PIPE)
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
        if s < 2.0: im.paste(aviso, (0, 1560), aviso)
        ff.stdin.write(im.tobytes())
    ff.stdin.close()
    assert ff.wait() == 0
    print("Entrega/Ghast_Short.mp4")
    if Path("Entrega/Miniatura.png").is_file():                               # la miniatura sustituye al primer fotograma
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", "Entrega/Ghast_Short.mp4", "-i", "Entrega/Miniatura.png", "-filter_complex",
                        "[1]scale=1080:1920[m];[0][m]overlay=enable='eq(n,0)',scale=out_color_matrix=bt709:out_range=tv", "-c:v", "libx264", "-crf", "16",
                        "-preset", "medium", "-pix_fmt", "yuv420p", "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709",
                        "-c:a", "copy", "-movflags", "+faststart", "Entrega/Ghast_Short_con_miniatura.mp4"], check=True)
        print("Entrega/Ghast_Short_con_miniatura.mp4")


sonido()
if "sonido" not in sys.argv:
    video()
