// Todo el sitio se dibuja a partir de datos/presupuesto.json (lo genera scripts/extraer.py).
{
const $ = id => document.getElementById(id);
const esc = s => String(s).replace(/[&<>"']/g, c => '&#' + c.charCodeAt(0) + ';');
const miles = (n, d = 0) => n.toLocaleString('es-MX', {minimumFractionDigits: d, maximumFractionDigits: d});
const mdp = n => Math.abs(n) >= 1e6 ? `$${miles(n / 1e6, 1)} mdp` : `$${miles(n)}`;
const signo = n => (n > 0 ? '+' : n < 0 ? '−' : '') + mdp(Math.abs(n));
const pct = (a, b) => { const x = b ? a / b * 100 : 0; return x > 0 && x < .1 ? '<0.1%' : miles(x, 1) + '%'; };
const suma = l => l.reduce((s, r) => s + r.m, 0);

const CAP = {
  1: ['Personal', 'Sueldos, aguinaldos, prestaciones y seguridad social de quienes trabajan en el municipio', 'Servicios personales'],
  2: ['Materiales y combustible', 'Gasolina, refacciones, asfalto, uniformes y papelería', 'Materiales y suministros'],
  3: ['Servicios y rentas', 'Renta de vehículos y maquinaria, luz, mantenimiento, asesorías y difusión', 'Servicios generales'],
  4: ['Subsidios y apoyos', 'Dinero que se transfiere a organismos, a la seguridad social y a personas', 'Transferencias, asignaciones, subsidios y otras ayudas'],
  5: ['Equipo y mobiliario', 'Compra de vehículos, cómputo, maquinaria y licencias', 'Bienes muebles, inmuebles e intangibles'],
  6: ['Obra pública', 'Calles, drenaje pluvial, edificios y espacios públicos', 'Inversión pública'],
  7: ['Créditos y reservas', 'Fondos de fomento económico y reserva para imprevistos', 'Inversiones financieras y otras provisiones'],
  8: ['Convenios', 'Aportaciones por convenios', 'Participaciones y aportaciones'],
  9: ['Deuda', 'Gastos asociados a la deuda pública', 'Deuda pública']};
const FIN = {1: 'Gobierno', 2: 'Desarrollo social', 3: 'Desarrollo económico'};
const FUN = {'1.2': 'Justicia', '1.3': 'Coordinación de la política de gobierno', '1.5': 'Asuntos financieros y hacendarios', '1.7': 'Orden público y seguridad', '1.8': 'Otros servicios generales',
  '2.1': 'Protección ambiental', '2.2': 'Vivienda y servicios a la comunidad', '2.3': 'Salud', '2.4': 'Recreación y cultura', '2.5': 'Educación', '2.6': 'Protección social', '2.7': 'Otros asuntos sociales',
  '3.1': 'Asuntos económicos y comerciales', '3.9': 'Otros asuntos económicos'};

const iniciar = D => {
  const T = D.total, filas = [], ramo = {}, uni = {};
  for (const r of D.ramos) { ramo[r.id] = r.n; for (const u of r.u) { uni[r.id + '.' + u.id] = u; for (const [c, p, m] of u.p) filas.push({r: r.id, u: r.id + '.' + u.id, c, p: String(p), m}); } }
  const deCap = c => suma(filas.filter(f => f.c[0] === String(c)));

  // --- Portada: 100 pesos repartidos por el método de restos mayores
  const g = [1, 3, 4, 2, 6, 5].map(c => ({t: CAP[c][0], d: CAP[c][1], m: deCap(c), ir: `enque-${c}`}));
  g.push({t: 'Lo demás', d: 'Créditos y reservas, convenios y gastos de deuda', m: T - suma(g), ir: 'enque'});
  g.forEach(x => { x.e = x.m / T * 100; x.n = Math.floor(x.e); });
  [...g].sort((a, b) => (b.e - b.n) - (a.e - a.n)).slice(0, 100 - g.reduce((s, x) => s + x.n, 0)).forEach(x => x.n++);
  $('cien').innerHTML = g.map(x => `<button data-ir="${x.ir}" aria-label="${x.n} de cada 100 pesos: ${esc(x.t)}, ${mdp(x.m)}. Ver desglose"><b class="num">$${x.n}</b><span>${esc(x.t)} <small>${esc(x.d)}. ${mdp(x.m)}</small></span><span class="monedas">${'<i></i>'.repeat(x.n)}</span></button>`).join('');

  // --- Explorador
  const nomP = c => D.partidas[c].n, nivelPartida = {k: f => f.c, n: nomP, s: c => 'Partida ' + c};
  const VISTAS = {
    quien: {t: 'Quién lo gasta', d: 'Dependencia, unidad que ejecuta y partida.', nada: 'Elige una dependencia para ver sus unidades.', L: [
      {k: f => f.r, n: k => ramo[k]}, {k: f => f.u, n: k => uni[k].n, s: k => 'Unidad ' + k.replace('.', '-')}, nivelPartida]},
    enque: {t: 'En qué se gasta', d: 'Capítulo, concepto, partida y qué unidades la usan.', L: [
      {k: f => f.c[0], n: k => CAP[k][0], s: k => `Capítulo ${k}0000: ${CAP[k][2]}`}, {k: f => f.c.slice(0, 2), n: k => D.conceptos[k], s: k => `Concepto ${k}000`}, nivelPartida,
      {k: f => f.u, n: k => uni[k].n, s: k => ramo[k.slice(0, 2)]}]},
    para: {t: 'Para qué se gasta', d: 'Finalidad, función, programa y partida.', L: [
      {k: f => D.programas[f.p].f[0], n: k => FIN[k]}, {k: f => D.programas[f.p].f.slice(0, 3), n: k => FUN[k], s: k => 'Función ' + k}, {k: f => f.p, n: k => D.programas[k].n, s: k => 'Programa ' + k}, nivelPartida]}};
  let vista = 'quien', ruta = [], todas = false, abierta = null;
  const agrupa = (l, k) => { const o = {}; for (const f of l) (o[k(f)] ??= {k: k(f), m: 0, n: 0}, o[k(f)].m += f.m, o[k(f)].n++); return Object.values(o).sort((a, b) => b.m - a.m); };
  const fila = (o, base, max, attr, ir, sub, nombre) => `<button class="fila" ${attr}><span>${esc(nombre)}${sub ? `<small>${esc(sub)}</small>` : ''}</span><span class="pista"><i style="width:${Math.max(0, o.m / max * 100)}%"></i></span><span class="num">${mdp(o.m)}</span><span class="num pct">${pct(o.m, base)}</span><span class="ir" aria-hidden="true">${ir}</span></button>`;

  const pinta = () => {
    const V = VISTAS[vista], L = V.L;
    for (const b of $('tabs').children) b.setAttribute('aria-pressed', b.dataset.v === vista);
    let l = filas; ruta.forEach((k, i) => l = l.filter(f => L[i].k(f) === k));
    const niv = L[ruta.length], tot = suma(l), gr = agrupa(l, niv.k), hoja = ruta.length === L.length - 1;
    $('ruta').innerHTML = ruta.length ? [`<button data-n="0">Todo el presupuesto</button>`, ...ruta.map((k, i) => i < ruta.length - 1 ? `<button data-n="${i + 1}">${esc(L[i].n(k))}</button>` : `<span aria-current="page">${esc(L[i].n(k))}</span>`)].join('<span aria-hidden="true">/</span>') : '';
    const ult = ruta.length - 1, sel = ruta[ult];
    $('titulo').textContent = ruta.length ? L[ult].n(sel) : 'Todo el presupuesto';
    $('monto').textContent = mdp(tot);
    const def = vista === 'enque' && ruta.length === 3 ? D.partidas[sel].d : '';
    $('detalle').textContent = ruta.length ? `${pct(tot, T)} del presupuesto total. ${def}` : V.d;
    const max = gr[0].m, ver = todas ? gr : gr.slice(0, 15);
    $('filas').innerHTML = ver.map(o => {
      const d = hoja && niv === nivelPartida ? D.partidas[o.k].d || 'El clasificador oficial no incluye una definición legible para esta partida.' : '';
      return `<li>${hoja && !d ? fila(o, tot, max, 'data-u="' + o.k + '"', '›', niv.s?.(o.k), niv.n(o.k)) : hoja ? fila(o, tot, max, `data-d="${o.k}" aria-expanded="${abierta === o.k}"`, abierta === o.k ? '−' : '+', niv.s?.(o.k), niv.n(o.k)) + (abierta === o.k ? `<p class="def">${esc(d)}</p>` : '') : fila(o, tot, max, `data-k="${o.k}"`, '›', niv.s?.(o.k), niv.n(o.k))}</li>`; }).join('');
    $('mas').hidden = todas || gr.length <= 15; $('mas').textContent = `Mostrar las ${gr.length}`;
  };
  const guarda = () => history.replaceState(null, '', '#' + [vista, ...ruta.map(k => k.replaceAll('.', '_'))].join('-'));
  const ve = (v, r) => { vista = v; ruta = r; todas = false; abierta = null; $('q').value = ''; resultados(); pinta(); guarda(); };
  const desdeHash = h => { const [v, ...r] = h.split('-'); if (!VISTAS[v]) return false; const k = r.map(x => x.replaceAll('_', '.'));
    let l = filas; const L = VISTAS[v].L; if (k.length >= L.length) return false;
    for (const [i, x] of k.entries()) { l = l.filter(f => L[i].k(f) === x); if (!l.length) return false; } ve(v, k); return true; };
  const foco = () => $('explorar').scrollIntoView();

  const norm = s => s.normalize('NFD').replace(/[\u0300-\u036f]/g, '').toLowerCase();
  const indice = [
    ...agrupa(filas, f => f.r).map(o => ({...o, t: ramo[o.k], s: 'Dependencia', ir: ['quien', [o.k]]})),
    ...agrupa(filas, f => f.u).map(o => ({...o, t: uni[o.k].n, s: 'Unidad de ' + ramo[o.k.slice(0, 2)], x: uni[o.k].o, ir: ['quien', [o.k.slice(0, 2), o.k]]})),
    ...agrupa(filas, f => f.c).map(o => ({...o, t: nomP(o.k), s: 'Partida ' + o.k, x: D.partidas[o.k].d, ir: ['enque', [o.k[0], o.k.slice(0, 2), o.k]]})),
    ...agrupa(filas, f => f.c.slice(0, 2)).map(o => ({...o, t: D.conceptos[o.k], s: `Concepto ${o.k}000`, ir: ['enque', [o.k[0], o.k]]})),
    ...agrupa(filas, f => f.p).map(o => ({...o, t: D.programas[o.k].n, s: 'Programa ' + o.k, ir: ['para', [D.programas[o.k].f[0], D.programas[o.k].f.slice(0, 3), o.k]]}))]
    .map(o => ({...o, b: norm(o.t + ' ' + o.s), y: norm(o.x || '')})).sort((a, b) => b.m - a.m);
  let hallados = [];
  function resultados() {
    const q = norm($('q').value.trim()).split(/\s+/).filter(Boolean); $('arbol').hidden = q.length > 0; $('hallazgos').hidden = !q.length;
    if (!q.length) return;
    const en = k => indice.filter(o => q.every(w => o[k].includes(w)));
    const a = en('b'); hallados = [...a, ...indice.filter(o => !a.includes(o) && q.every(w => (o.b + ' ' + o.y).includes(w)))].slice(0, 40);
    $('cuenta').textContent = hallados.length ? `${hallados.length === 40 ? 'Primeros 40' : hallados.length} resultado${hallados.length === 1 ? '' : 's'}. Un mismo peso puede aparecer en su dependencia, unidad, concepto, partida y programa: no los sumes.` : 'Sin resultados. Prueba con otra palabra, por ejemplo “combustible” o “bomberos”.';
    $('halla').innerHTML = hallados.map((o, i) => `<li>${fila(o, T, hallados.reduce((m, x) => Math.max(m, x.m), 0), `data-h="${i}"`, '›', o.s, o.t)}</li>`).join('');
  }
  $('tabs').innerHTML = Object.entries(VISTAS).map(([k, v]) => `<button data-v="${k}">${v.t}</button>`).join('');
  $('tabs').onclick = e => { const b = e.target.closest('button'); if (b) ve(b.dataset.v, []); };
  $('ruta').onclick = e => { const b = e.target.closest('button'); if (b) ve(vista, ruta.slice(0, +b.dataset.n)); };
  $('filas').onclick = e => { const b = e.target.closest('button'); if (!b) return;
    if (b.dataset.k) { ve(vista, [...ruta, b.dataset.k]); foco(); $('titulo').focus({preventScroll: true}); }
    else if (b.dataset.u) { ve('quien', [b.dataset.u.slice(0, 2), b.dataset.u]); foco(); }
    else { abierta = abierta === b.dataset.d ? null : b.dataset.d; const d = b.dataset.d; pinta(); $('filas').querySelector(`[data-d="${d}"]`).focus({preventScroll: true}); } };
  $('mas').onclick = () => { todas = true; pinta(); };
  $('q').oninput = resultados;
  $('halla').onclick = e => { const b = e.target.closest('button'); if (b) { ve(...hallados[+b.dataset.h].ir); foco(); } };
  $('cien').onclick = e => { const b = e.target.closest('button'); if (b && desdeHash(b.dataset.ir)) foco(); };
  addEventListener('hashchange', () => { if (desdeHash(location.hash.slice(1))) foco(); });
  pinta();

  // --- Historia
  const A = [2020, 2021, 2022, 2023, 2024, 2025, 2026], H = {t: 'Total', 1: 'Personal', 3: 'Servicios y rentas', 4: 'Subsidios y apoyos', 6: 'Obra pública', 9: 'Deuda'};
  const historia = k => { const v = A.map(a => k === 't' ? D.historia[a].t : D.historia[a].c[k] || 0), mx = Math.max(...v);
    $('columnas').innerHTML = v.map((x, i) => `<div><span class="num">${x && x < 1e7 ? miles(x / 1e6, 1) : miles(x / 1e6)}</span><i style="height:${x / mx * 86}%" title="${A[i]}: ${mdp(x)}"></i></div>`).join('');
    for (const b of $('series').children) b.setAttribute('aria-pressed', b.dataset.s === k); };
  $('series').innerHTML = Object.keys(H).sort((a, b) => (b === 't') - (a === 't')).map(k => `<button data-s="${k}">${H[k]}</button>`).join('');
  $('series').onclick = e => { const b = e.target.closest('button'); if (b) historia(b.dataset.s); }; historia('t');

  // --- 2025 contra 2026
  const c5 = D.historia[2025].c, c6 = D.historia[2026].c, dif = Object.keys(CAP).map(k => ({k, a: c5[k] || 0, b: c6[k] || 0})).map(x => ({...x, d: x.b - x.a})), mxd = Math.max(...dif.map(x => Math.abs(x.d)));
  $('cambios-filas').innerHTML = dif.map(x => `<div class="cambio"><span>${CAP[x.k][0]}</span><span class="num v25">${mdp(x.a)}</span><span class="num v26">${mdp(x.b)}</span><span class="eje"><i class="${x.d < 0 ? 'b' : 'a'}" style="width:${Math.abs(x.d) / mxd * 50}%"></i></span><span class="num">${signo(x.d)}</span></div>`).join('');
  const p6 = Object.fromEntries(agrupa(filas, f => f.c).map(o => [o.k, o.m])), dp = Object.entries(D.partidas).map(([c, p]) => ({c, n: p.n, a: p.a, b: p6[c] || 0, d: (p6[c] || 0) - p.a})).sort((x, y) => y.d - x.d);
  const li = x => `<li><span>${esc(x.n)}<small class="num">${mdp(x.a)} a ${mdp(x.b)}</small></span><span class="num">${signo(x.d)}</span></li>`;
  $('suben').innerHTML = dp.slice(0, 6).map(li).join(''); $('bajan').innerHTML = dp.slice(-6).reverse().map(li).join('');

  // --- Obra, contratos y plazas
  let tipo = '', largo = false; const tipos = [...new Set(D.obras.map(o => o.tipo))];
  const obras = () => { const l = D.obras.filter(o => !tipo || o.tipo === tipo).sort((a, b) => b.monto - a.monto);
    for (const b of $('tipos').children) b.setAttribute('aria-pressed', b.dataset.t === tipo);
    $('obrasmas').hidden = largo || l.length <= 10; $('obrasmas').textContent = `Mostrar las ${l.length}`;
    $('obras').innerHTML = (largo ? l : l.slice(0, 10)).map(o => `<li><span>${esc(o.obra)}<small>${esc([o.tipo, o.delegacion === 'Todas' ? 'Todas las delegaciones' : o.delegacion].filter(Boolean).join(', '))}</small></span><span class="num">${mdp(o.monto)}</span></li>`).join('');
    $('obrasn').textContent = `${l.length} obras y estudios, ${mdp(l.reduce((s, o) => s + o.monto, 0))}.`; };
  $('tipos').innerHTML = ['', ...tipos].map(t => `<button data-t="${esc(t)}">${esc(t || 'Todas')}</button>`).join('');
  $('tipos').onclick = e => { const b = e.target.closest('button'); if (b) { tipo = b.dataset.t; largo = false; obras(); } }; $('obrasmas').onclick = () => { largo = true; obras(); }; obras();
  $('contratos').innerHTML = D.contratos.map(c => `<li><span>${esc(c.concepto)}<small>${esc(c.proveedor)}</small></span><span class="num">${mdp(+c.monto_iva_incluido)}</span></li>`).join('');
  $('plazas').innerHTML = D.plazas.map(([n, a, b]) => `<li><span>${esc(n)}<small class="num">${miles(a)} en 2025</small></span><span class="num">${miles(b)}</span></li>`).join('');
  const h = location.hash.slice(1); if (h && desdeHash(h)) foco();
};
fetch('datos/presupuesto.json').then(r => { if (!r.ok) throw Error(r.status); return r.json(); }).then(iniciar)
  .catch(e => { console.error(e); for (const x of document.querySelectorAll('[data-carga]')) x.innerHTML = '<p class="fallo">No se pudieron cargar los datos. Recarga la página; si abriste el archivo desde tu computadora, usa un servidor local (ver “Cómo funciona”).</p>'; });
}
