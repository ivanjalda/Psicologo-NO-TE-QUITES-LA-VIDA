#!/usr/bin/env python3
"""Avisa a Bing (y a los buscadores que usan IndexNow) de las páginas de auroraalma.com.

Es gratis y no necesita cuenta: la clave pública está en la raíz de la web (<clave>.txt).
Lee las direcciones de sitemap.xml y sitemap-guias.xml.
"""
import glob
import json
import os
import re
import urllib.request

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
HOST = "auroraalma.com"


def main():
    claves = [os.path.basename(p)[:-4] for p in glob.glob(os.path.join(ROOT, "*.txt"))
              if re.fullmatch(r"[0-9a-f]{32}", os.path.basename(p)[:-4])]
    if not claves:
        print("No hay clave de IndexNow en la web.")
        return
    clave = claves[0]
    urls = []
    for sm in ("sitemap.xml", "sitemap-guias.xml"):
        try:
            with open(os.path.join(ROOT, sm), encoding="utf-8") as f:
                urls += re.findall(r"<loc>(.*?)</loc>", f.read())
        except FileNotFoundError:
            pass
    urls = sorted({u.replace("https://ivanjalda.github.io/Psicologo-NO-TE-QUITES-LA-VIDA/", f"https://{HOST}/") for u in urls})
    if not urls:
        print("No hay direcciones que avisar.")
        return
    body = json.dumps({"host": HOST, "key": clave, "keyLocation": f"https://{HOST}/{clave}.txt", "urlList": urls}).encode()
    req = urllib.request.Request("https://api.indexnow.org/indexnow", data=body,
                                 headers={"Content-Type": "application/json; charset=utf-8"})
    try:
        with urllib.request.urlopen(req, timeout=30) as r:
            print(f"IndexNow (Bing): {len(urls)} páginas avisadas · respuesta {r.status}")
    except Exception as exc:
        print("IndexNow no respondió hoy:", exc)


if __name__ == "__main__":
    main()
