"""Nota de ganchos en español: hookscore.py (skill yt-script) sin tocar, con sus listas de palabras traducidas una a una.

    python Scripts/nota.py "gancho" ["otro gancho"...]      en español
    python Scripts/nota.py --ingles "hook" ...              la herramienta original
"""
import re, sys
from pathlib import Path

sys.path.insert(0, str(Path.home() / ".claude/skills/yt-script"))
import hookscore as h

sys.stdout.reconfigure(encoding="utf-8")
ganchos = [a for a in sys.argv[1:] if not a.startswith("--")]
if "--ingles" not in sys.argv:
    h.words = lambda t: re.findall(r"[\w'%$.]+", re.sub(r"\.(\s|$)", r"\1", t.lower()))
    h.FILLER = {"básicamente", "realmente", "literalmente", "solo", "muy", "tan", "tipo", "como", "chicos", "hola", "bienvenidos", "hoy", "video",
                "suscríbete", "canal"}
    h.VAGUE = {"increíble", "asombroso", "loco", "locura", "enorme", "masivo", "secreto", "poderoso", "definitivo", "mejor", "revolucionario", "alucinante"}
    h.CONCRETE = re.compile(r"\b(\d[\d,.]*\s?(%|k|m|x|s|h)?|\$\d|\d+\s?(segundo|minuto|hora|día|semana|mes|año)(e?s)?)\b", re.I)
    h.YOU = re.compile(r"\b(tú|tu|tus|te|ti|contigo|tuy[oa]s?)\b", re.I)
    h.STAKE = re.compile(r"\b(pierdes?|perder|perdiste|perdido|desperdici\w+|abandon\w+|fall[aóo]\w*|fracas\w+|romp\w+|roto|cuesta|costó|costado|riesgo|antes|deja de|"
                         r"nunca|morir|mueres?|murió|muerto)\b", re.I)
    h.CURIOSITY = re.compile(r"\b(por qué|cómo|qué|cuál|hasta|antes|pero|nadie|casi|excepto|salvo|razón|motivo|en realidad)\b", re.I)

for nota, g, p in sorted(((h.score(g)[1], g, h.score(g)[0]) for g in ganchos), reverse=True):
    print(f"{nota:3d}  {g}\n     " + "  ".join(f"{a} {b}" for a, b in zip(("especificidad", "espectador", "apuesta", "curiosidad", "brevedad"), p.values())))

if "--guion" in sys.argv:                # cada tramo como si fuera la primera frase, y el conjunto con la duración en vez de la brevedad
    tramos = [l.strip() for l in (Path(__file__).resolve().parents[1] / "guion.txt").read_text(encoding="utf-8").splitlines() if l.strip()]
    todo = " ".join(tramos)
    for x in tramos:
        p, n, *_ = h.score(x)
        print(f"{n:3d}  ({len(h.words(x))} palabras, floja: {min(p, key=p.get)} {min(p.values())})  {x}")
    p = h.score(todo)[0]
    s = len(h.words(todo)) / 3.9         # ritmo medido en la toma anterior
    p["BREVITY"] = max(0, round(100 - 12 * max(0, abs(s + .75 - 30) - 1)))
    print(f"GUION {round(.6 * sum(p.values()) / 5 + .4 * min(p.values()))}  {p}  ~{s + .75:.1f} s, {len(h.words(todo))} palabras")
