# MOTORES — Aurora Alma

Equipo **Equipo de Motores · Aurora Alma**. Total: **79 motores reales** de la fábrica (tope 200). Corren juntos cada noche (`motores/ejecutar.py`, workflow `fabrica-motores.yml`). Trabajan solo dentro de este negocio; no tocan precios ni pagos y no publican nada solos.

| # | Motor | Rol | Qué vigila | Frecuencia | Último estado |
|---|---|---|---|---|---|
| 1 | ancho_completo_en | Ingeniería Web | Ancho completo (regla del dueno) en la seccion en | semanal | aviso · 12 paginas con ancho fijo en px en en (regla: ocupar todo el ancho) |
| 2 | ancho_completo_es | Ingeniería Web | Ancho completo (regla del dueno) en la seccion es | semanal | aviso · 13 paginas con ancho fijo en px en es (regla: ocupar todo el ancho) |
| 3 | ancho_completo_raiz | Ingeniería Web | Ancho completo (regla del dueno) en la seccion (raíz) | semanal | aviso · 1 paginas con ancho fijo en px en (raíz) (regla: ocupar todo el ancho) |
| 4 | canonical_absoluto_en | Jefa de SEO | Canonical absoluto (https) en la seccion en | semanal | ok · Canonical absoluto en en |
| 5 | canonical_absoluto_es | Jefa de SEO | Canonical absoluto (https) en la seccion es | semanal | ok · Canonical absoluto en es |
| 6 | canonical_absoluto_raiz | Jefa de SEO | Canonical absoluto (https) en la seccion (raíz) | semanal | ok · Canonical absoluto en (raíz) |
| 7 | canonical_en | Jefa de SEO | Enlace canónico en la sección en | semanal | ok · Canónico presente en en |
| 8 | canonical_es | Jefa de SEO | Enlace canónico en la sección es | semanal | ok · Canónico presente en es |
| 9 | canonical_raiz | Jefa de SEO | Enlace canónico en la sección (raíz) | semanal | ok · Canónico presente en (raíz) |
| 10 | enlace_externo_seguro_en | Ingeniería Web | Enlaces externos en nueva pestana seguros en la seccion en | semanal | ok · Enlaces externos seguros en en |
| 11 | enlace_externo_seguro_es | Ingeniería Web | Enlaces externos en nueva pestana seguros en la seccion es | semanal | ok · Enlaces externos seguros en es |
| 12 | enlace_externo_seguro_raiz | Ingeniería Web | Enlaces externos en nueva pestana seguros en la seccion (raíz) | semanal | ok · Enlaces externos seguros en (raíz) |
| 13 | enlaces_externos_https | Ingeniería Web | Enlaces que usan http:// en vez de https:// | semanal | ok · Ningún enlace usa http:// inseguro |
| 14 | enlaces_rotos_en | Ingeniería Web | Enlaces internos rotos en la sección en | diaria | aviso · 12 enlaces internos rotos en en |
| 15 | enlaces_rotos_es | Ingeniería Web | Enlaces internos rotos en la sección es | diaria | aviso · 1 enlaces internos rotos en es |
| 16 | enlaces_rotos_raiz | Ingeniería Web | Enlaces internos rotos en la sección (raíz) | diaria | aviso · 4 enlaces internos rotos en (raíz) |
| 17 | favicon | Ingeniería Web | Favicon declarado en todas las páginas | mensual | ok · Favicon declarado en todas las páginas |
| 18 | feed_valido | Analista de Datos | Feeds RSS/Atom con XML válido | semanal | ok · Este sitio no publica feed RSS |
| 19 | h1_unico_en | Jefa de SEO | Un H1 único por página en la sección en | semanal | ok · Un H1 por página en en |
| 20 | h1_unico_es | Jefa de SEO | Un H1 único por página en la sección es | semanal | ok · Un H1 por página en es |
| 21 | h1_unico_raiz | Jefa de SEO | Un H1 único por página en la sección (raíz) | semanal | ok · Un H1 por página en (raíz) |
| 22 | h2_presente_en | Jefa de SEO | Subtitulos H2 presentes en la seccion en | semanal | ok · Subtitulos H2 presentes en en |
| 23 | h2_presente_es | Jefa de SEO | Subtitulos H2 presentes en la seccion es | semanal | ok · Subtitulos H2 presentes en es |
| 24 | h2_presente_raiz | Jefa de SEO | Subtitulos H2 presentes en la seccion (raíz) | semanal | ok · Subtitulos H2 presentes en (raíz) |
| 25 | heading_orden_en | Jefa de SEO | Orden de encabezados sin saltos en la seccion en | semanal | ok · Orden de encabezados correcto en en |
| 26 | heading_orden_es | Jefa de SEO | Orden de encabezados sin saltos en la seccion es | semanal | ok · Orden de encabezados correcto en es |
| 27 | heading_orden_raiz | Jefa de SEO | Orden de encabezados sin saltos en la seccion (raíz) | semanal | aviso · 1 paginas que saltan niveles de encabezado en (raíz) |
| 28 | html_lang_en | Ingeniería Web | Atributo lang en <html> en la seccion en | mensual | ok · Atributo lang presente en en |
| 29 | html_lang_es | Ingeniería Web | Atributo lang en <html> en la seccion es | mensual | ok · Atributo lang presente en es |
| 30 | html_lang_raiz | Ingeniería Web | Atributo lang en <html> en la seccion (raíz) | mensual | ok · Atributo lang presente en (raíz) |
| 31 | img_alt_en | Ingeniería Web | Imágenes con texto alternativo en la sección en | semanal | aviso · 12 páginas con imágenes sin alt en en |
| 32 | img_alt_es | Ingeniería Web | Imágenes con texto alternativo en la sección es | semanal | aviso · 13 páginas con imágenes sin alt en es |
| 33 | img_alt_raiz | Ingeniería Web | Imágenes con texto alternativo en la sección (raíz) | semanal | aviso · 1 páginas con imágenes sin alt en (raíz) |
| 34 | img_src_existe_en | Ingeniería Web | Imagenes internas que existen en la seccion en | diaria | ok · Todas las imagenes internas existen en en |
| 35 | img_src_existe_es | Ingeniería Web | Imagenes internas que existen en la seccion es | diaria | ok · Todas las imagenes internas existen en es |
| 36 | img_src_existe_raiz | Ingeniería Web | Imagenes internas que existen en la seccion (raíz) | diaria | ok · Todas las imagenes internas existen en (raíz) |
| 37 | jsonld_en | Jefa de SEO | Datos estructurados (schema.org) en la sección en | semanal | ok · Datos estructurados presentes en en |
| 38 | jsonld_es | Jefa de SEO | Datos estructurados (schema.org) en la sección es | semanal | ok · Datos estructurados presentes en es |
| 39 | jsonld_raiz | Jefa de SEO | Datos estructurados (schema.org) en la sección (raíz) | semanal | ok · Datos estructurados presentes en (raíz) |
| 40 | lang_html | Cumplimiento y Transparencia | Atributo lang en <html> de todas las páginas | mensual | ok · Atributo lang presente en todas las páginas |
| 41 | logo_marca_en | Ingeniería Web | Logo o nombre de marca visible en la seccion en | semanal | ok · Marca o logo presente en en |
| 42 | logo_marca_es | Ingeniería Web | Logo o nombre de marca visible en la seccion es | semanal | ok · Marca o logo presente en es |
| 43 | logo_marca_raiz | Ingeniería Web | Logo o nombre de marca visible en la seccion (raíz) | semanal | ok · Marca o logo presente en (raíz) |
| 44 | meta_charset_en | Ingeniería Web | Codificacion <meta charset> en la seccion en | mensual | ok · charset declarado en en |
| 45 | meta_charset_es | Ingeniería Web | Codificacion <meta charset> en la seccion es | mensual | ok · charset declarado en es |
| 46 | meta_charset_raiz | Ingeniería Web | Codificacion <meta charset> en la seccion (raíz) | mensual | ok · charset declarado en (raíz) |
| 47 | metas_duplicadas | Jefa de SEO | Meta descripciones repetidas en varias páginas | semanal | ok · Cada página tiene su meta descripción |
| 48 | metas_unicas_en | Jefa de SEO | Meta descripciones unicas dentro de la seccion en | semanal | ok · Meta descripciones unicas en en |
| 49 | metas_unicas_es | Jefa de SEO | Meta descripciones unicas dentro de la seccion es | semanal | ok · Meta descripciones unicas en es |
| 50 | metas_unicas_raiz | Jefa de SEO | Meta descripciones unicas dentro de la seccion (raíz) | semanal | ok · Meta descripciones unicas en (raíz) |
| 51 | og_imagen_en | Jefa de SEO | Imagen social (og:image) declarada y real en la seccion en | semanal | ok · og:image correcto en en |
| 52 | og_imagen_es | Jefa de SEO | Imagen social (og:image) declarada y real en la seccion es | semanal | ok · og:image correcto en es |
| 53 | og_imagen_raiz | Jefa de SEO | Imagen social (og:image) declarada y real en la seccion (raíz) | semanal | ok · og:image correcto en (raíz) |
| 54 | open_graph_en | Jefa de SEO | Open Graph para compartir en redes en la sección en | semanal | ok · Open Graph completo en en |
| 55 | open_graph_es | Jefa de SEO | Open Graph para compartir en redes en la sección es | semanal | ok · Open Graph completo en es |
| 56 | open_graph_raiz | Jefa de SEO | Open Graph para compartir en redes en la sección (raíz) | semanal | ok · Open Graph completo en (raíz) |
| 57 | robots_sitemap | Cumplimiento y Transparencia | robots.txt presente y con el sitemap indicado | semanal | ok · robots.txt presente y con el sitemap indicado |
| 58 | seo_meta_en | Jefa de SEO | Meta descripción en la sección en | semanal | ok · Meta descripción presente en 12 páginas de en |
| 59 | seo_meta_es | Jefa de SEO | Meta descripción en la sección es | semanal | ok · Meta descripción presente en 13 páginas de es |
| 60 | seo_meta_raiz | Jefa de SEO | Meta descripción en la sección (raíz) | semanal | ok · Meta descripción presente en 1 páginas de (raíz) |
| 61 | seo_titulos_en | Jefa de SEO | Títulos <title> mejorables en la sección en | semanal | ok · Títulos correctos en 12 páginas de en |
| 62 | seo_titulos_es | Jefa de SEO | Títulos <title> mejorables en la sección es | semanal | ok · Títulos correctos en 13 páginas de es |
| 63 | seo_titulos_raiz | Jefa de SEO | Títulos <title> mejorables en la sección (raíz) | semanal | aviso · 1 páginas con el título mejorable en (raíz) |
| 64 | sin_placeholder_en | Jefa de SEO | Sin texto de relleno en la seccion en | semanal | ok · Sin texto de relleno en en |
| 65 | sin_placeholder_es | Jefa de SEO | Sin texto de relleno en la seccion es | semanal | aviso · 2 paginas con texto de relleno o pendiente en es |
| 66 | sin_placeholder_raiz | Jefa de SEO | Sin texto de relleno en la seccion (raíz) | semanal | aviso · 1 paginas con texto de relleno o pendiente en (raíz) |
| 67 | sitemap_cobertura | Jefa de SEO | Páginas públicas que faltan en el sitemap | semanal | aviso · 25 páginas públicas no están en el sitemap |
| 68 | sitemap_huerfanos | Jefa de SEO | URLs del sitemap que ya no tienen página | semanal | aviso · 1 URLs del sitemap no tienen página |
| 69 | texto_pobre_en | Analista de Conversión | Páginas con poco contenido en la sección en | semanal | ok · Contenido suficiente en en |
| 70 | texto_pobre_es | Analista de Conversión | Páginas con poco contenido en la sección es | semanal | ok · Contenido suficiente en es |
| 71 | texto_pobre_raiz | Analista de Conversión | Páginas con poco contenido en la sección (raíz) | semanal | ok · Contenido suficiente en (raíz) |
| 72 | titulos_duplicados | Jefa de SEO | Títulos repetidos en varias páginas | semanal | ok · Cada página tiene un título único |
| 73 | titulos_unicos_en | Jefa de SEO | Titulos unicos dentro de la seccion en | semanal | ok · Titulos unicos en en |
| 74 | titulos_unicos_es | Jefa de SEO | Titulos unicos dentro de la seccion es | semanal | ok · Titulos unicos en es |
| 75 | titulos_unicos_raiz | Jefa de SEO | Titulos unicos dentro de la seccion (raíz) | semanal | ok · Titulos unicos en (raíz) |
| 76 | twitter_card_en | Jefa de SEO | Tarjeta de Twitter/X declarada en la seccion en | semanal | aviso · 12 paginas sin twitter:card en en |
| 77 | twitter_card_es | Jefa de SEO | Tarjeta de Twitter/X declarada en la seccion es | semanal | aviso · 13 paginas sin twitter:card en es |
| 78 | twitter_card_raiz | Jefa de SEO | Tarjeta de Twitter/X declarada en la seccion (raíz) | semanal | ok · twitter:card en todas las paginas de (raíz) |
| 79 | viewport | Ingeniería Web | Meta viewport para móvil en todas las páginas | mensual | ok · Meta viewport presente en todas las páginas |
