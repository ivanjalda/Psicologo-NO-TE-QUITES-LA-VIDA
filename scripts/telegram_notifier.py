#!/usr/bin/env python3
"""Envía la píldora del día al canal de Telegram.

Necesita dos secretos en GitHub (Settings > Secrets and variables > Actions):
  TELEGRAM_BOT_TOKEN  -> el token del bot
  TELEGRAM_CHAT_ID    -> el canal, por ejemplo @notequiteslavida
Opcional: TELEGRAM_CHAT_ID_EN para un canal en inglés.
Si faltan, no hace nada y no da error.
"""
import json
import os
import urllib.parse
import urllib.request

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def send(token, chat_id, text):
    url = f"https://api.telegram.org/bot{token}/sendMessage"
    body = urllib.parse.urlencode({"chat_id": chat_id, "text": text, "disable_web_page_preview": "false"}).encode()
    with urllib.request.urlopen(urllib.request.Request(url, data=body), timeout=30) as r:
        return json.load(r).get("ok", False)


def main():
    token = os.environ.get("TELEGRAM_BOT_TOKEN", "").strip()
    chat_es = os.environ.get("TELEGRAM_CHAT_ID", "").strip()
    chat_en = os.environ.get("TELEGRAM_CHAT_ID_EN", "").strip()
    if not token or not chat_es:
        print("Telegram todavía sin configurar: no se envía nada.")
        return
    with open(os.path.join(ROOT, "data", "social_today.json"), encoding="utf-8") as f:
        post = json.load(f)
    head_es = "🌱 Píldora de fortaleza diaria\n\n"
    head_en = "🌱 Daily strength pill\n\n"
    help_es = "\n\n☎️ España 024 · México 800 911 2000 · EE. UU. 988 · Más países en la web."
    help_en = "\n\n☎️ US 988 · Spain 024 · Mexico 800 911 2000 · More countries on the site."
    try:
        print("Español:", send(token, chat_es, head_es + post["es"] + help_es))
        if chat_en:
            print("Inglés:", send(token, chat_en, head_en + post["en"] + help_en))
    except Exception as exc:
        print("No se pudo enviar a Telegram:", exc)


if __name__ == "__main__":
    main()
