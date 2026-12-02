"""python -m listas_69b <archivo|-> [--con-69] [--datos RUTA] [--csv] · python -m listas_69b --buscar "texto"

Los RFC se cruzan en esta computadora: sólo se descargan los datos publicados, nunca se envía un RFC.
"""

import argparse
import csv
import json
import pathlib
import sys
import urllib.request

from . import buscar, crear_indice, cruzar

PUBLICADOS = "https://cumplida.github.io/listas-69b-mx/datos/"
LOCAL = pathlib.Path(__file__).resolve().parents[3] / "docs" / "datos"


def cargar(nombre):
    local = LOCAL / nombre
    if local.exists():
        return json.loads(local.read_text(encoding="utf-8"))
    with urllib.request.urlopen(PUBLICADOS + nombre, timeout=120) as r:
        return json.loads(r.read().decode("utf-8"))


def main(argv=None):
    p = argparse.ArgumentParser(prog="listas_69b", description="Cruza RFC contra las listas 69-B y 69 del SAT.")
    p.add_argument("archivo", nargs="?", help="archivo con RFC (CSV, TXT…) o - para la entrada estándar")
    p.add_argument("--buscar", metavar="TEXTO", help="busca un RFC o un nombre")
    p.add_argument("--con-69", action="store_true", help="también contra las listas del artículo 69")
    p.add_argument("--datos", action="append", metavar="RUTA", help="archivo de datos (repetible)")
    p.add_argument("--csv", action="store_true", help="imprime el resultado como CSV")
    a = p.parse_args(argv)
    if a.datos:
        conjuntos = [json.loads(pathlib.Path(d).read_text(encoding="utf-8")) for d in a.datos]
    else:
        conjuntos = [cargar("69-b.json")] + ([cargar("69.json")] if a.con_69 else [])
    indice = crear_indice(*conjuntos)
    corte = next((f["fecha_de_corte"] for f in indice["fuentes"] if f["lista"] == "69-B"), None)

    if a.buscar is not None:
        r = buscar(a.buscar, indice)
        if not r:
            print(f"Sin resultados para «{a.buscar}».")
        for x in r:
            print(f"{x['rfc']}  {x['lista']}  {x['situacion']}  {x['nombre']}")
        return 0
    if not a.archivo:
        p.print_help()
        return 2
    texto = sys.stdin.read() if a.archivo == "-" else pathlib.Path(a.archivo).read_text(encoding="utf-8", errors="replace")
    res = cruzar(texto, indice)
    if a.csv:
        w = csv.writer(sys.stdout, lineterminator="\n")
        w.writerow(["rfc", "aparece", "lista", "situacion", "nombre_segun_el_sat", "presuncion_publicacion_dof",
                    "definitivo_publicacion_dof", "fecha_de_publicacion"])
        for c in res["coincidencias"]:
            for r in c["registros"]:
                w.writerow([c["rfc"], "sí", r["lista"], r["situacion"], r["nombre"], r.get("presuncion_publicacion_dof", ""),
                            r.get("definitivo_publicacion_dof", ""), r.get("fecha_de_publicacion", "")])
        for rfc in res["sin_coincidencia"]:
            w.writerow([rfc, "no", "", "", "", "", "", ""])
        return 0
    rep = f" ({res['repetidos']} repetidos se contaron una vez)" if res["repetidos"] else ""
    print(f"RFC revisados: {res['revisados']}{rep}. Corte del 69-B: {corte or 'desconocido'}.")
    print(f"Aparecen en las listas: {len(res['coincidencias'])}.")
    for s, n in res["por_situacion"].items():
        print(f"  {s}: {n}")
    for c in res["coincidencias"]:
        for r in c["registros"]:
            if r["lista"] == "69-B":
                fechas = "; ".join(f"{e} {r.get(k)}" for e, k in [("presunción, DOF", "presuncion_publicacion_dof"),
                                                                   ("definitivo, DOF", "definitivo_publicacion_dof")] if r.get(k))
            else:
                fechas = f"publicado {r.get('fecha_de_publicacion') or 'sin fecha'}"
            print(f"{c['rfc']}  {r['lista']} · {r['situacion']}  {r['nombre']}" + (f"  ({fechas})" if fechas else ""))
    print("Verifique siempre en la fuente oficial del SAT: la situación puede haber cambiado después del corte.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
