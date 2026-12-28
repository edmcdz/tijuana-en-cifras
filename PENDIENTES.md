# Lista de cambios pendientes

Seleccionamos lo más útil de la auditoría del 27 de diciembre de 2026 y lo ordenamos por prioridad. Marca cada punto al terminarlo.

## 1. Mudanza a tijuanaencifras.org

- [x] Cambiar la dirección en las páginas, el mapa del sitio, `robots.txt`, los metadatos y las imágenes para compartir.
- [x] Registrar el dominio y vincularlo en Cloudflare Pages.
- [x] Probar las 12 páginas y las 12 descargas en el dominio nuevo (28 de diciembre de 2026).
- [x] Publicar en `main` el cambio de dirección.
- [x] Crear `www.tijuanaencifras.org` y redirigirlo con un 301 que conserva la ruta (comprobado el 28 de diciembre de 2026).
- [ ] Redirigir `presupuesto-tijuana.pages.dev` con un 301 que conserve la ruta y los parámetros. Al 28 de diciembre todavía muestra una copia del sitio. Se hace en Cloudflare con [Bulk Redirects](https://developers.cloudflare.com/pages/how-to/redirect-to-custom-domain/); no se puede desde el repositorio con `_redirects`. Probar un enlace antiguo, como `/explorar#buscar=bomberos`.
- [ ] Enviar el mapa del sitio en Google Search Console (el dominio ya tiene su registro de verificación) y dar de alta el dominio en Bing Webmaster Tools.
- [x] Cambiar la dirección en la portada del repositorio.
- [ ] Confirmar que se volvió a subir su imagen para compartir.
- [x] Cambiar el nombre del sitio de “Presupuesto Tijuana” a “Tijuana en Cifras”.

## 2. Confianza

- [ ] **Presupuesto 2027.** Al 28 de diciembre de 2026 la Tesorería no publica documentos de 2027 y la última acta de Cabildo es la 54. Falta revisar los comunicados: su servidor (`apps.tijuana.gob.mx`) no respondió. Revisar los comunicados del Ayuntamiento que cita la auditoría y actualizar el aviso de la portada si ya hubo aprobación. No mezclar ingresos con egresos. Publicar el desglose solo cuando tengamos el documento oficial y sus anexos, y las sumas cuadren.
- [x] **Quiénes somos.** Página en `/quienes-somos`, con el texto de la auditoría y la misma voz en la portada, el pie y Privacidad. El foro público es GitHub Issues.
- [x] **Fecha y fuente junto a la cifra principal de cada sección.** Cada una se vio en la página citada del PDF el 28 de diciembre de 2026.
- [x] Hacer lo mismo con los seis datos de la portada. Se vieron en sus PDF el 28 de diciembre de 2026.
- [x] **Historial de correcciones.** Página en `/correcciones`. Agregar ahí cada corrección futura y la fecha de la última revisión.
- [ ] **Uso de inteligencia artificial.** Ya mencionamos a Claude y ChatGPT en “Cómo funciona”. Mantener al día para qué usamos cada uno y qué revisa el programa.

## 3. Lectura en el teléfono

- [x] Acortar el aviso de cookies: pasó del 22 % al 8 % de una pantalla de 375 × 812 y ya no tapa la cifra principal.
- [x] Poner “Presupuesto municipal · 2026” arriba del título de la portada.
- [x] Probar el menú y el buscador con teclado, y el contraste del texto en modo claro y oscuro.
- [ ] Probar menú, buscador, tablas y aviso con NVDA y VoiceOver. Necesita una persona con esos lectores.

## 4. Que nos encuentren

- [x] Títulos con ciudad y año.
- [x] Enlaces internos sin `.html`. El servidor local ahora es `python3 scripts/servidor.py`.
- [x] **Ficha de Bomberos, como prueba.** Una página propia en `/dependencias/bomberos/`. Explica por qué el programa suma $490.1 millones y la Dirección de Bomberos $6.6 millones, y que no se deben sumar.
- [x] **Otras cuatro fichas**, en `/temas/`: presupuesto 2026, combustible, obra pública y personal por dependencia. Cada una responde una pregunta que las secciones no contestan. Agregar más solo si cumplen lo mismo.
- [ ] Revisar en Search Console si las cinco fichas reciben visitas antes de hacer otras.
- [x] Botones para copiar el enlace y compartir por WhatsApp, y una imagen propia para cada sección con año, fuente y dirección.
- [x] Completar los datos estructurados: un conjunto por cada descarga, el glosario y las rutas.

## 5. Datos por comprobar

- [x] Segundo cotejo por dependencia de 2021, 2023 y 2024, con los listados por unidad de la Cuenta Pública. Las 60 filas de dependencias y fondos coinciden al centavo (28 de diciembre de 2026).
- [ ] Segundo cotejo del gasto 2025 por capítulo, cuando se corrija el enlace del reporte de Disciplina Financiera.

## Lo que dejamos para después

- **Decenas de fichas.** Primero veremos si las cinco publicadas sirven.
- **Optimizar la tipografía y la caché.** El sitio ya es ligero; conviene medir antes.
- **Dominio .mx.** No lo necesitamos por ahora.

## Cómo sabremos si funcionó

A los 30 días de la mudanza, revisar en Search Console las páginas indexadas, las búsquedas, los clics y los errores.
