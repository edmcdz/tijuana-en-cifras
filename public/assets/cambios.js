// La gráfica se dibuja con las cifras de la tabla que ya viene en la página. data-f lleva cada año a precios de diciembre de 2025.
{
const $ = id => document.getElementById(id);
const filas = [...$('historia-tabla').querySelectorAll('tbody tr')], nombres = [...$('historia-tabla').querySelectorAll('thead th')].slice(1, -1).map(t => t.textContent);
const millones = n => (n / 1e6).toLocaleString('es-MX', {maximumFractionDigits: n < 1e7 ? 1 : 0});
const anios = filas.map(f => f.cells[0].textContent), u = anios.length - 1;
let serie = 0, real = 1;
const datos = s => filas.map(f => { const n = +f.cells[s + 1].dataset.v; return {n, v: real ? n * f.dataset.f : n}; });
const cambio = d => { const p = (d[u].v / d[0].v - 1) * 100, x = p < -99 ? Math.round(p * 10) / 10 : Math.round(p); return !d[0].v ? '' : x > 0 ? `+${x}%` : x < 0 ? `−${-x}%` : 'Igual'; };
const columnas = (d, alto) => { const mayor = Math.max(...d.map(x => x.v)); return d.map((x, i) => alto(x, i, `<i style="height:calc((100% - var(--cab)) * ${x.v / mayor})"><b style="height:${x.v ? x.n / x.v * 100 : 100}%"></b></i>`)).join(''); };
const pinta = () => {
  const d = datos(serie);
  $('columnas').innerHTML = columnas(d, (x, i, c) => `<div><span class="num">${millones(x.v)}</span>${c}<small>${anios[i]}</small></div>`);
  $('serie-nombre').textContent = nombres[serie];
  $('serie').textContent = `De ${millones(d[0].v)} a ${millones(d[u].v)} millones entre ${anios[0]} y ${anios[u]} (${cambio(d)}), ${real ? 'a precios de diciembre de 2025' : 'en pesos de cada año, sin descontar la inflación'}.`;
  $('leyenda').hidden = !real;
  for (const b of $('modo').children) b.setAttribute('aria-pressed', +b.dataset.m === real);
  [...$('series').children].forEach((b, s) => { const x = datos(s); b.setAttribute('aria-pressed', s === serie); b.lastChild.textContent = cambio(x); b.children[1].innerHTML = columnas(x, (_, i, c) => c); });
};
$('series').innerHTML = nombres.map((n, i) => `<button type="button" data-s="${i}"><span>${n}</span><span class="mini" aria-hidden="true"></span><span class="num"></span></button>`).join('');
$('series').onclick = e => { const b = e.target.closest('button'); if (b) { serie = +b.dataset.s; pinta(); $('modo').scrollIntoView({block: 'nearest'}); } };
$('modo').onclick = e => { const b = e.target.closest('button'); if (b) { real = +b.dataset.m; pinta(); } };
$('grafica').hidden = false; $('historia-tabla').open = false; pinta();
}
