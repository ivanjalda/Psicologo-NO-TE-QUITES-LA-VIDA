# -*- coding: utf-8 -*-
"""Perfil de Aurora Alma para la fábrica de motores. SOLO este negocio; nada se comparte con otras marcas."""
MARCA = 'Aurora Alma'
SITE = 'https://auroraalma.com'
EMAIL = 'info@auroraalma.com'
EQUIPO_FIRMA = "Equipo de Motores · " + MARCA
REGLAS_IA = ('Formas parte del equipo de Aurora Alma, web gratuita de bienestar emocional en español e inglés. '
             'Tono cálido, humano y honesto. Nunca das diagnósticos ni sustituyes a un profesional. '
             'PROHIBIDO inventar datos, y no se tocan pagos.')

# Perfil que reciben los motores (base.Ctx lo usa). ROL_DE lo rellena el ejecutor.
PERFIL = {"SITE": SITE, "EQUIPO_FIRMA": EQUIPO_FIRMA, "ROL_DE": {}, "REGLAS_IA": REGLAS_IA, "MARCA": MARCA, "EMAIL": EMAIL}

# Backlog SOLO de higiene técnica del sitio (SEO, enlaces, imágenes, accesibilidad, rendimiento).
# Nada de ventas, precios ni contenido sensible: esos no corresponden a una web de ayuda.
# La fábrica crea cada noche los próximos que falten (hasta 200). Los "por_seccion" se repiten por sección real.
_GLOBAL = ['robots_sitemap', 'sitemap_cobertura', 'sitemap_huerfanos', 'titulos_duplicados',
           'metas_duplicadas', 'enlaces_externos_https', 'favicon', 'viewport', 'lang_html', 'feed_valido']
_POR_SECCION = ['enlaces_rotos', 'img_alt', 'seo_titulos', 'seo_meta', 'h1_unico', 'jsonld', 'open_graph',
                'canonical', 'texto_pobre',
                # auditorías añadidas (reales, por sección)
                'ancho_completo', 'logo_marca', 'og_imagen', 'twitter_card', 'meta_charset', 'html_lang',
                'img_src_existe', 'enlace_externo_seguro', 'titulos_unicos', 'metas_unicas', 'h2_presente',
                'sin_placeholder', 'canonical_absoluto', 'heading_orden']
BACKLOG = tuple(_GLOBAL) + tuple({"tarea": k, "por_seccion": True} for k in _POR_SECCION)
