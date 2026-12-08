#!/usr/bin/env python3
"""Genera las páginas de búsqueda (captación) de Aurora Alma en inglés y español.

Usa SOLO el contenido real que ya está en data/ (temas con su fuente oficial, hábitos y teléfonos).
Cada página: teléfonos de crisis fijos arriba, aviso de que no es un servicio médico, enlace a Aurora
y a las herramientas gratis, versión en el otro idioma y datos para Google.
También escribe sitemap-guias.xml (referenciado en robots.txt).
"""
import datetime as dt
import html
import json
import os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SITE = "https://auroraalma.com"


def load(name):
    with open(os.path.join(ROOT, "data", name), encoding="utf-8") as f:
        return json.load(f)


LEARN = {t["id"]: t for t in load("learn.json")["topics"]}
PROT = {p["id"]: p for p in load("natural_protocols.json")["protocols"]}
LINES = load("crisis_lines.json")["lines"]

# slug_en, slug_es, tema, hábito relacionado
PAGES = [
    ("anxiety-relief", "ansiedad", "ansiedad", "respiracion"),
    ("stress-relief", "estres", "estres", "sol"),
    ("cant-sleep", "no-puedo-dormir", "insomnio", "sueno"),
    ("feeling-down", "tristeza", "depresion", "movimiento"),
    ("grief-support", "duelo", "duelo", "movimiento"),
    ("help-someone-in-crisis", "ayudar-a-alguien", "senales", None),
    ("therapist-or-psychiatrist", "psicologo-o-psiquiatra", "psiquiatria", None),
]

T = {
    "en": {
        "lang": "en", "other": "es", "sos": "In danger right now? Free, 24/7:", "all": "All countries",
        "talk": "💬 Talk to Aurora (free)", "tools": "🌬️ Calm down in 2 minutes", "helps": "What usually helps",
        "habit": "A simple habit that helps", "source": "Source", "home": "Home", "guides": "Free guides",
        "disc": "Aurora Alma is not a medical service: it does not diagnose or prescribe and does not replace a health professional. Aurora is an automatic assistant, not a person. If you are in danger, call or text 988 (US) or call 911 now.",
        "crisis_title": "Free crisis hotlines, 24/7", "crisis_lead": "If you are thinking about suicide or are in crisis, talk to a person now. It is free and confidential.",
        "faq": [("Is Aurora Alma free?", "Yes. Aurora, the tools and the helplines are free, and emergency help will always be free."),
                ("Is Aurora a therapist?", "No. Aurora is an automatic wellbeing assistant. It does not diagnose or prescribe and it tells you so. If you are in danger it shows you how to reach a person right away."),
                ("Is my conversation saved?", "No. Conversations with Aurora never leave your device and are not saved.")],
        "other_label": "Español", "guides_lead": "Clear, free guides for hard moments, with official sources. Not a substitute for a professional.",
    },
    "es": {
        "lang": "es", "other": "en", "sos": "¿En peligro ahora? Gratis, 24 h:", "all": "Todos los países",
        "talk": "💬 Habla con Aurora (gratis)", "tools": "🌬️ Calmarme en 2 minutos", "helps": "Lo que suele ayudar",
        "habit": "Un hábito sencillo que ayuda", "source": "Fuente", "home": "Inicio", "guides": "Guías gratis",
        "disc": "Aurora Alma no es un servicio médico: no diagnostica ni receta y no sustituye a un profesional sanitario. Aurora es un asistente automático, no una persona. Si estás en peligro, llama ahora al 988 (EE. UU., pulsa 2 para español), al 024 (España) o a emergencias (911 / 112).",
        "crisis_title": "Teléfonos de crisis gratis, 24 horas", "crisis_lead": "Si estás pensando en el suicidio o estás en crisis, habla ahora con una persona. Es gratis y confidencial.",
        "faq": [("¿Aurora Alma es gratis?", "Sí. Aurora, las herramientas y los teléfonos de ayuda son gratis, y la ayuda de emergencia siempre lo será."),
                ("¿Aurora es un psicólogo?", "No. Aurora es un asistente automático de bienestar. No diagnostica ni receta, y lo dice. Si estás en peligro, te muestra al momento cómo hablar con una persona."),
                ("¿Se guarda mi conversación?", "No. Las conversaciones con Aurora no salen de tu dispositivo y no se guardan.")],
        "other_label": "English", "guides_lead": "Guías claras y gratis para los momentos difíciles, con fuentes oficiales. No sustituyen a un profesional.",
    },
}

SOS = {
    "en": [("🇺🇸 988", "tel:988"), ("💬 Text 988", "sms:988"), ("🚨 911", "tel:911"), ("🇪🇸 024", "tel:024"), ("🚨 112", "tel:112")],
    "es": [("🇺🇸 988", "tel:988"), ("🇪🇸 024", "tel:024"), ("🇲🇽 800 911 2000", "tel:8009112000"), ("🚨 911", "tel:911"), ("🚨 112", "tel:112")],
}

CSS = """*{box-sizing:border-box;margin:0;padding:0}body{font-family:system-ui,-apple-system,"Segoe UI",Roboto,Helvetica,Arial,sans-serif;background:#0b111c;color:#eef3fa;line-height:1.6}
a{color:#6ee7c8}.w{width:100%;padding:0 clamp(16px,4vw,56px)}
.sos{position:sticky;top:0;z-index:90;background:linear-gradient(90deg,#450a1a,#2a133d);border-bottom:1px solid #701a33}
.sos .w{display:flex;gap:10px;align-items:center;justify-content:center;flex-wrap:wrap;padding-top:8px;padding-bottom:8px}
.sos b{color:#fecdd3;font-size:.95rem}.sos a{color:#fff;font-weight:700;text-decoration:none;background:#ffffff18;border:1px solid #ffffff33;padding:4px 12px;border-radius:99px}
header .w{display:flex;justify-content:space-between;align-items:center;gap:14px;padding-top:14px;padding-bottom:14px;border-bottom:1px solid #24364f}
.brand{display:flex;align-items:center;gap:10px;color:#eef3fa;text-decoration:none;font-weight:800}.brand img{width:40px;height:40px}
main .w{padding-top:clamp(24px,4vw,56px);padding-bottom:40px}
h1{font-size:clamp(2rem,5vw,3.6rem);line-height:1.1;margin-bottom:14px}h2{font-size:clamp(1.3rem,2.5vw,1.9rem);margin:30px 0 12px}
.lead{color:#c9d5e6;font-size:clamp(1.05rem,1.6vw,1.25rem);max-width:80ch}
.grid{display:grid;gap:18px;grid-template-columns:repeat(auto-fit,minmax(300px,1fr));margin-top:22px}
.card{background:#132034;border:1px solid #24364f;border-radius:18px;padding:22px}.card li{margin:6px 0 6px 18px;color:#c9d5e6}
.btns{display:flex;flex-wrap:wrap;gap:12px;margin-top:22px}.btn{display:inline-block;padding:13px 20px;border-radius:14px;font-weight:800;text-decoration:none}
.btn.a{background:linear-gradient(90deg,#6ee7c8,#22b38f);color:#04120d}.btn.b{background:#182841;border:1px solid #24364f;color:#eef3fa}.btn.c{background:linear-gradient(90deg,#ffd27a,#f29a4a);color:#2a1400}
.note{margin-top:28px;background:#ffd27a12;border:1px solid #ffd27a44;color:#ffe7b5;border-radius:14px;padding:14px 18px}
.lines{display:grid;gap:14px;grid-template-columns:repeat(auto-fit,minmax(240px,1fr));margin-top:16px}.lines .card b{display:block}.lines a.t{font-size:1.4rem;font-weight:900;color:#ffd27a;text-decoration:none}
.small{color:#9fb0c8;font-size:.9rem}footer{border-top:1px solid #24364f;margin-top:30px}footer .w{padding-top:20px;padding-bottom:30px;color:#9fb0c8;font-size:.9rem}
@media(max-width:700px){.sos .w{flex-wrap:nowrap;overflow-x:auto;justify-content:flex-start;scrollbar-width:none}.sos .w>*{flex-shrink:0}.sos b{display:none}}"""


def esc(x):
    return html.escape(str(x), quote=True)


def lines_html(lang):
    order = sorted(LINES, key=lambda x: 0 if x["tel"] == "988" else (1 if lang == "es" and x["tel"] == "024" else 2))
    out = []
    for x in order:
        country = x["country_en"] if lang == "en" else x["country"]
        name = x.get("name_en", x["name"]) if lang == "en" else x["name"]
        phone = x.get("phone_en", x["phone"]) if lang == "en" else x["phone"]
        hours = x["hours_en"] if lang == "en" else x["hours_es"]
        em = "Emergency" if lang == "en" else "Emergencias"
        out.append(f'<div class="card"><b>{x["flag"]} {esc(country)}</b><a class="t" href="tel:{esc(x["tel"])}">{esc(phone)}</a>'
                   f'<p>{esc(name)}</p><p class="small">{esc(hours)}</p><p class="small">{em}: <a href="tel:{esc(x["emergency"])}">{esc(x["emergency"])}</a></p></div>')
    return "".join(out)


def page(lang, slug, alt_slug, title, desc, body, faq=True):
    t = T[lang]
    url = f"{SITE}/{lang}/{slug}.html" if slug else f"{SITE}/{lang}/"
    alt = f"{SITE}/{t['other']}/{alt_slug}.html" if alt_slug else f"{SITE}/{t['other']}/"
    en_url, es_url = (url, alt) if lang == "en" else (alt, url)
    sos = "".join(f'<a href="{h}">{esc(l)}</a>' for l, h in SOS[lang])
    ld = [{"@type": "WebPage", "name": title, "description": desc, "url": url, "inLanguage": lang,
           "publisher": {"@type": "Organization", "name": "Aurora Alma", "url": SITE + "/", "logo": SITE + "/assets/logo.svg",
                         "parentOrganization": {"@type": "Organization", "name": "Community16 LLC"}}}]
    if faq:
        ld.append({"@type": "FAQPage", "mainEntity": [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in t["faq"]]})
    faq_html = "".join(f'<div class="card"><b>{esc(q)}</b><p>{esc(a)}</p></div>' for q, a in t["faq"]) if faq else ""
    return f"""<!DOCTYPE html>
<html lang="{lang}">
<head>
<meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>{esc(title)} · Aurora Alma</title>
<meta name="description" content="{esc(desc)}">
<link rel="canonical" href="{url}">
<link rel="alternate" hreflang="en" href="{en_url}"><link rel="alternate" hreflang="es" href="{es_url}"><link rel="alternate" hreflang="x-default" href="{en_url}">
<link rel="icon" href="/assets/logo.svg" type="image/svg+xml">
<meta property="og:type" content="article"><meta property="og:title" content="{esc(title)}"><meta property="og:description" content="{esc(desc)}">
<meta property="og:url" content="{url}"><meta property="og:image" content="{SITE}/assets/social-card.svg"><meta name="theme-color" content="#0b111c">
<script type="application/ld+json">{json.dumps({"@context": "https://schema.org", "@graph": ld}, ensure_ascii=False)}</script>
<style>{CSS}</style>
</head>
<body>
<div class="sos"><div class="w"><b>{esc(t['sos'])}</b>{sos}<a href="/{lang}/{'crisis-hotlines' if lang == 'en' else 'telefonos-de-crisis'}.html">{esc(t['all'])}</a></div></div>
<header><div class="w"><a class="brand" href="/?lang={lang}"><img src="/assets/logo.svg" alt="">AURORA ALMA</a>
<nav><a href="/{lang}/">{esc(t['guides'])}</a> · <a href="{alt}" hreflang="{t['other']}">{esc(t['other_label'])}</a></nav></div></header>
<main><div class="w">
{body}
<div class="btns"><a class="btn a" href="/?lang={lang}#asistente">{esc(t['talk'])}</a><a class="btn b" href="/?lang={lang}#herramientas">{esc(t['tools'])}</a></div>
{('<h2>FAQ</h2><div class="grid">' + faq_html + '</div>') if faq else ''}
<p class="note">{esc(t['disc'])}</p>
</div></main>
<footer><div class="w">© {dt.date.today().year} Community16 LLC · Albuquerque, NM, USA · <a href="mailto:info@auroraalma.com">info@auroraalma.com</a> · <a href="/?lang={lang}">{esc(t['home'])}</a></div></footer>
</body>
</html>
"""


def write(path, content):
    full = os.path.join(ROOT, path)
    os.makedirs(os.path.dirname(full), exist_ok=True)
    with open(full, "w", encoding="utf-8") as f:
        f.write(content)


def main():
    urls = []
    for lang in ("en", "es"):
        t = T[lang]
        cards = []
        for slug_en, slug_es, topic, habit in PAGES:
            slug, alt = (slug_en, slug_es) if lang == "en" else (slug_es, slug_en)
            x = LEARN[topic]
            title = x["title_" + lang]
            summary = x["summary_" + lang]
            helps = "".join(f"<li>{esc(h)}</li>" for h in x["help_" + lang])
            body = (f"<h1>{esc(title)}</h1><p class='lead'>{esc(summary)}</p>"
                    f"<div class='grid'><div class='card'><h2 style='margin-top:0'>{esc(t['helps'])}</h2><ul>{helps}</ul>"
                    f"<p class='small'>{esc(t['source'])}: <a href='{esc(x['source'])}' rel='noopener'>{esc(x['source'].split('/')[2])}</a></p></div>")
            if habit and habit in PROT:
                p = PROT[habit]
                steps = "".join(f"<li>{esc(s)}</li>" for s in p["steps_" + lang])
                body += f"<div class='card'><h2 style='margin-top:0'>{p['icon']} {esc(t['habit'])}: {esc(p['title_' + lang])}</h2><ul>{steps}</ul></div>"
            body += "</div>"
            desc = summary[:155]
            write(f"{lang}/{slug}.html", page(lang, slug, alt, title, desc, body))
            urls.append(f"{SITE}/{lang}/{slug}.html")
            cards.append(f"<a class='card' style='text-decoration:none;color:inherit' href='/{lang}/{slug}.html'><b>{x['icon']} {esc(title)}</b><p class='small'>{esc(summary[:120])}…</p></a>")
        # Teléfonos de crisis
        cs, ca = ("crisis-hotlines", "telefonos-de-crisis") if lang == "en" else ("telefonos-de-crisis", "crisis-hotlines")
        body = f"<h1>{esc(t['crisis_title'])}</h1><p class='lead'>{esc(t['crisis_lead'])}</p><div class='lines'>{lines_html(lang)}</div>"
        write(f"{lang}/{cs}.html", page(lang, cs, ca, t["crisis_title"], t["crisis_lead"], body))
        urls.append(f"{SITE}/{lang}/{cs}.html")
        cards.insert(0, f"<a class='card' style='text-decoration:none;color:inherit' href='/{lang}/{cs}.html'><b>☎️ {esc(t['crisis_title'])}</b><p class='small'>{esc(t['crisis_lead'])}</p></a>")
        # 988 en español (solo en la versión española: comunidad hispana de EE. UU.)
        if lang == "es":
            body = ("<h1>988 en español: ayuda gratis las 24 horas en EE. UU.</h1>"
                    "<p class='lead'>Si vives en Estados Unidos y estás pasando por una crisis, puedes hablar con una persona que habla español. Es gratis y confidencial, y no hace falta hablar inglés.</p>"
                    "<div class='grid'>"
                    "<div class='card'><h2 style='margin-top:0'>📞 Llamar</h2><p>Marca <b>988</b> y luego pulsa <b>2</b> para hablar con un consejero en español.</p><div class='btns'><a class='btn c' href='tel:988'>Llamar al 988</a></div></div>"
                    "<div class='card'><h2 style='margin-top:0'>💬 Mensaje de texto</h2><p>Envía la palabra <b>AYUDA</b> al <b>988</b> para escribir con alguien en español.</p><div class='btns'><a class='btn c' href='sms:988?body=AYUDA'>Enviar «AYUDA» al 988</a></div></div>"
                    "<div class='card'><h2 style='margin-top:0'>💻 Chat</h2><p>Puedes chatear en español desde la web oficial de la línea 988.</p><div class='btns'><a class='btn b' href='https://988lifeline.org/es/' rel='noopener'>Abrir el chat oficial</a></div></div>"
                    "</div>"
                    "<div class='card' style='margin-top:18px'><h2 style='margin-top:0'>Lo que conviene saber</h2><ul>"
                    "<li>El 988 no es la policía y no es lo mismo que llamar al 911.</li>"
                    "<li>No hace falta estar pensando en el suicidio: también es para ansiedad muy fuerte, angustia o cuando sientes que la situación te supera.</li>"
                    "<li>Si hay un peligro inmediato para tu vida o la de otra persona, llama al 911.</li></ul>"
                    "<p class='small'>Fuente: <a href='https://988lifeline.org/get-help/' rel='noopener'>988lifeline.org</a></p></div>")
            write("es/988-en-espanol.html", page("es", "988-en-espanol", "crisis-hotlines", "988 en español: llamar, escribir o chatear gratis",
                                                 "Cómo usar la línea 988 en español en EE. UU.: marca 988 y pulsa 2, o envía AYUDA al 988. Gratis, confidencial y 24 horas.", body))
            urls.append(f"{SITE}/es/988-en-espanol.html")
            cards.insert(1, "<a class='card' style='text-decoration:none;color:inherit' href='/es/988-en-espanol.html'><b>🇺🇸 988 en español</b><p class='small'>Marca 988 y pulsa 2, o envía AYUDA al 988. Gratis y 24 horas.</p></a>")
        # Índice de guías
        body = f"<h1>{esc(t['guides'])}</h1><p class='lead'>{esc(t['guides_lead'])}</p><div class='grid'>{''.join(cards)}</div>"
        write(f"{lang}/index.html", page(lang, "", "", t["guides"], t["guides_lead"], body, faq=True))
        urls.append(f"{SITE}/{lang}/")
    today = dt.date.today().isoformat()
    xml = '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
    xml += "".join(f"  <url><loc>{u}</loc><lastmod>{today}</lastmod><changefreq>weekly</changefreq><priority>0.8</priority></url>\n" for u in urls)
    xml += "</urlset>\n"
    write("sitemap-guias.xml", xml)
    print(f"Páginas de captación: {len(urls)} (inglés y español)")


if __name__ == "__main__":
    main()
