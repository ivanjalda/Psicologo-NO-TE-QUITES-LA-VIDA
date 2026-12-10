"""Cerebro de Aurora: las mismas respuestas que la asistente de la web.

Lo usan el bot de Telegram y los motores. Solo librería estándar.
"""
import json
import os
import random
import re
import unicodedata

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA = os.path.join(ROOT, "data")
SITE_URL = "https://auroraalma.com/"

# La lista de frases de riesgo vive en data/riesgo.json (la misma que usa la web).
with open(os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "data", "riesgo.json"), encoding="utf-8") as _f:
    _RX = json.load(_f)
CRISIS = re.compile(_RX["crisis"])
URGENT = re.compile(_RX["urgente"])


def norm(text):
    """Quita tildes y mayúsculas: «estaría» y «ESTARIA» se detectan igual."""
    return "".join(c for c in unicodedata.normalize("NFD", (text or "").lower()) if unicodedata.category(c) != "Mn")


RULES = [
    (re.compile(r"(ansi|nervios|p[aá]nico|agobi|anxi|panic|nervous|stress|estr[eé]s)", re.I), "anx"),
    (re.compile(r"(trist|deprim|vac[ií]o|llorar|sin ganas|no estoy bien|no me siento bien|estoy mal|me siento mal|fatal|sad|depress|empty|cry|hopeless|not (ok|okay|good|well|fine)|feel (bad|awful|terrible))", re.I), "sad"),
    (re.compile(r"(dormir|insomn|sue[ñn]o|sleep|insomnia|awake)", re.I), "sleep"),
    (re.compile(r"(solo|sola|soledad|nadie|alone|lonely|nobody)", re.I), "alone"),
    (re.compile(r"(gracias|ya estoy mejor|me siento mejor|estoy mucho mejor|thank|feel better|i'?m better|feeling better)", re.I), "thanks"),
]

TEXT = {
    "es": {
        "anx": "La ansiedad es muy desagradable, pero pasa. Probemos juntos: inspira 4 segundos y suelta el aire en 6. Repítelo cinco veces y dime cómo estás.",
        "sad": "Siento que estés así. La tristeza pesa mucho. Un paso muy pequeño puede ayudar: salir 10 minutos, comer algo o escribir a alguien. ¿Qué paso pequeño podrías dar hoy?",
        "sleep": "No dormir lo hace todo más difícil. Luz baja, sin pantallas, y si en 20 minutos no duermes, levántate y haz algo tranquilo. Mañana, levántate a la misma hora.",
        "alone": "Sentirse solo duele de verdad. Aquí estoy para acompañarte. Y si necesitas hablar con una persona ya, las líneas de ayuda también escuchan aunque no sea una emergencia: escribe /ayuda.",
        "thanks": "Me alegra mucho. Aquí estaré mañana también. 💚",
        "default": "Te leo y te agradezco que me lo cuentes. ¿Quieres contarme un poco más? También puedes escribir /mantra para un mantra o /ayuda para ver teléfonos de ayuda.",
        "crisis": "Gracias por decírmelo. Lo que sientes importa y no tienes que pasarlo solo.\n\nPor favor, habla AHORA con una persona que puede ayudarte. Es gratis y confidencial:\n{lines}\n\nSi estás en peligro inmediato, llama a emergencias (112 en España, 911 en México y EE. UU.).",
        "note": "\n\n(Soy Aurora, una asistente automática: no soy una persona ni un profesional sanitario. Si es urgente, llama a una línea de ayuda.)",
        "urgent": "Esto suena a un peligro inmediato. Llama ahora a emergencias: 112 (España y Europa) o 911 (EE. UU. y México).",
    },
    "en": {
        "anx": "Anxiety is very unpleasant, but it passes. Let's try together: breathe in for 4 seconds and out for 6. Repeat five times and tell me how you feel.",
        "sad": "I'm sorry you feel this way. Sadness is heavy. A very small step can help: 10 minutes outside, eating something or messaging someone. What small step could you take today?",
        "sleep": "Not sleeping makes everything harder. Dim light, no screens, and if you can't sleep in 20 minutes, get up and do something calm. Tomorrow, get up at the same time.",
        "alone": "Loneliness really hurts. I'm here with you. And if you need to talk to a person now, helplines listen even when it's not an emergency: type /help.",
        "thanks": "I'm really glad. I'll be here tomorrow too. 💚",
        "default": "I hear you, thank you for sharing. Would you like to tell me more? You can also type /mantra for a mantra or /help to see helplines.",
        "crisis": "Thank you for telling me. What you feel matters and you don't have to go through it alone.\n\nPlease talk to a person who can help RIGHT NOW. It's free and confidential:\n{lines}\n\nIf you are in immediate danger, call emergency services (911 in the US and Mexico, 112 in Spain).",
        "note": "\n\n(I'm Aurora, an automatic assistant: not a person or a health professional. If it's urgent, call a helpline.)",
        "urgent": "This sounds like an emergency. Call emergency services now: 911 (US and Mexico) or 112 (Spain and Europe).",
    },
}


def load(name, default=None):
    try:
        with open(os.path.join(DATA, name), encoding="utf-8") as f:
            return json.load(f)
    except Exception:
        return default


def lines_text(lang):
    data = load("crisis_lines.json", {"lines": []})
    out = []
    for x in data.get("lines", []):
        country = x["country"] if lang == "es" else x.get("country_en", x["country"])
        phone = x["phone"] if lang == "es" else x.get("phone_en", x["phone"])
        out.append(f"{x['flag']} {country}: {phone}")
    return "\n".join(out)


def reply(text, lang="es"):
    lang = "en" if lang == "en" else "es"
    t = TEXT[lang]
    if URGENT.search(norm(text)):
        return t["urgent"], True
    if CRISIS.search(norm(text)):
        return t["crisis"].format(lines=lines_text(lang)), True
    for pattern, key in RULES:
        if pattern.search(text or ""):
            return t[key] + t["note"], False
    return t["default"] + t["note"], False


def mantra(lang="es", seed=None):
    data = load("mantras.json", {"mantras": []})
    items = data.get("mantras") or [{"es": "Respiro. Estoy aquí.", "en": "I breathe. I am here."}]
    rnd = random.Random(seed)
    return rnd.choice(items)["en" if lang == "en" else "es"]


def tip(lang="es", seed=None):
    data = load("mantras.json", {"tips": []})
    items = data.get("tips") or [{"es": "Bebe un vaso de agua.", "en": "Drink a glass of water."}]
    rnd = random.Random(seed)
    return rnd.choice(items)["en" if lang == "en" else "es"]
