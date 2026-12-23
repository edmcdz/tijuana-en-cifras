// La gráfica se dibuja con las cifras de la tabla que ya viene en la página.
{
const $ = id => document.getElementById(id);
const filas = [...$('historia-tabla').querySelectorAll('tbody tr')], nombres = [...$('historia-tabla').querySelectorAll('thead th')].slice(1).map(t => t.textContent);
const millones = n => (n / 1e6).toLocaleString('es-MX', {maximumFractionDigits: n < 1e7 ? 1 : 0});
const pinta = s => {
  const v = filas.map(f => +f.cells[s + 1].dataset.v), a = filas.map(f => f.cells[0].textContent), mayor = Math.max(...v), u = v.length - 1;
  $('columnas').innerHTML = v.map((x, i) => `<div><span class="num">${millones(x)}</span><i style="height:calc((100% - 66px) * ${x / mayor})"></i><small>${a[i]}</small></div>`).join('');
  $('serie').textContent = `${nombres[s]}: de ${millones(v[0])} millones en ${a[0]} a ${millones(v[u])} millones en ${a[u]}.`;
  [...$('series').children].forEach((b, i) => b.setAttribute('aria-pressed', i === s));
};
$('series').innerHTML = nombres.map((n, i) => `<button type="button" data-s="${i}">${n}</button>`).join('');
$('series').onclick = e => { const b = e.target.closest('button'); if (b) pinta(+b.dataset.s); };
$('grafica').hidden = false; $('historia-tabla').open = false; pinta(0);
}
