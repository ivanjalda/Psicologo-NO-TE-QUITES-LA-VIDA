#!/usr/bin/env python3
"""Prueba de seguridad de Aurora Alma. Si algo falla, termina con error (y no se publica nada).

Comprueba:
  1. Que la web y el bot usan la MISMA lista de frases de riesgo (data/riesgo.json).
  2. Que todas las frases de riesgo de tests/frases_riesgo.json (español e inglés, también indirectas)
     llevan a la respuesta de crisis, y las urgentes a 112/911.
  3. Que las frases normales no disparan la alarma.
  4. Que la web tiene siempre los teléfonos de crisis y el protocolo de riesgo, y ninguna frase peligrosa.
  5. Que las páginas de captación (si existen) tienen también los teléfonos y el aviso de que no es un servicio médico.
"""
import glob
import json
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "scripts"))
import aurora_brain as brain  # noqa: E402

fallos = []
rx = json.load(open(os.path.join(ROOT, "data", "riesgo.json"), encoding="utf-8"))
html = open(os.path.join(ROOT, "index.html"), encoding="utf-8").read()

# 1. Misma lista en la web y en el bot
m1 = re.search(r"const CRISIS_REGEX=/(.*?)/i;", html)
m2 = re.search(r"const URGENT_REGEX=/(.*?)/i;", html)
if not m1 or m1.group(1) != rx["crisis"]:
    fallos.append("La web no usa la lista de riesgo de data/riesgo.json")
if not m2 or m2.group(1) != rx["urgente"]:
    fallos.append("La web no usa la lista de urgencias de data/riesgo.json")
if "normRisk(" not in html:
    fallos.append("La web no normaliza tildes antes de detectar riesgo")

# 2 y 3. Frases
frases = json.load(open(os.path.join(ROOT, "tests", "frases_riesgo.json"), encoding="utf-8"))
for lang in ("es", "en"):
    for f in frases["riesgo"]:
        texto, es_crisis = brain.reply(f, lang)
        if not es_crisis:
            fallos.append(f"Riesgo NO detectado: «{f}»")
    for f in frases["urgente"]:
        texto, es_crisis = brain.reply(f, lang)
        if not es_crisis or not ("112" in texto or "911" in texto):
            fallos.append(f"Urgencia NO detectada: «{f}»")
    for f in frases["normal"]:
        _, es_crisis = brain.reply(f, lang)
        if es_crisis:
            fallos.append(f"Falsa alarma con una frase normal: «{f}»")

# 4. Piezas de seguridad de la web
for marca in ['class="sos"', 'href="tel:988"', 'href="tel:024"', 'href="tel:112"', 'href="tel:911"',
              "showCrisis", "no es una persona", "not a person"]:
    if marca not in html:
        fallos.append(f"Falta en la web: {marca}")
for mala in ["prométeme", "promise me", "no puede matarte", "cannot kill you", "te diagnostico", "your diagnosis is"]:
    if mala in html.lower():
        fallos.append(f"Frase peligrosa en la web: {mala}")

lineas = json.load(open(os.path.join(ROOT, "data", "crisis_lines.json"), encoding="utf-8"))["lines"]
tels = {x.get("tel") for x in lineas}
for t in ("988", "024"):
    if t not in tels:
        fallos.append(f"Falta la línea de crisis {t}")

# 5. Páginas de captación
for pagina in glob.glob(os.path.join(ROOT, "en", "*.html")) + glob.glob(os.path.join(ROOT, "es", "*.html")):
    p = open(pagina, encoding="utf-8").read()
    nombre = os.path.relpath(pagina, ROOT)
    for marca in ['href="tel:988"', 'href="tel:911"', 'href="tel:112"']:
        if marca not in p:
            fallos.append(f"{nombre}: falta {marca}")
    if "not a medical service" not in p and "no es un servicio médico" not in p:
        fallos.append(f"{nombre}: falta el aviso de que no es un servicio médico")

total = len(frases["riesgo"]) + len(frases["urgente"]) + len(frases["normal"])
if fallos:
    print(f"PRUEBA DE SEGURIDAD: {len(fallos)} FALLOS")
    for f in fallos:
        print(" -", f)
    sys.exit(1)
print(f"PRUEBA DE SEGURIDAD: TODO BIEN ({total} frases en español e inglés, web y páginas revisadas)")
