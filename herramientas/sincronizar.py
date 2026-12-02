#!/usr/bin/env python3
"""Copia los archivos que viven en más de un lugar: la biblioteca de JavaScript para la página y la licencia de código.

    python3 herramientas/sincronizar.py            copia
    python3 herramientas/sincronizar.py --revisar  sólo revisa; sale con 1 si algo difiere (lo usa el CI)

docs/lib/dias-habiles-fiscales.js y docs/lib/datos.js son una copia de https://github.com/Cumplida/dias-habiles-fiscales
(MIT); se actualizan a mano desde ese repositorio.
"""

import pathlib
import sys

RAIZ = pathlib.Path(__file__).resolve().parent.parent


def destinos():
    lic = (RAIZ / "LICENSE").read_bytes()
    yield "js/LICENSE", lic
    yield "python/LICENSE", lic
    yield "docs/lib/listas-69b.js", (RAIZ / "js" / "src" / "index.js").read_bytes()


def main():
    revisar = "--revisar" in sys.argv[1:]
    malos = []
    for destino, contenido in destinos():
        ruta = RAIZ / destino
        if ruta.exists() and ruta.read_bytes() == contenido:
            continue
        if revisar:
            malos.append(destino)
        else:
            ruta.parent.mkdir(parents=True, exist_ok=True)
            ruta.write_bytes(contenido)
            print(f"  copiado {destino}")
    if malos:
        print("Difieren de su origen: " + ", ".join(malos) + ". Corra python3 herramientas/sincronizar.py.")
        return 1
    if revisar:
        print("Copias al día.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
