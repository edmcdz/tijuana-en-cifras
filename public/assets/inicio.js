// Los enlaces antiguos apuntaban a secciones de una sola página: se envían a su página nueva.
{
const h = location.hash.slice(1), A = {explorar: 'explorar.html', cambios: 'cambios.html', 'obras-y-contratos': 'obras.html', glosario: 'glosario.html'};
if (Object.hasOwn(A, h)) location.replace(A[h]);
else if (/^(quien|enque|para)(-|$)/.test(h)) location.replace('explorar.html#' + h);
}

// Las monedas muestran los pesos del renglón abierto; si todos están cerrados, las cien.
{
const figura = document.getElementById('monedas'), svg = figura.querySelector('svg'), monedas = [...svg.querySelectorAll('use')], texto = figura.querySelector('figcaption'), filas = [...document.querySelectorAll('.cien details')];
const pinta = () => {
  let desde = 0, hasta = 100, abierta = null;
  for (let i = 0, n = 0; i < filas.length; n += +filas[i++].dataset.n) if (filas[i].open) { abierta = filas[i].dataset; desde = n; hasta = n + +abierta.n; }
  monedas.forEach((m, i) => m.setAttribute('href', i >= desde && i < hasta ? '#si' : '#no'));
  texto.innerHTML = abierta ? `De cada 100 pesos, <strong>${abierta.n}</strong> ${abierta.n === '1' ? 'es' : 'son'} para <strong>${abierta.t.toLowerCase()}</strong>.` : 'Estos son los 100 pesos.';
  svg.setAttribute('aria-label', texto.textContent);
};
for (const f of filas) f.addEventListener('toggle', pinta);
pinta();
}
// La palabra viaja después de "#": así no se envía a ningún servidor, como promete privacidad.html.
document.getElementById('buscador').onsubmit = e => { e.preventDefault(); location.href = 'explorar.html#buscar=' + encodeURIComponent(document.getElementById('q').value.trim()); };
