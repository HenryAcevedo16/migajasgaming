"""Montaje: fotogramas + subtítulos + voz + efectos y música sintetizados aquí -> Entrega/Herobrine_Short.mp4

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
    return [p["ini"] for p in PAL if p["texto"].lower().strip(".,:¿?«»") == palabra][n]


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
    golpe = lambda s, v=.6: suma(efectos, s, tono(110, 38, .5, 4, .3), v)
    def susto(s, v=.5):                                                           # racimo disonante
        for h in (466, 494, 659, 698, 1109): suma(efectos, s, tono(h, h * .97, .9, 4, .1), .16 * v)
        golpe(s, v)
    def pasos(a, b, cada, v=.4):                                                  # pisadas pesadas, cada vez más fuertes
        for i, s in enumerate(np.arange(a, b, cada)): suma(efectos, s, tono(85, 36, .22, 4, .45), v * (.6 + .15 * i))
    # 1. ojos encima, viene andando y ataca
    her = t("herobrine")
    suma(efectos, 0, soplo(1.6, 40), .5); susto(0, .7); pasos(.3, her - .1, .167, .4); suma(efectos, her - .1, soplo(.3, 10), .5); susto(her, .9)
    # 2. 2011, 1.6.6 y el haz que lo borra
    ver, borra, fin_b, que = t("1.6.6"), t("borró"), t("muerto") + .2, t("cómo")
    pop(t("2011"), .4, 220); pasos(t("en"), ver, .2, .28); pop(ver, .45, 180); golpe(ver)
    suma(efectos, borra, tono(900, 160, fin_b - borra, .6, .35), .28)
    for p in (.19, .48, .84): suma(efectos, borra + p * (fin_b - borra), tono(260, 70, .3, 4, .6), .5)
    pop(que, .45, 200)
    # 3. se abren los ojos
    suma(efectos, t("la", 1), soplo(.8, 40), .4); susto(t("ojos"), .8)
    # 4. la lápida
    suma(efectos, t("hermano") - .3, tono(60, 95, .5, 1.5, .6), .35); golpe(t("nunca", 1), .7); pop(t("nunca", 1), .3, 160)
    golpe(t("muerto", 2) + .25, .9)
    for p in (0, .33, .66): suma(efectos, t("y", 1) + .3 + p, tono(300, 240, .25, 3, .7), .18)        # araña la piedra
    # 5 y 6. el cuadro cambia, entra y grita
    pop(t("2010"), .4, 220); suma(efectos, t("textura") - .2, soplo(.35, 8), .5); susto(t("textura") + .05, .7)
    for i in range(5): suma(efectos, t("entró") + i * .167, tono(130, 70, .1, 5, .35), .3)
    susto(t("gritó"), 1.2); suma(efectos, t("gritó"), tono(700, 1150, .45, 1.5, .25), .2)
    # 7. los testigos y la figura detrás
    suma(efectos, t("juraban"), tono(45, 80, .6, 1.5, .4), .5); golpe(t("juraban") + .45, .6)
    # 8. el código, sin resultados
    a, nada = t("pero", 2), t("nunca", 2)
    for i in range(int((nada - a) / .067)): suma(efectos, a + i * .067, tono(1200 + 90 * (i % 5), 1200, .03, 4), .1)
    for i, h in enumerate((330, 220)): suma(efectos, nada + i * .16, tono(h, h, .16, 1.5), .28)
    suma(efectos, nada, soplo(.5, 6), .6)
    # 9. las notas, y alguien que se asoma
    susto(t("notas") + .1, .7); golpe(t("notas") + .3, .5)
    suma(efectos, t("lo"), soplo(.35, 8), .5); golpe(t("lo") + .32, .5)
    golpe(t("herobrine", 1), .4); golpe(t("eliminado"), .8); suma(efectos, t("eliminado") + .07, soplo(.6, 6), .7)
    for i in range(6): suma(efectos, t("repitieron") - .13 + i * .167, soplo(.18, 5), .35); golpe(t("repitieron") + .06 + i * .167, .4)
    # 10. el cuadro en silencio
    suma(efectos, t("cuadro", 1) + .1, tono(500, 60, .4, 2, .3), .45)              # se va del cuadro
    # 11. like y suscripción
    quieto, x = t("si"), t("cuadro", 1) - .05
    susto(t("quieres"), 1.1); pasos(t("quieres") + .3, t("deja"), .2, .35)
    suma(efectos, 29.55, soplo(.45, 10), .8); suma(efectos, 29.6, tono(60, 240, .4, .5, .3), .4)      # vuelve a los ojos
    pop(t("deja"), .5, 260); pop(t("like"), .5, 420); pop(t("suscríbete") - .4, .5, 300)
    for h in (1318, 1976): suma(efectos, t("suscríbete") + .1, tono(h, h, .4, 5), .1)

    # estática en cada interferencia (mismos tiempos que INTERFERENCIAS en Remotion/index.jsx)
    for s, d in ((t("muerto") + .13, .3), (t("textura") - .07, .27), (t("nunca", 2) - .1, .3), (t("eliminado") - .03, .27), (t("cuadro", 1) + .03, .33), (t("quieres") - .07, .23)):
        m = round(d * R)
        suma(efectos, s, rng.normal(size=m) * np.repeat(rng.random(m // 600 + 1) > .35, 600)[:m] * np.linspace(1, .2, m), .16)

    # cama: pulso grave y notas sueltas en menor; calla en las explosiones y mientras la criatura espera
    hz = lambda m: 440 * 2 ** ((m - 69) / 12)
    callan = [(her - .2, her + .1), (quieto, x)]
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
GRUPOS = [3, 3, 3, 3, 2, 2, 3, 4, 2, 2, 3, 2, 2, 2, 2, 3, 2, 3, 3, 3, 3, 1, 2, 2, 2, 3, 3, 2, 2, 2, 3, 1, 2, 3, 2, 2, 2, 2, 2, 2, 3, 3, 2]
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
                           "Entrega/Herobrine_Short.mp4"], stdin=subprocess.PIPE)
    # fotogramas de Blender -> golpes de zoom e interferencias en Remotion -> brillo y subtítulos aquí
    bt = ["-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", "-color_range", "tv"]
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-framerate", str(FPS), "-i", "Render/f_%04d.png", "-vf", "scale=out_color_matrix=bt709:out_range=tv",
                    "-c:v", "libx264", "-crf", "8", "-preset", "veryfast", "-g", "15", "-pix_fmt", "yuv420p", *bt, "Remotion/public/base.mp4"], check=True)
    subprocess.run("npm run render", shell=True, check=True, cwd="Remotion", stdout=subprocess.DEVNULL)
    lee = subprocess.Popen(["ffmpeg", "-v", "error", "-i", "Remotion/public/efectos.mp4", "-vf", "scale=in_color_matrix=bt709:in_range=tv", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"],
                           stdout=subprocess.PIPE)
    cache = {}
    aviso = Image.new("RGBA", (1080, 60))
    ImageDraw.Draw(aviso).text((540, 30), "Recreación con personaje original", font=ImageFont.truetype("C:/Windows/Fonts/arialbd.ttf", 34),
                               anchor="mm", fill=CREMA, stroke_width=3, stroke_fill=TINTA)
    for f in range(1, FIN + 1):
        im = Image.frombytes("RGB", (1080, 1920), lee.stdout.read(1080 * 1920 * 3))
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
    print("Entrega/Herobrine_Short.mp4")


sonido()
if "sonido" not in sys.argv:
    video()
