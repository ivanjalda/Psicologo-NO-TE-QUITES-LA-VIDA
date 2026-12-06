# Chat diario de Aurora con memoria — PREPARADO, NO ABIERTO

Estado: **cerrado al público**. Solo se abre con el permiso expreso del dueño y después de pasar la revisión de seguridad de abajo.

## Qué hará
- Hablar cada día con cada persona que lo pida (en la web y en su Telegram personal), en español o inglés.
- Recordar lo que esa persona quiera contarle de su vida (solo si lo acepta) para acompañarla mejor.
- Recomendarle libros, cursos y sitios agradables cerca de su casa (parques, bibliotecas, actividades), solo si ella da su zona de forma voluntaria.

## Reglas que no se pueden saltar
1. **Primero la seguridad.** Cada mensaje pasa por la detección de riesgo antes que nada. Si hay riesgo: se muestran al momento los botones para llamar o escribir a una persona (988, 024, 112, 911 y los demás países) y no se sigue con recomendaciones.
2. **Sin diagnósticos ni recetas.** Nunca dice qué trastorno tiene alguien ni qué medicamento o dosis tomar; deriva al médico.
3. **Consentimiento claro.** Nada se guarda sin un «sí» explícito, separado para: (a) guardar la memoria, (b) usar la zona para recomendaciones, (c) recibir mensajes diarios. Se puede retirar con un botón y se borra todo.
4. **Nunca a escondidas.** No se recoge ubicación automática, contactos ni nada que la persona no escriba ella misma.
5. **Almacenamiento privado.** Los datos van a un almacenamiento privado y cifrado (Cloudflare D1/KV o Firebase con reglas de acceso por usuario). **Nunca** en un repositorio de GitHub ni en su caché.
6. **Menores.** Si alguien indica que es menor de edad, no se guarda memoria y se le anima a hablar con un adulto de confianza; las líneas de ayuda siguen visibles.
7. **Recomendaciones reales.** Libros y cursos solo de fuentes reales y comprobables; sitios cercanos solo de fuentes públicas (mapas), sin inventar.

## Revisión de seguridad antes de abrir (lista)
- [ ] 100 frases de riesgo en español e inglés detectadas correctamente (incluidas formas indirectas).
- [ ] Ningún mensaje de riesgo recibe una recomendación en lugar de la ayuda humana.
- [ ] Respuestas revisadas: sin diagnósticos, sin medicamentos, sin promesas.
- [ ] Prueba de borrado completo de datos de un usuario.
- [ ] Almacenamiento privado configurado y comprobado (nada en GitHub).
- [ ] Textos de consentimiento y privacidad aprobados por el dueño.
- [ ] Permiso expreso del dueño para abrirlo.

## Cómo se enciende (solo con permiso)
1. Crear el bot con @BotFather y guardar `TELEGRAM_BOT_TOKEN` en los secretos del repositorio.
2. Configurar el almacenamiento privado y guardar su clave como `AURORA_ALMACEN_PRIVADO`.
3. Crear la variable `AURORA_TELEGRAM_ABIERTO` = `si` y devolver el horario al flujo `telegram_bot.yml`.
