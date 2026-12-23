// Filtra la lista de obras que ya viene en la página.
{
const $ = id => document.getElementById(id), obras = [...$('obras').children], tipo = $('tipo'), deleg = $('delegacion');
const mdp = n => '$' + (n / 1e6).toLocaleString('es-MX', {minimumFractionDigits: 1, maximumFractionDigits: 1}) + ' mdp';
const llena = (s, k) => { for (const x of [...new Set(obras.map(o => o.dataset[k]))].sort((a, b) => a.localeCompare(b, 'es'))) s.add(new Option(x, x)); };
const filtra = () => {
  const l = obras.filter(o => !(o.hidden = (tipo.value && o.dataset.t !== tipo.value) || (deleg.value && o.dataset.d !== deleg.value)));
  $('obrasn').textContent = l.length ? `${l.length === 1 ? '1 obra o estudio' : l.length + ' obras y estudios'}, ${mdp(l.reduce((s, o) => s + +o.dataset.m, 0))}.` : 'Ninguna obra coincide. Prueba con otro tipo o delegación.';
};
llena(tipo, 't'); llena(deleg, 'd'); tipo.onchange = deleg.onchange = filtra; $('filtros').hidden = false; filtra();
}
