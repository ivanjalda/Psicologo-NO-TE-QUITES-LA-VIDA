# Aurora Alma Premium — preparado para activar

Estado: **preparado**. En la web aparece como «Próximamente». No hay ningún enlace de pago ni producto creado en Stripe (eso solo con permiso del dueño; ya está apuntado en autorizaciones).

## Reglas que no cambian nunca
- **La ayuda de emergencia nunca se cobra ni se bloquea:** teléfonos de crisis, botones para llamar o escribir a una persona y protocolo de riesgo, en todas las pantallas, con o sin Premium.
- **La parte gratis sigue siendo gratis y completa:** Aurora en la web, herramientas, guías, hábitos, biblioteca, Mi espacio y las páginas de búsqueda.
- Premium solo añade comodidad y acompañamiento extra; nunca quita nada a quien no paga.

## Qué incluye Premium (propuesta)
- Programas guiados de 30 días (sueño, ansiedad, hábitos), un paso al día.
- Píldora diaria y recordatorios por correo (Brevo, con doble confirmación).
- Aurora en Telegram personal, cuando esté abierto tras la revisión de seguridad.
- Contenido extra antes que nadie.

## Precio propuesto
5 $/mes en EE. UU. y 5 €/mes en Europa (pendiente de tu sí).

## Cómo se enciende cuando des el sí
1. Crear en Stripe el producto «Aurora Alma Premium» con su enlace de pago (la página de éxito vuelve a https://auroraalma.com/?premium=ok).
2. Poner ese enlace en el botón «Premium» de la sección Planes (en vez de «Avísame cuando abra»).
3. Guardar la lista de suscriptores solo en sitio privado (Stripe y Brevo), nunca en GitHub.
4. Comprobar que, con o sin Premium, la barra de teléfonos y el protocolo de riesgo siguen igual (lo vigila `tests/test_seguridad.py` cada día).
