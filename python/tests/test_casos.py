import json
import pathlib
import sys
import unittest

AQUI = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(AQUI.parent / "src"))

from listas_69b import buscar, crear_indice, cruzar, extraer_rfcs, normalizar_nombre, normalizar_rfc  # noqa: E402

CASOS = json.loads((AQUI.parent.parent / "casos.json").read_text(encoding="utf-8"))


def indice(con_69):
    return crear_indice(CASOS["datos_69b"], CASOS["datos_69"] if con_69 else None)


class Casos(unittest.TestCase):
    def test_normalizar(self):
        for c in CASOS["normalizar_rfc"]:
            self.assertEqual(normalizar_rfc(c["texto"]), c["resultado"])
        for c in CASOS["normalizar_nombre"]:
            self.assertEqual(normalizar_nombre(c["texto"]), c["resultado"])

    def test_extraer(self):
        for c in CASOS["extraer"]:
            with self.subTest(c["nombre"]):
                r = extraer_rfcs(c["texto"])
                self.assertEqual(r["rfcs"], c["rfcs"])
                self.assertEqual(r["repetidos"], c["repetidos"])
                self.assertEqual(r["genericos"], c["genericos"])

    def test_cruzar(self):
        for c in CASOS["cruzar"]:
            with self.subTest(c["nombre"]):
                r = cruzar(c["entrada"], indice(c["con_69"]))
                self.assertEqual(r["revisados"], c["revisados"])
                self.assertEqual(r["repetidos"], c["repetidos"])
                self.assertEqual([{"rfc": x["rfc"], "situaciones": [f"{g['lista']} · {g['situacion']}" for g in x["registros"]]}
                                  for x in r["coincidencias"]], c["coincidencias"])
                self.assertEqual(r["sin_coincidencia"], c["sin_coincidencia"])
                self.assertEqual(r["por_situacion"], c["por_situacion"])

    def test_cruzar_acepta_lista(self):
        r = cruzar(["eje010101ab1", "SIN123456ZZ9"], indice(False))
        self.assertEqual([x["rfc"] for x in r["coincidencias"]], ["EJE010101AB1"])

    def test_buscar(self):
        for c in CASOS["buscar"]:
            with self.subTest(c["consulta"]):
                self.assertEqual([r["rfc"] for r in buscar(c["consulta"], indice(c["con_69"]))], c["rfcs"])

    def test_formato_completo_de_datos(self):
        cols = CASOS["datos_69b"]["columnas"]
        completo = {"fecha_de_corte": "2026-10-31", "registros": [dict(zip(cols, f)) for f in CASOS["datos_69b"]["filas"]]}
        r = cruzar("PRUE800101AB2", crear_indice(completo))
        self.assertEqual(r["coincidencias"][0]["registros"][0]["situacion"], "Presunto")


if __name__ == "__main__":
    unittest.main()
