# Guía para agentes de IA

Este archivo es para los asistentes de IA (Claude Code, Codex, Copilot, Cursor y otros) que trabajen en este repositorio. Léelo completo antes de cambiar algo. El detalle está en [README.md](README.md) y las reglas para personas, en [CONTRIBUTING.md](CONTRIBUTING.md).

## Todo en español

**El título y la descripción de cada pull request van siempre en español**, aunque tu herramienta los genere en inglés por defecto. También las ramas nuevas que nombres tú, los mensajes de commit, los comentarios del código, los issues, las respuestas en GitHub y los textos del sitio.

- Usa la plantilla `.github/PULL_REQUEST_TEMPLATE.md`.
- Antes de enviar, relee el título y la descripción. Si algo quedó en inglés, tradúcelo.
- Ejemplo de título: `Explica cómo se procesan los PDF`. No: `Document PDF processing`.

## Qué es el proyecto

Tijuana en Cifras es un sitio ciudadano e independiente que convierte los PDF del presupuesto municipal en páginas claras y datos abiertos. Es HTML, CSS y JavaScript sin framework, sin dependencias y sin compilación. Los scripts usan solo la biblioteca estándar de Python; `imagenes.js` es la excepción y requiere Playwright.

## Cómo pasa una cifra del PDF a la página

1. **Si el PDF trae texto**, `pdftotext -layout` lo convierte y el resultado se guarda en `fuentes/`. Python no abre los PDF: lee esos textos.
2. **Si el PDF es una imagen escaneada**, Claude lee las páginas y transcribe las cifras a un CSV. La excepción son los listados por unidad de 2021, 2023 y 2024: los leyó un programa de reconocimiento de texto y Claude revisó en la imagen lo que ese programa no pudo leer.
3. **`scripts/extraer.py`** lee `fuentes/` y los CSV transcritos, comprueba las sumas y los cotejos, genera los demás datos y escribe cifras en el HTML. Si algo no cuadra, se detiene con `ERROR`.
4. **`scripts/plantilla.py`** escribe en cada página los metadatos, el menú, el pie, la versión y el mapa del sitio.

## Qué se edita y qué se genera

| Qué | Dónde se cambia |
|---|---|
| Textos de las páginas | `public/**/*.html`, fuera de las marcas |
| Lo que está entre marcas como `<!--obras-->` y `<!--/obras-->` | `scripts/extraer.py` |
| Número de versión | `CHANGELOG.md`; después, `scripts/plantilla.py` |
| Lo que está entre `<!--meta-->`, `<!--cabecera-->` y `<!--pie-->` | `scripts/plantilla.py` |
| Obras y contratos | `public/datos/obras-2026.csv` y `contratos-plurianuales.csv` |
| Datos marcados como **transcrito** en el README | Su CSV, solo con el documento oficial a la vista |
| Los demás archivos de `public/datos/` | No se editan: los genera `scripts/extraer.py` |
| Textos de `fuentes/` | No se corrigen a mano: deben coincidir con el PDF |

## Antes de enviar un cambio

Ejecuta los dos scripts, en este orden. Ambos deben terminar en `OK`:

```bash
python3 scripts/extraer.py
```

```bash
python3 scripts/plantilla.py
```

Incluye en el commit los archivos que hayan cambiado. GitHub repite esta comprobación y falla si un archivo generado no está al día.

Si cambiaste una página, ábrela con `python3 scripts/servidor.py` en <http://localhost:8000>. Revísala en ancho de teléfono, con teclado, en modo oscuro y sin JavaScript.

Anota el cambio en "Sin publicar", en `CHANGELOG.md`. No subas el número de versión ni publiques versiones salvo que te lo pidan.

## Reglas para las cifras

- Nunca inventes, estimes ni completes una cifra. Si no aparece en el documento, dilo.
- Usa solo documentos oficiales del Ayuntamiento o del gobierno. No cites notas de prensa.
- Da el enlace al documento y la página de cada cifra nueva.
- Si `extraer.py` se detiene, busca la causa. No quites ni aflojes una comprobación para que pase.
- Cambia `REVISADO`, en `scripts/extraer.py`, solo después de abrir cada PDF y ver la cifra en la página citada.
- Si transcribiste cifras de una imagen, dilo en el pull request para que alguien las coteje.
- Distingue lo planeado (presupuesto) de lo gastado (Cuenta Pública).
- Si corriges un dato ya publicado, anótalo en `public/correcciones.html`.

## Reglas para los textos

- Escribe para gente no técnica, con frases cortas y palabras comunes.
- Habla en plural: "nuestra ciudad", no "mi ciudad".
- Describe lo que dicen los documentos, sin calificar si un gasto es bueno o malo.
- Informa, no recomiendes: evita "conviene", "te sugerimos" o "aprovecha". Usa "la ley permite" o "el decreto dice".
- En páginas sobre pagos o trámites, deja claro que la información es ciudadana, no oficial y puede tener errores.
- No uses nombres de funcionarios, logotipos, lemas ni colores de partidos o administraciones.

## Reglas para el código

- Los comentarios explican el porqué, en español. Actualízalos si cambias lo que describen.
- No agregues dependencias, cookies ni recursos de terceros sin acordarlo antes en un issue.
- Los enlaces internos empiezan con `/` y no llevan `.html`.
- Si cambia el contenido del sitio, sube la fecha `ACTUALIZADO` en `scripts/plantilla.py`.
- Si cambias archivos, comandos o el método, actualiza también el README, CONTRIBUTING, esta guía y `public/como-funciona.html`, donde corresponda.
