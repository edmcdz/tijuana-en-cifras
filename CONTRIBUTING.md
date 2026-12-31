# Cómo aportar

## Enviar un mensaje

Si no programas, sigue la [guía paso a paso](https://tijuanaencifras.org/aportar#mensaje).

## Reportar un error

Abre un issue con el dato que ves, el correcto y el documento oficial con su página.

## Proponer un cambio

1. Haz un fork y crea una rama.
2. Edita. Los textos están en `public/*.html`; obras y contratos, en `public/datos/*.csv`. Los demás datos se generan. El menú, el pie y los títulos se editan en `scripts/plantilla.py`; ejecútalo después.
3. Si tocaste datos, `fuentes/` o el extractor, ejecuta `python3 scripts/extraer.py` y después `python3 scripts/plantilla.py`. Ambos deben terminar en `OK`.
4. Revisa el sitio con `python3 scripts/servidor.py`, también en ancho de teléfono, con el teclado y en modo oscuro.
5. Anota el cambio en "Sin publicar", en [CHANGELOG.md](CHANGELOG.md).
6. Envía el pull request con el enlace a la fuente. El título, la descripción y los commits van siempre en español.

Al enviarlo, GitHub ejecuta los dos scripts y muestra si las cifras cuadran. Si sale una cruz roja, abre *Details* para ver qué falló.

## Usar un agente de IA

Puedes trabajar con Claude Code, Codex, Copilot u otro asistente. Pídele que lea primero [AGENTS.md](AGENTS.md). Muchos escriben los pull requests en inglés por defecto: revisa que el título y la descripción estén en español antes de enviarlos. Tú respondes por el cambio, así que coteja cada cifra con el documento oficial.

## Agregar un año

Descarga los PDF de la Tesorería, conviértelos con `pdftotext -layout documento.pdf` y guarda el texto en `fuentes/` con el año al inicio. Si el PDF es una imagen escaneada, no saldrá texto: transcribe las cifras a un CSV, a mano o con una IA, y cotéjalas con el documento. Después adapta los nombres y las reglas en `scripts/extraer.py`: el formato cambia un poco cada año.

## Licencia

Al enviar un cambio aceptas que se publique con las licencias del proyecto: [MIT](LICENSE) para el código y [CC BY 4.0](LICENCIA-DATOS.md) para textos y datos.

## Neutralidad

- Toda cifra lleva fuente oficial y se puede volver a calcular. No se aceptan notas de prensa como fuente.
- Sin nombres de funcionarios, logotipos, lemas ni colores de partidos o administraciones.
- Se describe lo que dicen los documentos, sin calificar el gasto.
- Los textos informan, no recomiendan. En temas de pagos o trámites, avisamos que la información es ciudadana, no oficial y puede tener errores.
