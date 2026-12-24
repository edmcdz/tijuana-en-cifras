// Explorador: se dibuja a partir de datos/presupuesto.json (lo genera scripts/extraer.py).
{
const $ = id => document.getElementById(id);
const esc = s => String(s).replace(/[&<>"']/g, c => '&#' + c.charCodeAt(0) + ';');
const miles = (n, d = 0) => n.toLocaleString('es-MX', {minimumFractionDigits: d, maximumFractionDigits: d});
const mdp = n => Math.abs(n) >= 1e6 ? `$${miles(n / 1e6, 1)} millones` : `$${miles(n)}`;
const pct = (a, b) => { const x = b ? a / b * 100 : 0; return x > 0 && x < .1 ? '<0.1%' : miles(x, 1) + '%'; };
const HABITANTES = 1922523; // Censo 2020, INEGI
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
  // Medidas: el mismo monto en millones, por habitante o de cada $100 del presupuesto total.
  const chico = n => n > 0 && n < .01 ? '<$0.01' : '$' + miles(n, n < 100 ? 2 : 0);
  const MEDIDAS = {mdp, hab: n => chico(n / HABITANTES), cien: n => chico(n / T * 100)};
  let medida = mdp;
  // El proyecto 2025 solo se compara por tipo de gasto: las partidas son las mismas en ambos años.
  const en2025 = k => Object.entries(D.partidas).reduce((s, [c, p]) => c.startsWith(k) ? s + p.a : s, 0);
  let vista = 'quien', ruta = [], todas = false, abierta = null;
  const agrupa = (l, k) => { const o = {}; for (const f of l) (o[k(f)] ??= {k: k(f), m: 0, n: 0}, o[k(f)].m += f.m, o[k(f)].n++); return Object.values(o).sort((a, b) => b.m - a.m); };
  const fila = (o, base, max, attr, ir, sub, nombre) => `<button type="button" class="fila" ${attr}><span>${esc(nombre)}${sub ? `<small>${esc(sub)}</small>` : ''}</span><span class="pista" aria-hidden="true"><i style="width:${Math.max(0, o.m / max * 100)}%"></i></span><span class="num">${medida(o.m)}</span><span class="num pct">${pct(o.m, base)}</span><span class="ir" aria-hidden="true">${ir}</span></button>`;

  // Mapa de rectángulos (treemap "squarified"): el área es el dinero. Repite la lista de abajo, que es la versión accesible.
  let celdas = [];
  const mapa = (gr, tot, niv, hoja) => {
    const caja = $('mapa'), W = caja.parentElement.clientWidth, H = W < 600 ? 360 : 340, todo = gr.filter(o => o.m > 0);
    caja.hidden = todo.length < 2 || !W; if (caja.hidden) return;
    let l = todo.filter((o, i) => o.m / tot > .008 && i < 24); const resto = todo.slice(l.length);
    if (resto.length === 1) l = todo; else if (resto.length) l = [...l, {resto: resto.length, m: suma(resto)}];
    const total = suma(l), px = l.map(o => o.m / total * W * H); celdas = [];
    for (let i = 0, x = 0, y = 0, w = W, h = H; i < l.length;) {
      const lado = Math.min(w, h), peor = (n, s) => Math.max(...px.slice(i, n).map(a => Math.max(lado * lado * a / (s * s), s * s / (lado * lado * a))));
      let n = i + 1, s = px[i]; while (n < l.length && peor(n + 1, s + px[n]) <= peor(n, s)) s += px[n++];
      const g = s / lado; let d = 0;
      for (; i < n; i++) { const t = px[i] / g; celdas.push({o: l[i], c: w >= h ? [x, y + d, g, t] : [x + d, y, t, g]}); d += t; }
      if (w >= h) { x += g; w -= g; } else { y += g; h -= g; }
    }
    caja.style.height = H + 'px';
    caja.innerHTML = celdas.map(({o, c}, i) => `<div data-i="${i}" class="${o.resto ? 'resto' : ''}" style="left:${c[0]}px;top:${c[1]}px;width:${Math.max(1, c[2] - 2)}px;height:${Math.max(1, c[3] - 2)}px"><span><b>${esc(celdas[i].n = o.resto ? `Otros ${o.resto}` : niv.n(o.k)).replace(/^Secretaría de (las? )?/, '')}</b><small>${medida(o.m)}</small></span></div>`).join('') + '<p hidden></p>';
    for (const d of caja.querySelectorAll('div')) { const t = d.firstChild, cabe = () => t.offsetHeight <= d.clientHeight && t.scrollWidth <= d.clientWidth; if (!cabe()) d.classList.add('chica'); if (!cabe()) t.lastChild.remove(); if (!cabe()) t.remove(); }
    caja.onpointermove = e => { const d = e.target.closest('[data-i]'), p = caja.lastChild; if (e.pointerType === 'touch' || !d) { p.hidden = true; return; }
      const {o, n} = celdas[d.dataset.i], r = caja.getBoundingClientRect(); p.innerHTML = `<b>${esc(n)}</b><br>${medida(o.m)}, ${pct(o.m, tot)}`; p.hidden = false;
      p.style.left = Math.max(0, Math.min(e.clientX - r.left + 14, r.width - p.offsetWidth)) + 'px'; p.style.top = Math.max(0, Math.min(e.clientY - r.top + 18, r.height - p.offsetHeight)) + 'px'; };
    caja.onpointerleave = () => { caja.lastChild.hidden = true; };
    caja.onclick = e => { const d = e.target.closest('[data-i]'); if (!d) return; const {o} = celdas[d.dataset.i];
      if (o.resto) { todas = true; quieta(); pinta(); $('filas').children[celdas.length - 1].querySelector('button').focus(); return; }
      if (gr.indexOf(o) > 14) { todas = true; pinta(); }
      const b = [...$('filas').querySelectorAll('button')].find(b => [b.dataset.k, b.dataset.d, b.dataset.u].includes(o.k)); if (hoja && b.dataset.d) { if (abierta !== o.k) b.click(); $('filas').querySelector(`[data-d="${o.k}"]`).focus(); } else b.click(); };
  };

  const pinta = () => {
    const V = VISTAS[vista], L = V.L;
    for (const b of $('tabs').children) b.setAttribute('aria-pressed', b.dataset.v === vista);
    let l = filas; ruta.forEach((k, i) => l = l.filter(f => L[i].k(f) === k));
    const niv = L[ruta.length], tot = suma(l), gr = agrupa(l, niv.k), hoja = ruta.length === L.length - 1;
    $('ruta').innerHTML = ruta.length ? [`<button type="button" data-n="0">Todo el presupuesto</button>`, ...ruta.map((k, i) => i < ruta.length - 1 ? `<button type="button" data-n="${i + 1}">${esc(L[i].n(k))}</button>` : `<span aria-current="true">${esc(L[i].n(k))}</span>`)].join('<span aria-hidden="true">/</span>') : '';
    const ult = ruta.length - 1, sel = ruta[ult];
    $('titulo').textContent = ruta.length ? L[ult].n(sel) : 'Todo el presupuesto';
    $('monto').textContent = medida(tot);
    const def = vista === 'enque' && ruta.length === 3 ? D.partidas[sel].d : '';
    $('detalle').textContent = ruta.length ? `${pct(tot, T)} del presupuesto total, unos $${miles(tot / HABITANTES, tot / HABITANTES < 10 ? 2 : 0)} por habitante. ${vista === 'enque' && ruta.length <= 3 ? `En el proyecto 2025: ${mdp(en2025(sel))}. ` : ''}${def}` : V.d;
    const sub = k => [niv.s?.(k), vista === 'enque' && ruta.length < 3 && `En 2025: ${mdp(en2025(k))}`].filter(Boolean).join('. ');
    mapa(gr, tot, niv, hoja);
    const max = gr[0].m, ver = todas ? gr : gr.slice(0, 15);
    $('filas').innerHTML = ver.map(o => {
      const d = hoja && niv === nivelPartida ? D.partidas[o.k].d || 'El clasificador oficial no incluye una definición legible para esta partida.' : '';
      return `<li>${hoja && !d ? fila(o, tot, max, 'data-u="' + o.k + '"', '›', sub(o.k), niv.n(o.k)) : hoja ? fila(o, tot, max, `data-d="${o.k}" aria-expanded="${abierta === o.k}"`, abierta === o.k ? '−' : '+', sub(o.k), niv.n(o.k)) + (abierta === o.k ? `<p class="def">${esc(d)}</p>` : '') : fila(o, tot, max, `data-k="${o.k}"`, '›', sub(o.k), niv.n(o.k))}</li>`; }).join('');
    $('mas').hidden = todas || gr.length <= 15; $('mas').textContent = `Mostrar las ${gr.length}`;
  };
  // Cada nivel es una entrada del historial: el botón Atrás sube de nivel y la dirección se puede compartir.
  const hash = () => '#' + [vista, ...ruta.map(k => k.replaceAll('.', '_'))].join('-');
  const guarda = () => { if (location.hash !== hash()) history.pushState(null, '', hash()); document.title = `${$('titulo').textContent} | Presupuesto Tijuana 2026`; };
  const ve = (v, r) => { vista = v; ruta = r; todas = false; abierta = null; $('copiado').textContent = ''; $('q').value = ''; resultados(); $('filas').classList.add('crece'); pinta(); guarda(); };
  const desdeHash = h => { const [v, ...r] = h.split('-'); if (!VISTAS[v]) return false; const k = r.map(x => x.replaceAll('_', '.'));
    let l = filas; const L = VISTAS[v].L; if (k.length >= L.length) return false;
    for (const [i, x] of k.entries()) { l = l.filter(f => L[i].k(f) === x); if (!l.length) return false; } ve(v, k); return true; };
  // Al abrir una definición o la lista completa, los renglones que ya se ven no repiten su entrada.
  const quieta = () => $('filas').classList.remove('crece');
  const foco = () => { $('arbol').scrollIntoView(); $('titulo').focus({preventScroll: true}); };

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
    const q = norm($('q').value.trim()).split(/\s+/).filter(Boolean); $('arbol').hidden = q.length > 0; $('halla').hidden = !q.length;
    if (!q.length) { $('cuenta').textContent = ''; return; }
    const en = k => indice.filter(o => q.every(w => o[k].includes(w)));
    const a = en('b'); hallados = [...a, ...indice.filter(o => !a.includes(o) && q.every(w => (o.b + ' ' + o.y).includes(w)))].slice(0, 40);
    $('cuenta').textContent = hallados.length ? `${hallados.length === 40 ? 'Primeros 40' : hallados.length} resultado${hallados.length === 1 ? '' : 's'}. Un mismo peso puede aparecer en su dependencia, unidad, concepto, partida y programa: no los sumes.` : 'Sin resultados. Prueba con otra palabra, por ejemplo “combustible” o “bomberos”.';
    $('halla').innerHTML = hallados.map((o, i) => `<li>${fila(o, T, hallados.reduce((m, x) => Math.max(m, x.m), 0), `data-h="${i}"`, '›', o.s, o.t)}</li>`).join('');
  }
  $('tabs').innerHTML = Object.entries(VISTAS).map(([k, v]) => `<button type="button" data-v="${k}">${v.t}</button>`).join('');
  $('tabs').onclick = e => { const b = e.target.closest('button'); if (b) ve(b.dataset.v, []); };
  $('ruta').onclick = e => { const b = e.target.closest('button'); if (b) { ve(vista, ruta.slice(0, +b.dataset.n)); $('titulo').focus({preventScroll: true}); } };
  $('filas').onclick = e => { const b = e.target.closest('button'); if (!b) return;
    if (b.dataset.k) { ve(vista, [...ruta, b.dataset.k]); foco(); }
    else if (b.dataset.u) { ve('quien', [b.dataset.u.slice(0, 2), b.dataset.u]); foco(); }
    else { abierta = abierta === b.dataset.d ? null : b.dataset.d; const d = b.dataset.d; quieta(); pinta(); $('filas').querySelector(`[data-d="${d}"]`).focus({preventScroll: true}); } };
  $('mas').onclick = () => { todas = true; quieta(); pinta(); $('filas').children[15].querySelector('button').focus(); };
  if (navigator.clipboard) { $('copia').hidden = false; $('copia').onclick = () => navigator.clipboard.writeText(location.origin + location.pathname + hash()).then(() => 'Enlace copiado.', () => 'No se pudo copiar. Copia la dirección del navegador.').then(t => { $('copiado').textContent = t; }); }
  $('medida').onchange = e => { medida = MEDIDAS[e.target.value]; quieta(); pinta(); };
  let ancho = 0; new ResizeObserver(([e]) => { const w = Math.round(e.contentRect.width); if (w && w !== ancho) { ancho = w; pinta(); } }).observe($('arbol'));
  $('q').oninput = resultados;
  $('halla').onclick = e => { const b = e.target.closest('button'); if (b) { ve(...hallados[+b.dataset.h].ir); foco(); } };
  // La portada manda la búsqueda en la dirección: explorar.html#buscar=bomberos
  const buscaDireccion = () => { const [, q] = location.hash.match(/^#buscar=(.+)/) || []; if (!q) return false; try { $('q').value = decodeURIComponent(q); } catch { return false; } resultados(); return true; };
  addEventListener('popstate', () => { if (buscaDireccion()) return; $('q').value = ''; resultados(); const h = location.hash.slice(1); if (h ? desdeHash(h) : (vista = 'quien', ruta = [], todas = false, abierta = null, pinta(), true)) foco(); });
  if (!$('filas').getAnimations?.({subtree: true}).some(a => a.playState === 'running')) quieta();
  pinta(); $('buscador').classList.add('listo');
  const h = location.hash.slice(1); if (!buscaDireccion() && h && h !== 'contenido' && desdeHash(h)) foco();

};
fetch('datos/presupuesto.json').then(r => { if (!r.ok) throw Error(r.status); return r.json(); }).then(iniciar)
  .catch(e => { console.error(e); $('cuenta').innerHTML = 'No se pudieron cargar los datos. Recarga la página o <a href="datos.html">descarga los archivos</a>. Abajo están los totales por dependencia.'; });
}
