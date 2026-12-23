"""Montaje: fotogramas + subtítulos + voz + efectos y ambiente grabados (Biblioteca/Sonidos, CC0) y algunos sintetizados aquí -> Entrega/FinDelMundo_Short.mp4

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
VOL_EFECTOS = .56                                                                # volumen general de los efectos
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
    def trueno(s, v=.8): graba("100-cc0-sfx-2/sfx100v2_thunder_01.ogg", s, v, 1.8, .85); golpe(s, v * .7)
    def lluvia(a, b, v=.05):
        m = round((b - a) * R)
        suma(efectos, a, np.diff(rng.normal(size=m + 1)) * np.minimum(1, np.minimum(np.arange(m), np.arange(m)[::-1]) / 2000), v)
    swish = lambda s, v=.35, n=7: graba(f"swishes-sound-pack/swish-{n}.wav", s, v, .4, .7)
    aliento = lambda s, v=.4, dur=.9: graba("ghost-breath/ghostbreath.flac", s, v, dur, .8)
    # 1. cara a cara con algo detrás, giro de látigo, y el rayo descubre el muro
    golpe(.05, .8, .5); gruñe(.08, .5, 4, .5, .7); suma(efectos, .2, soplo(.42, 9), .5); swish(.38, .4, 5)
    fin, sig = t("final"), t("pero"); lluvia(0, sig); graba("100-cc0-sfx-2/sfx100v2_air_01.ogg", .1, .4, .8)
    pasos(.05, fin, .1, .3); trueno(fin, 1.0); suma(efectos, fin - .05, soplo(.5, 14), .5); gruñe(fin + .5, .55, 6)
    # 2 a 5. un corte por año, con el mismo paso
    roto = t("roto"); pasos(sig, roto, .133, .3)
    for i, q in enumerate((0, 17, 33, 49)): swish(sig + q / 30, .4, 7 - i); golpe(sig + q / 30, .3 + .12 * i, .35)
    aliento(sig + 1.75, .35, .4)
    # 6. el suelo revienta en 2025
    for i in range(7): piedra(roto + i * .1, .6 - .04 * i, 1 + i % 3)
    golpe(roto + .05, 1.0, 1.2); golpe(t("2025"), .6, .5); gruñe(roto + .5, .5, 7, .9, .75)
    # 7. algo sale del túnel hacia la cámara
    a = t("qué"); aliento(a + .1, .5, .7); pasos(a + .43, t("a"), .08, .4); susto(a + .62, .85, "High 13", .6); gruñe(a + .55, .7, 4, .7, .75)
    # 8. contador de bloques y la grieta
    swish(t("a"), .35)
    for i in range(14): suma(efectos, t("a") + i * (t("bloques") + .2 - t("a")) / 14, tono(700 + 40 * i, 700, .04, 4), .12)
    golpe(t("bloques") + .2, .5, .5); rompe = t("rompía"); golpe(rompe - .1, 1.0, 1.2); gruñe(rompe + .22, .6, 6, .5, .7)
    for i in range(5): piedra(rompe - .1 + i * .1, .55, 1 + i % 3)
    # 9. subida pegada al muro, zambullida en un túnel y ojos
    un, tun, luz = t("un", 1), t("túneles"), t("luz"); lluvia(un, tun); trueno(un + .07, .9); suma(efectos, un + .3, soplo(1.2, 30), .55)
    suma(efectos, tun - .15, soplo(.5, 12), .6); golpe(tun + .1, .5); aliento(t("sin") - .1, .4, .6)
    for i, q in enumerate((3, 6, 7, 9, 10)): pop(luz + (q - 7) / 30, .16, 150 - 12 * i)
    susto(luz - .1, .6, "Mid 8", .6)
    # 10. «IMPO» «SIBLE» se estrellan
    imp = t("imposible"); pasos(t("notch"), imp - .1, .167, .35); suma(efectos, imp - .22, soplo(.25, 10), .45)
    for q in (0, .1): golpe(imp + q, 1.0); graba("100-cc0-sfx/slam_03.ogg", imp + q, .6, .7, .8)
    for i in range(5): piedra(imp + .12 + i * .13, .5 - .07 * i, 1 + i % 3)
    # 11. sus botas llegan hasta la cámara
    a, el = t("en", 1), t("el", 2); pop(t("2011"), .3, 240)
    for i, s in enumerate(np.arange(a + .17, el - .1, .333)):
        graba(f"50-rpg-sound-effects/footstep0{i % 10}.ogg", s, .35 + .1 * i, .3, .6); golpe(s, .12 + .13 * i, .3)
    aliento(t("empezó"), .3, .7)
    # 12. el muro se borra a mordiscos
    borra, pero = t("borró"), t("pero", 1)
    suma(efectos, borra - .1, tono(900, 90, pero - borra + .1, .6, .35), .28)
    for i in range(9): suma(efectos, borra + i * .085, tono(1500 - 130 * i, 500 - 40 * i, .06, 3, .5), .16); piedra(borra + i * .1, .3, 1 + i % 3)
    # 13. el suelo se hunde detrás
    a, sig = pero, t("cuanto"); pasos(a, sig, .1, .28); gruñe(a + .3, .55, 7, .8, .7)
    for i in range(9): piedra(a + .1 + i * .2, .42, 1 + i % 3); golpe(a + .14 + i * .2, .24, .3)
    pop(t("versión"), .3, 300)
    # 14. la cara: silencio, aliento y algo detrás
    a, mas = sig, t("más", 1); aliento(a + .35, .5, .7); susto(a + .55, .4, "Mid 8", .5)
    # 15. el mundo se tuerce
    sig = t("14", 1); m = round((sig - a) * R)
    tiembla = np.convolve(rng.normal(size=m), np.ones(260) / 260, "same") * 16 ** .5 * np.linspace(.05, 1, m) ** 2 * (.7 + .3 * np.sin(np.arange(m) / R * 2 * np.pi * 9))
    suma(efectos, a, tiembla, 1.6)
    for i in range(8): piedra(mas + i * .12, .35 + .04 * i, 1 + i % 3)
    golpe(mas, .7); golpe(t("temblaba") + .4, .7)
    # 16 y 17. con sus ojos; llega, y no llega solo
    lle = t("llegó"); lluvia(sig, t("y", 1)); pasos(sig, lle - .15, .25, .4); aliento(sig + .2, .3, .8); trueno(lle, 1.0)
    graba("100-cc0-sfx-2/sfx100v2_wood_hit_01.ogg", lle + .1, .7, .5, .8); gruñe(lle + .12, .6, 4, .45, .7)
    # 18 y 19. el oro lo levanta; una antorcha tras otra
    a, para, sig = t("y", 1), t("para"), t("y", 2)
    for i in range(8): graba(f"50-rpg-sound-effects/handleCoins{'2' if i % 2 else ''}.ogg", a + .08 + i * .23, .32, .35)
    for i in range(6): piedra(a + .1 + i * .28, .2, 1 + i % 3)
    golpe(t("500.000"), .6, .5)
    for i in range(10): suma(efectos, para + .1 + i * .075, soplo(.16, 5), .16)
    for i, h in enumerate((392, 523, 659)): suma(efectos, t("ayudar") + i * .1, tono(h, h, .5, 4), .09)
    # 20. algo se asoma por encima
    seg, tu, asoma = t("seguir"), t("tú", 1), t("final", 1); lluvia(sig, seg); aliento(sig + .3, .5, .6); susto(asoma - .1, .75, "High 13", .6); gruñe(asoma, .6, 4, .5, .7)
    # 21. el túnel: pasos, la antorcha se apaga, y la mirada
    for i, s in enumerate(np.arange(seg, seg + .75, .167)): graba(f"100-cc0-sfx-2/sfx100v2_footstep_0{1 + i % 2}.ogg", s, .5, .3, .8)
    suma(efectos, seg + .6, soplo(.22, 5), .5); golpe(seg + .87, .9, .5); gruñe(seg + .9, .7, 6, .35, .65)
    # 22. se da la vuelta; like, suscripción y sus ojos
    susto(tu + .1, .8, "High 2"); trueno(tu + .17, .5)
    pop(t("deja"), .35, 260); pop(t("like") + .42, .3, 420); pop(t("suscríbete") - .33, .35, 300)
    for h in (1318, 1976): suma(efectos, t("suscríbete") + .1, tono(h, h, .4, 5), .1)
    golpe(t("suscríbete") + .25, .6, .5); aliento(t("suscríbete") + .25, .4, .45)

    # estática en cada interferencia (mismos tiempos que INTERFERENCIAS en Remotion/index.jsx)
    for s, d in ((t("roto") - .07, .27), (t("rompía") - .1, .3), (t("borró") - .03, .3), (t("temblaba") - .07, .3), (tu - .07, .23)):
        m = round(d * R)
        suma(efectos, s, rng.normal(size=m) * np.repeat(rng.random(m // 600 + 1) > .35, 600)[:m] * np.linspace(1, .2, m), .16)

    # cama: mazmorra y latido grabados; calla antes de los sustos
    callan = [(t("final") - .25, t("final")), (t("cuanto") - .05, t("cuanto") + .5), (seg + .6, seg + .85)]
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
GRUPOS = [3, 2, 3, 3, 3, 3, 2, 2, 3, 3, 2, 2, 2, 2, 3, 3, 2, 2, 3, 1, 2, 2, 2, 2, 3, 3, 1, 3, 3, 1, 2, 2, 3, 1, 3, 3, 1, 2, 2, 3, 2, 2, 2, 3, 3, 2]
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
    x, d = 540 - total / 2, ImageDraw.Draw(im)
    for p, an in zip(palabras, anchos):  # mancha oscura y difusa detrás: se lee sobre cualquier fondo
        d.text((x, 134), p, font=fu, anchor="lm", fill=(0, 0, 0, 255), stroke_width=30, stroke_fill=(0, 0, 0, 255))
        x += an + hueco
    im = im.filter(ImageFilter.GaussianBlur(16))
    im.putalpha(im.getchannel("A").point(lambda v: round(v * .72)))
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
                           "Entrega/FinDelMundo_Short.mp4"], stdin=subprocess.PIPE)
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
    print("Entrega/FinDelMundo_Short.mp4")


sonido()
if "sonido" not in sys.argv:
    video()
