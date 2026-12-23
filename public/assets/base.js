// Menú del teléfono y aviso de cookies. Se carga antes de dibujar la página para que el aviso no parpadee.
{
const raiz = document.documentElement, CLAVE = 'aviso-cookies';
// El navegador puede bloquear el almacenamiento: en ese caso el aviso solo se cierra en esta página.
const guardado = f => { try { return f(localStorage); } catch { return null; } };
raiz.classList.add('js');
if (guardado(s => s.getItem(CLAVE)) === 'visto') raiz.classList.add('aviso-visto');

addEventListener('DOMContentLoaded', () => {
  const $ = id => document.getElementById(id), boton = $('menu-boton'), menu = $('menu'), aviso = $('aviso');
  const abre = si => { boton.setAttribute('aria-expanded', si); menu.classList.toggle('abierto', si); };
  boton.onclick = () => abre(boton.getAttribute('aria-expanded') !== 'true');
  addEventListener('keydown', e => { if (e.key === 'Escape' && menu.classList.contains('abierto')) { abre(false); boton.focus(); } });

  // El aviso no tapa lo que recibe el foco: se reserva su altura al desplazar la página.
  const mide = () => raiz.style.setProperty('--aviso', aviso.offsetHeight + 'px');
  mide(); addEventListener('resize', mide);
  $('aviso-ok').onclick = () => { guardado(s => s.setItem(CLAVE, 'visto')); raiz.classList.add('aviso-visto'); mide(); $('contenido').focus({preventScroll: true}); };
  const olvida = $('aviso-olvida');
  if (olvida) olvida.onclick = () => { guardado(s => s.removeItem(CLAVE)); raiz.classList.remove('aviso-visto'); mide(); $('aviso-estado').textContent = 'Listo: se borró la preferencia y el aviso vuelve a aparecer.'; };
});
}
