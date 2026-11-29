#!/usr/bin/env python3
"""Motor principal de NO TE QUITES LA VIDA.

Se ejecuta cada día en GitHub Actions. Solo usa la librería estándar.
Trabajos:
  1. Revisión: comprueba que todos los JSON están bien y que los teléfonos de ayuda siguen ahí.
  2. Contenido: elige la píldora del día (data/today.json).
  3. Redes: prepara la publicación del día para redes sociales (data/social_today.json).
  4. Estado: escribe data/status.json para el panel de administración.
  5. Google: actualiza la fecha del sitemap.xml.
"""
import datetime as dt
import json
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA = os.path.join(ROOT, "data")
SITE_URL = "https://ivanjalda.github.io/Psicologo-NO-TE-QUITES-LA-VIDA/"

REQUIRED = {
    "crisis_lines.json": "lines",
    "learn.json": "topics",
    "natural_protocols.json": "protocols",
    "books_library.json": "books",
    "success_stories.json": "stories",
    "daily_pills.json": "pills",
}


def load(name):
    with open(os.path.join(DATA, name), encoding="utf-8") as f:
        return json.load(f)


def save(name, obj):
    with open(os.path.join(DATA, name), "w", encoding="utf-8") as f:
        json.dump(obj, f, ensure_ascii=False, indent=2)
        f.write("\n")


def review():
    """Revisión automática. Devuelve (ok, lista de avisos, recuentos)."""
    problems, counts = [], {}
    for name, key in REQUIRED.items():
        try:
            data = load(name)
            items = data.get(key)
            if not isinstance(items, list):
                problems.append(f"{name}: falta la lista '{key}'")
                continue
            counts[key] = len(items)
        except Exception as exc:  # archivo roto o ausente
            problems.append(f"{name}: {exc}")
    try:
        lines = load("crisis_lines.json")["lines"]
        for line in lines:
            if not line.get("phone") or not line.get("tel"):
                problems.append(f"Teléfono incompleto: {line.get('country')}")
        if len(lines) < 5:
            problems.append("Hay menos de 5 países con teléfono de ayuda")
    except Exception:
        pass
    index = os.path.join(ROOT, "index.html")
    if not os.path.exists(index):
        problems.append("Falta index.html")
    else:
        with open(index, encoding="utf-8") as f:
            html = f.read()
        for must in ("crisis_lines", "NO TE QUITES LA VIDA", "setLang"):
            if must not in html:
                problems.append(f"index.html no contiene: {must}")
    return (not problems), problems, counts


def pill_of_day(today):
    pills = load("daily_pills.json")["pills"]
    return pills[today.toordinal() % len(pills)]


def social_post(today, pill):
    tags_es = "#saludmental #bienestar #ansiedad #notequiteslavida #pedirayuda"
    tags_en = "#mentalhealth #wellbeing #anxiety #youarenotalone #askforhelp"
    return {
        "date": today.isoformat(),
        "es": f"{pill['es']}\n\nSi lo estás pasando mal, no estás solo: en la web tienes teléfonos de ayuda gratis 24 h.\n{SITE_URL}\n\n{tags_es}",
        "en": f"{pill['en']}\n\nIf you are struggling, you are not alone: free 24/7 helplines on our site.\n{SITE_URL}?lang=en\n\n{tags_en}",
        "link": SITE_URL,
        "image": SITE_URL + "assets/social-card.svg",
        "platforms": ["telegram", "pinterest", "facebook", "instagram", "tiktok"],
    }


def update_sitemap(today):
    path = os.path.join(ROOT, "sitemap.xml")
    xml = (
        '<?xml version="1.0" encoding="UTF-8"?>\n'
        '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
        f"  <url><loc>{SITE_URL}</loc><lastmod>{today.isoformat()}</lastmod><changefreq>daily</changefreq><priority>1.0</priority></url>\n"
        f"  <url><loc>{SITE_URL}?lang=en</loc><lastmod>{today.isoformat()}</lastmod><changefreq>daily</changefreq><priority>0.9</priority></url>\n"
        "</urlset>\n"
    )
    with open(path, "w", encoding="utf-8") as f:
        f.write(xml)


def main():
    now = dt.datetime.now(dt.timezone.utc)
    today = now.date()
    ok, problems, counts = review()

    pill = pill_of_day(today)
    save("today.json", {"date": today.isoformat(), "pill": pill})
    save("social_today.json", social_post(today, pill))
    update_sitemap(today)

    previous = {}
    try:
        previous = load("status.json")
    except Exception:
        pass
    history = previous.get("history", [])
    history.append({"date": today.isoformat(), "ok": ok, "problems": len(problems)})
    history = history[-30:]

    telegram_ready = bool(os.environ.get("TELEGRAM_BOT_TOKEN") and os.environ.get("TELEGRAM_CHAT_ID"))
    status = {
        "updated": now.strftime("%Y-%m-%d %H:%M UTC"),
        "ok": ok,
        "problems": problems,
        "counts": counts,
        "engines": [
            {"id": "revision", "name_es": "Motor de revisión", "name_en": "Review engine", "role_es": "Revisa toda la web cada día", "role_en": "Checks the whole site daily", "state": "ok" if ok else "aviso"},
            {"id": "contenido", "name_es": "Motor de contenido (escaparate)", "name_en": "Content engine (showcase)", "role_es": "Elige la píldora del día", "role_en": "Picks the daily pill", "state": "ok"},
            {"id": "redes", "name_es": "Motor de redes (distribución)", "name_en": "Social engine (distribution)", "role_es": "Prepara la publicación diaria", "role_en": "Prepares the daily post", "state": "ok"},
            {"id": "telegram", "name_es": "Motor de Telegram", "name_en": "Telegram engine", "role_es": "Envía la píldora al canal", "role_en": "Sends the pill to the channel", "state": "ok" if telegram_ready else "pendiente"},
            {"id": "google", "name_es": "Motor de Google (visibilidad)", "name_en": "Google engine (visibility)", "role_es": "Actualiza el mapa del sitio", "role_en": "Updates the sitemap", "state": "ok"},
        ],
        "history": history,
    }
    save("status.json", status)

    print("Revisión:", "TODO BIEN" if ok else "HAY AVISOS")
    for p in problems:
        print(" -", p)
    print("Píldora del día:", pill["es"])
    return 0  # nunca rompe el flujo: los avisos se ven en el panel


if __name__ == "__main__":
    sys.exit(main())
