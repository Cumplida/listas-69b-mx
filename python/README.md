# listas-69b-mx (Python)

Cruza una lista de RFC contra los listados de los artículos 69-B y 69 del CFF que publica el SAT. Sólo biblioteca
estándar; Python 3.10 o posterior. Documentación, datos y herramienta en línea:
<https://github.com/Cumplida/listas-69b-mx>.

```python
import json, urllib.request
from listas_69b import crear_indice, cruzar
datos = json.load(urllib.request.urlopen("https://cumplida.github.io/listas-69b-mx/datos/69-b.json"))
cruzar("AAA010101AAA", crear_indice(datos))["coincidencias"]
```

Línea de comandos: `listas-69b proveedores.csv [--con-69] [--csv]` o `listas-69b --buscar "texto"`.

Licencia MIT · © 2026 Cumplida. Material de consulta; no constituye asesoría fiscal ni legal.
