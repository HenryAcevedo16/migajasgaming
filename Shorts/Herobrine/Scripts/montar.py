"""Montaje: fotogramas + subtítulos + voz + efectos y ambiente grabados (Biblioteca/Sonidos, CC0) y algunos sintetizados aquí -> Entrega/Herobrine_Short.mp4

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
VOL_EFECTOS = .58                                                                # volumen general de los efectos
SONIDOS = Path("../../Biblioteca/Sonidos").resolve()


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

    cache = {}
    def graba(nombre, s, v=.5, dur=1.0, agudo=1.0):
        """Sonido grabado de Biblioteca/Sonidos (CC0, ver FUENTES.txt): su golpe cae justo en el segundo s."""
        if (nombre, agudo) not in cache:
            q = subprocess.run(["ffmpeg", "-v", "error", "-i", str(SONIDOS / nombre), "-ac", "1", "-ar", str(round(R / agudo)), "-f", "f32le", "-"], capture_output=True, check=True).stdout
            x = np.frombuffer(q, np.float32).astype(float)
            assert len(x) > 400, nombre
            env = np.sqrt(np.convolve(x * x, np.ones(882) / 882, "same"))
            sube = env[1764:] - env[:-1764]                                       # subida más brusca en 40 ms
            cache[nombre, agudo] = x / np.abs(x).max(), int(sube.argmax()) + 882
        x, g = cache[nombre, agudo]
        antes = min(g, round(.12 * R), max(0, round(s * R)))
        x = x[g - antes:g + round(dur * R)].copy()
        x[:antes] *= np.linspace(0, 1, antes) ** 2
        m = min(len(x), round(dur * .5 * R)); x[-m:] *= np.linspace(1, 0, m) ** 1.5
        suma(efectos, s - antes / R, x, v)
    H = "horror-hit-soundpack-1/"
    pop = lambda s, v=.35, h=320: suma(efectos, s, tono(h, h * 2.6, .11, 3), v)
    golpe = lambda s, v=.6, dur=.9: graba(H + "Very Bassy 1.wav", s, v, dur)
    def susto(s, v=.5, n="High 13", dur=1.3):
        graba(H + n + ".wav", s, v, dur); golpe(s, v * .8)
    def piedra(s, v=.4, n=2): graba(f"100-cc0-sfx-2/sfx100v2_stones_0{n}.ogg", s, v, .5, .75)
    def hoja(s, v=.4, n=1): graba(f"10-book-page-flips/book_flip.{n}.ogg", s, v, .5)
    def pasos(a, b, cada, v=.4):                                                  # pisada grabada más un golpe grave; cada vez más fuertes
        for i, s in enumerate(np.arange(a, b, cada)):
            graba(f"50-rpg-sound-effects/footstep0{i % 10}.ogg", s, v * (.9 + .15 * i), .25, .7)
            suma(efectos, s, tono(80, 36, .2, 4, .2), v * (.45 + .1 * i))
    gruñe = lambda s, v, n=4, dur=1.0, agudo=.85: graba(f"80-cc0-creature-sfx/monster_0{n}.ogg", s, v, dur, agudo)
    # 1. ojos encima, viene andando y ataca
    her = t("herobrine")
    susto(0, .8, "Mid 3"); pasos(.3, her - .1, .167, .5); suma(efectos, her - .1, soplo(.3, 10), .4); susto(her, 1.0, "High 2"); gruñe(her + .05, .6, 6)
    # 2. 2011, 1.6.6, el haz que lo borra y su vuelta detrás de la interrogación
    ver, borra, fin_b, que = t("1.6.6"), t("borró"), t("muerto") + .2, t("cómo")
    golpe(t("2011"), .5, .5); pasos(t("en"), ver, .2, .4); golpe(ver, .7)
    suma(efectos, borra, tono(900, 160, fin_b - borra, .6, .35), .22)
    for p, m in ((.19, 1), (.48, 2), (.84, 3)): piedra(borra + p * (fin_b - borra), .45, m)
    piedra(que + .12, .5, 3); gruñe(que + .25, .8, 4, 1.1); golpe(que + .33, .8); piedra(que + .7, .55, 1); golpe(que + .75, .6, .5)
    # 3. aliento en el pasillo y se abren los ojos
    graba("ghost-breath/ghostbreath.flac", t("la", 1) + .35, .4, .9); susto(t("ojos"), .8, "High 12", 1.1); suma(efectos, t("ojos"), soplo(.7, 30), .4)
    # 4. la lápida
    graba("stone-door/stone_door.ogg", t("hermano") - .25, .55, 1.1); golpe(t("nunca", 1), .7); piedra(t("nunca", 1), .4)
    golpe(t("muerto", 2) + .25, .9); piedra(t("muerto", 2) + .25, .6, 3)
    for p in (0, .33, .66): piedra(t("y", 1) + .3 + p, .16, 1)                     # araña la piedra
    # 5 y 6. el cuadro cambia, entra y grita
    golpe(t("2010"), .5, .5); graba("swishes-sound-pack/swish-7.wav", t("textura") - .1, .5, .3, .7); susto(t("textura") + .05, .7, "Mid 15", 1.0)
    graba("50-rpg-sound-effects/creak2.ogg", t("entró") + .1, .5, .7, .85)
    for i in range(5): graba(f"50-rpg-sound-effects/footstep0{i}.ogg", t("entró") + i * .167, .35, .2)
    susto(t("gritó"), .9, "High 2"); graba("horror-scream1/scream_horror1_0.mp3", t("gritó") + .1, .75, 1.0)
    # 7. los testigos y la figura detrás
    golpe(t("juraban") + .45, .8, 1.2); gruñe(t("juraban") + .4, .5, 7)
    # 8. el código, sin resultados
    a, nada = t("pero", 2), t("nunca", 2)
    for i in range(int((nada - a) / .067)): suma(efectos, a + i * .067, tono(1200 + 90 * (i % 5), 1200, .03, 4), .08)
    for i, h in enumerate((330, 220)): suma(efectos, nada + i * .16, tono(h, h, .16, 1.5), .22)
    suma(efectos, nada, soplo(.5, 6), .5); golpe(nada, .5)
    # 9. las notas, y alguien que se asoma
    hoja(t("lo") + .1, .6, 2); golpe(t("lo") + .32, .5, .5)
    susto(t("notas") + .15, .6, "Mid 8", 1.2); gruñe(t("notas") + .4, .5, 6)
    golpe(t("herobrine", 1), .5, .5); golpe(t("eliminado"), .9); piedra(t("eliminado") + .07, .5, 3); suma(efectos, t("eliminado") + .07, soplo(.6, 6), .4)
    for i in range(6): hoja(t("repitieron") - .1 + i * .167, .5, (1, 3, 4, 5, 7, 8)[i]); golpe(t("repitieron") + .06 + i * .167, .3, .3)
    # 10. el cuadro en silencio, solo un aliento
    graba("ghost-breath/ghostbreath.flac", t("si") + .5, .3, 1.1, .85)
    suma(efectos, t("cuadro", 1) + .1, tono(500, 60, .4, 2, .3), .35)              # se va del cuadro
    # 11. like y suscripción
    quieto, x = t("si"), t("cuadro", 1) - .05
    susto(t("quieres"), 1.0, "High 2"); gruñe(t("quieres") + .1, .6, 7); pasos(t("quieres") + .3, t("deja"), .2, .45)
    suma(efectos, 29.55, soplo(.45, 10), .6); suma(efectos, 29.6, tono(60, 240, .4, .5, .3), .3)      # vuelve a los ojos
    golpe(t("deja"), .4, .4); pop(t("like"), .35, 420); pop(t("suscríbete") - .4, .35, 300)
    for h in (1318, 1976): suma(efectos, t("suscríbete") + .1, tono(h, h, .4, 5), .1)

    # estática en cada interferencia (mismos tiempos que INTERFERENCIAS en Remotion/index.jsx)
    for s, d in ((t("muerto") + .13, .3), (t("textura") - .07, .27), (t("nunca", 2) - .1, .3), (t("eliminado") - .03, .27), (t("cuadro", 1) + .03, .33), (t("quieres") - .07, .23)):
        m = round(d * R)
        suma(efectos, s, rng.normal(size=m) * np.repeat(rng.random(m // 600 + 1) > .35, 600)[:m] * np.linspace(1, .2, m), .16)

    # cama: mazmorra y latido grabados; calla antes de los sustos
    callan = [(her - .2, her + .1), (quieto, x)]
    def lee(nombre):
        q = subprocess.run(["ffmpeg", "-v", "error", "-i", str(SONIDOS / nombre), "-ac", "1", "-ar", str(R), "-f", "f32le", "-"], capture_output=True, check=True).stdout
        z = np.frombuffer(q, np.float32); return z / np.abs(z).max()
    cueva = lee("loopable-dungeon-ambience/dungeon_ambient_1_0.ogg")[10 * R:10 * R + n].copy()
    for a, b in callan: cueva *= 1 - .8 * np.interp(np.arange(n) / R, [a - .05, a + .05, b, b + .3], [0, 1, 1, 0])
    suma(musica, 0, cueva / np.sqrt((cueva ** 2).mean()) * .3, 1)
    latido = lee("heartbeat-sounds/heartbeat_slow_reverb.wav")
    for s in np.arange(1.9, 28, 1.8):
        if not any(a - .3 < s < b for a, b in callan): suma(musica, s, latido, .9)
    with wave.open("Audio/voz.wav") as w:
        assert w.getframerate() == R and w.getnchannels() == 1
        voz = np.frombuffer(w.readframes(w.getnframes()), "<i2") / 32768
    v = np.zeros(n); v[:min(n, len(voz))] = voz[:n]
    v /= np.abs(v).max()
    nivel = np.convolve(np.abs(v), np.ones(4410) / 4410, "same")
    baja = 1 - .45 * np.clip(nivel / .08, 0, 1)                                   # música y efectos ceden ante la voz
    fuerza = np.sqrt(np.convolve(efectos ** 2, np.ones(2205) / 2205, "same"))
    tope = .16
    antes = fuerza.max()
    efectos *= np.minimum(1, (tope / np.maximum(fuerza, 1e-6)) ** .6)             # recorta sobre todo los efectos más altos
    print("efecto más fuerte: %.1f dB" % (20 * np.log10(VOL_EFECTOS / .75 * np.sqrt(np.convolve(efectos ** 2, np.ones(2205) / 2205, "same")).max() / antes)))
    mezcla = .8 * v + efectos * (.35 + .65 * baja) * VOL_EFECTOS + musica * baja * .26
    mezcla[-2205:] *= np.linspace(1, 0, 2205)
    mezcla = np.tanh(mezcla * .95)
    with wave.open("Audio/mezcla.wav", "wb") as w:
        w.setparams((1, 2, R, 0, "NONE", ""))
        w.writeframes((mezcla * 32000).astype("<i2").tobytes())
    dice = nivel > .05
    rms = lambda z: 20 * np.log10(np.sqrt((z[dice] ** 2).mean()))
    print("voz sobre el resto mientras habla: %.1f dB" % (rms(.8 * v) - rms(efectos * (.35 + .65 * baja) * VOL_EFECTOS + musica * baja * .26)))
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
