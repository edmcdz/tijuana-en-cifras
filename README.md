# Tijuana en Cifras

**Sitio:** <https://tijuanaencifras.org>

**¿En qué se gasta el dinero de Tijuana?** Un sitio ciudadano, independiente y sin partido que convierte los PDF del presupuesto de egresos municipal en un explorador claro y en datos abiertos.

> En 2026 el municipio planea gastar **$12,699,909,315**. De cada 100 pesos, 56 pagan al personal, 20 son servicios y rentas, y 7 son obra pública.

## Qué puedes hacer

- Ver cómo se reparte cada 100 pesos.
- Bajar de dependencia a unidad y partida, o entrar por tipo de gasto o por propósito.
- Ver en un mapa de áreas qué pesa más, en millones, por habitante o de cada $100.
- Buscar por palabra, desde la portada o el explorador, entre 319 unidades, 227 partidas y 44 programas.
- Comparar 2026 con 2025 y ver la serie desde 2020, con y sin inflación.
- Comparar lo aprobado con lo gastado y lo pagado, de 2020 a 2025.
- Ver de dónde viene el dinero, según la Ley de Ingresos 2027, y qué cambia frente a 2026.
- Saber cómo se calcula el predial en 2027, buscar el valor del suelo de una colonia y ver cuánto cuestan 28 trámites.
- Consultar obras, contratos plurianuales y plazas.
- Compartir el enlace a cualquier nivel del explorador.
- Descargar todo en CSV o JSON.

## Verlo en tu computadora

No requiere instalación ni compilación, solo un servidor local que entienda las direcciones sin `.html`:

```bash
python3 scripts/servidor.py
```

Abre <http://localhost:8000>.

## Datos

| Archivo | Contenido |
|---|---|
| `public/datos/presupuesto-tijuana-2026.csv` | 5,154 renglones: dependencia, unidad, programa, función, partida y monto |
| `public/datos/partidas-2025-2026.csv` | Monto de cada partida en ambos años y su definición oficial |
| `public/datos/historico-por-capitulo.csv` | Total por capítulo, 2020 a 2026 |
| `public/datos/obras-2026.csv` | Programa anual de obra pública, **editable a mano** |
| `public/datos/contratos-plurianuales.csv` | Contratos de varios años, **editable a mano** |
| `public/datos/gasto-real-2020-2025.csv` | Cuenta Pública por capítulo, **transcrito** de PDF escaneados |
| `public/datos/gasto-real-2025-por-concepto.csv` | Cuenta Pública 2025 por concepto, **transcrito** |
| `public/datos/gasto-real-por-dependencia.csv` | Cuenta Pública 2020 a 2025 por dependencia, **transcrito** |
| `public/datos/gasto-real-2025-por-unidad.csv` | Cuenta Pública 2025 por unidad; las obras del FISM van sumadas en un renglón, **transcrito** |
| `public/datos/ingresos-2027.csv` | Ley de Ingresos 2027, **transcrito** |
| `public/datos/valores-catastrales-2026-2027.csv` | Valor del suelo por zona, con su página en el Periódico Oficial |
| `public/datos/tarifas-2027.csv` | 28 cobros en veces la UMA, con su página y su texto en la ley, **transcrito** |
| `public/datos/ingresos-2026.csv` | Ley de Ingresos 2026, **transcrito** |
| `public/datos/ingresos-2025.csv` | Ingresos esperados y recibidos en 2025, **transcrito** |
| `public/datos/presupuesto.json` | Lo que usa el explorador |

Salvo los marcados, los archivos los genera `scripts/extraer.py`. No los edites directamente.

<details>
<summary>Columnas de <code>presupuesto-tijuana-2026.csv</code></summary>

| Columna | Significado |
|---|---|
| `ramo`, `dependencia` | Clave y nombre de la dependencia o fondo |
| `unidad`, `unidad_nombre_oficial` | Unidad ejecutora, tal como aparece en el PDF |
| `programa`, `programa_nombre` | Programa presupuestario |
| `funcion` | Clave funcional (finalidad.función.subfunción) |
| `capitulo`, `partida`, `partida_nombre` | Clasificación por objeto del gasto |
| `monto_2026` | Pesos corrientes |

</details>

## Cómo se verifican las cifras

`scripts/extraer.py` usa solo la biblioteca estándar de Python y lee los textos de `fuentes/`, obtenidos de los PDF con `pdftotext -layout`. Si el PDF es una imagen escaneada y no trae texto, Claude lee las páginas y transcribe las cifras; después el script comprueba las sumas. La excepción son los listados por unidad de 2021, 2023 y 2024: los leyó un programa de reconocimiento de texto y Claude revisó en la imagen lo que ese programa no pudo leer.

```bash
python3 scripts/extraer.py
```

Para 2026 compara al centavo cada unidad, dependencia, partida, programa y función, además del total. Las obras se comparan con el presupuesto de su unidad; los contratos, con el monto, proveedor y vigencia del PDF; el total y las plazas, con el Acta 32 de Cabildo. El gasto real debe cuadrar por fila y por columna, y lo aprobado, coincidir con el proyecto de cada año; de 2020 a 2024 se coteja además con el reporte de Disciplina Financiera (`fuentes/cotejo_DisciplinaFinanciera_2020-2024.csv`, transcrito); por dependencia debe sumar el total del año y, en 2025, coincidir con la suma de sus unidades; en 2020 y 2022, con un segundo documento (`fuentes/cotejo_dependencias_2020_2022.csv`), y en 2021, 2023 y 2024, con el listado por unidad (`fuentes/cotejo_unidades_2021_2023_2024.csv`, 1,375 renglones leídos con reconocimiento de texto; los nombres conservan los errores de esa lectura); los ingresos de 2026 y 2027, las tarifas y las reglas del predial se buscan en el texto de su página en la ley. Los valores catastrales se leen del texto del Periódico Oficial; al agregarlos se compararon los 1,880 con un segundo lector de PDF. Las cifras sueltas de actas y otros documentos se buscan en el texto de su página (`CITAS`). También revisa las cifras principales escritas a mano en las páginas (`a_mano`, al final del script). Si algo no cuadra, se detiene. También escribe las cifras en el HTML, entre marcas como `<!--obras-->`: no las edites a mano. En años anteriores tolera centavos de redondeo que ya vienen en los originales.

GitHub ejecuta esta comprobación en cada pull request y en cada cambio a `main` (`.github/workflows/verifica.yml`). También falla si un archivo generado se editó a mano. Compara con los textos de `fuentes/`; no abre los PDF en línea.

## Fuentes

[Presupuesto de Egresos, Tesorería Municipal de Tijuana](https://www.tijuana.gob.mx/Dependencias/Tesoreria/PresupuestoEgresos/presupuestoEgresos.aspx), consultado el 23 de diciembre de 2026. La lista por documento está en [`como-funciona.html`](public/como-funciona.html).

## Límites

- Salvo `gasto-real.html` y los ingresos de 2025, es lo planeado, no lo gastado. Cabildo aprobó el proyecto por unanimidad y por el mismo total el 13 de noviembre de 2025 ([Acta 32](https://www.tijuana.gob.mx/dependencias/cabildo/documentos/ACTA_32_XXV_13%20de%20Noviembre%20de%202025.pdf), página 31).
- Los pesos son corrientes, salvo donde se indica “descontando la inflación”: ahí se usa el INPC de `fuentes/inpc_diciembre.csv`, a precios de diciembre de 2025. Se cotejaron el 24 de diciembre de 2026 con la [calculadora del INEGI](https://www.inegi.org.mx/app/indicesdeprecios/CalculadoraInflacion.aspx) y sus boletines de enero de 2020 a 2026; el script comprueba que cuadren con la inflación anual publicada.
- No incluye el gasto interno de los organismos paramunicipales.
- 2027: la [Ley de Ingresos](https://www.tijuana.gob.mx/dependencias/tesoreria/cp/2027/LI-TJBC_E-2027.pdf) se publicó el 30 de diciembre de 2026. El 14 de noviembre Cabildo había aprobado la iniciativa y retirado del orden del día el presupuesto de egresos ([Acta 54](https://www.tijuana.gob.mx/dependencias/cabildo/documentos/ACTA_54_XXV_14%20de%20Noviembre%20de%202026.pdf), páginas 1 y 58). El presupuesto de egresos no aparecía en la página de la Tesorería el 31 de diciembre de 2026. Se agregará cuando el Ayuntamiento lo publique.
- La UMA cambia cada 1 de febrero. Las páginas de predial y tarifas usan la de 2026 (`fuentes/2026_INEGI_UMA.txt`): hay que actualizarla cuando el INEGI publique la de 2027.
- El buscador de valores catastrales cubre las zonas, no los tramos de calle, bulevares ni corredores comerciales. La tabla de 2022, que aún se puede elegir para pagar el predial, está escaneada y solo se enlaza.
- Gasto de 2025: la [Guía de Disciplina Financiera](https://www.tijuana.gob.mx/dependencias/tesoreria/cp/2025/I/V.LeyDeDisciplinaFinanciera/LDF-GuiaDeCumplimientoDiciembre2025.pdf) da $12,559.6 millones, no los $13,120.0 de la Cuenta Pública, y no explica la diferencia.

## Estructura

```text
public/                  Lo que se publica
  index.html             Presentación del proyecto y datos clave
  explorar.html          Buscador y desglose completo
  cambios.html           2020 a 2026 y comparación con 2025
  gasto-real.html        Aprobado, gastado y pagado, 2020 a 2025
  ingresos.html          De dónde viene el dinero
  obras.html             Obras y contratos plurianuales
  personal.html          Plazas y gasto de personal
  datos.html             Descargas
  como-funciona.html     Método, límites y fuentes
  glosario.html          Palabras del presupuesto
  dependencias/bomberos/ Ficha de Bomberos
  temas/                 Fichas: presupuesto 2026, predial y tarifas 2027, valores catastrales, combustible, obra pública y personal por dependencia
  quienes-somos.html     Quién hace el sitio
  correcciones.html      Lo que publicamos mal y cómo se corrigió, editable a mano
  aportar.html           Cómo participar
  privacidad.html        Privacidad y cookies
  assets/                Estilos, código y tipografía
  datos/                 Datos abiertos
fuentes/                 Texto extraído de los PDF oficiales e INPC y UMA del INEGI
scripts/extraer.py       Extracción y verificación
scripts/plantilla.py     Menú, pie, versión, botones para compartir, aviso, metadatos, datos estructurados y mapa del sitio
scripts/servidor.py      Servidor local
scripts/imagenes.js      Imágenes para compartir el sitio y el repositorio
.github/workflows/       Verificación automática en GitHub
.github/ISSUE_TEMPLATE/  Formularios para mensajes, errores e ideas
.github/PULL_REQUEST_TEMPLATE.md  Plantilla en español para enviar cambios
CHANGELOG.md             Historial de versiones; de aquí sale el número de versión
AGENTS.md                Guía para agentes de IA
CLAUDE.md                Lleva a Claude Code a AGENTS.md
```

Para cambiar el menú, el pie o el título de una página, edita `scripts/plantilla.py` y ejecuta `python3 scripts/plantilla.py`.

Los enlaces internos empiezan con `/` y no llevan `.html`. Cuando cambie el contenido, sube la fecha `ACTUALIZADO` de ese archivo.

La fecha “Revisamos esta cifra el…” es `REVISADO`, en `scripts/extraer.py`. Cámbiala solo después de abrir cada PDF y ver la cifra en la página citada.

Para rehacer las imágenes, ejecuta `node scripts/imagenes.js` (requiere Playwright) después de `extraer.py` y antes de `plantilla.py`. Genera:

- `public/assets/compartir.png`, la que sale al compartir la portada, y una por sección en `public/assets/compartir/`, con el título de cada página.
- `.github/social-preview.png`, la que sale al compartir el repositorio. GitHub no la toma sola: súbela en *Settings > General > Social preview*.

## Accesibilidad y cookies

La meta es WCAG 2.2 AA: navegación con teclado, contraste, texto que crece sin romperse, modo oscuro y contenido legible sin JavaScript. El sitio no pone cookies propias; solo recuerda en `localStorage` que cerraste el aviso. Si agregas algo que guarde datos o cargue recursos de terceros, actualiza `privacidad.html` y el aviso.

## Publicación

El sitio se publica con Cloudflare Pages desde la rama `main`, sin compilación. El directorio de salida es `public`. Si cambia el dominio, cambia `SITIO` en `scripts/plantilla.py`, ejecútalo y reemplaza la dirección en `public/robots.txt`, `scripts/imagenes.js`, `CONTRIBUTING.md`, `LICENCIA-DATOS.md` y este README. Después rehaz las imágenes, porque llevan la dirección escrita.

## Versiones

El historial y la forma de numerar están en [CHANGELOG.md](CHANGELOG.md). El número que sale en el pie del sitio se toma de ahí: si lo cambias, ejecuta `python3 scripts/plantilla.py`.

## Aportar

Correcciones, mejoras de texto, diseño y nuevos años son bienvenidos. Lee [CONTRIBUTING.md](CONTRIBUTING.md).

¿Trabajas con un agente de IA? Pídele que lea primero [AGENTS.md](AGENTS.md): explica cómo funciona el proyecto y qué reglas debe seguir. Los pull requests van siempre en español.

## Licencia

El código usa [MIT](LICENSE). Los textos y los datos preparados usan [CC BY 4.0](LICENCIA-DATOS.md): puedes reutilizarlos dando crédito a Tijuana en Cifras. Los documentos oficiales de `fuentes/` no son nuestros y quedan fuera.

## Créditos

Tipografía [Archivo](https://github.com/Omnibus-Type/Archivo), de Omnibus-Type, con licencia SIL OFL 1.1. Este proyecto no pertenece al Ayuntamiento de Tijuana ni a ningún partido.
