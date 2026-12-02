"""listas-69b-mx: cruza una lista de RFC contra las listas de los artículos 69-B y 69 del CFF que publica el SAT.

Sólo biblioteca estándar. Licencia MIT. https://github.com/Cumplida/listas-69b-mx
"""

import re
import unicodedata

__all__ = ["RFC_GENERICOS", "SITUACIONES_69B", "normalizar_rfc", "normalizar_nombre", "extraer_rfcs", "crear_indice",
           "cruzar", "buscar"]
__version__ = "0.1.0"

PATRON_RFC = re.compile(r"(?<![A-ZÑ&0-9])[A-ZÑ&]{3,4}[0-9]{6}[A-Z0-9]{3}(?![A-ZÑ&0-9])")
COMPACTAR = re.compile(r"([A-ZÑ&]{3,4})[ \-]?([0-9]{6})[ \-]?([A-Z0-9]{3})")
RFC_COMPLETO = re.compile(r"[A-ZÑ&]{3,4}[0-9]{6}[A-Z0-9]{3}")
RFC_GENERICOS = ("XAXX010101000", "XEXX010101000")
SITUACIONES_69B = ("Definitivo", "Presunto", "Desvirtuado", "Sentencia Favorable")


def normalizar_rfc(texto):
    """Mayúsculas, sin espacios, guiones ni puntos."""
    return re.sub(r"[\s.\-_/]+", "", str(texto or "").upper())


def normalizar_nombre(texto):
    """Sin acentos ni signos, en mayúsculas: «Avalúos, S.A. de C.V.» -> «AVALUOS SA DE CV»."""
    t = unicodedata.normalize("NFD", str(texto or ""))
    t = "".join(c for c in t if not unicodedata.combining(c)).upper()
    t = re.sub(r"[.,;:'\"()]", "", t)
    return re.sub(r"[^A-Z0-9Ñ&]+", " ", t).strip()


def extraer_rfcs(texto):
    """Los RFC de un texto cualquiera, en orden y sin repetir: {"rfcs", "repetidos", "genericos"}."""
    vistos, rfcs, genericos, repetidos = set(), [], [], 0
    for linea in str(texto or "").upper().splitlines():
        compacta = COMPACTAR.sub(r"\1\2\3", linea)
        for m in PATRON_RFC.finditer(compacta):
            rfc = m.group(0)
            if rfc in RFC_GENERICOS:
                if rfc not in genericos:
                    genericos.append(rfc)
                continue
            if rfc in vistos:
                repetidos += 1
                continue
            vistos.add(rfc)
            rfcs.append(rfc)
    return {"rfcs": rfcs, "repetidos": repetidos, "genericos": genericos}


def _registros_69b(datos):
    regs = datos.get("registros")
    if isinstance(regs, list) and regs and isinstance(regs[0], dict):
        return [{"lista": "69-B", **r} for r in regs]
    return [{"lista": "69-B", **dict(zip(datos["columnas"], f))} for f in datos["filas"]]


def _registros_69(datos):
    salida = []
    for rfc, nombre, k, fecha in datos["filas"]:
        s = datos["supuestos"][k]
        salida.append({"lista": "69", "rfc": rfc, "nombre": nombre, "situacion": s["nombre"], "supuesto": s["clave"],
                       "fraccion": s["fraccion"], "fecha_de_publicacion": fecha})
    return salida


def crear_indice(*conjuntos):
    """Índice con docs/datos/69-b.json y, si se quiere, docs/datos/69.json (o el datos/69-b.json completo)."""
    por_rfc, registros, fuentes = {}, [], []
    for datos in conjuntos:
        if not datos:
            continue
        es69 = isinstance(datos.get("supuestos"), list)
        lista = _registros_69(datos) if es69 else _registros_69b(datos)
        fuentes.append({"lista": "69", "fecha_declarada": datos.get("fecha_declarada_por_el_sat"), "supuestos": datos["supuestos"]}
                       if es69 else {"lista": "69-B", "fecha_de_corte": datos.get("fecha_de_corte"), "fuente": datos.get("fuente")})
        for r in lista:
            registros.append(r)
            por_rfc.setdefault(r["rfc"], []).append(r)
    return {"por_rfc": por_rfc, "registros": registros, "fuentes": fuentes}


def cruzar(entrada, indice):
    """Cruza una lista de RFC (o un texto del que se sacan) contra el índice."""
    ext = extraer_rfcs(entrada if isinstance(entrada, str) else "\n".join(entrada))
    coincidencias, sin, por_situacion = [], [], {}
    for rfc in ext["rfcs"]:
        regs = indice["por_rfc"].get(rfc)
        if not regs:
            sin.append(rfc)
            continue
        coincidencias.append({"rfc": rfc, "nombre": regs[0]["nombre"], "registros": regs})
        for s in dict.fromkeys(f"{r['lista']} · {r['situacion']}" for r in regs):
            por_situacion[s] = por_situacion.get(s, 0) + 1
    return {"revisados": len(ext["rfcs"]), "repetidos": ext["repetidos"], "genericos": ext["genericos"],
            "coincidencias": coincidencias, "sin_coincidencia": sin, "por_situacion": por_situacion}


def buscar(consulta, indice, limite=50):
    """Un RFC exacto o un nombre (todas las palabras, sin importar acentos ni mayúsculas)."""
    rfc = normalizar_rfc(consulta)
    if RFC_COMPLETO.fullmatch(rfc):
        return indice["por_rfc"].get(rfc, [])[:limite]
    palabras = [p for p in normalizar_nombre(consulta).split(" ") if p]
    if not palabras or len("".join(palabras)) < 3:
        return []
    salida = []
    for r in indice["registros"]:
        if r["rfc"] == "XXXXXXXXXXXX":
            continue
        nombre = f" {normalizar_nombre(r['nombre'])} "
        if all(p in nombre for p in palabras):
            salida.append(r)
            if len(salida) >= limite:
                break
    return salida
