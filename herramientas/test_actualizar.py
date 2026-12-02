"""Pruebas del normalizador (python -m unittest discover -s herramientas). No usan la red."""

import pathlib
import sys
import unittest

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))

import actualizar as a  # noqa: E402

PREAMBULO = ('"Información actualizada al 31 de octubre de 2026; los listados a que se hace mención, son de carácter '
             'público",,,,,,,,,,,,,,,,,,,\r\nListado completo de contribuyentes (Artículo 69-B del CFF),,,,,,,,,,,,,,,,,,,\r\n')
ENCABEZADO = "No," + ",".join(a.ENCABEZADO_69B) + "\r\n"


def fila(*valores):
    v = list(valores) + [""] * (20 - len(valores))
    return ",".join(f'"{x}"' if "," in x else x for x in v) + "\r\n"


class Normalizador(unittest.TestCase):
    def test_fechas(self):
        self.assertEqual(a.fecha_iso("01/06/2018"), "2018-06-01")
        self.assertEqual(a.fecha_iso("1/6/2018"), "2018-06-01")
        for rara in ("13-03-206", "12/04/2022 - 22/02/2021", "44014", "31/02/2020", "30/10/18"):
            self.assertIsNone(a.fecha_iso(rara), rara)
        self.assertEqual(a.fecha_en_palabras("Información actualizada al 1 de octubre de 2026."), "2026-10-01")
        self.assertEqual(a.fecha_en_palabras("Información actualizada al 09 de Octubre de 2026"), "2026-10-09")

    def test_leer_69b(self):
        csv = (PREAMBULO + ENCABEZADO
               + fila("1", "eje010101ab1", "EJEMPLO, S.A. DE C.V.", "Definitivo", "500-05-2025-1 de fecha 1 de enero de 2025",
                      "02/01/2025", "500-05-2025-1 de fecha 1 de enero de 2025", "44014", "", "", "", "",
                      "500-05-2025-9 de fecha 3 de julio de 2025", "03/07/2025", "500-05-2025-9 de fecha 3 de julio de 2025",
                      "12/04/2022 - 22/02/2021")
               + ",,,,,,,,,,,,,,,,,,,\r\n")
        corte, regs = a.leer_69b(csv.encode("cp1252"))
        self.assertEqual(corte, "2026-10-31")
        self.assertEqual(len(regs), 1)
        r = regs[0]
        self.assertEqual(r["rfc"], "EJE010101AB1")
        self.assertEqual(r["nombre"], "EJEMPLO, S.A. DE C.V.")
        self.assertEqual(r["presuncion_publicacion_sat"], "2025-01-02")
        self.assertEqual(r["presuncion_publicacion_dof"], "")
        self.assertEqual(r["definitivo_publicacion_dof"], "")
        self.assertIn("presuncion_publicacion_dof: 44014", r["fechas_sin_interpretar"])
        self.assertIn("definitivo_publicacion_dof: 12/04/2022 - 22/02/2021", r["fechas_sin_interpretar"])
        self.assertEqual(list(r), a.COLUMNAS_69B)

    def test_falla_cerrado(self):
        with self.assertRaises(a.FormatoCambiado):
            a.leer_69b((PREAMBULO + "No,RFC,Otra cosa\r\n" + fila("1", "EJE010101AB1")).encode("cp1252"))
        with self.assertRaises(a.FormatoCambiado):
            a.leer_69b((PREAMBULO + ENCABEZADO + fila("1", "EJE010101AB1", "X", "Situación nueva")).encode("cp1252"))
        with self.assertRaises(a.FormatoCambiado):
            a.leer_69("firmes", "RFC,RAZON SOCIAL\r\nEJE010101AB1,X\r\n".encode("cp1252"))

    def test_leer_69(self):
        csv = ("RFC,RAZON SOCIAL,TIPO PERSONA,SUPUESTO,FECHA DE CANCELACION,MONTO ,FECHA DE PUBLICACION,ENTIDAD FEDERATIVA\r\n"
               'EJE010101AB1,EJEMPLO SA DE CV,M,CANCELADOS POR INSOLVENCIA,28/05/2019,"1,390,273",20/08/2019,JALISCO\r\n')
        cols, regs = a.leer_69("cancelados", csv.encode("cp1252"))
        self.assertEqual(cols[-1], "fechas_sin_interpretar")
        self.assertEqual(regs[0]["monto"], "1,390,273")
        self.assertEqual(regs[0]["fecha_de_publicacion"], "2019-08-20")


if __name__ == "__main__":
    unittest.main()
