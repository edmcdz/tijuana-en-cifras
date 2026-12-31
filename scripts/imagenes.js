#!/usr/bin/env node
// Dibuja las imágenes que aparecen al compartir el sitio y el repositorio, con las cifras de presupuesto.json.
// Requiere Playwright con Chromium: npm install --no-save playwright && npx playwright install chromium
const {chromium} = require('playwright'), fs = require('fs'), path = require('path');
const RAIZ = path.join(__dirname, '..'), lee = f => fs.readFileSync(path.join(RAIZ, f));

const D = JSON.parse(lee('public/datos/presupuesto.json')), total = +D.total;
const personal = Math.round(D.historia['2026'].c['1'] / D.historia['2026'].t * 100);
const millones = '$' + (total / 1e6).toLocaleString('en-US', {minimumFractionDigits: 1, maximumFractionDigits: 1}) + ' millones';
const renglones = (lee('public/datos/presupuesto-tijuana-2026.csv').toString().trim().split('\n').length - 1).toLocaleString('en-US');
const SITIO = 'tijuanaencifras.org';

const marca = '<div class="marca"><svg viewBox="0 0 32 32"><circle cx="16" cy="16" r="15" fill="#c9994a"/><circle cx="16" cy="16" r="10" fill="#eef4f4"/></svg>Tijuana en Cifras</div>';
const monedas = columnas => `<svg class="monedas" viewBox="0 0 ${columnas * 10} ${1000 / columnas}">` + Array.from({length: 100}, (_, i) => {
  const x = i % columnas * 10 + 5, y = Math.floor(i / columnas) * 10 + 5;
  return i < personal
    ? `<circle cx="${x}" cy="${y}" r="4.3" fill="#c9994a"/><circle cx="${x}" cy="${y}" r="2.9" fill="#f3f6f6"/>`
    : `<circle cx="${x}" cy="${y}" r="4" fill="none" stroke="#8fbac1" stroke-width=".5"/><circle cx="${x}" cy="${y}" r="2.7" fill="none" stroke="#8fbac1" stroke-width=".3"/>`;
}).join('') + '</svg>';
const leyenda = salto => `<p>De cada 100 pesos,${salto}<b>${personal} pagan al personal</b></p>`;

const IMAGENES = [
  // Sitio: WhatsApp, Facebook, X y demás (og:image)
  {archivo: 'public/assets/compartir.png', ancho: 1200, alto: 630, html: `<style>
    body{padding:60px 64px;display:grid;grid-template-columns:1fr 410px;gap:56px}
    .izq{display:flex;flex-direction:column;justify-content:space-between}h1{font-size:67px}
    .der{display:flex;flex-direction:column;justify-content:space-between}
    </style><div class="izq">${marca}<h1>El presupuesto de Tijuana, en números fáciles de leer</h1><p><b>${millones}</b> en 2026<br>${SITIO}</p></div>
    <div class="der">${monedas(10)}${leyenda('<br>')}</div>`},
  // Repositorio: se sube a mano en GitHub, Settings > General > Social preview
  {archivo: '.github/social-preview.png', ancho: 1280, alto: 640, html: `<style>
    body{padding:64px 72px;display:flex;flex-direction:column;justify-content:space-between}
    h1{font-size:76px}.monedas{margin-bottom:18px}
    </style>${marca}<div><h1>El presupuesto<br>de Tijuana, en datos abiertos</h1>
    <p style="margin-top:26px;font-size:32px"><b>${renglones} renglones</b> en CSV y JSON, con código abierto</p></div>
    <div>${monedas(50)}${leyenda(' ')}</div>`},
];

// Una por sección: toma el título principal de la página, que ya trae la cifra. Por eso se ejecuta después de extraer.py.
const SECCIONES = [ // página, etiqueta, fuente, dirección
  ['explorar', 'Presupuesto · 2026', 'Tesorería Municipal de Tijuana', '/explorar'],
  ['cambios', 'Presupuesto · 2020 a 2026', 'Tesorería Municipal de Tijuana e INEGI', '/cambios'],
  ['gasto-real', 'Gasto real · 2025', 'Cuenta Pública 2025 de Tijuana', '/gasto-real'],
  ['ingresos', 'Ingresos · 2027', 'Ley de Ingresos de Tijuana 2027', '/ingresos'],
  ['obras', 'Obras y contratos de Tijuana · 2026', 'Programa anual de obra pública 2026', '/obras'],
  ['personal', 'Personal del municipio · 2026', 'Comparativo de plazas 2025-2026, Tesorería de Tijuana', '/personal'],
  ['dependencias/bomberos/index', 'Bomberos · 2026', 'Tesorería Municipal de Tijuana', '/dependencias/bomberos'],
  ['temas/presupuesto-2026/index', 'Presupuesto de egresos · 2026', 'Acta 32 de Cabildo de Tijuana', '/temas/presupuesto-2026'],
  ['temas/combustible/index', 'Combustible · 2026', 'Tesorería Municipal de Tijuana', '/temas/combustible'],
  ['temas/obra-publica/index', 'Obra pública · 2026', 'Tesorería Municipal de Tijuana', '/temas/obra-publica'],
  ['temas/personal-por-dependencia/index', 'Personal por dependencia · 2026', 'Tesorería Municipal de Tijuana', '/temas/personal-por-dependencia'],
  ['temas/predial-2027/index', 'Predial · 2027', 'Periódico Oficial del Estado, 30 de diciembre de 2026', '/temas/predial-2027'],
  ['temas/valores-catastrales/index', 'Valor del suelo · 2026 y 2027', 'Periódico Oficial del Estado de Baja California', '/temas/valores-catastrales'],
  ['temas/tarifas-2027/index', 'Trámites municipales · 2027', 'Ley de Ingresos de Tijuana 2027', '/temas/tarifas-2027'],
  ['datos', 'Datos abiertos · 2020 a 2026', 'Documentos oficiales del municipio de Tijuana', '/datos'],
];
for (const [pagina, etiqueta, fuente, ruta] of SECCIONES) {
  const h1 = lee(`public/${pagina}.html`).toString().match(/<h1>([\s\S]*?)<\/h1>/)[1].replace(/<!--.*?-->/g, '');
  IMAGENES.push({archivo: `public/assets/compartir/${ruta.split('/').pop()}.png`, ancho: 1200, alto: 630, html: `<style>
    body{padding:60px 64px;display:flex;flex-direction:column;justify-content:space-between}h1{font-size:${h1.length > 60 ? 68 : 80}px}.et{color:#e3b873;font-weight:650;margin-bottom:18px;font-size:32px}
    </style>${marca}<div><p class="et">${etiqueta}</p><h1>${h1}</h1></div><p>Fuente: ${fuente}<br><b>${SITIO}${ruta}</b></p>`});
}

(async () => {
  const navegador = await chromium.launch();
  for (const {archivo, ancho, alto, html} of IMAGENES) {
    const p = await navegador.newPage({viewport: {width: ancho, height: alto}});
    await p.setContent(`<!doctype html><html lang="es-MX"><meta charset="utf-8"><style>
      @font-face{font-family:Archivo;src:url(data:font/woff2;base64,${lee('public/assets/fuentes-tipograficas/archivo.woff2').toString('base64')});font-weight:100 900;font-stretch:62% 125%}
      *{box-sizing:border-box;margin:0}body{width:${ancho}px;height:${alto}px;background:#0b4753;color:#fff;font:28px/1.4 Archivo}
      h1{font-weight:680;font-stretch:108%;letter-spacing:-.015em;line-height:1.08;text-wrap:balance}
      p{color:#c0dce0}b{color:#fff;font-weight:680}svg{display:block;width:100%}
      .marca{display:flex;gap:14px;align-items:center;font-size:30px;font-weight:700;font-stretch:108%}.marca svg{width:42px}
      </style>${html}</html>`);
    await p.evaluate(() => document.fonts.ready);
    fs.mkdirSync(path.dirname(path.join(RAIZ, archivo)), {recursive: true});
    await p.screenshot({path: path.join(RAIZ, archivo)});
    console.log('OK:', archivo);
  }
  await navegador.close();
})();
