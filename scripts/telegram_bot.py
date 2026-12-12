#!/usr/bin/env python3
"""Bot de Telegram de Aurora: personal para cada usuario.

- Modo normal (cada 10 minutos): lee los mensajes nuevos y contesta a cada persona.
- Modo --daily (una vez al día): saluda por su nombre a cada persona apuntada
  con su mensaje de ánimo, un mantra y un consejo de vida sana.

Comandos para el usuario: /start  /stop  /mantra  /ayuda (/help)  /english  /espanol

Necesita el secreto TELEGRAM_BOT_TOKEN en GitHub. Si falta, no hace nada.
La lista de personas se guarda en .state/ (fuera del repositorio público,
en la caché privada de GitHub Actions). Nunca se guardan los mensajes.
"""
import datetime as dt
import json
import os
import sys
import urllib.parse
import urllib.request

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import aurora_brain as brain  # noqa: E402

ROOT = brain.ROOT
STATE_DIR = os.path.join(ROOT, ".state")
STATE = os.path.join(STATE_DIR, "telegram_state.json")
TOKEN = os.environ.get("TELEGRAM_BOT_TOKEN", "").strip()

WELCOME = {
    "es": "Hola {name} 🌅 Soy Aurora.\n\nA partir de hoy te escribiré cada mañana con un mensaje de ánimo, un mantra y un consejo de vida sana. Y puedes hablarme cuando quieras: te contesto en pocos minutos.\n\nComandos: /mantra · /ayuda (teléfonos de ayuda) · /stop (dejar de recibir mensajes) · /english\n\nSoy una asistente automática, no una persona ni un profesional sanitario. Si estás en peligro, escribe /ayuda.",
    "en": "Hi {name} 🌅 I'm Aurora.\n\nFrom today I'll message you every morning with encouragement, a mantra and a healthy-living tip. And you can talk to me any time: I reply within a few minutes.\n\nCommands: /mantra · /help (helplines) · /stop (stop messages) · /espanol\n\nI'm an automatic assistant, not a person or a health professional. If you are in danger, type /help.",
}
BYE = {"es": "Hecho. Ya no te enviaré mensajes diarios. Si quieres volver, escribe /start. Cuídate mucho 💚", "en": "Done. No more daily messages. To come back, type /start. Take good care 💚"}
MORNING = {
    "es": "Buenos días, {name} 🌅\n\n{pill}\n\n🧘 Mantra de hoy: «{mantra}»\n\n🌿 Consejo de vida sana: {tip}\n\n¿Cómo te sientes hoy? Puedes contestarme aquí.",
    "en": "Good morning, {name} 🌅\n\n{pill}\n\n🧘 Today's mantra: “{mantra}”\n\n🌿 Healthy-living tip: {tip}\n\nHow are you feeling today? You can reply here.",
}


def api(method, **params):
    url = f"https://api.telegram.org/bot{TOKEN}/{method}"
    body = urllib.parse.urlencode(params).encode()
    with urllib.request.urlopen(urllib.request.Request(url, data=body), timeout=40) as r:
        return json.load(r)


def say(chat_id, text):
    try:
        api("sendMessage", chat_id=chat_id, text=text, disable_web_page_preview="true")
        return True
    except Exception as exc:
        print("No se pudo enviar a un usuario:", exc)
        return False


def load_state():
    try:
        with open(STATE, encoding="utf-8") as f:
            return json.load(f)
    except Exception:
        return {"offset": 0, "users": {}}


def save_state(state):
    os.makedirs(STATE_DIR, exist_ok=True)
    with open(STATE, "w", encoding="utf-8") as f:
        json.dump(state, f, ensure_ascii=False)


def write_public_stats(state):
    """Solo números, sin datos personales: para el panel de administración."""
    users = state["users"]
    active = [u for u in users.values() if u.get("active")]
    stats = {
        "updated": dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%d %H:%M UTC"),
        "active_users": len(active),
        "spanish": sum(1 for u in active if u.get("lang") == "es"),
        "english": sum(1 for u in active if u.get("lang") == "en"),
        "messages_today": state.get("messages_today", 0),
    }
    with open(os.path.join(brain.DATA, "telegram_stats.json"), "w", encoding="utf-8") as f:
        json.dump(stats, f, ensure_ascii=False, indent=2)
        f.write("\n")


def handle(state, msg):
    chat = msg.get("chat", {})
    if chat.get("type") != "private":
        return
    chat_id = str(chat["id"])
    frm = msg.get("from", {})
    users = state["users"]
    user = users.get(chat_id) or {
        "name": (frm.get("first_name") or "").strip()[:40] or "amigo",
        "lang": "en" if (frm.get("language_code") or "es")[:2] != "es" else "es",
        "joined": dt.date.today().isoformat(),
        "active": True,
    }
    users[chat_id] = user
    lang = user["lang"]
    text = (msg.get("text") or "").strip()
    cmd = text.split()[0].lower() if text.startswith("/") else ""

    if cmd == "/start":
        user["active"] = True
        say(chat_id, WELCOME[lang].format(name=user["name"]))
    elif cmd == "/stop":
        user["active"] = False
        say(chat_id, BYE[lang])
    elif cmd == "/mantra":
        say(chat_id, "🧘 " + brain.mantra(lang))
    elif cmd in ("/ayuda", "/help"):
        title = "☎️ Teléfonos de ayuda gratuitos:" if lang == "es" else "☎️ Free helplines:"
        say(chat_id, title + "\n\n" + brain.lines_text(lang))
    elif cmd == "/english":
        user["lang"] = "en"
        say(chat_id, "Okay, I'll talk to you in English from now on. 💚")
    elif cmd in ("/espanol", "/español"):
        user["lang"] = "es"
        say(chat_id, "Perfecto, a partir de ahora te hablo en español. 💚")
    elif text:
        answer, _ = brain.reply(text, lang)
        say(chat_id, answer)
    user["last_seen"] = dt.date.today().isoformat()
    state["messages_today"] = state.get("messages_today", 0) + 1


def poll(state):
    res = api("getUpdates", offset=state.get("offset", 0), timeout=0, allowed_updates='["message"]')
    for upd in res.get("result", []):
        state["offset"] = upd["update_id"] + 1
        if "message" in upd:
            try:
                handle(state, upd["message"])
            except Exception as exc:
                print("Error con un mensaje:", exc)


def daily(state):
    today = brain.load("today.json", {}) or {}
    pill = (today.get("pill") or {})
    seed = dt.date.today().toordinal()
    sent = 0
    for chat_id, user in state["users"].items():
        if not user.get("active"):
            continue
        lang = user.get("lang", "es")
        text = MORNING[lang].format(
            name=user.get("name", ""),
            pill=pill.get(lang, ""),
            mantra=brain.mantra(lang, seed + hash(chat_id) % 1000),
            tip=brain.tip(lang, seed),
        )
        if say(chat_id, text):
            sent += 1
    state["messages_today"] = 0
    print("Mensajes diarios enviados:", sent)


PAUSA = (
    "🌅 Aurora Alma\n\n"
    "Si estás en peligro ahora, llama ya:\n"
    "🇺🇸 988 (llamada o SMS, también en español) · 🇪🇸 024 · 🚨 Emergencias 112 / 911\n\n"
    "El chat de Aurora en Telegram está en pausa mientras lo mejoramos. "
    "Puedes hablar con Aurora gratis y sin registro en https://auroraalma.com\n\n"
    "— — —\n\n"
    "If you are in danger right now, call now:\n"
    "🇺🇸 988 (call or text) · 🇪🇸 024 · 🚨 Emergency 112 / 911\n\n"
    "Aurora's Telegram chat is paused while we improve it. "
    "You can talk to Aurora for free, no sign-up, at https://auroraalma.com/?lang=en\n\n"
    "Aurora es una asistente automática, no un servicio médico. · Aurora is an automatic assistant, not a medical service."
)


def contestador_seguro():
    """Bot CERRADO: a cada mensaje privado contesta con los teléfonos de crisis y la web.
    No guarda nada: ni nombres, ni mensajes, ni identificadores. Solo confirma a Telegram
    los mensajes ya contestados para no repetirlos."""
    res = api("getUpdates", timeout=0, allowed_updates='["message"]')
    ups = res.get("result", []) if isinstance(res, dict) else []
    vistos = set()
    for upd in ups:
        chat = (upd.get("message") or {}).get("chat") or {}
        if chat.get("type") == "private" and chat.get("id") not in vistos:
            vistos.add(chat.get("id"))
            say(str(chat["id"]), PAUSA)
    if ups:
        api("getUpdates", offset=ups[-1]["update_id"] + 1, timeout=0, limit=1)
    print(f"Contestador seguro: {len(vistos)} personas recibieron los teléfonos de ayuda (no se guarda ningún dato).")


def main():
    # SEGURIDAD: el bot personal NO se abre al público hasta pasar la revisión de seguridad
    # y con permiso expreso del dueño. Además, los datos de los usuarios solo pueden guardarse
    # en un almacenamiento privado (nunca en GitHub, tampoco en su caché).
    abierto = os.environ.get("AURORA_TELEGRAM_ABIERTO", "").strip().lower() == "si"
    almacen = os.environ.get("AURORA_ALMACEN_PRIVADO", "").strip()
    if not abierto or not almacen or "--daily" in sys.argv:
        if not TOKEN:
            print("Telegram sin configurar (falta TELEGRAM_BOT_TOKEN). No se hace nada.")
            return
        if "--daily" in sys.argv:
            print("Saludo diario apagado mientras el chat esté cerrado.")
            return
        contestador_seguro()
        return
    if not TOKEN:
        print("Telegram sin configurar todavía (falta TELEGRAM_BOT_TOKEN). No se hace nada.")
        return
    state = load_state()
    state.setdefault("users", {})
    try:
        poll(state)
        if "--daily" in sys.argv:
            daily(state)
    finally:
        save_state(state)
        write_public_stats(state)


if __name__ == "__main__":
    main()
