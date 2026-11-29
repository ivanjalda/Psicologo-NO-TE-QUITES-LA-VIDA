#!/usr/bin/env python3
"""Motor de mejora diaria: hace crecer la web un poco cada día.

Mejoras automáticas cada día:
  1. Nuevos mantras y consejos de vida sana en español e inglés (con Gemini, si hay clave).
     Todo pasa un filtro de seguridad antes de publicarse.
  2. Elige el tema destacado del día para la portada.
  3. Guarda un registro de mejoras en data/improvements.json (se ve en el panel).

Secreto opcional en GitHub: GEMINI_API_KEY (gratis en Google AI Studio).
Opcional: GEMINI_MODEL (por defecto gemini-2.5-flash).
"""
import datetime as dt
import json
import os
import re
import urllib.request

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA = os.path.join(ROOT, "data")
MAX_POOL = 400

# Nada de dosis, fármacos, diagnósticos ni temas de riesgo en el contenido automático.
FORBIDDEN = re.compile(
    r"(mg\b|dosis|dose|medicament|medication|f[aá]rmaco|pastilla|pill|antidepres|suicid|morir|die\b|death|muerte|"
    r"diagn[oó]stic|diagnos|cura\b|cure\b|alcohol|droga|drug|ayuno|fasting|dieta estricta|calor[ií]as|calorie|peso\b|weight)",
    re.I,
)


def load(name, default):
    try:
        with open(os.path.join(DATA, name), encoding="utf-8") as f:
            return json.load(f)
    except Exception:
        return default


def save(name, obj):
    with open(os.path.join(DATA, name), "w", encoding="utf-8") as f:
        json.dump(obj, f, ensure_ascii=False, indent=2)
        f.write("\n")


def safe(item):
    es, en = (item.get("es") or "").strip(), (item.get("en") or "").strip()
    return 8 <= len(es) <= 160 and 8 <= len(en) <= 160 and not FORBIDDEN.search(es + " " + en)


def ask_gemini(existing):
    key = os.environ.get("GEMINI_API_KEY", "").strip()
    if not key:
        return None
    model = os.environ.get("GEMINI_MODEL", "gemini-2.5-flash").strip()
    sample = "; ".join(m["es"] for m in existing[-15:])
    prompt = (
        "Eres redactor de una web de bienestar emocional. Escribe contenido NUEVO, cálido, positivo y breve, "
        "sin consejos médicos, sin dosis, sin medicamentos, sin dietas ni pesos. "
        "Devuelve SOLO JSON con esta forma exacta: "
        '{"mantras":[{"es":"...","en":"..."}],"tips":[{"es":"...","en":"..."}]} '
        "con 3 mantras en primera persona y 3 consejos sencillos de vida sana (sueño, luz del sol, paseo, agua, "
        "conexión con otras personas, orden, naturaleza). Máximo 20 palabras cada uno. "
        f"No repitas estos: {sample}"
    )
    url = f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent?key={key}"
    body = json.dumps({
        "contents": [{"parts": [{"text": prompt}]}],
        "generationConfig": {"temperature": 0.9, "responseMimeType": "application/json"},
    }).encode()
    req = urllib.request.Request(url, data=body, headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=60) as r:
        out = json.load(r)
    text = out["candidates"][0]["content"]["parts"][0]["text"]
    return json.loads(text)


def main():
    today = dt.date.today()
    changes = []

    pool = load("mantras.json", {"mantras": [], "tips": []})
    pool.setdefault("mantras", [])
    pool.setdefault("tips", [])
    try:
        new = ask_gemini(pool["mantras"])
    except Exception as exc:
        new = None
        print("Gemini no respondió hoy:", exc)
    if new:
        for kind in ("mantras", "tips"):
            seen = {x["es"].lower() for x in pool[kind]}
            added = 0
            for item in new.get(kind, [])[:5]:
                if safe(item) and item["es"].lower() not in seen:
                    pool[kind].append({"es": item["es"].strip(), "en": item["en"].strip(), "origin": today.isoformat()})
                    seen.add(item["es"].lower())
                    added += 1
            if added:
                changes.append(f"{added} {'mantras' if kind == 'mantras' else 'consejos'} nuevos")
            pool[kind] = pool[kind][-MAX_POOL:]
        pool["updated"] = today.isoformat()
        save("mantras.json", pool)

    topics = load("learn.json", {"topics": []}).get("topics", [])
    featured = topics[today.toordinal() % len(topics)]["id"] if topics else None
    if featured:
        changes.append(f"tema destacado: {featured}")

    log = load("improvements.json", {"history": []})
    log["updated"] = dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%d %H:%M UTC")
    log["featured"] = featured
    log["ai_active"] = bool(os.environ.get("GEMINI_API_KEY"))
    log["totals"] = {"mantras": len(pool["mantras"]), "tips": len(pool["tips"]), "topics": len(topics)}
    log["history"] = (log.get("history", []) + [{"date": today.isoformat(), "changes": changes}])[-30:]
    save("improvements.json", log)
    print("Mejoras de hoy:", ", ".join(changes) or "ninguna")


if __name__ == "__main__":
    main()
