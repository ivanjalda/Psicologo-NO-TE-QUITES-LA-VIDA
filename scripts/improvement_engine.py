#!/usr/bin/env python3
"""Motor de mejora diaria: hace crecer la web un poco cada día (aparte del de mantenimiento).

Cada día, sin falta:
  1. Elige el tema, el hábito y la reflexión del día y los pone en la portada (data/daily_feature.json).
  2. Mide la calidad de la web (contenido, los dos idiomas completos, Google, peso de la página)
     y anota sugerencias de mejora en el panel.
  3. Guarda la evolución del contenido día a día para ver cómo crece.

Con la clave gratuita de Gemini (secreto GEMINI_API_KEY), además:
  4. Añade cada día mantras, consejos de vida sana, píldoras de ánimo y preguntas de reflexión nuevas,
     en español e inglés, después de pasar un filtro de seguridad.
  5. Traduce solo cualquier texto al que le falte el español o el inglés.
Todo queda registrado en data/improvements.json y se ve en el panel de administración.
"""
import datetime as dt
import json
import os
import re
import urllib.request

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA = os.path.join(ROOT, "data")
MAX_POOL = 500

# Nada de dosis, fármacos, diagnósticos, dietas ni temas de riesgo en lo que se crea solo.
FORBIDDEN = re.compile(
    r"(\bmg\b|dosis|\bdose|medicament|medication|f[aá]rmaco|pastilla|\bpill(s)?\b|antidepres|suicid|morir|\bdie\b|death|muerte|"
    r"diagn[oó]stic|diagnos|\bcura\b|\bcure\b|alcohol|droga|\bdrug|ayuno|fasting|dieta|\bdiet\b|calor[ií]as|calorie|\bpeso\b|weight|"
    r"terapeuta|therapist|psic[oó]log|psycholog|psiquiatr|psychiatr|m[eé]dico|doctor)",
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


def safe(item, max_len=170):
    es, en = (item.get("es") or "").strip(), (item.get("en") or "").strip()
    return 8 <= len(es) <= max_len and 8 <= len(en) <= max_len and not FORBIDDEN.search(es + " " + en)


# Modelos de Gemini en orden (Google retira modelos para cuentas nuevas: 404). GEMINI_MODELS (separados por comas) los cambia.
MODELOS_GEMINI = ["gemini-3.5-flash-lite", "gemini-3.6-flash", "gemini-3.1-flash-lite", "gemini-flash-lite-latest", "gemini-flash-latest"]


def gemini(prompt):
    key = os.environ.get("GEMINI_API_KEY", "").strip()
    if not key:
        return None
    body = json.dumps({
        "contents": [{"parts": [{"text": prompt}]}],
        "generationConfig": {"temperature": 0.9, "responseMimeType": "application/json"},
    }).encode()
    ultimo = None
    for model in list(dict.fromkeys([m.strip() for m in [os.environ.get("GEMINI_MODEL", "")] + os.environ.get("GEMINI_MODELS", "").split(",") if m.strip()]
                         + MODELOS_GEMINI)):
        url = f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent?key={key}"
        req = urllib.request.Request(url, data=body, headers={"Content-Type": "application/json"})
        try:
            with urllib.request.urlopen(req, timeout=90) as r:
                out = json.load(r)
        except urllib.error.HTTPError as ex:
            if ex.code in (400, 403, 404, 429, 500, 503):
                ultimo = ex
                continue  # modelo retirado, sin cuota u ocupado: el siguiente
            raise
        return json.loads(out["candidates"][0]["content"]["parts"][0]["text"])
    raise ultimo or RuntimeError("Gemini sin modelos")


def grow_content(today, changes):
    """Contenido nuevo con Gemini: mantras, consejos, píldoras y reflexiones."""
    mantras = load("mantras.json", {"mantras": [], "tips": []})
    mantras.setdefault("mantras", [])
    mantras.setdefault("tips", [])
    pills = load("daily_pills.json", {"pills": []})
    refl = load("reflections.json", {"reflections": []})
    recent = "; ".join(m["es"] for m in mantras["mantras"][-12:] + pills["pills"][-6:])
    prompt = (
        "Eres redactor de Aurora, una web de bienestar emocional en español e inglés. Escribe contenido NUEVO, "
        "cálido, positivo, breve y útil para cualquier persona. Prohibido: consejos médicos, medicamentos, dosis, "
        "dietas, pesos, diagnósticos, profesiones sanitarias y cualquier mención a morir o hacerse daño. "
        "Devuelve SOLO JSON con esta forma exacta: "
        '{"mantras":[{"es":"","en":""}],"tips":[{"es":"","en":""}],"pills":[{"es":"","en":""}],"reflections":[{"es":"","en":""}]} '
        "con 2 mantras en primera persona, 2 consejos de vida sana (sueño, luz del sol, paseo, agua, naturaleza, "
        "orden, conexión con otras personas), 1 píldora de ánimo o pequeño reto del día y 1 pregunta de reflexión. "
        f"Máximo 22 palabras cada uno. No repitas ni parafrasees estos: {recent}"
    )
    try:
        new = gemini(prompt)
    except Exception as exc:
        print("Gemini no respondió hoy:", exc)
        return False
    if not new:
        return False

    # SEGURIDAD: nada escrito por una IA se publica directamente en una web de prevención del suicidio.
    # Todo va a data/ia_pendiente.json; solo pasa a la web cuando Claude lo revisa
    # (python3 scripts/revisar_ia.py --aprobar <id> …).
    pend = load("ia_pendiente.json", {"items": []})
    pend.setdefault("items", [])
    seen = {x["es"].strip().lower() for x in pend["items"]}
    for pool in (mantras["mantras"], mantras["tips"], pills["pills"], refl["reflections"]):
        seen |= {x["es"].strip().lower() for x in pool}
    destinos = {"mantras": ("mantras.json", "mantras"), "tips": ("mantras.json", "tips"),
                "pills": ("daily_pills.json", "pills"), "reflections": ("reflections.json", "reflections")}
    n = 0
    for clave, (fname, key) in destinos.items():
        for it in (new.get(clave) or [])[:4]:
            if safe(it) and it["es"].strip().lower() not in seen:
                n += 1
                pend["items"].append({"id": f"{today.isoformat()}-{clave}-{n}", "archivo": fname, "lista": key,
                                      "es": it["es"].strip(), "en": it["en"].strip(), "origin": today.isoformat()})
                seen.add(it["es"].strip().lower())
    pend["items"] = pend["items"][-60:]
    save("ia_pendiente.json", pend)
    if n:
        changes.append(f"{n} textos nuevos de IA esperando revisión (no publicados)")
    return True


def fill_translations(changes):
    """Las traducciones automáticas ya no se publican solas: si falta un idioma, se avisa en el panel."""
    return
    targets = [("mantras.json", "mantras"), ("mantras.json", "tips"), ("daily_pills.json", "pills"), ("reflections.json", "reflections")]
    fixed = 0
    for fname, key in targets:
        data = load(fname, {})
        changed = False
        for it in data.get(key, []):
            for src, dst in (("es", "en"), ("en", "es")):
                if it.get(src) and not it.get(dst):
                    try:
                        out = gemini(f'Traduce al {"inglés" if dst == "en" else "español"} de forma natural y cálida. Devuelve solo JSON {{"t":""}}. Texto: {it[src]}')
                        t = (out or {}).get("t", "").strip()
                        if t and not FORBIDDEN.search(t):
                            it[dst] = t
                            changed = True
                            fixed += 1
                    except Exception:
                        pass
        if changed:
            save(fname, data)
    if fixed:
        changes.append(f"{fixed} traducciones completadas")


def quality(changes):
    """Puntuación de calidad de 0 a 100 y sugerencias concretas."""
    score, tips = 0, []
    learn = load("learn.json", {}).get("topics", [])
    prots = load("natural_protocols.json", {}).get("protocols", [])
    books = load("books_library.json", {}).get("books", [])
    mantras = load("mantras.json", {})
    pills = load("daily_pills.json", {}).get("pills", [])
    stories = load("success_stories.json", {}).get("stories", [])

    # Contenido (40 puntos)
    content = len(learn) + len(prots) + len(books) + len(mantras.get("mantras", [])) + len(mantras.get("tips", [])) + len(pills)
    score += min(40, content // 3)
    if len(mantras.get("mantras", [])) < 60:
        tips.append({"es": "Ampliar los mantras hasta 60 (lo hace solo el motor con la clave de Gemini)", "en": "Grow mantras to 60 (done automatically with the Gemini key)"})
    if not stories:
        tips.append({"es": "Publicar las primeras historias reales que lleguen por correo", "en": "Publish the first real stories received by email"})

    # Dos idiomas completos (25 puntos)
    missing = 0
    for x in learn:
        missing += sum(1 for k in ("title_es", "title_en", "summary_es", "summary_en") if not x.get(k))
    for pool in (mantras.get("mantras", []), mantras.get("tips", []), pills):
        missing += sum(1 for it in pool if not it.get("es") or not it.get("en"))
    score += 25 if missing == 0 else max(0, 25 - missing)
    if missing:
        tips.append({"es": f"Hay {missing} textos sin traducir", "en": f"{missing} texts are missing a translation"})

    # Google (20 puntos) y peso de la página (15 puntos)
    try:
        with open(os.path.join(ROOT, "index.html"), encoding="utf-8") as f:
            html = f.read()
        seo = ["<title>", 'name="description"', 'hreflang="en"', 'hreflang="es"', "application/ld+json", 'property="og:image"', "canonical"]
        have = sum(1 for s in seo if s in html)
        score += round(20 * have / len(seo))
        if have < len(seo):
            tips.append({"es": "Completar las etiquetas para Google", "en": "Complete the Google tags"})
        kb = len(html.encode()) / 1024
        score += 15 if kb < 120 else 8 if kb < 250 else 0
        if kb >= 120:
            tips.append({"es": f"La página pesa {kb:.0f} KB: conviene aligerarla", "en": f"The page weighs {kb:.0f} KB: worth slimming down"})
    except Exception:
        pass
    if not os.path.exists(os.path.join(ROOT, "CNAME")):
        tips.append({"es": "Conectar el dominio propio cuando se compre", "en": "Connect the own domain once purchased"})
    if not os.environ.get("GEMINI_API_KEY"):
        tips.append({"es": "Activar la clave gratuita de Gemini para que el motor cree contenido nuevo cada día", "en": "Add the free Gemini key so the engine creates new content daily"})
    return min(100, score), tips[:6], content


def main():
    today = dt.date.today()
    changes = []

    ai_ok = grow_content(today, changes)
    fill_translations(changes)

    # Destacados del día para la portada (siempre)
    learn = load("learn.json", {}).get("topics", [])
    prots = load("natural_protocols.json", {}).get("protocols", [])
    refl = load("reflections.json", {}).get("reflections", [])
    n = today.toordinal()
    feature = {
        "date": today.isoformat(),
        "topic": learn[n % len(learn)]["id"] if learn else None,
        "habit": prots[n % len(prots)]["id"] if prots else None,
        "reflection": refl[n % len(refl)] if refl else None,
    }
    save("daily_feature.json", feature)
    changes.append(f"portada renovada: tema «{feature['topic']}», hábito «{feature['habit']}» y reflexión nueva")

    score, tips, content = quality(changes)

    log = load("improvements.json", {"history": []})
    mantras = load("mantras.json", {})
    log.update({
        "updated": dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%d %H:%M UTC"),
        "featured": feature["topic"],
        "ai_active": bool(os.environ.get("GEMINI_API_KEY")) and ai_ok,
        "score": score,
        "suggestions": tips,
        "totals": {
            "mantras": len(mantras.get("mantras", [])),
            "tips": len(mantras.get("tips", [])),
            "pills": len(load("daily_pills.json", {}).get("pills", [])),
            "reflections": len(refl),
            "topics": len(learn),
            "content": content,
        },
    })
    hist = [h for h in log.get("history", []) if h.get("date") != today.isoformat()]
    hist.append({"date": today.isoformat(), "changes": changes, "score": score, "content": content})
    log["history"] = hist[-60:]
    save("improvements.json", log)
    print(f"Mejora diaria · puntuación {score}/100 · contenido {content}")
    for c in changes:
        print(" -", c)


if __name__ == "__main__":
    main()
