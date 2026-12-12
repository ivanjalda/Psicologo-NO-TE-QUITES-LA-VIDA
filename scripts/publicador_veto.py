#!/usr/bin/env python3
"""Publicaciones de Aurora Alma con veto del dueño.

Paso 1 (--avisar): prepara la publicación del día (data/social_today.json), la pasa por la revisión
de seguridad y, si la supera, la manda a Telegram del dueño con el botón «🚫 No publicar».
Paso 2 (--publicar, horas después): si el dueño no ha pulsado el botón, publica en las redes que
tengan su clave guardada en GitHub. Si no hay ninguna cuenta conectada todavía, no hace nada.

Secretos (todos opcionales; sin ellos el motor no envía ni publica nada):
  AURORA_AVISOS_TOKEN y AURORA_AVISOS_CHAT  -> bot y chat del dueño para el aviso con veto
  FB_PAGE_ID y FB_PAGE_TOKEN                -> página de Facebook de Aurora Alma
Nunca se guardan datos de usuarios. Solo se guarda el texto de la publicación del día.
"""
import datetime as dt
import json
import os
import re
import sys
import urllib.parse
import urllib.request

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA = os.path.join(ROOT, "data")
PEND = os.path.join(DATA, "publicacion_pendiente.json")

# Reglas de mensajes seguros: nada de métodos ni detalles, siempre con teléfono de ayuda.
PROHIBIDO = re.compile(
    r"(pastillas|sobredosis|ahorc|horca|saltar|tirarse|cortarse|cuchill|veneno|pistola|arma\b|"
    r"pills|overdose|hang(ing)?\b|jump(ing)? off|cut(ting)? (yourself|myself)|knife|poison|gun\b|"
    r"diagn[oó]stic|diagnos|cura\b|\bcure\b|garantiz|guarantee|medicamento|medication|dosis|\bdose)",
    re.I,
)


def revisar(post):
    """Devuelve la lista de problemas (vacía = se puede publicar)."""
    problemas = []
    for lang in ("es", "en"):
        texto = post.get(lang, "")
        if not texto or len(texto) < 40:
            problemas.append(f"texto {lang} vacío o muy corto")
        if len(texto) > 2000:
            problemas.append(f"texto {lang} demasiado largo")
        m = PROHIBIDO.search(texto)
        if m:
            problemas.append(f"palabra no permitida en {lang}: «{m.group(0)}»")
        if "auroraalma.com" not in texto and "github.io" not in texto:
            problemas.append(f"falta el enlace a la web en {lang}")
    return problemas


def con_telefonos(post):
    """Añade siempre los teléfonos de ayuda al final."""
    p = dict(post)
    p["es"] = post["es"].rstrip() + "\n\n☎️ ¿En peligro? 988 (EE. UU., pulsa 2) · 024 (España) · 911/112"
    p["en"] = post["en"].rstrip() + "\n\n☎️ In danger? Call or text 988 (US) · 911"
    p["es"] = p["es"].replace("https://ivanjalda.github.io/Psicologo-NO-TE-QUITES-LA-VIDA/", "https://auroraalma.com/")
    p["en"] = p["en"].replace("https://ivanjalda.github.io/Psicologo-NO-TE-QUITES-LA-VIDA/", "https://auroraalma.com/")
    return p


def tg(method, **params):
    token = os.environ.get("AURORA_AVISOS_TOKEN", "").strip()
    url = f"https://api.telegram.org/bot{token}/{method}"
    body = urllib.parse.urlencode(params).encode()
    with urllib.request.urlopen(urllib.request.Request(url, data=body), timeout=30) as r:
        return json.load(r)


def guardar(obj):
    with open(PEND, "w", encoding="utf-8") as f:
        json.dump(obj, f, ensure_ascii=False, indent=2)
        f.write("\n")


def avisar():
    with open(os.path.join(DATA, "social_today.json"), encoding="utf-8") as f:
        post = con_telefonos(json.load(f))
    hoy = dt.date.today().isoformat()
    problemas = revisar(post)
    estado = {"fecha": hoy, "es": post["es"], "en": post["en"], "link": "https://auroraalma.com/",
              "revision": "aprobada" if not problemas else "rechazada", "problemas": problemas, "estado": "pendiente"}
    if problemas:
        estado["estado"] = "no se publica (no pasó la revisión de seguridad)"
        guardar(estado)
        print("Revisión de seguridad NO superada:", problemas)
        return
    token, chat = os.environ.get("AURORA_AVISOS_TOKEN", "").strip(), os.environ.get("AURORA_AVISOS_CHAT", "").strip()
    if not token or not chat:
        estado["estado"] = "preparada (sin bot de avisos todavía: no se envía ni se publica)"
        guardar(estado)
        print("Publicación preparada y revisada. Falta el bot de avisos del dueño; no se envía nada.")
        return
    teclado = json.dumps({"inline_keyboard": [[{"text": "🚫 No publicar", "callback_data": f"veto:aurora:{hoy}"}]]})
    texto = ("🌅 Aurora Alma · publicación de hoy (sale sola en 3 horas si no pulsas el botón)\n\n"
             f"🇪🇸 {post['es']}\n\n🇺🇸 {post['en']}")
    res = tg("sendMessage", chat_id=chat, text=texto[:4000], reply_markup=teclado, disable_web_page_preview="true")
    estado["aviso_id"] = res.get("result", {}).get("message_id")
    guardar(estado)
    print("Aviso con veto enviado al dueño.")


def vetada(estado):
    token = os.environ.get("AURORA_AVISOS_TOKEN", "").strip()
    chat = os.environ.get("AURORA_AVISOS_CHAT", "").strip()
    if not token:
        return False
    res = tg("getUpdates", allowed_updates='["callback_query"]', timeout=0)
    clave = f"veto:aurora:{estado['fecha']}"
    for u in res.get("result", []):
        cq = u.get("callback_query") or {}
        if cq.get("data") == clave and str(cq.get("message", {}).get("chat", {}).get("id")) == chat:
            try:
                tg("answerCallbackQuery", callback_query_id=cq["id"], text="Cancelada: no se publica.")
                if estado.get("aviso_id"):
                    tg("editMessageText", chat_id=chat, message_id=estado["aviso_id"], text="🚫 Publicación de Aurora Alma cancelada. No sale hoy.")
            except Exception:
                pass
            return True
    return False


def publicar_facebook(texto, link):
    page, token = os.environ.get("FB_PAGE_ID", "").strip(), os.environ.get("FB_PAGE_TOKEN", "").strip()
    if not page or not token:
        return "Facebook: sin cuenta conectada todavía"
    body = urllib.parse.urlencode({"message": texto, "link": link, "access_token": token}).encode()
    with urllib.request.urlopen(urllib.request.Request(f"https://graph.facebook.com/v21.0/{page}/feed", data=body), timeout=30) as r:
        return "Facebook: publicada " + json.load(r).get("id", "")


def publicar():
    try:
        with open(PEND, encoding="utf-8") as f:
            estado = json.load(f)
    except Exception:
        print("No hay publicación pendiente.")
        return
    if estado.get("fecha") != dt.date.today().isoformat() or estado.get("estado") != "pendiente":
        print("Nada que publicar hoy:", estado.get("estado"))
        return
    if revisar(estado):
        estado["estado"] = "no se publica (no pasó la segunda revisión)"
        guardar(estado)
        return
    if vetada(estado):
        estado["estado"] = "cancelada por el dueño"
        guardar(estado)
        print("El dueño pulsó «No publicar». No se publica.")
        return
    if os.environ.get("AURORA_REDES_ABIERTAS", "").strip().lower() != "si":
        estado["estado"] = "preparada, sin publicar: las redes de Aurora siguen cerradas hasta la revisión de seguridad y el permiso del dueño"
        guardar(estado)
        print(estado["estado"])
        return
    resultados = []
    try:
        resultados.append(publicar_facebook(estado["es"] + "\n\n— — —\n\n" + estado["en"], estado["link"]))
    except Exception as exc:
        resultados.append(f"Facebook: error {exc}")
    estado["estado"] = "publicada" if any("publicada" in r for r in resultados) else "sin redes conectadas todavía"
    estado["resultados"] = resultados
    guardar(estado)
    print("\n".join(resultados))


if __name__ == "__main__":
    if "--publicar" in sys.argv:
        publicar()
    else:
        avisar()
