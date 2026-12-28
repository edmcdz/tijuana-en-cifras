# Lista de cambios pendientes

Seleccionamos lo más útil de la auditoría del 27 de diciembre de 2026 y lo ordenamos por prioridad. Marca cada punto al terminarlo.

## 1. Mudanza a tijuanaencifras.org

- [x] Cambiar la dirección en las páginas, el mapa del sitio, `robots.txt`, los metadatos y las imágenes para compartir.
- [x] Registrar el dominio y vincularlo en Cloudflare Pages.
- [x] Probar las 12 páginas y las 12 descargas en el dominio nuevo (28 de diciembre de 2026).
- [ ] Publicar en `main` el cambio de dirección.
- [ ] Crear `www.tijuanaencifras.org`, que todavía no existe en el DNS.
- [ ] Redirigir `www` y `presupuesto-tijuana.pages.dev` con un 301 que conserve la ruta y los parámetros. Probar un enlace antiguo, como `/explorar#buscar=bomberos`.
- [ ] Dar de alta el dominio en Google Search Console y Bing Webmaster Tools, y enviar el mapa del sitio.
- [ ] Cambiar la dirección en la portada del repositorio y volver a subir su imagen para compartir.
- [ ] Decidir si el sitio pasa a llamarse “Tijuana en Cifras”, como el dominio. Hoy se llama “Presupuesto Tijuana”.

## 2. Confianza

- [ ] **Presupuesto 2027.** Revisar los comunicados del Ayuntamiento que cita la auditoría y actualizar el aviso de la portada si ya hubo aprobación. No mezclar ingresos con egresos. Publicar el desglose solo cuando tengamos el documento oficial y sus anexos, y las sumas cuadren.
- [ ] **Quiénes somos.** Crear una página que explique quién hace el sitio, cómo trabajamos y cómo participar. No decir que hay un equipo formal ni que representamos a toda la ciudad. Usar la misma descripción en el pie, que hoy dice “iniciativa personal”.
- [ ] **Fecha y fuente junto a cada cifra importante.** “Revisamos esta cifra el [fecha]. Puedes comprobarla en [documento], página [número]”.
- [ ] **Historial de correcciones.** Una página con el dato anterior, el nuevo, el documento que lo sustenta y el enlace a la conversación en GitHub.
- [ ] **Uso de inteligencia artificial.** Ya mencionamos a Claude y ChatGPT en “Cómo funciona”. Mantener al día para qué usamos cada uno y qué revisa el programa.

## 3. Lectura en el teléfono

- [ ] Acortar el aviso de cookies: cubre cerca del 22 % de una pantalla de 375 × 812 y tapa parte de la cifra principal.
- [ ] Poner “Presupuesto municipal · 2026” arriba del título de la portada.
- [ ] Probar menú, buscador, tablas y aviso con teclado, NVDA y VoiceOver, y el contraste en modo oscuro.

## 4. Que nos encuentren

- [ ] Títulos con ciudad y año. Por ejemplo: “Presupuesto municipal de Tijuana 2026” u “Obras públicas y contratos de Tijuana 2026”.
- [ ] Enlaces internos sin `.html`, para evitar una redirección en cada clic. El servidor local debe seguir funcionando.
- [ ] **Ficha de Bomberos, como prueba.** Una página propia en `/dependencias/bomberos/`. Debe explicar por qué el programa suma $490.1 millones y la Dirección de Bomberos $6.6 millones, y que no se deben sumar.
- [ ] Si la ficha funciona, hacer otras cuatro: presupuesto 2026, combustible, obras y personal. Agregar más solo si cada una responde una pregunta distinta.
- [ ] Botones para copiar el enlace y compartir por WhatsApp, y una imagen propia para cada sección con año, fuente y dirección.
- [ ] Completar los datos estructurados: un conjunto por cada descarga, el glosario y las rutas.

## 5. Datos por comprobar

- [ ] Segundo cotejo por dependencia de 2021, 2023 y 2024, con los listados por unidad de la Cuenta Pública.
- [ ] Segundo cotejo del gasto 2025 por capítulo, cuando se corrija el enlace del reporte de Disciplina Financiera.

## Lo que dejamos para después

- **Decenas de fichas.** Primero veremos si las cinco iniciales sirven.
- **Optimizar la tipografía y la caché.** El sitio ya es ligero; conviene medir antes.
- **Dominio .mx.** No lo necesitamos por ahora.

## Cómo sabremos si funcionó

A los 30 días de la mudanza, revisar en Search Console las páginas indexadas, las búsquedas, los clics y los errores.
