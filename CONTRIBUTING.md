# Cómo contribuir

Gracias por su interés en `listas-69b-mx`. Las primeras secciones de este documento son iguales en todos los
repositorios abiertos de Cumplida; la última dice lo propio de éste.

## Antes de empezar

- Lea el [código de conducta](CODE_OF_CONDUCT.md).
- Para un error o una propuesta, abra primero un *issue* con la plantilla que corresponda: «Error», «Error en un texto
  legal o en un dato» o «Propuesta». Un *issue* con la entrada, lo que esperaba y lo que obtuvo es igual de útil que
  una corrección.
- No incluya datos reales de personas ni de contribuyentes (RFC, CURP, nombres, CFDI, montos de un cliente): invente
  uno que reproduzca el problema.
- Una vulnerabilidad no va en un *issue* público: siga [`SECURITY.md`](SECURITY.md).

## Reglas comunes

1. **Un cambio por *pull request*,** chico y con su motivo.
2. **Todo dato oficial lleva su fuente** (DOF u otra publicación oficial), su liga y su fecha. Nunca se estima ni se
   extrapola un dato que no se ha publicado.
3. **Los textos van en español llano y de usted,** sin emojis ni signos de exclamación, y dicen por qué y qué revisar.
4. **Las pruebas del repositorio pasan** antes de pedir revisión.
5. **El cambio se anota** en [`CHANGELOG.md`](CHANGELOG.md), en la sección «Sin publicar», cuando el repositorio lo
   lleva.

## Licencia de las contribuciones

Al contribuir, usted acepta que su aportación se publique con la licencia de este repositorio (MIT).

## En este repositorio

Hay dos implementaciones de la biblioteca, JavaScript en `js/` y Python en `python/`, que deben dar exactamente el
mismo resultado, y un normalizador de los archivos del SAT en `herramientas/actualizar.py`.

1. **Los datos no se editan a mano.** Todo lo de `datos/`, `docs/datos/` e `historial/` lo escribe
   `herramientas/actualizar.py` a partir de los archivos oficiales del SAT. Un error en un dato se corrige en la fuente
   (el SAT) o, si es de la normalización, en el script, con su prueba.
2. **No se enriquecen ni se cruzan los datos** con ninguna otra información: se publica lo que publica el SAT.
3. **Todo cambio de comportamiento de la biblioteca entra con su caso en [`casos.json`](casos.json).**
4. **Sin dependencias de ejecución**, ni en JavaScript ni en Python.
5. Antes de abrir el *pull request*:

   ```sh
   cd js && node --test
   cd python && python -m unittest discover -s tests
   python3 -m unittest discover -s herramientas
   python3 herramientas/sincronizar.py && python3 herramientas/actualizar.py --revisar
   ```
