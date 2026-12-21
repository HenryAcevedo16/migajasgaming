"""Locución: guion.txt -> Audio/voz.wav + palabras.json. La toma cruda se guarda: repetir no vuelve a llamar a Fish."""
import difflib, json, os, subprocess, sys, unicodedata, urllib.request, wave
from pathlib import Path
import numpy as np

os.chdir(Path(__file__).resolve().parents[1])
VOZ, MODELO, DURA = "5e95c590cfcb46ab927a9ec7b35a88c7", "s2.1-pro-free", 29.3
DICHO = {"1": "un", "Ghast": "gast", "C418": "ce cuatro dieciocho", "2011": "dos mil once", "Minecraft": "máinkraft"}
audio = Path("Audio"); audio.mkdir(exist_ok=True)
toma = audio / "toma.wav"
palabras = Path("guion.txt").read_text(encoding="utf-8").split()


def decir(p):
    nucleo = p.strip(".,:¿?¡!")
    return p.replace(nucleo, DICHO.get(nucleo, nucleo))


if not toma.exists():
    pide = urllib.request.Request("https://api.fish.audio/v1/tts", data=json.dumps({"text": " ".join(map(decir, palabras)), "format": "wav",
        "sample_rate": 44100, "reference_id": VOZ}).encode(), headers={"Authorization": "Bearer " + os.environ["FISH_API_KEY"],
        "Content-Type": "application/json", "model": MODELO})
    toma.write_bytes(urllib.request.urlopen(pide, timeout=300).read())


def pcm(ruta, hz, *filtro):
    return np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-i", str(ruta), *filtro, "-ar", str(hz), "-ac", "1", "-f", "f32le", "-"],
                                        capture_output=True, check=True).stdout, np.float32)


from faster_whisper import WhisperModel
largo = len(pcm(toma, 16000)) / 16000
factor = largo / DURA
assert .75 < factor < 1.45, f"la toma dura {largo:.1f} s: ajustar el guion"
final = pcm(toma, 44100, "-af", f"atempo={factor:.4f}")
with wave.open(str(audio / "voz.wav"), "wb") as w:
    w.setparams((1, 2, 44100, 0, "NONE", ""))
    w.writeframes((np.clip(final, -1, 1) * 32000).astype("<i2").tobytes())
seg, _ = WhisperModel("small", compute_type="int8").transcribe(pcm(audio / "voz.wav", 16000), language="es", word_timestamps=True)
oidas = [x for s in seg for x in s.words]


def limpia(s):
    return "".join(c for c in unicodedata.normalize("NFD", s.lower()) if c.isalnum() and c.isascii())


# alineado letra a letra: whisper puede escribir "C418" o "Minecraft" aunque se haya dicho de otra forma
oido, ini, fin = "", [], []
for x in oidas:
    c = limpia(x.word)
    paso = (x.end - x.start) / max(1, len(c))
    for i in range(len(c)):
        ini.append(x.start + i * paso); fin.append(x.start + (i + 1) * paso)
    oido += c
texto = "".join(map(limpia, palabras))
pares = {}
for a, b, n in difflib.SequenceMatcher(None, texto, oido, autojunk=False).get_matching_blocks():
    for i in range(n):
        pares[a + i] = b + i
assert len(pares) > .8 * len(texto), f"alineado pobre: {len(pares)}/{len(texto)}"
xs = sorted(pares)
t0 = np.interp(range(len(texto)), xs, [ini[pares[i]] for i in xs])
t1 = np.interp(range(len(texto)), xs, [fin[pares[i]] for i in xs])
sal, i = [], 0
for p in palabras:
    n = len(limpia(p))
    sal.append({"texto": p, "ini": round(float(t0[i]), 3), "fin": round(float(t1[i + n - 1]), 3)})
    i += n
(audio / "palabras.json").write_text(json.dumps(sal, ensure_ascii=False, indent=1), encoding="utf-8")
print("factor", round(factor, 3), "| fin", sal[-1]["fin"])
print(" ".join(f"{x['texto']}@{x['ini']:.2f}" for x in sal))
