#!/usr/bin/env python3
"""Escribe en cada página lo que todas comparten: metadatos, aviso del sitio y de cookies, menú y pie.
Solo reemplaza lo que está entre marcas como <!--cabecera--> y <!--/cabecera-->; el resto se edita a mano.
Con --revisa no escribe: falla si alguna página no está al día."""
import hashlib, html, json, re, sys
from pathlib import Path
from urllib.parse import quote

PUB = Path(__file__).resolve().parent.parent/'public'
SITIO = 'https://tijuanaencifras.org'
REPO = 'https://github.com/edmcdz/tijuana-en-cifras'
OFICIAL = 'https://www.tijuana.gob.mx/Dependencias/Tesoreria/PresupuestoEgresos/presupuestoEgresos.aspx'

ACTUALIZADO = '2026-12-31'  # fecha del mapa del sitio: súbela cuando cambie el contenido
# La versión es la primera con número en CHANGELOG.md: se cambia solo ahí
VERSION = re.search(r'^## (\d+\.\d+\.\d+) - \d{4}-\d\d-\d\d$', (PUB.parent/'CHANGELOG.md').read_text(encoding='utf-8'), re.M)
if not VERSION: sys.exit('ERROR: CHANGELOG.md no tiene una versión como "## 1.0.0 - 2026-12-28"')
VERSION = VERSION[1]
# La misma descripción en todo el sitio
QUIENES = 'Somos una iniciativa ciudadana independiente, sin fines de lucro y abierta a todas las personas que quieran participar.'

# Va en el pie de todas las páginas
AVISO = 'Construimos esta herramienta entre ciudadanas y ciudadanos, para informar. No es un sitio oficial, no da asesoría ni sirve para trámites o pagos. Revisamos las cifras, pero puede haber errores: los datos que valen son los de los documentos oficiales. Si algo no cuadra, <a href="/aportar">avísanos</a>. <a href="/quienes-somos#que-es">Qué es este sitio y qué no es</a>.'

# archivo: (título, descripción)
PAGINAS = {
 'index': ('Presupuesto municipal de Tijuana 2026, en números fáciles de leer | Tijuana en Cifras', '¿En qué se gastará el dinero de nuestra ciudad? Mira cuánto va a sueldos, seguridad, obras y servicios en 2026, con fuentes oficiales.'),
 'explorar': ('Explorar el presupuesto de Tijuana 2026 por dependencia y partida | Tijuana en Cifras', 'Busca y recorre los 5,154 renglones del presupuesto 2026 de Tijuana por dependencia, tipo de gasto o propósito.'),
 'cambios': ('Cómo cambió el presupuesto de Tijuana, de 2020 a 2026 | Tijuana en Cifras', 'Cómo ha cambiado el presupuesto de Tijuana de 2020 a 2026 y qué partidas suben o bajan frente a 2025.'),
 'gasto-real': ('Gasto real del municipio de Tijuana, de 2020 a 2025 | Tijuana en Cifras', 'Cuánto se aprobó, se gastó y se pagó en Tijuana, por año y por dependencia, según la Cuenta Pública.'),
 'ingresos': ('Ingresos del municipio de Tijuana 2027: de dónde viene el dinero | Tijuana en Cifras', 'Cuánto espera recibir el municipio de Tijuana en 2027, de qué fuentes, qué cambia frente a 2026 y cuánto recibió en 2025.'),
 'obras': ('Obras públicas y contratos de Tijuana 2026 | Tijuana en Cifras', 'Las 37 obras y estudios del programa anual 2026 de Tijuana, por tipo y delegación, y los contratos de varios años.'),
 'personal': ('Plazas y gasto de personal del municipio de Tijuana 2026 | Tijuana en Cifras', 'Cuántas plazas tiene el municipio de Tijuana en 2026, de qué tipo son y en qué se va el gasto de personal.'),
 'dependencias/bomberos/index': ('Presupuesto de Bomberos de Tijuana 2026 | Tijuana en Cifras', 'Cuánto dinero tienen los Bomberos de Tijuana en 2026, en qué se usa, cuántas plazas hay y por qué aparecen dos cifras distintas.'),
 'temas/presupuesto-2026/index': ('De cuánto es el presupuesto de Tijuana 2026 y quién lo aprobó | Tijuana en Cifras', 'El presupuesto de Tijuana para 2026, quién lo aprobó, qué dependencias tienen más dinero y con qué otras cifras se puede confundir.'),
 'temas/combustible/index': ('Presupuesto para combustible del municipio de Tijuana 2026 | Tijuana en Cifras', 'Cuánto dinero hay para combustible en el municipio de Tijuana en 2026, qué dependencias lo tienen y cuánto se gastó en 2025.'),
 'temas/obra-publica/index': ('Cuánto hay para obra pública en Tijuana en 2026 y en qué se usará | Tijuana en Cifras', 'Cuánto del dinero para obra pública de Tijuana en 2026 tiene una lista de obras, cuánto no y qué dicen los documentos por delegación.'),
 'temas/personal-por-dependencia/index': ('Plazas y gasto de personal por dependencia en Tijuana 2026 | Tijuana en Cifras', 'Cuántas plazas tiene cada dependencia del municipio de Tijuana en 2026 y cuánto dinero hay para su personal.'),
 'temas/predial-2027/index': ('Predial 2027 en Tijuana: cómo se calcula, fechas y descuentos | Tijuana en Cifras', 'Cómo se calcula el predial 2027 en Tijuana, hasta cuándo se paga, qué descuentos hay y qué tasa se aplica, con la página oficial de cada regla.'),
 'temas/valores-catastrales/index': ('Valores catastrales de Tijuana 2027 por colonia | Tijuana en Cifras', 'Valor catastral del suelo por metro cuadrado en cada colonia de Tijuana, en 2026 y 2027, con la página oficial de cada dato.'),
 'temas/tarifas-2027/index': ('Cuánto cuestan los trámites municipales en Tijuana en 2027 | Tijuana en Cifras', 'Precio de actas, constancias, licencias para obras en casa, mascotas y estacionómetros en Tijuana en 2027, según la Ley de Ingresos.'),
 'datos': ('Datos abiertos del presupuesto de Tijuana, de 2020 a 2026 | Tijuana en Cifras', 'Datos abiertos del presupuesto de Tijuana en CSV y JSON, con la explicación de cada archivo y columna.'),
 'como-funciona': ('Cómo funciona y fuentes | Tijuana en Cifras', 'De dónde salen las cifras del presupuesto de Tijuana, cómo se verifican contra los PDF oficiales y qué límites tienen.'),
 'glosario': ('Glosario del presupuesto municipal de Tijuana | Tijuana en Cifras', 'Qué significan partida, ramo, unidad ejecutora, FORTAMUN y otras palabras del presupuesto, en lenguaje sencillo.'),
 'quienes-somos': ('Quiénes somos | Tijuana en Cifras', 'Somos una iniciativa ciudadana independiente que explica el presupuesto de Tijuana con documentos públicos. Conoce cómo trabajamos y cómo participar.'),
 'correcciones': ('Historial de correcciones | Tijuana en Cifras', 'Qué hemos corregido en Tijuana en Cifras: el dato anterior, el nuevo y el documento oficial que lo sustenta.'),
 'aportar': ('Cómo aportar | Tijuana en Cifras', 'Reporta un error, propón una idea o envía un cambio. Tijuana en Cifras está abierto a cualquier persona.'),
 '404': ('Página no encontrada | Tijuana en Cifras', 'Esta página no existe.'),
 'privacidad': ('Privacidad y cookies | Tijuana en Cifras', 'Qué datos se tratan en Tijuana en Cifras y qué cookies puede haber: sin registro, publicidad ni rastreadores propios.'),
}
MENU = [('explorar', 'Explorar'), ('cambios', 'Qué cambió'), ('gasto-real', 'Gasto real'), ('ingresos', 'Ingresos'), ('obras', 'Obras'), ('personal', 'Personal'), ('datos', 'Datos'), ('como-funciona', 'Cómo funciona'), ('aportar', 'Aportar')]
MONEDA = '<svg viewBox="0 0 32 32" width="28" height="28" aria-hidden="true"><circle cx="16" cy="16" r="15" fill="#b98a3c"/><circle cx="16" cy="16" r="10" fill="#eef4f4"/></svg>'

def ruta(p): return '/' + p.removesuffix('index')
def url(p): return SITIO + ruta(p)
def texto(h): return html.unescape(re.sub(r'\s+', ' ', re.sub(r'<[^>]+>', '', h))).strip()

# Cada sección tiene su imagen (scripts/imagenes.js). El ?v= sale del contenido: si la imagen cambia, las redes la vuelven a pedir.
def imagen(p, s):
    f = PUB/'assets/compartir'/f"{p.removesuffix('/index').split('/')[-1]}.png"; h1 = re.search(r'<h1>(.*?)</h1>', s, re.S)
    if p != 'index' and f.exists(): alt = texto(h1[1]) + '. Tijuana en Cifras.'
    else: f = PUB/'assets/compartir.png'; alt = 'El presupuesto de Tijuana, en números fáciles de leer: $12,699.9 millones en 2026. De cada 100 pesos, 56 pagan al personal.'
    return f"{SITIO}/{f.relative_to(PUB)}?v={hashlib.sha256(f.read_bytes()).hexdigest()[:8]}", html.escape(alt)

# Datos estructurados para buscadores
def estructura(p, s):
    corto = PAGINAS[p][0].split(' | ')[0]; org = {'@type': 'Organization', 'name': 'Tijuana en Cifras', 'url': SITIO + '/'}
    if p == '404': return []
    if p == 'index': return [{'@type': 'WebSite', 'name': 'Tijuana en Cifras', 'url': SITIO + '/', 'inLanguage': 'es-MX'}]
    l = [{'@type': 'BreadcrumbList', 'itemListElement': [{'@type': 'ListItem', 'position': i, 'name': n, 'item': u} for i, (n, u) in enumerate([('Inicio', SITIO + '/'), (corto, url(p))], 1)]}]
    if p == 'glosario':
        l.append({'@type': 'DefinedTermSet', '@id': url(p), 'name': corto, 'url': url(p), 'inLanguage': 'es-MX', 'hasDefinedTerm': [{'@type': 'DefinedTerm', 'name': texto(a), 'description': texto(b)} for a, b in re.findall(r'<dt>(.*?)</dt><dd>(.*?)</dd>', s, re.S)]})
    if p == 'datos':
        for nombre, d in re.findall(r'<li><span><strong>([\w.-]+)</strong><small>(.*?)</small>', s, re.S):
            d = re.sub(r' [\d.,]+ [KM]B$', '', texto(d)); anios = re.findall(r'20\d\d', nombre) or re.findall(r'20\d\d', d) or ['2020', '2026']
            l.append({'@type': 'Dataset', 'name': f"Tijuana: {nombre.rsplit('.', 1)[0].replace('-', ' ')}", 'description': f'{d} Datos del municipio de Tijuana, Baja California, preparados por Tijuana en Cifras a partir de documentos oficiales.', 'url': url(p), 'inLanguage': 'es-MX',
             'temporalCoverage': anios[0] if anios[0] == anios[-1] else f'{anios[0]}/{anios[-1]}', 'spatialCoverage': 'Tijuana, Baja California, México', 'license': 'https://creativecommons.org/licenses/by/4.0/', 'isAccessibleForFree': True, 'creator': org, 'isBasedOn': url('como-funciona') + '#fuentes',
             'distribution': [{'@type': 'DataDownload', 'encodingFormat': 'application/json' if nombre.endswith('.json') else 'text/csv', 'contentUrl': f'{SITIO}/datos/{nombre}'}]})
    return l

def meta(p, s):
    t, d = map(html.escape, PAGINAS[p]); u = url(p); img, alt = imagen(p, s)
    datos = ''.join('<script type="application/ld+json">' + json.dumps({'@context': 'https://schema.org', **x}, ensure_ascii=False).replace('<', '\\u003c') + '</script>\n' for x in estructura(p, s))
    return f'''
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{t}</title>
<meta name="description" content="{d}">
<link rel="canonical" href="{u}">
<meta property="og:type" content="website">
<meta property="og:locale" content="es_MX">
<meta property="og:site_name" content="Tijuana en Cifras">
<meta property="og:title" content="{t}">
<meta property="og:description" content="{d}">
<meta property="og:url" content="{u}">
<meta property="og:image" content="{img}">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta property="og:image:alt" content="{alt}">
<meta name="twitter:card" content="summary_large_image">
<link rel="icon" href="/assets/icono.svg" type="image/svg+xml">
<link rel="stylesheet" href="/assets/estilo.css">
<script src="/assets/base.js"></script>
{datos}'''

def liga(p, t, actual): return f'<a href="{ruta(p)}"{" aria-current=" + chr(34) + "page" + chr(34) if p == actual else ""}>{t}</a>'

def cabecera(p):
    return f'''
<a class="salto" href="#contenido">Saltar al contenido</a>
<section class="aviso" id="aviso" aria-label="Aviso del sitio y de cookies">
<p><strong>Sitio hecho por ciudadanos, no oficial.</strong> Es para informar y puede tener errores. Sin publicidad ni rastreo. <a href="/privacidad#cookies">Cookies</a></p>
<button class="boton" id="aviso-ok" type="button">Entendido</button>
</section>
<header class="barra"><div>
<a class="marca" href="/"{' aria-current="page"' if p == 'index' else ''}>{MONEDA}Tijuana en Cifras</a>
<button class="boton" id="menu-boton" type="button" aria-expanded="false" aria-controls="menu"><i aria-hidden="true"></i>Menú</button>
<nav id="menu" aria-label="Principal">{''.join(liga(k, t, p) for k, t in MENU)}</nav>
</div></header>
<div class="telon"></div>
'''

# Compartir: un enlace normal a WhatsApp, sin código de terceros. base.js lo cambia por la dirección exacta que se ve.
def comparte(p):
    if p == '404': return ''
    t = PAGINAS[p][0].split(' | ')[0]
    return f'''
<section class="comparte banda" aria-labelledby="comparte-t"><h2 id="comparte-t">Comparte esta página</h2><div class="acciones"><a class="boton" id="wa" data-t="{html.escape(t)}" href="https://wa.me/?text={quote(t + ' ' + url(p))}">Enviar por WhatsApp</a><button class="boton solo-js" id="copia-enlace" type="button">Copiar enlace</button></div><p class="nota" id="copia-estado" role="status"></p></section>'''

def pie(p):
    return comparte(p) + f'''
<footer class="banda pie"><div>
<div><h2>Tijuana en Cifras · Proyecto ciudadano independiente</h2>
<p>{QUIENES} No pertenecemos al Ayuntamiento ni a ningún partido político.</p>
<p>{AVISO}</p>
<p><a href="{REPO}/blob/main/CHANGELOG.md">Versión {VERSION}</a></p></div>
<nav aria-label="Datos del presupuesto"><h3>Consulta</h3>{''.join(liga(k, t, p) for k, t in MENU[:7])}</nav>
<nav aria-label="Sobre el sitio"><h3>El proyecto</h3>{''.join(liga(k, t, p) for k, t in [('quienes-somos', 'Quiénes somos'), *MENU[7:], ('correcciones', 'Correcciones'), ('glosario', 'Glosario'), ('privacidad', 'Privacidad y cookies')])}</nav>
<nav aria-label="Enlaces externos"><h3>Verifica</h3><a href="{OFICIAL}">Documentos oficiales</a><a href="{REPO}/issues">Foro en GitHub</a><a href="{REPO}">Código en GitHub</a><a href="{REPO}/issues/new/choose">Reportar un error</a></nav>
</div></footer>
'''

# La página 404 aparece en cualquier dirección y no se indexa.
def sin_indice(h): return re.sub(r'<(link rel="canonical"|meta property="og:url")[^>]*>\n', '', h).replace('<title>', '<meta name="robots" content="noindex">\n<title>')
def mapa(): return '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' + ''.join(f'  <url><loc>{url(p)}</loc><lastmod>{ACTUALIZADO}</lastmod></url>\n' for p in PAGINAS if p != '404') + '</urlset>\n'

def pone(s, marca, h):
    if f'<!--{marca}-->' not in s: sys.exit('ERROR: falta la marca ' + marca)
    return re.sub(f'<!--{marca}-->.*?<!--/{marca}-->', lambda _: f'<!--{marca}-->{h}<!--/{marca}-->', s, flags=re.S)

if __name__ == '__main__':
    viejas = []
    for p in PAGINAS:
        f = PUB/f'{p}.html'; s = n = f.read_text(encoding='utf-8')
        for m, h in (('meta', meta(p, s)), ('cabecera', cabecera(p)), ('pie', pie(p))): n = pone(n, m, sin_indice(h) if p == '404' else h)
        if n != s: viejas.append(p)
        if '--revisa' not in sys.argv: f.write_text(n, encoding='utf-8')
    f = PUB/'sitemap.xml'
    if f.read_text(encoding='utf-8') != mapa(): viejas.append('sitemap.xml')
    if '--revisa' not in sys.argv: f.write_text(mapa(), encoding='utf-8')
    if '--revisa' in sys.argv and viejas: sys.exit('ERROR: ejecuta scripts/plantilla.py; no están al día: ' + ', '.join(viejas))
    print(f'OK: {len(PAGINAS)} páginas, versión {VERSION}')
