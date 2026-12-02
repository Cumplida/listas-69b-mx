# listas-69b-mx (JavaScript)

Cruza una lista de RFC contra los listados de los artículos 69-B y 69 del CFF que publica el SAT. Sin dependencias;
Node 18 o posterior y navegador. Documentación, datos y herramienta en línea:
<https://github.com/Cumplida/listas-69b-mx>.

```js
import { crearIndice, cruzar } from 'listas-69b-mx';
const datos = await (await fetch('https://cumplida.github.io/listas-69b-mx/datos/69-b.json')).json();
cruzar('AAA010101AAA', crearIndice(datos)).coincidencias;
```

Licencia MIT · © 2026 Cumplida. Material de consulta; no constituye asesoría fiscal ni legal.
