#!/usr/bin/env python3
"""Motor de mantenimiento: busca errores y los corrige solo.

Qué revisa cada día:
  1. Que existan todos los archivos importantes. Si falta uno, lo recupera del historial.
  2. Que todos los JSON se puedan leer. Si uno está roto, recupera la última versión buena.
  3. Que la web (index.html) tenga sus piezas clave. Si no, recupera la última versión buena.
  4. Que haya teléfonos de ayuda completos.
  5. Que los enlaces externos de las fuentes respondan (los rotos se avisan en el panel).
Guarda lo que ha hecho en data/maintenance_log.json.
"""
import datetime as dt
import json
import re
import os
import subprocess
import urllib.request

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA = os.path.join(ROOT, "data")

REQUIRED_FILES = [
    "index.html", "assets/logo.svg", "robots.txt",
    "data/crisis_lines.json", "data/learn.json", "data/natural_protocols.json",
    "data/books_library.json", "data/success_stories.json", "data/daily_pills.json", "data/mantras.json", "data/reflections.json",
]
JSON_LISTS = {
    "data/crisis_lines.json": "lines", "data/learn.json": "topics", "data/natural_protocols.json": "protocols",
    "data/books_library.json": "books", "data/success_stories.json": "stories",
    "data/daily_pills.json": "pills", "data/mantras.json": "mantras", "data/reflections.json": "reflections",
}
INDEX_MARKERS = ["setLang", "crisis_lines", "Aurora", "openLines", "auroraFab"]
# Seguridad (Aurora Alma): estas piezas tienen que estar SIEMPRE en la web.
SAFETY_MARKERS = ['class="sos"', 'href="tel:988"', 'href="tel:024"', 'href="tel:112"', 'href="tel:911"',
                  "CRISIS_REGEX", "URGENT_REGEX", "showCrisis", "no es una persona", "not a person"]
# Frases que nunca deben aparecer (promesas, diagnósticos o consejos peligrosos).
UNSAFE_PHRASES = ["prométeme", "promise me", "no puede matarte", "cannot kill you", "can't kill you",
                  "te diagnostico", "tu diagnóstico es", "your diagnosis is", "toma esta dosis", "take this dose"]


def git(*args):
    return subprocess.run(["git", *args], cwd=ROOT, capture_output=True, text=True)


def valid_json(text, key=None):
    try:
        obj = json.loads(text)
    except Exception:
        return False
    if key is None:
        return True
    items = obj.get(key)
    if not isinstance(items, list):
        return False
    return key == "stories" or len(items) > 0


def safety_problems(text):
    low = text.lower()
    missing = [m for m in SAFETY_MARKERS if m not in text]
    unsafe = [p for p in UNSAFE_PHRASES if p in low]
    return missing, unsafe


def js_errors(text):
    """Comprueba con Node que los programas de la portada no tienen errores de sintaxis.
    Un error así para el chat y la detección de crisis (pasó el 14/12/2026).
    Devuelve None si Node no está instalado (entonces no bloquea)."""
    import shutil
    import subprocess
    import tempfile
    node = shutil.which("node")
    if not node:
        return None
    bloques = [b for b in re.findall(r"(?is)<script(?![^>]*\bsrc=)(?![^>]*application/ld\+json)[^>]*>(.*?)</script>", text) if b.strip()]
    errores = 0
    for b in bloques:
        with tempfile.NamedTemporaryFile("w", suffix=".js", delete=False, encoding="utf-8") as f:
            f.write(b)
            ruta = f.name
        try:
            if subprocess.run([node, "--check", ruta], capture_output=True, timeout=30).returncode != 0:
                errores += 1
        finally:
            os.unlink(ruta)
    return errores


def valid_index(text):
    missing, unsafe = safety_problems(text)
    return (all(m in text for m in INDEX_MARKERS) and text.strip().endswith("</html>")
            and not missing and not unsafe and not js_errors(text))


def restore(path, check):
    """Busca hacia atrás en el historial la última versión que pasa la comprobación."""
    log = git("log", "--format=%H", "-n", "40", "--", path).stdout.split()
    for sha in log:
        old = git("show", f"{sha}:{path}")
        if old.returncode == 0 and check(old.stdout):
            with open(os.path.join(ROOT, path), "w", encoding="utf-8") as f:
                f.write(old.stdout)
            return sha[:7]
    return None


def check_links():
    broken = []
    try:
        with open(os.path.join(DATA, "learn.json"), encoding="utf-8") as f:
            urls = [t["source"] for t in json.load(f)["topics"]]
        with open(os.path.join(DATA, "crisis_lines.json"), encoding="utf-8") as f:
            urls += [x["source"] for x in json.load(f)["lines"]]
    except Exception:
        return broken
    for url in sorted(set(urls)):
        try:
            req = urllib.request.Request(url, method="GET", headers={"User-Agent": "Mozilla/5.0 (AuroraAlma maintenance)"})
            with urllib.request.urlopen(req, timeout=20) as r:
                if r.status >= 400:
                    broken.append(url)
        except urllib.error.HTTPError as e:
            if e.code in (404, 410):
                broken.append(url)
        except Exception:
            pass  # sin conexión o bloqueo temporal: no es un error de la web
    return broken


def main():
    fixed, warnings = [], []

    for path in REQUIRED_FILES:
        if not os.path.exists(os.path.join(ROOT, path)):
            sha = restore(path, lambda t: len(t) > 0)
            (fixed if sha else warnings).append(f"{path}: {'recuperado (' + sha + ')' if sha else 'falta y no se pudo recuperar'}")

    for path, key in JSON_LISTS.items():
        full = os.path.join(ROOT, path)
        if not os.path.exists(full):
            continue
        with open(full, encoding="utf-8") as f:
            text = f.read()
        if not valid_json(text, key):
            sha = restore(path, lambda t, k=key: valid_json(t, k))
            (fixed if sha else warnings).append(f"{path}: {'estaba roto, restaurado (' + sha + ')' if sha else 'roto y sin copia buena'}")

    index = os.path.join(ROOT, "index.html")
    if os.path.exists(index):
        with open(index, encoding="utf-8") as f:
            if not valid_index(f.read()):
                sha = restore("index.html", valid_index)
                (fixed if sha else warnings).append(f"index.html: {'incompleto, restaurado (' + sha + ')' if sha else 'incompleto y sin copia buena'}")

    if os.path.exists(index):
        with open(index, encoding="utf-8") as f:
            missing, unsafe = safety_problems(f.read())
        for m in missing:
            warnings.append(f"SEGURIDAD: falta en la web «{m}»")
        for u in unsafe:
            warnings.append(f"SEGURIDAD: frase no permitida en la web «{u}»")

    try:
        with open(os.path.join(DATA, "crisis_lines.json"), encoding="utf-8") as f:
            lines = json.load(f)["lines"]
        tels = {x.get("tel") for x in lines}
        for must in ("988", "024"):
            if must not in tels:
                warnings.append(f"SEGURIDAD: falta la línea de crisis {must}")
        bad = [x.get("country", "?") for x in lines if not x.get("phone") or not x.get("tel")]
        if bad:
            warnings.append("Teléfonos incompletos: " + ", ".join(bad))
    except Exception:
        pass

    broken = check_links()
    for url in broken:
        warnings.append(f"Enlace de fuente caído: {url}")

    log = {
        "updated": dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%d %H:%M UTC"),
        "ok": not warnings,
        "fixed": fixed,
        "warnings": warnings,
    }
    history = []
    try:
        with open(os.path.join(DATA, "maintenance_log.json"), encoding="utf-8") as f:
            history = json.load(f).get("history", [])
    except Exception:
        pass
    history.append({"date": dt.date.today().isoformat(), "fixed": len(fixed), "warnings": len(warnings)})
    log["history"] = history[-30:]
    with open(os.path.join(DATA, "maintenance_log.json"), "w", encoding="utf-8") as f:
        json.dump(log, f, ensure_ascii=False, indent=2)
        f.write("\n")

    print(f"Mantenimiento: {len(fixed)} arreglos, {len(warnings)} avisos")
    for x in fixed + warnings:
        print(" -", x)


if __name__ == "__main__":
    main()
