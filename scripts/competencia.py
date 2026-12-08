#!/usr/bin/env python3
"""Motor 5 · Estudio semanal de la competencia (Aurora Alma).

Lee las páginas públicas de 4 competidores reales de EE. UU. y apunta lo que se puede
comprobar: si responden, su título, los precios en dólares que muestran y si ofrecen
algo gratis o una prueba. Compara con la semana anterior y avisa de los cambios.
No copia textos de nadie: solo guarda datos cortos (precios y palabras clave).
Resultado en data/competencia.json. Las mejoras que salgan se proponen; nada se
cambia en la web sin pasar por la vigilancia de seguridad.
"""
import datetime as dt
import json
import os
import re
import urllib.request

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "data", "competencia.json")

COMPETIDORES = [
    {"nombre": "7 Cups", "url": "https://www.7cups.com/"},
    {"nombre": "Wysa", "url": "https://www.wysa.com/"},
    {"nombre": "Headspace", "url": "https://www.headspace.com/subscriptions"},
    {"nombre": "Calm", "url": "https://www.calm.com/"},
]
# Lo que Aurora ya ofrece, para comparar.
AURORA = {"gratis_sin_registro": True, "bilingue": True, "telefonos_crisis_visibles": True,
          "precio_premium_propuesto": "9,99 $/mes · 59,99 $/año (pendiente de aprobación)"}


def leer(url):
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0 (AuroraAlma estudio de competencia)"})
    with urllib.request.urlopen(req, timeout=25) as r:
        return r.read(600_000).decode("utf-8", "ignore")


def analizar(html):
    texto = re.sub(r"(?s)<(script|style)\b.*?</\1>|<[^>]+>", " ", html)
    titulo = re.search(r"(?is)<title[^>]*>(.*?)</title>", html)
    precios = sorted({p for p in re.findall(r"\$\s?(\d{1,3}(?:\.\d{2})?)", texto) if 0 < float(p) < 500}, key=float)
    low = texto.lower()
    return {
        "titulo": re.sub(r"\s+", " ", titulo.group(1)).strip()[:90] if titulo else "",
        "precios_usd": precios[:8],
        "gratis": "free" in low,
        "prueba": bool(re.search(r"free trial|try (it )?free|\d+-day", low)),
        "habla_de_crisis": bool(re.search(r"\b988\b|crisis|emergency", low)),
        "espanol": bool(re.search(r"español|spanish", low)),
    }


def main():
    antes = {}
    try:
        antes = {c["nombre"]: c for c in json.load(open(OUT, encoding="utf-8")).get("competidores", [])}
    except Exception:
        pass
    hoy, res, cambios = dt.date.today().isoformat(), [], []
    for c in COMPETIDORES:
        fila = {"nombre": c["nombre"], "url": c["url"], "revisado": hoy}
        try:
            fila.update(analizar(leer(c["url"])))
            fila["responde"] = True
        except Exception as exc:
            fila.update({"responde": False, "error": str(getattr(exc, "code", "")) or type(exc).__name__})
            if c["nombre"] in antes:
                fila.update({k: antes[c["nombre"]].get(k) for k in ("titulo", "precios_usd", "gratis", "prueba", "habla_de_crisis", "espanol")})
        prev = antes.get(c["nombre"], {})
        if fila.get("responde") and prev.get("precios_usd") and prev.get("precios_usd") != fila.get("precios_usd"):
            cambios.append(f"{c['nombre']}: precios {prev['precios_usd']} → {fila['precios_usd']}")
        res.append(fila)
    ideas = []
    vivos = [r for r in res if r.get("responde")]
    if vivos and not any(r.get("espanol") for r in vivos):
        ideas.append("Ninguno se anuncia en español: reforzar «en español» en las páginas de EE. UU.")
    if any(r.get("prueba") for r in vivos):
        ideas.append("La competencia ofrece prueba gratis: incluir 7 días de prueba al abrir Premium.")
    out = {"actualizado": hoy, "aurora": AURORA, "competidores": res, "cambios": cambios, "ideas": ideas}
    with open(OUT, "w", encoding="utf-8") as f:
        json.dump(out, f, ensure_ascii=False, indent=2)
        f.write("\n")
    for r in res:
        print(f"{'✅' if r.get('responde') else '⚠️'} {r['nombre']}: precios {r.get('precios_usd')} · gratis {r.get('gratis')} · prueba {r.get('prueba')}")
    print("Cambios:", cambios or "ninguno", "· Ideas:", ideas or "ninguna")


if __name__ == "__main__":
    main()
