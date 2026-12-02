# Cambios

Formato basado en [Keep a Changelog](https://keepachangelog.com/es-ES/1.1.0/); versiones según
[SemVer](https://semver.org/lang/es/). Los cortes de datos no cambian la versión: quedan en [`historial/`](historial/).

## Sin publicar

### Corregido

- La copia de `dias-habiles-fiscales` de la herramienta en línea (`docs/lib/`) se actualiza: la prórroga al día hábil siguiente está en el **quinto** párrafo del artículo 12 del CFF, no en el sexto.

## [0.1.0] — 2026-12-01

Primera versión.

- Listado completo del artículo 69-B del CFF (corte del SAT al 31 de octubre de 2026) y siete listas del artículo 69,
  normalizados a JSON y CSV con su fuente, su `Last-Modified`, su SHA-256 y su fecha de descarga.
- Historial: el corte del 31 de diciembre de 2025 (el último del archivo antiguo de `omawww.sat.gob.mx`) y el del 31 de
  octubre de 2026, con las altas, bajas y cambios de situación entre ambos.
- `herramientas/actualizar.py` (biblioteca estándar) y flujo semanal de GitHub Actions que refresca los datos.
- Herramienta en línea en `docs/`: cruce de una columna pegada o de un Excel/CSV en el navegador, plazo del octavo párrafo
  del 69-B en días hábiles, búsqueda por RFC o nombre y descarga del resultado en Excel o CSV.
- Biblioteca y línea de comandos en JavaScript (sin dependencias) y Python (biblioteca estándar) con la misma batería
  `casos.json`.
