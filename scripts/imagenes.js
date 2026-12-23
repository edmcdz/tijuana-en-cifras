#!/usr/bin/env node
// Dibuja las imágenes que aparecen al compartir el sitio y el repositorio, con las cifras de presupuesto.json.
// Requiere Playwright con Chromium: npm install --no-save playwright && npx playwright install chromium
const {chromium} = require('playwright'), fs = require('fs'), path = require('path');
const RAIZ = path.join(__dirname, '..'), lee = f => fs.readFileSync(path.join(RAIZ, f));

const D = JSON.parse(lee('public/datos/presupuesto.json')), total = +D.total;
const personal = Math.round(D.historia['2026'].c['1'] / D.historia['2026'].t * 100);
const millones = '$' + (total / 1e6).toLocaleString('en-US', {minimumFractionDigits: 1, maximumFractionDigits: 1}) + ' millones';
const renglones = (lee('public/datos/presupuesto-tijuana-2026.csv').toString().trim().split('\n').length - 1).toLocaleString('en-US');
const SITIO = 'presupuesto-tijuana.pages.dev';

const marca = '<div class="marca"><svg viewBox="0 0 32 32"><circle cx="16" cy="16" r="15" fill="#c9994a"/><circle cx="16" cy="16" r="10" fill="#eef4f4"/></svg>Presupuesto Tijuana</div>';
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
    await p.screenshot({path: path.join(RAIZ, archivo)});
    console.log('OK:', archivo);
  }
  await navegador.close();
})();
