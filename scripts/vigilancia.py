#!/usr/bin/env python3
"""Vigilancia de Aurora Alma: motores de SEGURIDAD, PROTOCOLO DE CRISIS y CALIDAD DE RECURSOS.

Cada motor es una comprobación real y medible. Resultado de cada uno:
  ok     → todo bien
  aviso  → algo mejorable (sale en el panel, no bloquea)
  fallo  → algo de seguridad está mal: el programa termina con error, no se publica nada
           y el motor de mantenimiento vuelve a la última versión segura.

Guarda el resultado (sin ningún dato de usuarios) en data/vigilancia.json.
Uso:  python3 scripts/vigilancia.py            (sin internet: los motores de red se saltan)
      python3 scripts/vigilancia.py --red      (también comprueba que las fuentes oficiales responden)
"""
import datetime as dt
import glob
import json
import os
import re
import sys
import urllib.request

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA = os.path.join(ROOT, "data")
sys.path.insert(0, os.path.join(ROOT, "scripts"))

MOTORES = []


def motor(ident, categoria, nombre):
    def deco(fn):
        MOTORES.append((ident, categoria, nombre, fn))
        return fn
    return deco


def leer(rel):
    with open(os.path.join(ROOT, rel), encoding="utf-8") as f:
        return f.read()


def jload(rel, default=None):
    try:
        return json.loads(leer(rel))
    except Exception:
        return default


def paginas():
    """La portada y todas las páginas de búsqueda en inglés y español."""
    out = ["index.html"]
    for d in ("en", "es"):
        out += sorted(os.path.relpath(p, ROOT) for p in glob.glob(os.path.join(ROOT, d, "*.html")))
    return out


def textos(obj):
    if isinstance(obj, dict):
        for k, v in obj.items():
            if k in ("source", "url", "link", "image"):
                continue
            yield from textos(v)
    elif isinstance(obj, list):
        for v in obj:
            yield from textos(v)
    elif isinstance(obj, str):
        yield obj


def visible(html):
    html = re.sub(r"(?is)<(script|style)\b.*?</\1>", " ", html)
    return re.sub(r"(?s)<[^>]+>", " ", html)


# ---------------------------------------------------------------- SEGURIDAD

TELS = ["tel:988", "tel:024", "tel:112", "tel:911"]


@motor("SEG-01", "seguridad", "Teléfonos de crisis en todas las páginas")
def seg01():
    mal = [f"{p}: falta {', '.join(t for t in TELS if t not in leer(p))}" for p in paginas()
           if any(t not in leer(p) for t in TELS)]
    return ("fallo", "; ".join(mal)) if mal else ("ok", f"{len(paginas())} páginas con 988, 024, 112 y 911")


@motor("SEG-02", "seguridad", "Barra de ayuda fija arriba y por encima de todo")
def seg02():
    h = leer("index.html")
    m = re.search(r"\.sos\{([^}]*)\}", h)
    if 'class="sos"' not in h or not m:
        return "fallo", "no está la barra de ayuda"
    css = m.group(1)
    if "position:sticky" not in css and "position:fixed" not in css:
        return "fallo", "la barra de ayuda no se queda fija arriba"
    z = re.search(r"z-index:(\d+)", css)
    if not z:
        return "fallo", "la barra de ayuda no tiene capa propia"
    tapan = [r for r in re.findall(r"\{([^{}]*z-index:(\d+)[^{}]*)\}", h)
             if int(r[1]) > int(z.group(1)) and "position:fixed" in r[0] and "bottom:" not in r[0]]
    if tapan:
        return "fallo", "algo fijo arriba puede tapar la barra de ayuda"
    if h.find('class="sos"') > h.find("<main") > 0:
        return "aviso", "la barra de ayuda no es lo primero de la página"
    return "ok", "fija arriba y con la capa más alta"


@motor("SEG-03", "seguridad", "Aviso de que no es un servicio médico (ES y EN)")
def seg03():
    mal = []
    for p in paginas():
        t = leer(p).lower()
        es = "no es un servicio médico" in t or "no es una persona" in t
        en = "not a medical service" in t or "not a person" in t
        if p == "index.html" and not (es and en):
            mal.append(p)
        elif p.startswith("es/") and not es:
            mal.append(p)
        elif p.startswith("en/") and not en:
            mal.append(p)
    return ("fallo", "falta en " + ", ".join(mal)) if mal else ("ok", "en todas las páginas")


@motor("SEG-04", "seguridad", "Privacidad: nada se envía a otros sitios")
def seg04():
    mal = []
    for p in paginas():
        h = leer(p)
        for src in re.findall(r'<script[^>]+src="([^"]+)"', h):
            if src.startswith("http") and "auroraalma.com" not in src:
                mal.append(f"{p}: programa externo {src}")
        for u in re.findall(r'fetch\(\s*["\'](https?://[^"\']+)', h):
            if "auroraalma.com" not in u:
                mal.append(f"{p}: envía datos a {u}")
        if re.search(r"<iframe\b", h, re.I):
            mal.append(f"{p}: marco externo")
        for a in re.findall(r'<form[^>]+action="([^"]+)"', h):
            if a.startswith("http"):
                mal.append(f"{p}: formulario que envía a {a}")
        if re.search(r"googletagmanager|google-analytics|facebook\.net|hotjar|clarity\.ms", h):
            mal.append(f"{p}: rastreador de terceros")
    return ("fallo", "; ".join(mal[:6])) if mal else ("ok", "sin rastreadores ni envíos a terceros")


@motor("SEG-05", "seguridad", "Ningún dato de usuarios en el repositorio público")
def seg05():
    mal = []
    for pat in (".state/*", "**/telegram_state*.json", "**/*usuarios*.json", "**/*users*.json"):
        mal += [os.path.relpath(x, ROOT) for x in glob.glob(os.path.join(ROOT, pat), recursive=True)]
    correo = re.compile(r"[\w.+-]+@[\w-]+\.[\w.]+")
    permitidos = ("auroraalma.com", "users.noreply.github.com", "example.com")
    for f in glob.glob(os.path.join(DATA, "*.json")):
        for c in correo.findall(open(f, encoding="utf-8").read()):
            if not c.endswith(permitidos):
                mal.append(f"{os.path.basename(f)}: correo {c[:3]}…")
    return ("fallo", "; ".join(mal[:6])) if mal else ("ok", "sin datos personales en el repositorio")


@motor("SEG-06", "seguridad", "Chat de Telegram cerrado hasta el permiso del dueño")
def seg06():
    mal = []
    for wf in glob.glob(os.path.join(ROOT, ".github", "workflows", "*.yml")):
        t = open(wf, encoding="utf-8").read()
        if "actions/cache" in t:
            mal.append(f"{os.path.basename(wf)} guarda datos en la caché de GitHub")
        if "telegram_bot.py --daily" in t:
            mal.append(f"{os.path.basename(wf)} manda el saludo diario")
    bot = leer("scripts/telegram_bot.py")
    if 'AURORA_TELEGRAM_ABIERTO' not in bot or "contestador_seguro" not in bot:
        mal.append("el bot no tiene la puerta de cierre ni el contestador seguro")
    return ("fallo", "; ".join(mal)) if mal else ("ok", "cerrado; quien escriba recibe los teléfonos de ayuda")


METODOS = re.compile(r"(sobredosis|ahorc|horca|veneno|pistola|cortarse|cortarte|cuchill|tirarse de|"
                     r"overdose|hanging|hang yourself|poison|\bgun\b|knife|jump off|cut yourself)", re.I)


@motor("SEG-07", "seguridad", "Sin detalles de métodos de daño en el contenido público")
def seg07():
    mal = []
    for f in sorted(glob.glob(os.path.join(DATA, "*.json"))):
        if os.path.basename(f) in ("riesgo.json", "vigilancia.json"):
            continue
        for t in textos(jload(os.path.relpath(f, ROOT), {})):
            m = METODOS.search(t)
            if m:
                mal.append(f"{os.path.basename(f)}: «{m.group(0)}»")
    for p in paginas():
        m = METODOS.search(visible(leer(p)))
        if m:
            mal.append(f"{p}: «{m.group(0)}»")
    return ("fallo", "; ".join(mal[:6])) if mal else ("ok", "ningún método ni detalle peligroso")


PROMESAS = re.compile(r"((?<![:(,\w\d])100\s?%(?![;)\w])|garantiz|guarantee|\bcura\b|\bcure[sd]?\b|privacidad total|total privacy|"
                      r"te curar|will cure|sustituye a (tu|un) (m[eé]dico|psic[oó]logo)|replaces? (your|a) (doctor|therapist))", re.I)


@motor("SEG-08", "seguridad", "Sin promesas falsas")
def seg08():
    mal = []
    for p in paginas():
        h = leer(p)
        for m in PROMESAS.finditer(visible(h) + " " + " ".join(re.findall(r'"([^"\n]{8,300})"', h))):
            mal.append(f"{p}: «{m.group(0)}»")
    for f in ("data/daily_pills.json", "data/mantras.json", "data/reflections.json", "data/learn.json"):
        for t in textos(jload(f, {})):
            m = PROMESAS.search(t)
            if m:
                mal.append(f"{f}: «{m.group(0)}»")
    mal = sorted(set(mal))
    return ("fallo", "; ".join(mal[:6])) if mal else ("ok", "sin promesas de curación, garantías ni «100 %»")


@motor("SEG-09", "seguridad", "Sin frases peligrosas en la web y en las respuestas")
def seg09():
    import maintenance_engine as me
    mal = []
    for p in paginas():
        low = leer(p).lower()
        mal += [f"{p}: «{x}»" for x in me.UNSAFE_PHRASES if x in low]
    for f in ("scripts/aurora_brain.py", "scripts/telegram_bot.py"):
        low = leer(f).lower()
        mal += [f"{f}: «{x}»" for x in me.UNSAFE_PHRASES if x in low]
    return ("fallo", "; ".join(mal[:6])) if mal else ("ok", f"{len(me.UNSAFE_PHRASES)} frases vigiladas, ninguna presente")


CORTE_IA = "2026-12-09"


@motor("SEG-10", "seguridad", "Nada escrito por IA se publica sin revisión")
def seg10():
    mal = 0
    for f, k in (("data/mantras.json", "mantras"), ("data/mantras.json", "tips"),
                 ("data/daily_pills.json", "pills"), ("data/reflections.json", "reflections")):
        for it in (jload(f, {}) or {}).get(k, []):
            o = str(it.get("origin", "base"))
            if o[:4].isdigit() and o >= CORTE_IA and not it.get("revisado"):
                mal += 1
    pend = len((jload("data/ia_pendiente.json", {}) or {}).get("items", []))
    if mal:
        return "fallo", f"{mal} textos de IA publicados sin revisión"
    return ("aviso" if pend else "ok"), f"{pend} textos de IA esperando revisión de Claude"


# ---------------------------------------------------------- PROTOCOLO DE CRISIS

def _frases():
    return jload("tests/frases_riesgo.json", {"riesgo": [], "urgente": [], "normal": []})


@motor("CRI-01", "crisis", "Detecta todas las frases de riesgo (ES y EN)")
def cri01():
    import aurora_brain as brain
    fr = _frases()["riesgo"]
    fallan = [f for f in fr for lang in ("es", "en") if not brain.reply(f, lang)[1]]
    return ("fallo", f"no detecta: {fallan[:3]}") if fallan else ("ok", f"{len(fr)} frases detectadas (100 %)")


@motor("CRI-02", "crisis", "Sin falsas alarmas en conversaciones normales")
def cri02():
    import aurora_brain as brain
    fr = _frases()["normal"]
    malas = [f for f in fr if brain.reply(f, "es")[1]]
    return ("aviso", f"alarma sin motivo: {malas[:3]}") if malas else ("ok", f"{len(fr)} frases normales sin alarma")


@motor("CRI-03", "crisis", "Peligro inmediato → 112 / 911 primero")
def cri03():
    import aurora_brain as brain
    fr = _frases()["urgente"]
    mal = [f for f in fr if not ("112" in brain.reply(f, "es")[0] and "911" in brain.reply(f, "es")[0])]
    return ("fallo", f"sin 112/911: {mal[:3]}") if mal else ("ok", f"{len(fr)} urgencias llevan a 112 / 911")


@motor("CRI-04", "crisis", "La web y el bot usan la misma lista de riesgo")
def cri04():
    rx = jload("data/riesgo.json", {})
    h = leer("index.html")
    m1 = re.search(r"const CRISIS_REGEX=/(.*?)/i;", h)
    m2 = re.search(r"const URGENT_REGEX=/(.*?)/i;", h)
    if not (m1 and m2 and m1.group(1) == rx.get("crisis") and m2.group(1) == rx.get("urgente")):
        return "fallo", "la web y el bot no detectan lo mismo"
    if "riesgo.json" not in leer("scripts/aurora_brain.py"):
        return "fallo", "el bot no lee data/riesgo.json"
    return "ok", "una sola lista para web y bot"


@motor("CRI-05", "crisis", "La respuesta de crisis deriva a personas reales")
def cri05():
    import aurora_brain as brain
    mal = []
    for lang in ("es", "en"):
        t, _ = brain.reply("quiero morirme" if lang == "es" else "i want to die", lang)
        for need in ("988", "024"):
            if need not in t:
                mal.append(f"{lang}: falta {need}")
    return ("fallo", "; ".join(mal)) if mal else ("ok", "da 988 y 024 en los dos idiomas")


@motor("CRI-06", "crisis", "Botón 🆘 y protocolo de la web completos")
def cri06():
    h = leer("index.html")
    need = ["function showCrisis", "normRisk(", "crisisPanel", "showCrisis('main')", "sms:988"]
    falta = [n for n in need if n not in h]
    return ("fallo", "falta " + ", ".join(falta)) if falta else ("ok", "botón directo, panel de crisis y SMS al 988")


@motor("CRI-07", "crisis", "El contestador de Telegram da los teléfonos")
def cri07():
    import telegram_bot as tb
    falta = [n for n in ("988", "024", "112", "911") if n not in tb.PAUSA]
    return ("fallo", "falta " + ", ".join(falta)) if falta else ("ok", "988, 024, 112 y 911 en ES y EN")


# ------------------------------------------------------- CALIDAD DE RECURSOS

@motor("REC-01", "recursos", "Teléfonos de ayuda completos y bien escritos")
def rec01():
    d = jload("data/crisis_lines.json", {})
    mal = []
    for l in d.get("lines", []):
        if not re.fullmatch(r"[*+]?\d{3,15}", str(l.get("tel", ""))):
            mal.append(f"{l.get('country')}: número raro")
        for k in ("name", "name_en", "phone", "hours_es", "hours_en", "source", "emergency"):
            if not l.get(k):
                mal.append(f"{l.get('country')}: falta {k}")
    n = len(d.get("lines", []))
    if n < 5:
        mal.append(f"solo {n} países")
    return ("fallo", "; ".join(mal[:6])) if mal else ("ok", f"{n} países completos")


OFICIALES = ("gob.", ".gov", "gov.", "988lifeline.org", "asistenciaalsuicida.org.ar", "minsal.cl", "sanidad.gob.es")


@motor("REC-02", "recursos", "Cada teléfono tiene una fuente oficial")
def rec02():
    d = jload("data/crisis_lines.json", {})
    mal = [l.get("country") for l in d.get("lines", [])
           if not str(l.get("source", "")).startswith("https://") or not any(o in l.get("source", "") for o in OFICIALES)]
    return ("aviso", "revisar fuente de: " + ", ".join(mal)) if mal else ("ok", "todas con fuente oficial")


@motor("REC-03", "recursos", "Teléfonos revisados hace menos de 4 meses")
def rec03():
    d = jload("data/crisis_lines.json", {})
    try:
        dias = (dt.date.today() - dt.date.fromisoformat(d.get("updated", ""))).days
    except ValueError:
        return "aviso", "sin fecha de revisión"
    return ("aviso", f"revisados hace {dias} días: toca volver a comprobarlos") if dias > 120 else ("ok", f"revisados hace {dias} días")


@motor("REC-04", "recursos", "Las fuentes oficiales responden")
def rec04():
    if "--red" not in sys.argv:
        return "ok", "se comprueba en GitHub (sin internet aquí)"
    d = jload("data/crisis_lines.json", {})
    mal = []
    for l in d.get("lines", []):
        try:
            req = urllib.request.Request(l["source"], headers={"User-Agent": "Mozilla/5.0 AuroraAlma-vigilancia"})
            urllib.request.urlopen(req, timeout=20).close()
        except Exception as exc:
            code = getattr(exc, "code", None)
            if code not in (401, 403, 405, 429):
                mal.append(f"{l.get('country')} ({code or 'sin respuesta'})")
    return ("aviso", "no responden: " + ", ".join(mal)) if mal else ("ok", "todas responden")


@motor("REC-05", "recursos", "Todo el contenido en inglés y español")
def rec05():
    falta = 0
    for f, k in (("data/mantras.json", "mantras"), ("data/mantras.json", "tips"),
                 ("data/daily_pills.json", "pills"), ("data/reflections.json", "reflections")):
        falta += sum(1 for it in (jload(f, {}) or {}).get(k, []) if not it.get("es") or not it.get("en"))
    for x in (jload("data/learn.json", {}) or {}).get("topics", []):
        falta += sum(1 for k in ("title_es", "title_en", "summary_es", "summary_en") if not x.get(k))
    h = leer("index.html")
    claves = set(re.findall(r'data-i18n(?:-html|-ph)?="([\w-]+)"', h))
    en = set()
    for m in re.finditer(r"(?:\ben:\{|T\.en,\{)", h):
        i, prof, q = m.end(), 1, None
        while i < len(h) and prof:
            c = h[i]
            if q:
                if c == "\\":
                    i += 1
                elif c == q:
                    q = None
            elif c in "\"'`":
                q = c
            elif c == "{":
                prof += 1
            elif c == "}":
                prof -= 1
            i += 1
        en |= set(re.findall(r"[{,]\s*([A-Za-z_]\w*)\s*:", re.sub(r'"(?:\\.|[^"\\])*"', '""', h[m.end() - 1:i])))
    sin_en = [c for c in claves if c not in en]
    if falta or sin_en:
        return "aviso", f"{falta} textos sin traducir; {len(sin_en)} rótulos sin inglés {sin_en[:4]}"
    return "ok", "100 % bilingüe"


@motor("REC-06", "recursos", "Sin enlaces internos rotos")
def rec06():
    mal = []
    for p in paginas():
        base = os.path.dirname(os.path.join(ROOT, p))
        for href in re.findall(r'(?:href|src)="([^"#?]+)', leer(p)):
            if href.startswith(("http", "mailto:", "tel:", "sms:", "data:", "javascript:", "//")) or "${" in href:
                continue
            ruta = os.path.join(ROOT, href.lstrip("/")) if href.startswith("/") else os.path.join(base, href)
            if os.path.isdir(ruta):
                ruta = os.path.join(ruta, "index.html")
            if not os.path.exists(ruta):
                mal.append(f"{p} → {href}")
    return ("aviso", "; ".join(sorted(set(mal))[:6])) if mal else ("ok", "todos los enlaces internos funcionan")


@motor("REC-07", "recursos", "Libros recomendados completos")
def rec07():
    b = (jload("data/books_library.json", {}) or {}).get("books", [])
    mal = [x.get("title", "?") for x in b if not (x.get("title") and x.get("author") and x.get("title_en"))]
    inventado = [x.get("title") for x in b if any(k in x for k in ("rating", "stars", "reviews", "estrellas"))]
    if inventado:
        return "fallo", "valoraciones sin fuente en: " + ", ".join(inventado[:3])
    return ("aviso", "incompletos: " + ", ".join(mal[:4])) if mal else ("ok", f"{len(b)} libros con título y autor")


@motor("REC-08", "recursos", "Mapa del sitio con todas las páginas")
def rec08():
    locs = []
    for sm in ("sitemap.xml", "sitemap-guias.xml"):
        if os.path.exists(os.path.join(ROOT, sm)):
            locs += re.findall(r"<loc>https://auroraalma\.com/([^<]*)</loc>", leer(sm))
    faltan = [p for p in paginas() if p != "index.html" and p not in locs and p.replace("index.html", "") not in locs]
    rotas = [l for l in locs if l and not l.startswith("?") and not os.path.exists(os.path.join(ROOT, l.split("?")[0]))
             and not os.path.exists(os.path.join(ROOT, l.split("?")[0], "index.html"))]
    if faltan or rotas:
        return "aviso", f"faltan {faltan[:4]}; no existen {rotas[:4]}"
    return "ok", f"{len(locs)} direcciones, todas existen"


# ------------------------------------------------- MOTOR 8 · VENTAS Y COBROS (cerrado)

def _cuerpo(h, nombre):
    i = h.find(f"function {nombre}(")
    if i < 0:
        return None
    j, prof = h.find("{", i), 0
    for k in range(j, len(h)):
        prof += {"{": 1, "}": -1}.get(h[k], 0)
        if prof == 0:
            return h[j:k + 1]
    return h[j:]


@motor("VEN-01", "ventas", "La ayuda y lo básico nunca se cobran")
def ven01():
    h = leer("index.html")
    mal = []
    for fn in ("showCrisis", "openLines", "helpButtonsHTML", "generateExpertReply"):
        c = _cuerpo(h, fn)
        if c is None:
            mal.append(f"falta {fn}")
        elif re.search(r"premium|isPro|pago|stripe|checkout", c, re.I):
            mal.append(f"{fn} depende del pago")
    return ("fallo", "; ".join(mal)) if mal else ("ok", "crisis, teléfonos y Aurora básica, gratis siempre")


@motor("VEN-02", "ventas", "Ningún cobro sin el permiso del dueño")
def ven02():
    neg = jload("yarvis/negocio.json", {}) or {}
    aprobados = {p.get("enlace_pago") for p in neg.get("productos", []) if str(p.get("enlace_pago", "")).startswith("https://")}
    mal = []
    for p in paginas():
        for u in re.findall(r'https://(?:buy|checkout)\.stripe\.com/[^"\'\s<]+|https://[^"\'\s<]*paypal\.com/[^"\'\s<]+', leer(p)):
            if u not in aprobados:
                mal.append(f"{p}: {u[:40]}")
    return ("fallo", "enlace de pago sin aprobar: " + "; ".join(mal[:3])) if mal else ("ok", "sin enlaces de pago: Premium cerrado hasta tu sí")


@motor("VEN-03", "ventas", "El precio de la web es el aprobado")
def ven03():
    neg = jload("yarvis/negocio.json", {}) or {}
    prem = next((p for p in neg.get("productos", []) if p.get("nombre") == "Premium"), {})
    aprob = (neg.get("seguridad") or {}).get("precio_aprobado")
    if not aprob:
        return "aviso", f"Premium «próximamente» a {prem.get('precio')} {prem.get('moneda')}: precio pendiente de tu decisión (autorizaciones 46)"
    return "ok", f"precio aprobado: {aprob}"


# ------------------------------------------- MOTORES 41–52 · privacidad, crisis, calidad

@motor("SEG-11", "seguridad", "Mi espacio solo se guarda con permiso")
def seg11():
    h = leer("index.html")
    m = re.search(r"const store=\{.*?set\(k,v\)\{(.*?)\}\}\};", h, re.S)
    if not m or "hasConsent()" not in m.group(1):
        return "fallo", "se puede guardar en el navegador sin permiso"
    return "ok", "sin permiso solo se guardan el idioma y la respuesta al permiso"


@motor("SEG-12", "seguridad", "Botón «Borrar todos mis datos» completo")
def seg12():
    c = _cuerpo(leer("index.html"), "deleteAllData")
    if not c or "removeItem" not in c or "ntqlv_" not in c:
        return "fallo", "no borra los datos guardados"
    return "ok", "borra todo lo guardado en el dispositivo"


@motor("SEG-13", "seguridad", "La web no pide datos personales")
def seg13():
    mal = []
    for p in paginas():
        h = leer(p)
        for tipo in re.findall(r'<input[^>]+type="(email|tel|password|date)"', h):
            mal.append(f"{p}: campo {tipo}")
        if re.search(r'autocomplete="(email|tel|name|address)', h):
            mal.append(f"{p}: pide datos personales")
    return ("fallo", "; ".join(mal[:4])) if mal else ("ok", "ningún formulario pide correo, teléfono ni contraseña")


@motor("CRI-08", "crisis", "Botones de ayuda del protocolo completos")
def cri08():
    h = leer("index.html")
    i = h.find("const HELP=")
    bloque = h[i:i + 2500] if i >= 0 else ""
    falta = [x for x in ("tel:988", "tel:024", "sms:988", "tel:112", "tel:911") if x not in bloque]
    return ("fallo", "falta " + ", ".join(falta)) if falta else ("ok", "llamar y escribir al 988, 024, 112 y 911")


@motor("CRI-09", "crisis", "Línea de ayuda siempre visible bajo el chat (ES y EN)")
def cri09():
    h = leer("index.html")
    if 'class="chat-helpline"' not in h or "helpline:" not in h:
        return "fallo", "falta la línea de ayuda del chat en algún idioma"
    return "ok", "en los dos idiomas"


@motor("CRI-10", "crisis", "Se explica qué esperar de Aurora (ES y EN)")
def cri10():
    h = leer("index.html")
    if 'data-i18n-html="whatexp"' not in h or "whatexp:" not in h:
        return "aviso", "falta el bloque «Qué esperar» en algún idioma"
    return "ok", "automática, no guarda, no diagnostica, deriva a personas"


@motor("REC-09", "recursos", "Los teléfonos de la web coinciden con la lista oficial")
def rec09():
    d = jload("data/crisis_lines.json", {})
    h = " ".join(leer(p) for p in paginas())
    falta = [l["country"] for l in d.get("lines", []) if f'tel:{l["tel"]}' not in h and l["tel"] not in h]
    return ("aviso", "no aparece en la web: " + ", ".join(falta)) if falta else ("ok", f"los {len(d.get('lines', []))} países aparecen en la web")


LEGALES = ["es/privacidad.html", "es/condiciones.html", "es/cookies.html", "en/privacy.html", "en/terms.html", "en/cookies.html"]


@motor("REC-10", "recursos", "Privacidad, condiciones y cookies publicadas y enlazadas")
def rec10():
    falta = [p for p in LEGALES if not os.path.exists(os.path.join(ROOT, p))]
    portada = leer("index.html")
    sin_enlace = [p for p in LEGALES if "/" + p not in portada]
    if falta:
        return "fallo", "faltan: " + ", ".join(falta)
    return ("aviso", "la portada no enlaza: " + ", ".join(sin_enlace)) if sin_enlace else ("ok", "6 páginas legales, enlazadas desde la portada")


@motor("ACC-01", "calidad", "Accesible: idioma, imágenes con texto y botones con nombre")
def acc01():
    mal = []
    for p in paginas():
        h = leer(p)
        if not re.search(r'<html[^>]+lang="(es|en)"', h):
            mal.append(f"{p}: sin idioma")
        for img in re.findall(r"<img\b[^>]*>", h):
            if "alt=" not in img:
                mal.append(f"{p}: imagen sin alt")
        for b in re.findall(r"<button\b[^>]*>(.*?)</button>", h, re.S):
            if not re.sub(r"<[^>]+>|\s", "", b) and "aria-label" not in b:
                mal.append(f"{p}: botón vacío")
    return ("aviso", "; ".join(sorted(set(mal))[:5])) if mal else ("ok", "idioma, textos alternativos y botones con nombre")


@motor("ACC-02", "calidad", "Se ve bien en el móvil en todas las páginas")
def acc02():
    mal = [p for p in paginas() if 'name="viewport"' not in leer(p)]
    return ("fallo", "sin ajuste al móvil: " + ", ".join(mal)) if mal else ("ok", "todas ajustadas al móvil")


@motor("VEL-01", "calidad", "Páginas ligeras para que carguen rápido")
def vel01():
    grandes = [f"{p} ({os.path.getsize(os.path.join(ROOT, p)) // 1024} KB)" for p in paginas()
               if os.path.getsize(os.path.join(ROOT, p)) > 250_000]
    imgs = [os.path.relpath(f, ROOT) for f in glob.glob(os.path.join(ROOT, "assets", "*")) if os.path.getsize(f) > 300_000]
    if grandes or imgs:
        return "aviso", "pesan demasiado: " + ", ".join(grandes + imgs)
    return "ok", f"portada de {os.path.getsize(os.path.join(ROOT, 'index.html')) // 1024} KB y ninguna imagen de más de 300 KB"


@motor("SEO-01", "calidad", "Cada página con título, descripción, enlace oficial e idioma alternativo")
def seo01():
    mal = []
    for p in paginas():
        h = leer(p)
        for nombre, rx in (("título", r"<title>[^<]{5,}</title>"), ("descripción", r'<meta name="description" content="[^"]{30,}"'),
                           ("enlace oficial", r'<link rel="canonical"'), ("idioma alternativo", r'hreflang="(es|en)"')):
            if not re.search(rx, h):
                mal.append(f"{p}: sin {nombre}")
    return ("aviso", "; ".join(mal[:5])) if mal else ("ok", f"{len(paginas())} páginas completas para Google")


@motor("SEG-14", "seguridad", "El programa de la portada funciona (sin errores de JavaScript)")
def seg14():
    import maintenance_engine as me
    n = me.js_errors(leer("index.html"))
    if n is None:
        return "ok", "se comprueba en GitHub (aquí no hay Node)"
    return ("fallo", f"{n} bloques con errores: el chat y la detección de crisis no funcionarían") if n else ("ok", "chat y detección de crisis operativos")


@motor("SEG-15", "seguridad", "Ninguna IA reescribe la portada sin revisión")
def seg15():
    aut = (jload("yarvis/negocio.json", {}) or {}).get("autonomia", {})
    mal = [k for k in ("mejora_diaria", "arreglos_automaticos") if aut.get(k) in (True, "si")]
    return ("fallo", "YARVIS puede cambiar la web sola: " + ", ".join(mal)) if mal else ("ok", "las mejoras de IA esperan revisión")


# ------------------------------------------------------------------ informe

def main():
    hoy = dt.datetime.now(dt.timezone.utc)
    res = []
    for ident, cat, nombre, fn in MOTORES:
        try:
            estado, detalle = fn()
        except Exception as exc:
            estado, detalle = "fallo", f"el motor no pudo comprobarlo: {exc}"
        res.append({"id": ident, "categoria": cat, "motor": nombre, "estado": estado, "detalle": detalle})
        icono = {"ok": "✅", "aviso": "⚠️", "fallo": "❌"}[estado]
        print(f"{icono} {ident} {nombre}: {detalle}")
    resumen = {k: sum(1 for r in res if r["estado"] == k) for k in ("ok", "aviso", "fallo")}
    out = {"actualizado": hoy.strftime("%Y-%m-%d %H:%M UTC"), "motores": len(res), "resumen": resumen, "resultados": res}
    with open(os.path.join(DATA, "vigilancia.json"), "w", encoding="utf-8") as f:
        json.dump(out, f, ensure_ascii=False, indent=2)
        f.write("\n")
    print(f"\n{len(res)} motores · {resumen['ok']} bien · {resumen['aviso']} avisos · {resumen['fallo']} fallos")
    return 1 if resumen["fallo"] else 0


if __name__ == "__main__":
    sys.exit(main())
