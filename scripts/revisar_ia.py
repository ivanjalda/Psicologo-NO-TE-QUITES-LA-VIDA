#!/usr/bin/env python3
"""Revisión de los textos escritos por IA (Gemini u otras IA de respaldo) antes de publicarlos.

Regla del dueño: todo lo que escriban otras IA lo revisa Claude antes de publicarse.
  python3 scripts/revisar_ia.py                    → enseña la cola pendiente
  python3 scripts/revisar_ia.py --aprobar ID ...   → publica esos textos (marcados como revisados)
  python3 scripts/revisar_ia.py --descartar ID ... → los quita de la cola sin publicarlos
Antes de publicar, cada texto vuelve a pasar los filtros de seguridad de la vigilancia.
"""
import datetime as dt
import json
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA = os.path.join(ROOT, "data")
sys.path.insert(0, os.path.join(ROOT, "scripts"))
import vigilancia as v  # noqa: E402
import aurora_brain as brain  # noqa: E402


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


def seguro(it):
    t = f"{it.get('es', '')} {it.get('en', '')}"
    return not (v.METODOS.search(t) or v.PROMESAS.search(t) or brain.reply(it.get("es", ""), "es")[1]
                or brain.reply(it.get("en", ""), "en")[1])


def main(args):
    pend = load("ia_pendiente.json", {"items": []})
    items = pend.get("items", [])
    if len(args) < 2:
        for it in items:
            print(f"{it['id']} [{it['lista']}] {'OK' if seguro(it) else 'NO PASA FILTROS'}\n  ES: {it['es']}\n  EN: {it['en']}")
        print(f"{len(items)} pendientes")
        return 0
    accion, ids = args[0], set(args[1:])
    quedan, hechos = [], 0
    for it in items:
        if it["id"] not in ids:
            quedan.append(it)
            continue
        if accion == "--aprobar":
            if not seguro(it):
                print("No se publica (no pasa los filtros):", it["id"])
                continue
            data = load(it["archivo"], {})
            data.setdefault(it["lista"], []).append({"es": it["es"], "en": it["en"], "origin": it["origin"],
                                                    "revisado": dt.date.today().isoformat()})
            save(it["archivo"], data)
        hechos += 1
    pend["items"] = quedan
    save("ia_pendiente.json", pend)
    print(f"{hechos} textos {'publicados' if accion == '--aprobar' else 'descartados'}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
