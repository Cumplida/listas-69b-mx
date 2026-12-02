<!-- cumplida:cabecera -->
<p align="center">
  <a href="https://cumplida.com">
    <picture>
      <source media="(prefers-color-scheme: dark)" srcset=".github/marca/logo-oscuro.svg">
      <img src=".github/marca/logo-claro.svg" alt="Cumplida" width="176">
    </picture>
  </a>
</p>

<h1 align="center">listas-69b-mx</h1>

<p align="center">Las listas de los artículos 69 y 69-B del CFF publicadas por el SAT, normalizadas y con historial.</p>

<p align="center">
  <a href="https://github.com/Cumplida/listas-69b-mx/actions/workflows/ci.yml"><img alt="Pruebas" src="https://img.shields.io/github/actions/workflow/status/Cumplida/listas-69b-mx/ci.yml?branch=main&label=pruebas&style=flat-square&labelColor=67645c&color=1a2b4a"></a>
  <a href="https://github.com/Cumplida/listas-69b-mx#licencia"><img alt="Licencia" src="https://img.shields.io/badge/licencia-MIT%20%C2%B7%20datos%20CC%20BY%204.0-1a2b4a?style=flat-square&labelColor=67645c"></a>
  <a href="https://github.com/Cumplida/listas-69b-mx/tree/main/historial"><img alt="Corte" src="https://img.shields.io/badge/dynamic/json?url=https%3A%2F%2Fraw.githubusercontent.com%2FCumplida%2Flistas-69b-mx%2Fmain%2Fdatos%2Ffuente.json&query=%24%5B%2269-b%22%5D.fecha_de_corte&label=corte%20del%20SAT&style=flat-square&labelColor=67645c&color=1a2b4a"></a>
</p>

<p align="center">
  <a href="https://cumplida.github.io/listas-69b-mx/">Herramienta en línea</a> ·
  <a href="#el-dato">El dato</a> ·
  <a href="#límites">Límites</a> ·
  <a href="#fundamento-legal">Fundamento legal</a>
</p>
<!-- /cumplida:cabecera -->

## ¿Algún proveedor suyo está en el 69-B?

**[Revíselo en línea: cumplida.github.io/listas-69b-mx](https://cumplida.github.io/listas-69b-mx/)**

Pegue la columna de RFC de sus proveedores o arrastre su Excel o CSV. En un minuto sabrá cuántos aparecen en los
listados del SAT del artículo 69-B del Código Fiscal de la Federación (presuntos, definitivos, desvirtuados y con
sentencia favorable) y, si lo pide, en las listas del artículo 69 (créditos firmes, no localizados, sello digital sin
efectos y otras). Para cada uno ve su situación, las fechas de publicación en la página del SAT y en el Diario Oficial
de la Federación y, si es definitivo, el día en que vence el plazo de treinta días del octavo párrafo del 69-B, contado
en días hábiles. El resultado se descarga en Excel o CSV.

**Ningún RFC sale de su equipo.** La página descarga el listado publicado desde este mismo sitio y hace el cruce en su
navegador. No tiene analítica ni cookies, y su política de seguridad de contenido (`connect-src 'self'`) le impide
enviar datos a otro sitio.

## El dato

Los listados que el SAT publica como datos abiertos en su página
[Contribuyentes publicados](https://www.sat.gob.mx/minisitio/DatosAbiertos/contribuyentes_publicados.html),
normalizados y con historial por fecha de corte.

<!-- datos:resumen -->
Corte del SAT: **31 de octubre de 2026** (descargado el 1 de diciembre de 2026).

| Lista | Situación | Registros |
| --- | --- | ---: |
| 69-B | Definitivo | 12,290 |
| 69-B | Presunto | 829 |
| 69-B | Desvirtuado | 340 |
| 69-B | Sentencia Favorable | 1,667 |
| 69-B | **Total** | **15,126** |
| 69, fracción I | Créditos fiscales firmes (archivo del 26 de noviembre de 2026) | 261,097 |
| 69, fracción II | Créditos fiscales exigibles no pagados ni garantizados (archivo del 26 de noviembre de 2026) | 3,891 |
| 69, fracción III | No localizados (archivo del 26 de noviembre de 2026) | 53,369 |
| 69, fracción IV | Sentencia condenatoria ejecutoria por delito fiscal (archivo del 4 de noviembre de 2026) | 611 |
| 69, fracción V | Créditos fiscales cancelados (archivo del 26 de noviembre de 2026) | 185,314 |
| 69, fracción VII | Entes públicos y de gobierno omisos (archivo del 18 de noviembre de 2026) | 4,088 |
| 69, fracción X | Certificado de sello digital sin efectos (archivo del 18 de noviembre de 2026) | 60,581 |
<!-- /datos:resumen -->

| Archivo | Qué trae |
| --- | --- |
| [`datos/69-b.csv`](datos/69-b.csv) · [`datos/69-b.json`](datos/69-b.json) | El «Listado completo» del 69-B: un registro por cada renglón del SAT, con RFC, nombre, situación y, de cada etapa (presunción, desvirtuado, definitivo, sentencia favorable), el oficio y la fecha de publicación en la página del SAT y en el DOF |
| [`datos/69/`](datos/69/) | Una lista por supuesto del artículo 69, en CSV, con las columnas que publica el SAT |
| [`datos/fuente.json`](datos/fuente.json) | De dónde salió cada archivo: liga oficial, fecha de corte que declara el SAT, `Last-Modified`, `ETag`, SHA-256, tamaño y fecha de descarga |
| [`historial/`](historial/) | Cada corte con sus conteos, y las altas, bajas y cambios de situación contra el corte anterior |
| [`docs/datos/`](docs/datos/) | Las mismas listas en formato compacto, para la herramienta en línea |

### Cómo se normaliza

- Se publica tal cual lo publica el SAT: no se enriquece ni se cruza con ninguna otra información, no se quitan ni
  se agregan registros, y los RFC duplicados (un contribuyente con dos procedimientos) se conservan como renglones
  distintos. Los registros que el SAT publica con RFC `XXXXXXXXXXXX` e «Información suprimida» por resolución
  judicial (90 en el corte del 31 de octubre de 2026) también se conservan así; no coinciden con ningún RFC.
- Sólo cambia la forma: UTF-8 (el SAT publica en Windows-1252), fechas `AAAA-MM-DD`, nombres de columna sin espacios.
- Una fecha que el SAT escribió de forma ambigua (dos fechas en una celda, un año de tres cifras, un número de serie de
  Excel) no se interpreta: queda vacía y su texto literal va en la columna `fechas_sin_interpretar`.
- Falla cerrado: si cambia el encabezado de un archivo, si no trae filas o si trae menos de la mitad que el corte
  anterior, no se escribe nada.

### Actualización

Un flujo de GitHub Actions ([`actualizar.yml`](.github/workflows/actualizar.yml)) corre cada lunes,
descarga los archivos oficiales, los normaliza, corre las pruebas y, si el SAT publicó algo nuevo, lo guarda con su
fecha de corte. Para correrlo a mano:

```sh
python3 herramientas/actualizar.py                          # descarga de la fuente oficial
python3 herramientas/actualizar.py --archivo-69b Listado_completo_69-B.csv   # archivo bajado a mano del SAT
```

Si algún día la descarga automática se bloquea, se baja el archivo desde la página del SAT y se carga con
`--archivo-69b` (o `--archivo-69 firmes=Firmes.csv`); el resto del proceso es el mismo. No se rodea ningún bloqueo.

### Cómo citar

> Listados de los artículos 69-B y 69 del CFF, publicados por el Servicio de Administración Tributaria; normalización
> de Cumplida, <https://github.com/Cumplida/listas-69b-mx>, corte al *fecha*, licencia CC BY 4.0.

El archivo [`CITATION.cff`](CITATION.cff) trae la cita en formato estructurado.

## Para quien programa

Biblioteca mínima, sin dependencias, en JavaScript y en Python, con la misma batería de pruebas
([`casos.json`](casos.json)).

```js
import { crearIndice, cruzar, buscar } from 'listas-69b-mx';
const datos = await (await fetch('https://cumplida.github.io/listas-69b-mx/datos/69-b.json')).json();
const r = cruzar('AAA010101AAA\nBBB020202BB2', crearIndice(datos));
r.coincidencias;   // [{ rfc, nombre, registros: [{ lista: '69-B', situacion, definitivo_publicacion_dof, … }] }]
buscar('avaluos', crearIndice(datos));   // por RFC o por nombre, sin importar acentos
```

```python
import json, urllib.request
from listas_69b import crear_indice, cruzar
datos = json.load(urllib.request.urlopen("https://cumplida.github.io/listas-69b-mx/datos/69-b.json"))
cruzar(open("proveedores.csv").read(), crear_indice(datos))["coincidencias"]
```

Línea de comandos (sólo descarga el listado publicado; los RFC no salen de la computadora):

```sh
node js/bin/cli.js proveedores.csv              # resumen en texto
node js/bin/cli.js proveedores.csv --con-69 --csv > resultado.csv
cd python/src && python3 -m listas_69b ../../proveedores.csv --buscar "avaluos"
```

Instalación desde este repositorio (todavía no se publican en npm ni en PyPI):

```sh
git clone https://github.com/Cumplida/listas-69b-mx.git && npm install ./listas-69b-mx/js
pip install "git+https://github.com/Cumplida/listas-69b-mx.git#subdirectory=python"
```

El plazo del octavo párrafo se calcula en la página con
[dias-habiles-fiscales](https://github.com/Cumplida/dias-habiles-fiscales):
`sumarDiasHabiles(registro.definitivo_publicacion_dof, 30)`.

Pruebas: `cd js && node --test`, `cd python && python -m unittest discover -s tests` y
`python3 -m unittest discover -s herramientas`.

## Límites

- **La situación puede cambiar después del corte.** Un contribuyente puede desvirtuar los hechos u obtener una sentencia
  favorable; el SAT publica el listado completo con una fecha de corte que va semanas detrás de sus publicaciones en el
  DOF. Verifique siempre en la fuente oficial y en el DOF.
- **Que un RFC no aparezca** sólo dice que no está en los archivos del SAT de ese corte.
- **El plazo de treinta días es una referencia.** Se cuenta en días hábiles desde el día siguiente a la publicación del
  listado definitivo en el DOF. No se calcula si el archivo del SAT no trae esa fecha (226 definitivos en el corte del
  31 de octubre de 2026) o la trae ambigua. Los días inhábiles del SAT de 2027 aún no se publican: los plazos que llegan
  a 2027 salen con un aviso.
- No incluye las listas del artículo 69 de condonaciones y reducciones (fracción VI) ni las históricas de 2007 a 2015,
  ni el listado del artículo 69-B Bis.
- La herramienta y la biblioteca describen lo que publica el SAT y lo que dice la ley; no concluyen nada sobre un caso
  concreto ni sustituyen la revisión de quien firma. No es asesoría fiscal ni legal.

## Fundamento legal

Textos leídos el 1 de diciembre de 2026 en la [Biblioteca fiscal de Cumplida](https://github.com/Cumplida/biblioteca-fiscal-mcp)
(edición abierta, `https://mcp.cumplida.com/mcp`, herramienta `leer_disposicion`):

- **Código Fiscal de la Federación, artículo 69-B**, texto vigente desde el 1 de enero de 2022 (DOF del 12 de noviembre
  de 2021). Primer párrafo: presunción de inexistencia de operaciones. Segundo y tercero: notificación por buzón
  tributario, página del SAT y DOF; quince días para desvirtuar y prórroga única de cinco. Cuarto: resolución en
  cincuenta días y publicación del listado definitivo. Quinto: las operaciones de esos comprobantes «no producen ni
  produjeron efecto fiscal alguno». Sexto: listado trimestral de desvirtuados y de sentencias favorables. Octavo: quien
  dio efectos fiscales a esos comprobantes «contará con treinta días siguientes al de la citada publicación» para
  acreditar la operación o corregir su situación. Noveno: créditos fiscales y actos simulados si no lo hace.
- **Código Fiscal de la Federación, artículo 69**, mismo texto vigente: supuestos de publicación (fracciones I a X) y
  obligación del SAT de publicar nombre y RFC; la fracción IX remite al octavo párrafo del 69-B.
- **Código Fiscal de la Federación, artículo 12**, mismo texto vigente: en los plazos fijados en días no se cuentan
  sábados, domingos ni los días que enumera, ni las vacaciones generales de las autoridades fiscales.

## Licencia

Código (herramienta, biblioteca, scripts): [MIT](LICENSE). Normalización de los datos: [CC BY 4.0](datos/LICENSE). Los
datos son información pública que el SAT publica como datos abiertos; la fuente es el SAT.

## English summary

**listas-69b-mx** republishes, as-is and normalized (UTF-8, ISO dates), the lists the Mexican Tax Administration (SAT)
publishes under articles 69-B (taxpayers presumed or confirmed to issue invoices for non-existent transactions,
"EFOS") and 69 (unpaid tax debts, non-located taxpayers, voided digital seals, and others) of the Federal Tax Code,
with source metadata and a history of every cut-off date. A weekly GitHub Actions workflow refreshes them from the
SAT's open-data files. The [online tool](https://cumplida.github.io/listas-69b-mx/) lets an accountant paste a column
of RFCs (tax IDs) or drop an Excel/CSV file and cross-check it entirely in the browser — no RFC leaves the device —
showing each match's status, publication dates and the 30-business-day deadline of article 69-B, eighth paragraph.
Zero-dependency JavaScript and Python libraries and CLIs are included. Code: MIT. Data normalization: CC BY 4.0.
Always verify against the official SAT source; status may change after the cut-off date.

<!-- cumplida:pie -->
---

## Sobre Cumplida

Cumplida es software de auditoría y cumplimiento fiscal para despachos contables de México. Con la e.firma de cada cliente descarga del SAT sus CFDI y declaraciones y los concilia todos los días para decirle al despacho qué falta, qué no cuadra y qué riesgo tiene.

[cumplida.com](https://cumplida.com) · [Biblioteca fiscal](https://cumplida.com/biblioteca) · [La lista del artículo 69-B](https://cumplida.com/respuestas/lista-del-articulo-69-b) · [Todas las herramientas abiertas](https://github.com/Cumplida) · [hola@cumplida.com](mailto:hola@cumplida.com)

### Otras herramientas abiertas de Cumplida

| Repositorio | Qué hace | Para quién |
| --- | --- | --- |
| [biblioteca-fiscal-mcp](https://github.com/Cumplida/biblioteca-fiscal-mcp) | Ley fiscal y jurisprudencia de México por MCP, vigentes a una fecha y listas para citar. Sin cuenta, sólo lectura. | Asistentes de inteligencia artificial |
| [rfc-mx](https://github.com/Cumplida/rfc-mx) | Valida RFC y CURP con su dígito verificador y explica por qué no son válidos. JavaScript, Python y línea de comandos. | Contadores y fiscalistas · Quienes programan |
| [dias-habiles-fiscales](https://github.com/Cumplida/dias-habiles-fiscales) | Cuenta plazos fiscales en días hábiles conforme al artículo 12 del CFF, con los días inhábiles del SAT. JavaScript y Python. | Contadores y fiscalistas · Quienes programan |
| [recargos-y-actualizacion](https://github.com/Cumplida/recargos-y-actualizacion) | Calcula la actualización y los recargos de una contribución (CFF 17-A y 21) con el INPC y las tasas oficiales. JavaScript y Python. | Contadores y fiscalistas · Quienes programan |
| [calculadoras-de-nomina-mx](https://github.com/Cumplida/calculadoras-de-nomina-mx) | Calculadoras de nómina en línea y biblioteca de JavaScript y Python: ISR de sueldos con subsidio, aguinaldo, prima vacacional, PTU, finiquito y liquidación, y cuotas del IMSS e INFONAVIT. | Contadores y fiscalistas · Quienes programan |
| [datos-fiscales-mx](https://github.com/Cumplida/datos-fiscales-mx) | Datos fiscales de fuente oficial en JSON, CSV y Excel: tarifas del ISR y del RESICO, UMA, salarios mínimos, INPC, recargos, cuotas del IMSS y el calendario fiscal 2027. | Contadores y fiscalistas · Quienes programan |
| [herramientas-fiscales-mcp](https://github.com/Cumplida/herramientas-fiscales-mcp) | Servidor MCP local para su asistente de inteligencia artificial: valida RFC y CURP, cuenta plazos en días hábiles, calcula recargos, lee CFDI, cruza el 69-B y calcula ISR de sueldos, aguinaldo y finiquito, con su fundamento. | Asistentes de inteligencia artificial |
| [skills-fiscales-mx](https://github.com/Cumplida/skills-fiscales-mx) | Skills para Claude: consulta de ley fiscal con la versión vigente a la fecha del hecho, explicar un CFDI, contar un plazo fiscal y revisar proveedores en el 69-B. | Asistentes de inteligencia artificial |
| [cfdi-lector](https://github.com/Cumplida/cfdi-lector) | Lee CFDI 4.0 y 3.3 (ingreso, egreso, traslado, pago y nómina) con sus complementos y los entrega como datos. JavaScript, Python y línea de comandos. | Quienes programan |
| [xml-a-excel](https://github.com/Cumplida/xml-a-excel) | Convierte los XML de sus CFDI, sueltos o en ZIP, a un Excel con comprobantes, conceptos, pagos, nómina y resumen por mes. En su navegador, sin subir nada. | Contadores y fiscalistas |
| [plantillas-fiscales-mx](https://github.com/Cumplida/plantillas-fiscales-mx) | Plantillas de Excel y formatos de Word para contadores: control de cartera, recargos, plazos en días hábiles, IVA mensual, ISR de sueldos y validación de RFC, sin macros y con su fundamento. | Contadores y fiscalistas |

<sub>© 2026 Cumplida · Zapopan, Jalisco, México · Licencia de este repositorio: [MIT](LICENSE) · No constituye asesoría fiscal ni legal.</sub>
<!-- /cumplida:pie -->
