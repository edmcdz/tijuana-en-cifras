// Menú del teléfono, aviso del sitio y de cookies, y animaciones de entrada. Se carga antes de dibujar la página para que el aviso no parpadee.
{
const raiz = document.documentElement, CLAVE = 'aviso-sitio';
// El navegador puede bloquear el almacenamiento: en ese caso el aviso solo se cierra en esta página.
const guardado = f => { try { return f(localStorage); } catch { return null; } };
raiz.classList.add('js');
// El aviso anterior solo hablaba de cookies: quien lo cerró debe ver el nuevo una vez.
guardado(s => s.removeItem('aviso-cookies'));
if (guardado(s => s.getItem(CLAVE)) === 'visto') raiz.classList.add('aviso-visto');

// Bloques que entran con animación al llegar a la pantalla. Los grupos animan a sus hijos uno por uno.
const GRUPOS = '.filas,.datos,.lee,.preguntas,.dos,dl';
const BLOQUES = `main :is(.banda:not(.portada)>:not(${GRUPOS}),.banda>:is(${GRUPOS})>*,.cab>*,.resumen>*)`;
const mueve = 'IntersectionObserver' in window && matchMedia('(prefers-reduced-motion:no-preference)').matches;
if (mueve) document.head.insertAdjacentHTML('beforeend', `<style>@media screen{${BLOQUES}:not(.vista){opacity:0}}</style>`);

addEventListener('DOMContentLoaded', () => {
  const $ = id => document.getElementById(id), boton = $('menu-boton'), menu = $('menu'), aviso = $('aviso');
  if (mueve) {
    document.querySelectorAll('#monedas use').forEach((m, n) => m.style.setProperty('--n', n));
    const ojo = new IntersectionObserver(l => l.filter(e => e.isIntersecting).forEach(({target: b}, i) => {
      ojo.unobserve(b); b.style.setProperty('--i', Math.min(i, 8)); b.classList.add('vista');
      (b.id === 'explorador' ? $('filas') : b).classList.add('crece');
    }), {rootMargin: '0px 0px -6%'});
    document.querySelectorAll(BLOQUES).forEach(b => ojo.observe(b));
  }

  const abre = si => { boton.setAttribute('aria-expanded', si); menu.classList.toggle('abierto', si); };
  boton.onclick = () => abre(boton.getAttribute('aria-expanded') !== 'true');
  // El menú se cierra al tocar fuera, al elegir un enlace o cuando el foco sale de él.
  document.querySelector('.telon').onclick = () => abre(false);
  menu.onclick = e => { if (e.target.closest('a')) abre(false); };
  boton.closest('.barra').addEventListener('focusout', e => { if (e.relatedTarget && !e.currentTarget.contains(e.relatedTarget)) abre(false); });
  addEventListener('keydown', e => { if (e.key === 'Escape' && menu.classList.contains('abierto')) { abre(false); boton.focus(); } });

  // Compartir: el enlace lleva a lo que se ve en ese momento, también dentro del explorador.
  const wa = $('wa'), copia = $('copia-enlace');
  if (wa) wa.addEventListener('click', () => { wa.href = 'https://wa.me/?text=' + encodeURIComponent((location.hash.length > 1 ? document.title.split(' | ')[0] : wa.dataset.t) + ' ' + location.href); });
  if (copia) { copia.hidden = !navigator.clipboard; copia.onclick = () => navigator.clipboard.writeText(location.href).then(() => 'Enlace copiado.', () => 'No se pudo copiar. Copia la dirección del navegador.').then(t => { $('copia-estado').textContent = t; }); }

  // El aviso no tapa lo que recibe el foco: se reserva su altura al desplazar la página.
  const mide = () => raiz.style.setProperty('--aviso', aviso.offsetHeight + 'px');
  mide(); addEventListener('resize', mide);
  $('aviso-ok').onclick = () => { guardado(s => s.setItem(CLAVE, 'visto')); raiz.classList.add('aviso-visto'); mide(); $('contenido').focus({preventScroll: true}); };
  const olvida = $('aviso-olvida');
  if (olvida) olvida.onclick = () => { guardado(s => s.removeItem(CLAVE)); raiz.classList.remove('aviso-visto'); mide(); $('aviso-estado').textContent = 'Listo: se borró la preferencia y el aviso vuelve a aparecer.'; };
});
}
