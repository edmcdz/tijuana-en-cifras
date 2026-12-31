// Busca entre las zonas que ya vienen en la página. Sin JavaScript se ven todas.
{
const $ = id => document.getElementById(id), LOTE = 20, campo = $('colonia'), mas = $('mas');
// Sin acentos ni mayúsculas: “cañon” encuentra “Cañón”
const llano = t => t.normalize('NFD').replace(/[\u0300-\u036f]/g, '').toLowerCase();
const filas = [...$('zonas').rows].map(f => ({f, t: llano(f.cells[0].textContent.replace('Zona ', ' '))}));
let tope = LOTE;
const pinta = () => {
  const palabras = llano(campo.value).split(/\s+/).filter(Boolean), hay = filas.filter(({t}) => palabras.every(p => t.includes(p)));
  for (const {f} of filas) f.hidden = true;
  for (const {f} of hay.slice(0, tope)) f.hidden = false;
  const ve = Math.min(tope, hay.length);
  $('cuenta').textContent = !hay.length ? 'No encontramos esa colonia. Prueba con otra palabra: algunas aparecen con el nombre del fraccionamiento o del ejido.' : `${hay.length === 1 ? '1 zona' : hay.length + ' zonas'}${ve < hay.length ? `. Se ven las primeras ${ve}` : ''}.`;
  mas.hidden = ve >= hay.length;
};
campo.oninput = () => { tope = LOTE; pinta(); };
mas.onclick = () => { tope += 50; pinta(); };
$('filtro').classList.add('listo'); pinta();
}
