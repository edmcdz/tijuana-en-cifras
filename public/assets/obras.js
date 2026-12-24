// Filtra por delegación las obras que ya vienen en la página, agrupadas por tipo.
{
const $ = id => document.getElementById(id), deleg = $('delegacion'), grupos = [...$('obras').children], de = g => [...g.querySelectorAll('.lista li')], obras = grupos.flatMap(de);
const dinero = l => { const n = l.reduce((s, o) => s + +o.dataset.m, 0); return n < 1e6 ? '$' + Math.round(n).toLocaleString('es-MX') : '$' + (n / 1e6).toLocaleString('es-MX', {minimumFractionDigits: 1, maximumFractionDigits: 1}) + ' millones'; };
const filtra = () => {
  for (const o of obras) o.hidden = deleg.value && o.dataset.d !== deleg.value;
  const visibles = l => l.filter(o => !o.hidden), montos = grupos.map(g => visibles(de(g)).reduce((s, o) => s + +o.dataset.m, 0));
  grupos.forEach((g, i) => {
    const l = visibles(de(g)), [nombre, barra, monto] = g.querySelector('summary').children, uno = nombre.firstChild.textContent.startsWith('Estudios') ? 'estudio' : 'obra';
    g.hidden = !l.length; g.firstChild.open = !!deleg.value;
    nombre.lastChild.textContent = `${l.length} ${uno}${l.length === 1 ? '' : 's'}`; barra.firstChild.style.width = montos[i] / Math.max(...montos) * 100 + '%'; monto.textContent = dinero(l);
  });
  const l = visibles(obras);
  $('obrasn').textContent = `${l.length === 1 ? '1 obra o estudio' : l.length + ' obras y estudios'}, ${dinero(l)}.`;
};
for (const x of [...new Set(obras.map(o => o.dataset.d))].sort((a, b) => a.localeCompare(b, 'es'))) deleg.add(new Option(x, x));
deleg.onchange = filtra; $('filtros').hidden = false;
}
