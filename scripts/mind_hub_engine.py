#!/usr/bin/env python3
"""Motor central de Aurora Alma (se ejecuta cada día después de mantenimiento y mejora).

  1. Contenido: elige la píldora del día (data/today.json).
  2. Redes: prepara la publicación del día (data/social_today.json).
  3. Google: actualiza el mapa del sitio (sitemap.xml).
  4. Estado: junta el trabajo de todos los motores en data/status.json para el panel.
Solo usa la librería estándar.
"""
import datetime as dt
import json
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA = os.path.join(ROOT, "data")
SITE_URL = "https://ivanjalda.github.io/Psicologo-NO-TE-QUITES-LA-VIDA/"


def load(name, default=None):
    try:
        with open(os.path.join(DATA, name), encoding="utf-8") as f:
            return json.load(f)
    except Exception:
        return default


def save(name, obj):
    with open(os.path.join(DATA, name), "w", encoding="utf-8") as f:
        json.dump(obj, f, ensure_ascii=False, indent=2)
        f.write("\n")


def social_post(today, pill, mantra):
    tags_es = "#saludmental #bienestar #mantras #auroraalma #nuevoamanecer"
    tags_en = "#mentalhealth #wellbeing #mantra #auroraalma #newdawn"
    return {
        "date": today.isoformat(),
        "es": f"🌅 {pill['es']}\n\n🧘 «{mantra['es']}»\n\nHabla con Aurora gratis, cuando quieras:\n{SITE_URL}\n\n{tags_es}",
        "en": f"🌅 {pill['en']}\n\n🧘 “{mantra['en']}”\n\nTalk to Aurora for free, any time:\n{SITE_URL}?lang=en\n\n{tags_en}",
        "link": SITE_URL,
        "image": SITE_URL + "assets/social-card.svg",
        "platforms": ["telegram", "pinterest", "facebook", "instagram", "tiktok", "bing"],
    }


def update_sitemap(today):
    xml = (
        '<?xml version="1.0" encoding="UTF-8"?>\n'
        '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
        f"  <url><loc>{SITE_URL}</loc><lastmod>{today.isoformat()}</lastmod><changefreq>daily</changefreq><priority>1.0</priority></url>\n"
        f"  <url><loc>{SITE_URL}?lang=en</loc><lastmod>{today.isoformat()}</lastmod><changefreq>daily</changefreq><priority>0.9</priority></url>\n"
        "</urlset>\n"
    )
    with open(os.path.join(ROOT, "sitemap.xml"), "w", encoding="utf-8") as f:
        f.write(xml)


def main():
    now = dt.datetime.now(dt.timezone.utc)
    today = now.date()

    pills = load("daily_pills.json", {"pills": []})["pills"]
    pill = pills[today.toordinal() % len(pills)]
    mantras = (load("mantras.json", {}) or {}).get("mantras") or [{"es": "Respiro. Estoy aquí.", "en": "I breathe. I am here."}]
    mantra = mantras[today.toordinal() % len(mantras)]
    save("today.json", {"date": today.isoformat(), "pill": pill, "mantra": mantra})
    save("social_today.json", social_post(today, pill, mantra))
    update_sitemap(today)

    maint = load("maintenance_log.json", {}) or {}
    impr = load("improvements.json", {}) or {}
    tg = load("telegram_stats.json", {}) or {}
    tg_ready = bool(os.environ.get("TELEGRAM_BOT_TOKEN"))
    last_changes = (impr.get("history") or [{}])[-1].get("changes", [])

    engines = [
        {"id": "mantenimiento", "name_es": "Motor de mantenimiento", "name_en": "Maintenance engine",
         "role_es": f"Busca errores y los corrige solo · hoy: {len(maint.get('fixed', []))} arreglos, {len(maint.get('warnings', []))} avisos",
         "role_en": f"Finds and fixes errors · today: {len(maint.get('fixed', []))} fixes, {len(maint.get('warnings', []))} warnings",
         "state": "ok" if maint.get("ok", True) else "aviso"},
        {"id": "mejora", "name_es": "Motor de mejora diaria", "name_en": "Daily improvement engine",
         "role_es": "Hace crecer la web cada día · hoy: " + (", ".join(last_changes) or "sin cambios"),
         "role_en": "Grows the site every day · today: " + (", ".join(last_changes) or "no changes"),
         "state": "ok" if impr.get("ai_active") else "basico"},
        {"id": "contenido", "name_es": "Motor de contenido (escaparate)", "name_en": "Content engine (showcase)",
         "role_es": "Píldora y mantra del día", "role_en": "Daily pill and mantra", "state": "ok"},
        {"id": "redes", "name_es": "Motor de redes (distribución)", "name_en": "Social engine (distribution)",
         "role_es": "Prepara la publicación diaria", "role_en": "Prepares the daily post", "state": "ok"},
        {"id": "telegram", "name_es": "Motor de Telegram (Aurora personal)", "name_en": "Telegram engine (personal Aurora)",
         "role_es": f"Habla cada día con cada usuario · {tg.get('active_users', 0)} personas", "role_en": f"Talks daily with each user · {tg.get('active_users', 0)} people",
         "state": "ok" if tg_ready else "pendiente"},
        {"id": "google", "name_es": "Motor de Google (visibilidad)", "name_en": "Google engine (visibility)",
         "role_es": "Actualiza el mapa del sitio", "role_en": "Updates the sitemap", "state": "ok"},
    ]
    ok = maint.get("ok", True)
    prev = load("status.json", {}) or {}
    history = (prev.get("history", []) + [{"date": today.isoformat(), "ok": ok}])[-30:]
    status = {
        "updated": now.strftime("%Y-%m-%d %H:%M UTC"),
        "ok": ok,
        "problems": maint.get("warnings", []),
        "fixed": maint.get("fixed", []),
        "counts": impr.get("totals", {}),
        "telegram": tg,
        "engines": engines,
        "history": history,
    }
    save("status.json", status)
    print("Estado:", "TODO BIEN" if ok else "HAY AVISOS")
    print("Píldora:", pill["es"])
    return 0


if __name__ == "__main__":
    sys.exit(main())
