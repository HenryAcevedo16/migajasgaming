"""Locución del Short: guion.txt -> Audio/voz.wav + palabras.json. La toma cruda se guarda: repetir no vuelve a llamar a Fish."""
import os, sys, types, json
from pathlib import Path
os.chdir(Path(__file__).resolve().parents[1])
sys.path.insert(0, str(Path("../../Fabrica").resolve()))
sys.modules["claves"] = types.SimpleNamespace(clave=lambda k, **kw: os.environ[k])
sys.modules["idiomas"] = types.SimpleNamespace(IDIOMAS={"es-MX": {"pps": 3.7}})
import voz as v
v.FISH_MODELO = "s2.1-pro-free"
p = Path("Audio"); raw = p / "toma.wav"; mar = p / "marcas.json"
texto = " ".join(Path("guion.txt").read_text(encoding="utf-8").split())
# Fish leía «2011» como «dos mil once mil»: los números se le mandan con letras; subtítulos y marcas usan guion.txt
hablado = texto
for x, y in (("14 años", "catorce años"), ("12 millones", "doce millones"), ("2025", "dos mil veinticinco"), ("2011", "dos mil once"), ("500.000", "quinientos mil")):
    assert x in hablado, x
    hablado = hablado.replace(x, y)
guardar = lambda f, d: f.write_text(json.dumps(d, ensure_ascii=False, indent=1), encoding="utf-8")
if not raw.exists():  # solo TTS (modelo gratuito); la transcripción de Fish es de pago
    import urllib.request
    r = urllib.request.Request(v.FISH_API + "/tts", data=json.dumps({"text": hablado, "format": "wav", "sample_rate": 44100,
        "language": "es-MX", "reference_id": v.FISH_RICO_ID}).encode(), headers={"Authorization": "Bearer " + os.environ["FISH_API_KEY"],
        "Content-Type": "application/json", "model": v.FISH_MODELO, "User-Agent": "fabrica-shorts/0.1"})
    v._wav(raw, v._pcm(urllib.request.urlopen(r, timeout=300).read()))
if not mar.exists():
    try:
        from faster_whisper import WhisperModel
    except ImportError:
        sys.exit("toma.wav lista; falta alinear (sin faster_whisper)")
    import subprocess, numpy as np
    pcm16 = subprocess.run(["ffmpeg", "-v", "error", "-i", str(raw), "-ar", "16000", "-ac", "1", "-f", "f32le", "-"], capture_output=True, check=True).stdout
    seg, _ = WhisperModel("small", compute_type="int8").transcribe(np.frombuffer(pcm16, np.float32), language="es", word_timestamps=True, initial_prompt=texto)
    guardar(mar, v._a_palabras(texto.split(), [{"start": x.start, "end": x.end, "text": x.word} for s in seg for x in s.words]))
w = json.loads(mar.read_text(encoding="utf-8"))
a = v.aprieta(raw, w, p / "voz.wav", 1, .21)
f = min(1.3, max(.975, 3.6 / v._pps(a)))
a = v.aprieta(raw, w, p / "voz.wav", f, .21)
guardar(p / "palabras.json", a)
print("factor", round(f, 3), "pps", round(v._pps(a), 2))
print(" ".join(f"{x['texto']}@{x['ini']:.2f}" for x in a), "| fin", round(a[-1]["fin"], 2))
