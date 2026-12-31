# Historial de versiones

Aquí se anota qué cambia en cada versión de Tijuana en Cifras. Los errores en datos ya publicados se explican además en el [historial de correcciones](https://tijuanaencifras.org/correcciones).

## Cómo numeramos

Cada versión tiene tres números, como `1.0.0`:

- **El primero** sube si algo deja de ser compatible: cambian las columnas o el nombre de un archivo de datos, o una dirección del sitio deja de funcionar.
- **El segundo** sube si hay algo nuevo: otro año, otra sección, otros datos u otra función.
- **El tercero** sube con correcciones de cifras, textos, diseño o código.

## Sin publicar

### Nuevo

- Los ingresos de 2027, según la Ley de Ingresos publicada el 30 de diciembre de 2026, y su comparación con 2026.
- Ficha del predial 2027: fechas, descuentos, tasas y opciones, con la página oficial de cada regla.
- Buscador del valor catastral del suelo en 941 zonas, en 2026 y 2027.
- Precio de 28 trámites municipales en 2027.
- Tres archivos de datos: `ingresos-2027.csv`, `valores-catastrales-2026-2027.csv` y `tarifas-2027.csv`.
- Cinco palabras en el glosario: predial, valor catastral, clave catastral, al millar y UMA.

### Cambios

- Los textos informan sin recomendar, y "Quiénes somos" explica qué es este sitio y qué no es.
- El pie de todas las páginas avisa que el sitio es para consulta ciudadana, no es oficial y puede tener errores. El aviso que aparece en la primera visita también lo dice, junto con lo de las cookies; quien ya lo había cerrado lo verá una vez más.
- La portada y la ficha del presupuesto 2026 citan la ley de 2027 en lugar de la iniciativa.

## 1.0.0 - 2026-12-28

Lanzamiento oficial. Reúne todo el trabajo hecho desde el inicio del proyecto.

### Qué incluye

- Explorador del presupuesto 2026: 5,154 renglones por dependencia, tipo de gasto y propósito, con buscador y mapa de áreas.
- Comparación de 2020 a 2026, con y sin inflación.
- Gasto real de 2020 a 2025, por tipo de gasto y por dependencia.
- Ingresos de 2025 y 2026.
- Obras, contratos de varios años y plazas de 2026.
- Fichas de Bomberos, presupuesto 2026, combustible, obra pública y personal por dependencia.
- Datos abiertos en CSV y JSON, con licencia CC BY 4.0.
- Glosario, explicación del método, fuentes e historial de correcciones.
- Verificación automática de las cifras en cada cambio.
- Guía para agentes de IA y plantilla de pull request en español.
- Sistema de versiones: este historial y el número en el pie del sitio.

### Commits

#### 22 de diciembre de 2026

- Initial commit ([`acca0b0`](https://github.com/edmcdz/tijuana-en-cifras/commit/acca0b0))

#### 23 de diciembre de 2026

- Sitio ciudadano del presupuesto de egresos 2026 de Tijuana ([`001a148`](https://github.com/edmcdz/tijuana-en-cifras/commit/001a148))
- Sustituye notas de prensa por actas oficiales de Cabildo ([`79582ee`](https://github.com/edmcdz/tijuana-en-cifras/commit/79582ee))
- Prepara Cloudflare Pages, SEO y política de privacidad ([`c19ef67`](https://github.com/edmcdz/tijuana-en-cifras/commit/c19ef67))
- Separa el sitio en páginas accesibles y agrega aviso de cookies ([`bb43404`](https://github.com/edmcdz/tijuana-en-cifras/commit/bb43404))
- Explica paso a paso cómo enviar un mensaje ([`786cd49`](https://github.com/edmcdz/tijuana-en-cifras/commit/786cd49))
- Usa presupuesto-tijuana.pages.dev como dirección del sitio ([`2afb2ff`](https://github.com/edmcdz/tijuana-en-cifras/commit/2afb2ff))
- Agrega licencias MIT y CC BY 4.0 ([`53c86a5`](https://github.com/edmcdz/tijuana-en-cifras/commit/53c86a5))
- Renueva la imagen para compartir y agrega la de GitHub ([`fa5d67c`](https://github.com/edmcdz/tijuana-en-cifras/commit/fa5d67c))
- Completa en el README los archivos que llevan el dominio ([`b022753`](https://github.com/edmcdz/tijuana-en-cifras/commit/b022753))
- Mejora la descripción que aparece al compartir el sitio ([`e1ca21c`](https://github.com/edmcdz/tijuana-en-cifras/commit/e1ca21c))
- Menú flotante, animaciones de entrada y espacios uniformes ([`0e5e53b`](https://github.com/edmcdz/tijuana-en-cifras/commit/0e5e53b))

#### 24 de diciembre de 2026

- Propone nuevo diseño: buscador en portada, monedas interactivas, mapa del gasto e inflación ([`e1028e3`](https://github.com/edmcdz/tijuana-en-cifras/commit/e1028e3))
- Actualiza el estado del presupuesto 2027 y coteja la inflación con el INEGI ([`e6483b9`](https://github.com/edmcdz/tijuana-en-cifras/commit/e6483b9))
- Quita el dato de prensa sobre el presupuesto 2027 y cita el acta oficial de Cabildo ([`f830c0f`](https://github.com/edmcdz/tijuana-en-cifras/commit/f830c0f))
- Explica en Cómo funciona el uso de inteligencia artificial ([`93fc544`](https://github.com/edmcdz/tijuana-en-cifras/commit/93fc544))
- Aclara que la lista de obras se transcribió con Claude ([`69e03aa`](https://github.com/edmcdz/tijuana-en-cifras/commit/69e03aa))
- Corrige qué datos vienen del INEGI ([`564e427`](https://github.com/edmcdz/tijuana-en-cifras/commit/564e427))
- Comprueba contratos, Acta 32 y cifras escritas a mano, y explica qué se verifica ([`34154f0`](https://github.com/edmcdz/tijuana-en-cifras/commit/34154f0))
- Agrega gasto real 2020-2025 e ingresos, con doble comprobación ([`b5f0dca`](https://github.com/edmcdz/tijuana-en-cifras/commit/b5f0dca))
- Agrega gasto real por dependencia y por unidad ([`2231053`](https://github.com/edmcdz/tijuana-en-cifras/commit/2231053))
- Agrega gasto por dependencia de 2020 a 2022 ([`e525423`](https://github.com/edmcdz/tijuana-en-cifras/commit/e525423))
- Actualiza 2027 y contratos, y explica la segunda cifra del gasto 2025 ([`3adbf85`](https://github.com/edmcdz/tijuana-en-cifras/commit/3adbf85))
- Hace más fácil leer los datos: comparaciones con barras, detalle a un toque y obras por tipo ([`a89174e`](https://github.com/edmcdz/tijuana-en-cifras/commit/a89174e))

#### 28 de diciembre de 2026

- Prepara la mudanza a tijuanaencifras.org, menciona a ChatGPT y agrega la lista de pendientes ([`5fa102d`](https://github.com/edmcdz/tijuana-en-cifras/commit/5fa102d))
- Actualiza la lista: el dominio nuevo ya responde ([`0c29aaa`](https://github.com/edmcdz/tijuana-en-cifras/commit/0c29aaa))
- Cambia el nombre del sitio a Tijuana en Cifras ([`2ef98ad`](https://github.com/edmcdz/tijuana-en-cifras/commit/2ef98ad))
- Agrega ficha de Bomberos, quiénes somos, correcciones y botones para compartir ([`d1952c0`](https://github.com/edmcdz/tijuana-en-cifras/commit/d1952c0))
- Quita del historial la nota sobre quién copió la lista de obras ([`c5dda68`](https://github.com/edmcdz/tijuana-en-cifras/commit/c5dda68))
- Adapta Quiénes somos al texto de la auditoría y usa la misma voz en todo el sitio ([`ceae849`](https://github.com/edmcdz/tijuana-en-cifras/commit/ceae849))
- Agrega fecha, documento y página a los seis datos de la portada ([`ba4e171`](https://github.com/edmcdz/tijuana-en-cifras/commit/ba4e171))
- Agrega el segundo cotejo de 2021, 2023 y 2024, y cuatro fichas por tema ([`8383541`](https://github.com/edmcdz/tijuana-en-cifras/commit/8383541))
- Elimina la lista de pendientes ([`196a42b`](https://github.com/edmcdz/tijuana-en-cifras/commit/196a42b))
- Quita del README el encabezado de pendientes ([`ff12070`](https://github.com/edmcdz/tijuana-en-cifras/commit/ff12070))
- Verifica las cifras en GitHub en cada cambio ([`eb8c28d`](https://github.com/edmcdz/tijuana-en-cifras/commit/eb8c28d))
- Amplía el glosario y lo ordena por temas ([`23e2851`](https://github.com/edmcdz/tijuana-en-cifras/commit/23e2851))
- Explica cómo se procesan los PDF: Python y, si son imágenes, Claude ([`e12c42a`](https://github.com/edmcdz/tijuana-en-cifras/commit/e12c42a))
- Agrega la guía para agentes de IA y pide los pull requests en español ([`9b74c01`](https://github.com/edmcdz/tijuana-en-cifras/commit/9b74c01))
