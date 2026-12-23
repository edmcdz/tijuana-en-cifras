// Los enlaces antiguos apuntaban a secciones de una sola página: se envían a su página nueva.
{
const h = location.hash.slice(1), A = {explorar: 'explorar.html', cambios: 'cambios.html', 'obras-y-contratos': 'obras.html', glosario: 'glosario.html'};
if (Object.hasOwn(A, h)) location.replace(A[h]);
else if (/^(quien|enque|para)(-|$)/.test(h)) location.replace('explorar.html#' + h);
}
