# Aurora Alma

**Siempre hay un nuevo amanecer.** / *There is always a new dawn.*

Web gratuita de bienestar emocional (https://auroraalma.com) en español e inglés, con **Aurora**, una asistente automática que acompaña en todas las secciones (Telegram personal: preparado y cerrado hasta permiso del dueño).

- Web: https://auroraalma.com/
- Propietario: Community16 LLC (Albuquerque, Nuevo México, EE. UU.)
- Contacto: info@auroraalma.com

## Motores automáticos

| Motor | Cuándo | Qué hace |
|---|---|---|
| Mantenimiento (`scripts/maintenance_engine.py`) | Cada día, dos veces | Busca errores y los corrige solo, recuperando la última versión buena |
| Mejora diaria (`scripts/improvement_engine.py`) | Cada día | Añade mantras y consejos nuevos (con Gemini) y elige el tema destacado |
| Contenido, redes y Google (`scripts/mind_hub_engine.py`) | Cada día | Píldora y mantra del día, publicación para redes, mapa del sitio y panel |
| Aurora en Telegram (`scripts/telegram_bot.py`) | Cada 10 minutos y cada mañana | Contesta a cada persona y la saluda por su nombre cada día |

## Claves (Settings → Secrets and variables → Actions)

- `TELEGRAM_BOT_TOKEN`: el token del bot de Aurora (se crea con @BotFather).
- `GEMINI_API_KEY`: clave gratuita de Google AI Studio para la mejora diaria.

## Aviso

Aurora es una asistente automática. No es una persona ni un profesional sanitario. Si estás en peligro, llama al número de emergencias de tu país.

## Seguridad (prioridad absoluta)

- Teléfonos de crisis siempre visibles arriba en todas las pantallas: 988 (EE. UU.), 024 (España), 112 y 911.
- Si alguien escribe algo de riesgo, Aurora muestra al momento botones para llamar o escribir a una persona, antes de cualquier otra cosa.
- Aurora es un asistente automático: no es una persona, no diagnostica y no receta.
- Las conversaciones no se guardan. «Mi espacio» solo se guarda en el dispositivo del usuario y solo si lo acepta; se puede borrar con un botón.
- El chat diario con memoria y Telegram personal están preparados pero **cerrados** (ver `docs/CHAT-DIARIO.md`).
- El motor de mantenimiento restaura la última versión segura si falta un teléfono de crisis o aparece una frase peligrosa.
