#!/usr/bin/env python3
"""Escribe en cada página lo que todas comparten: metadatos, aviso de cookies, menú y pie.
Solo reemplaza lo que está entre marcas como <!--cabecera--> y <!--/cabecera-->; el resto se edita a mano.
Con --revisa no escribe: falla si alguna página no está al día."""
import html, re, sys
from pathlib import Path

PUB = Path(__file__).resolve().parent.parent/'public'
SITIO = 'https://presupuesto-tijuana.pages.dev'
REPO = 'https://github.com/edmcdz/tijuana-en-cifras'
OFICIAL = 'https://www.tijuana.gob.mx/Dependencias/Tesoreria/PresupuestoEgresos/presupuestoEgresos.aspx'

# archivo: (título, descripción)
PAGINAS = {
 'index': ('Presupuesto Tijuana: el dinero de la ciudad en números fáciles de leer', '¿En qué se gastará el dinero de nuestra ciudad? Mira cuánto va a sueldos, seguridad, obras y servicios en 2026, con fuentes oficiales.'),
 'explorar': ('Explorar el presupuesto 2026 | Presupuesto Tijuana', 'Busca y recorre los 5,154 renglones del presupuesto 2026 de Tijuana por dependencia, tipo de gasto o propósito.'),
 'cambios': ('Qué cambió en el presupuesto | Presupuesto Tijuana', 'Cómo ha cambiado el presupuesto de Tijuana de 2020 a 2026 y qué partidas suben o bajan frente a 2025.'),
 'gasto-real': ('Gasto real de 2020 a 2025 | Presupuesto Tijuana', 'Cuánto se aprobó, se gastó y se pagó en Tijuana, por año y por dependencia, según la Cuenta Pública.'),
 'ingresos': ('De dónde viene el dinero | Presupuesto Tijuana', 'Cuánto espera recibir el municipio de Tijuana en 2026, de qué fuentes, y cuánto recibió en 2025.'),
 'obras': ('Obras y contratos 2026 | Presupuesto Tijuana', 'Las 37 obras y estudios del programa anual 2026 de Tijuana, por tipo y delegación, y los contratos de varios años.'),
 'personal': ('Personal y plazas 2026 | Presupuesto Tijuana', 'Cuántas plazas tiene el municipio de Tijuana en 2026, de qué tipo son y en qué se va el gasto de personal.'),
 'datos': ('Descargar los datos | Presupuesto Tijuana', 'Datos abiertos del presupuesto de Tijuana en CSV y JSON, con la explicación de cada archivo y columna.'),
 'como-funciona': ('Cómo funciona y fuentes | Presupuesto Tijuana', 'De dónde salen las cifras del presupuesto de Tijuana, cómo se verifican contra los PDF oficiales y qué límites tienen.'),
 'glosario': ('Glosario | Presupuesto Tijuana', 'Qué significan partida, ramo, unidad ejecutora, FORTAMUN y otras palabras del presupuesto, en lenguaje sencillo.'),
 'aportar': ('Cómo aportar | Presupuesto Tijuana', 'Reporta un error, propón una idea o envía un cambio. Presupuesto Tijuana está abierto a cualquier persona.'),
 '404': ('Página no encontrada | Presupuesto Tijuana', 'Esta página no existe.'),
 'privacidad': ('Privacidad y cookies | Presupuesto Tijuana', 'Qué datos se tratan en Presupuesto Tijuana y qué cookies puede haber: sin registro, publicidad ni rastreadores propios.'),
}
MENU = [('explorar', 'Explorar'), ('cambios', 'Qué cambió'), ('gasto-real', 'Gasto real'), ('ingresos', 'Ingresos'), ('obras', 'Obras'), ('personal', 'Personal'), ('datos', 'Datos'), ('como-funciona', 'Cómo funciona'), ('aportar', 'Aportar')]
MONEDA = '<svg viewBox="0 0 32 32" width="28" height="28" aria-hidden="true"><circle cx="16" cy="16" r="15" fill="#b98a3c"/><circle cx="16" cy="16" r="10" fill="#eef4f4"/></svg>'

# Al cambiar compartir.png, sube el número de ?v= para que las redes no muestren la imagen anterior.
def meta(p):
    t, d = map(html.escape, PAGINAS[p]); url = f"{SITIO}/{'' if p == 'index' else p}"
    return f'''
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{t}</title>
<meta name="description" content="{d}">
<link rel="canonical" href="{url}">
<meta property="og:type" content="website">
<meta property="og:locale" content="es_MX">
<meta property="og:site_name" content="Presupuesto Tijuana">
<meta property="og:title" content="{t}">
<meta property="og:description" content="{d}">
<meta property="og:url" content="{url}">
<meta property="og:image" content="{SITIO}/assets/compartir.png?v=2">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta property="og:image:alt" content="El presupuesto de Tijuana, en números fáciles de leer: $12,699.9 millones en 2026. De cada 100 pesos, 56 pagan al personal.">
<meta name="twitter:card" content="summary_large_image">
<link rel="icon" href="assets/icono.svg" type="image/svg+xml">
<link rel="stylesheet" href="assets/estilo.css">
<script src="assets/base.js"></script>
'''

def liga(p, t, actual): return f'<a href="{p}.html"{" aria-current=" + chr(34) + "page" + chr(34) if p == actual else ""}>{t}</a>'

def cabecera(p):
    return f'''
<a class="salto" href="#contenido">Saltar al contenido</a>
<section class="aviso" id="aviso" aria-label="Aviso de cookies">
<p><strong>Aquí no hay cookies de publicidad ni de rastreo.</strong> Cloudflare, que aloja el sitio, puede poner cookies de seguridad estrictamente necesarias. <a href="privacidad.html#cookies">Ver detalle de cookies</a></p>
<button class="boton" id="aviso-ok" type="button">Entendido</button>
</section>
<header class="barra"><div>
<a class="marca" href="index.html"{' aria-current="page"' if p == 'index' else ''}>{MONEDA}Presupuesto Tijuana</a>
<button class="boton" id="menu-boton" type="button" aria-expanded="false" aria-controls="menu"><i aria-hidden="true"></i>Menú</button>
<nav id="menu" aria-label="Principal">{''.join(liga(k, t, p) for k, t in MENU)}</nav>
</div></header>
<div class="telon"></div>
'''

def pie(p):
    return f'''
<footer class="banda pie"><div>
<div><h2>Un sitio ciudadano e independiente</h2>
<p>Es una iniciativa personal, sin fines de lucro. No pertenece al Ayuntamiento ni a ningún partido. Las cifras salen de los documentos de la Tesorería Municipal; si algo no coincide, manda el documento oficial.</p></div>
<nav aria-label="Datos del presupuesto"><h3>Consulta</h3>{''.join(liga(k, t, p) for k, t in MENU[:7])}</nav>
<nav aria-label="Sobre el sitio"><h3>El proyecto</h3>{''.join(liga(k, t, p) for k, t in [*MENU[7:], ('glosario', 'Glosario'), ('privacidad', 'Privacidad y cookies')])}</nav>
<nav aria-label="Enlaces externos"><h3>Verifica</h3><a href="{OFICIAL}">Documentos oficiales</a><a href="{REPO}">Código en GitHub</a><a href="{REPO}/issues/new/choose">Reportar un error</a></nav>
</div></footer>
'''

# La página 404 aparece en cualquier dirección: sus enlaces parten de la raíz y no se indexa.
def absoluta(h):
    h = re.sub(r'<(link rel="canonical"|meta property="og:url")[^>]*>\n', '', h)
    return re.sub(r'(href|src)="(?!https?:|#|/)', r'\1="/', h).replace('<title>', '<meta name="robots" content="noindex">\n<title>')

def pone(s, marca, h):
    if f'<!--{marca}-->' not in s: sys.exit('ERROR: falta la marca ' + marca)
    return re.sub(f'<!--{marca}-->.*?<!--/{marca}-->', lambda _: f'<!--{marca}-->{h}<!--/{marca}-->', s, flags=re.S)

if __name__ == '__main__':
    viejas = []
    for p in PAGINAS:
        f = PUB/f'{p}.html'; s = n = f.read_text(encoding='utf-8')
        for m, h in (('meta', meta(p)), ('cabecera', cabecera(p)), ('pie', pie(p))): n = pone(n, m, absoluta(h) if p == '404' else h)
        if n != s: viejas.append(p)
        if '--revisa' not in sys.argv: f.write_text(n, encoding='utf-8')
    if '--revisa' in sys.argv and viejas: sys.exit('ERROR: ejecuta scripts/plantilla.py; no están al día: ' + ', '.join(viejas))
    print(f'OK: {len(PAGINAS)} páginas')
