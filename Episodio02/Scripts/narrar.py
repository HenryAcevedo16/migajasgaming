"""Voz del episodio 2, por capítulos.

    python Scripts/narrar.py                 enseña el texto y el coste; no gasta nada
    python Scripts/narrar.py 1 --generar     crea la voz del capítulo 1 (DE PAGO: pide permiso antes)
    python Scripts/narrar.py 1 --prueba      lo mismo con el modelo gratuito, en Audio/Pruebas (NO publicar: uso no comercial)

Cada capítulo deja Audio/CC/toma.wav (original), marcas.json, voz.wav y palabras.json. Si toma.wav existe, no se vuelve a pagar.
"""
import json, os, re, subprocess, sys, types, urllib.error, urllib.request
from pathlib import Path
os.chdir(Path(__file__).resolve().parents[1])
sys.path.insert(0, str(Path("../Fabrica").resolve()))
sys.modules["claves"] = types.SimpleNamespace(clave=lambda k, **kw: os.environ[k])
sys.modules["idiomas"] = types.SimpleNamespace(IDIOMAS={"es-MX": {"pps": 3.7}})
import voz as v

MODELO, PRECIO = "s2.1-pro", 15 / 1e6          # dólares por byte; el modelo gratuito no cubre el uso comercial
PRUEBA = "--prueba" in sys.argv
if PRUEBA:
    MODELO = "s2.1-pro-free"
VELOCIDAD, PAUSA = 1.0, .5                     # más calmado que un Short; se afina al escuchar el primer capítulo
# Fish lee mal los números en cifras: se le mandan con letras. Los subtítulos y las marcas usan el guion.
LETRAS = {"256 formas": "doscientas cincuenta y seis formas", "281": "doscientos ochenta y un", "100.000": "cien mil", "40.000": "cuarenta mil",
          "2010": "dos mil diez", "2020": "dos mil veinte", "2021": "dos mil veintiuno", "2024": "dos mil veinticuatro",
          "300": "trescientos", "256": "doscientos cincuenta y seis", "20": "veinte", "16": "dieciséis", "14": "catorce", "12": "doce",
          "11": "once", "10": "diez", "9": "nueve", "8": "ocho", "5": "cinco", "4": "cuatro", "3": "tres"}


def capitulos():
    """{número: texto} desde Guion_y_escenas.md, que debe decir lo mismo que guion.txt."""
    md = Path("Guion/Guion_y_escenas.md").read_text(encoding="utf-8").split("\n---")[0]
    caps = {}
    for trozo in re.split(r"^## ", md, flags=re.M)[1:]:
        titulo, *lineas = trozo.splitlines()
        caps[int(titulo.split(".")[0])] = [x.strip() for x in lineas if x.strip() and not x.startswith((">", "#"))]
    guion = [x.strip() for x in Path("Guion/guion.txt").read_text(encoding="utf-8").splitlines() if x.strip()]
    assert sum(caps.values(), []) == guion, "Guion_y_escenas.md y guion.txt no dicen lo mismo"
    return {n: "\n".join(x) for n, x in caps.items()}


def hablado(texto):
    dicho = re.sub("|".join(rf"(?<![\d.]){re.escape(x)}(?!\d|\.\d)" for x in LETRAS), lambda m: LETRAS[m[0]], texto)
    assert not re.search(r"\d", dicho), "Falta un número en LETRAS: " + str(re.findall(r"\S*\d\S*", dicho))
    return dicho


def narra(n, texto):
    p = Path("Audio/Pruebas" if PRUEBA else "Audio") / f"{n:02d}"; p.mkdir(parents=True, exist_ok=True)
    raw, mar = p / "toma.wav", p / "marcas.json"
    guardar = lambda f, d: f.write_text(json.dumps(d, ensure_ascii=False, indent=1), encoding="utf-8")
    if not raw.exists():
        r = urllib.request.Request(v.FISH_API + "/tts", data=json.dumps({"text": hablado(texto), "format": "wav", "sample_rate": 44100,
            "language": "es-MX", "reference_id": v.FISH_RICO_ID}).encode(), headers={"Authorization": "Bearer " + os.environ["FISH_API_KEY"],
            "Content-Type": "application/json", "model": MODELO, "User-Agent": "fabrica-shorts/0.1"})
        try:
            audio = urllib.request.urlopen(r, timeout=600).read()
        except urllib.error.HTTPError as e:
            sys.exit(f"Fish Audio: error {e.code}. " + ("No hay saldo en la API: hay que recargar. No se ha cobrado nada." if e.code == 402 else e.read()[:300].decode("utf-8", "replace")))
        v._wav(raw, v._pcm(audio))
    if not mar.exists():
        import numpy as np
        from faster_whisper import WhisperModel
        pcm = subprocess.run(["ffmpeg", "-v", "error", "-i", str(raw), "-ar", "16000", "-ac", "1", "-f", "f32le", "-"], capture_output=True, check=True).stdout
        seg, _ = WhisperModel("small", compute_type="int8").transcribe(np.frombuffer(pcm, np.float32), language="es", word_timestamps=True)
        oido = [{"start": x.start, "end": x.end, "text": x.word} for s in seg for x in s.words]
        guardar(mar, v._a_palabras(texto.split(), oido))
        print("se oye:", "".join(x["text"] for x in oido))
    a = v.aprieta(raw, json.loads(mar.read_text(encoding="utf-8")), p / "voz.wav", VELOCIDAD, PAUSA)
    guardar(p / "palabras.json", a)
    print(f"capítulo {n}: {a[-1]['fin']:.1f} s, {v._pps(a) * 60:.0f} palabras por minuto")


caps = capitulos()
elegidos = [int(x) for x in sys.argv[1:] if x.isdigit()]
if PRUEBA or "--generar" in sys.argv:
    assert elegidos, "Di qué capítulos: por ejemplo, 1 --generar"
    for n in elegidos:
        narra(n, caps[n])
else:
    total = 0
    for n in elegidos or caps:
        b = len(hablado(caps[n]).encode()); total += b
        print(f"{n:2d}  {len(caps[n].split()):4d} palabras  {b:5d} bytes  {b * PRECIO:.3f} $")
        if elegidos: print(hablado(caps[n]))
    print(f"total: {total} bytes, {total * PRECIO:.2f} $ (no se ha gastado nada)")
