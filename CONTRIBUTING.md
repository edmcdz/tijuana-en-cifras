# Cómo aportar

## Enviar un mensaje

Si no programas, sigue la [guía paso a paso](https://tijuanaencifras.org/aportar#mensaje).

## Reportar un error

Abre un issue con el dato que ves, el correcto y el documento oficial con su página.

## Proponer un cambio

1. Haz un fork y crea una rama.
2. Edita. Los textos están en `public/*.html`; obras y contratos, en `public/datos/*.csv`. Los demás datos se generan. El menú, el pie y los títulos se editan en `scripts/plantilla.py`; ejecútalo después.
3. Si tocaste datos, `fuentes/` o el extractor, ejecuta `python3 scripts/extraer.py`. Debe terminar en `OK`.
4. Revisa el sitio con `python3 scripts/servidor.py`, también en ancho de teléfono, con el teclado y en modo oscuro.
5. Envía el pull request con el enlace a la fuente.

Al enviarlo, GitHub ejecuta los dos scripts y muestra si las cifras cuadran. Si sale una cruz roja, abre *Details* para ver qué falló.

## Agregar un año

Descarga los PDF de la Tesorería, conviértelos con `pdftotext -layout documento.pdf` y guarda el texto en `fuentes/` con el año al inicio. Después adapta los nombres y las reglas en `scripts/extraer.py`: el formato cambia un poco cada año.

## Licencia

Al enviar un cambio aceptas que se publique con las licencias del proyecto: [MIT](LICENSE) para el código y [CC BY 4.0](LICENCIA-DATOS.md) para textos y datos.

## Neutralidad

- Toda cifra lleva fuente oficial y se puede volver a calcular. No se aceptan notas de prensa como fuente.
- Sin nombres de funcionarios, logotipos, lemas ni colores de partidos o administraciones.
- Se describe lo que dicen los documentos, sin calificar el gasto.
