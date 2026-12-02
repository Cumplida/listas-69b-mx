#!/usr/bin/env python3
"""Descarga las listas de los artículos 69-B y 69 del CFF que publica el SAT y las normaliza. Sólo biblioteca estándar.

    python3 herramientas/actualizar.py                         descarga de la fuente oficial y actualiza todo
    python3 herramientas/actualizar.py --sin-69                sólo el 69-B
    python3 herramientas/actualizar.py --archivo-69b RUTA.csv  usa el «Listado completo» del 69-B descargado a mano
    python3 herramientas/actualizar.py --archivo-69 CLAVE=RUTA usa un archivo del 69 descargado a mano (repetible)
    python3 herramientas/actualizar.py --revisar               no descarga: revisa que docs/datos/ y el README salgan
                                                               de datos/ (lo usa el CI); sale con 1 si algo difiere

Qué escribe:
    datos/69-b.json, datos/69-b.csv   el listado completo del 69-B, normalizado (un registro por fila del SAT)
    datos/69/<clave>.csv              cada lista del artículo 69, normalizada
    datos/fuente.json                 de dónde salió cada archivo: liga, fecha, Last-Modified, ETag, SHA-256, filas
    historial/indice.json             cada corte con sus conteos, altas, bajas y cambios de situación
    historial/69-b/<corte>.json       las altas, bajas y cambios de situación del corte contra el anterior
    historial/69/<clave>/<fecha>.json las altas y bajas de RFC de cada lista del 69 contra la versión anterior
    docs/datos/69-b.json, 69.json     las mismas listas en formato compacto para la herramienta en línea

Los datos no se enriquecen ni se cruzan con nada: cada valor es el que publica el SAT. Sólo se cambia la forma: UTF-8,
fechas AAAA-MM-DD y nombres de columna sin espacios. Una fecha que el SAT escribió de forma ambigua (dos fechas en una
celda, un año de tres cifras, un número de serie de Excel) no se interpreta: se deja vacía y su texto literal va en la
columna `fechas_sin_interpretar`.

Falla cerrado: si el encabezado de un archivo cambia, si no trae filas o si trae menos de la mitad de las del corte
anterior, no escribe nada de esa lista y sale con 1 (si es el 69-B, no escribe nada de nada).
"""

import argparse
import csv
import datetime as dt
import hashlib
import html
import io
import json
import pathlib
import re
import sys
import time
import unicodedata
import urllib.error
import urllib.request

RAIZ = pathlib.Path(__file__).resolve().parent.parent
DATOS = RAIZ / "datos"
DOCS_DATOS = RAIZ / "docs" / "datos"
HISTORIAL = RAIZ / "historial"

PAGINA = "https://www.sat.gob.mx/minisitio/DatosAbiertos/contribuyentes_publicados.html"
BLOB = "https://wu1agsprosta001.blob.core.windows.net/agsc-publicaciones/Datos_abiertos"
URL_69B = f"{BLOB}/Documents_AGAFF/Listado_completo_69-B.csv"
AGENTE = "Mozilla/5.0 (X11; Linux x86_64)"

LICENCIA = ("Datos publicados por el Servicio de Administración Tributaria (SAT) como datos abiertos. Normalización: "
            "Cumplida, licencia CC BY 4.0 (https://creativecommons.org/licenses/by/4.0/deed.es).")
ADVERTENCIA = ("La situación de un contribuyente puede cambiar después de la fecha de corte (por ejemplo, si desvirtúa los "
               "hechos u obtiene una sentencia favorable). Verifique siempre en la fuente oficial del SAT y en el Diario "
               "Oficial de la Federación. Material de consulta; no constituye asesoría fiscal ni legal.")

ENCABEZADO_69B = [
    "RFC", "Nombre del Contribuyente", "Situación del contribuyente",
    "Número y fecha de oficio global de presunción SAT", "Publicación página SAT presuntos",
    "Número y fecha de oficio global de presunción DOF", "Publicación DOF presuntos",
    "Número y fecha de oficio global de contribuyentes que desvirtuaron SAT", "Publicación página SAT desvirtuados",
    "Número y fecha de oficio global de contribuyentes que desvirtuaron DOF", "Publicación DOF desvirtuados",
    "Número y fecha de oficio global de definitivos SAT", "Publicación página SAT definitivos",
    "Número y fecha de oficio global de definitivos DOF", "Publicación DOF definitivos",
    "Número y fecha de oficio global de sentencia favorable SAT", "Publicación página SAT sentencia favorable",
    "Número y fecha de oficio global de sentencia favorable DOF", "Publicación DOF sentencia favorable",
]
ETAPAS = ["presuncion", "desvirtuado", "definitivo", "sentencia_favorable"]
COLUMNAS_69B = ["numero", "rfc", "nombre", "situacion"] + [
    f"{etapa}_{campo}" for etapa in ETAPAS
    for campo in ("oficio_sat", "publicacion_sat", "oficio_dof", "publicacion_dof")
] + ["fechas_sin_interpretar"]
SITUACIONES = ["Definitivo", "Presunto", "Desvirtuado", "Sentencia Favorable"]

# Las listas del artículo 69 que el SAT mantiene vigentes, en el orden de las fracciones del penúltimo párrafo.
# No se incluyen las de condonaciones y reducciones (fracción VI) ni las históricas de 2007 a 2015.
SUPUESTOS_69 = [
    ("firmes", "Firmes.csv", "Créditos fiscales firmes", "I"),
    ("exigibles", "Exigibles.csv", "Créditos fiscales exigibles no pagados ni garantizados", "II"),
    ("no_localizados", "No_localizados.csv", "No localizados", "III"),
    ("sentencias", "Sentencias.csv", "Sentencia condenatoria ejecutoria por delito fiscal", "IV"),
    ("cancelados", "Cancelados.csv", "Créditos fiscales cancelados", "V"),
    ("entes_omisos", "EntespublicosydeGobiernoomisos.csv", "Entes públicos y de gobierno omisos", "VII"),
    ("csd_sin_efectos", "CSDsinefectos.csv", "Certificado de sello digital sin efectos", "X"),
]
ENCABEZADOS_69 = {
    "firmes": ["rfc", "nombre", "tipo_persona", "supuesto", "fecha_de_primera_publicacion", "entidad_federativa"],
    "exigibles": ["rfc", "nombre", "tipo_persona", "supuesto", "fecha_de_primera_publicacion", "entidad_federativa"],
    "no_localizados": ["rfc", "nombre", "tipo_persona", "supuesto", "fecha_de_primera_publicacion", "entidad_federativa"],
    "sentencias": ["rfc", "nombre", "tipo_persona", "supuesto", "fecha_de_primera_publicacion", "entidad_federativa"],
    "cancelados": ["rfc", "nombre", "tipo_persona", "supuesto", "fecha_de_cancelacion", "monto", "fecha_de_publicacion",
                   "entidad_federativa"],
    "entes_omisos": ["rfc", "nombre", "supuesto", "ejercicio", "periodo", "fecha_de_primera_publicacion"],
    "csd_sin_efectos": ["rfc", "nombre", "supuesto_de_cancelacion_csd", "fecha_de_cancelacion_csd",
                        "administracion_general_responsable_de_la_cancelacion", "fecha_de_publicacion"],
}
SINONIMOS = {"razon_social": "nombre", "nombre_o_razon_social": "nombre", "nombre_denominacion_o_razon_social": "nombre",
             "fechas_de_primera_publicacion": "fecha_de_primera_publicacion"}
MESES = {m: i for i, m in enumerate(["enero", "febrero", "marzo", "abril", "mayo", "junio", "julio", "agosto",
                                     "septiembre", "octubre", "noviembre", "diciembre"], 1)}


class FormatoCambiado(Exception):
    pass


# ---------------------------------------------------------------------------------------------------------------------
# Lectura


def descargar(url, intentos=3):
    ultimo = None
    for n in range(intentos):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": AGENTE})
            with urllib.request.urlopen(req, timeout=180) as r:
                cuerpo = r.read()
                return cuerpo, {"last_modified": r.headers.get("Last-Modified"), "etag": r.headers.get("ETag")}
        except (urllib.error.URLError, TimeoutError, ConnectionError) as e:
            ultimo = e
            time.sleep(5 * (n + 1))
    raise SystemExit(f"No se pudo descargar {url}: {ultimo}. Si la descarga automática está bloqueada, baje el archivo "
                     f"a mano desde {PAGINA} y páselo con --archivo-69b o --archivo-69.")


def decodificar(contenido):
    try:
        return contenido.decode("utf-8-sig")
    except UnicodeDecodeError:
        return contenido.decode("cp1252", errors="replace")


def fecha_iso(texto):
    """dd/mm/aaaa -> aaaa-mm-dd; None si no es una sola fecha válida."""
    m = re.fullmatch(r"(\d{1,2})/(\d{1,2})/(\d{4})", texto.strip())
    if not m:
        return None
    try:
        return dt.date(int(m.group(3)), int(m.group(2)), int(m.group(1))).isoformat()
    except ValueError:
        return None


def fecha_en_palabras(texto):
    m = re.search(r"actualizada al (\d{1,2}) de ([a-záéíóú]+) de (\d{4})", texto, re.I)
    if not m or m.group(2).lower() not in MESES:
        return None
    return dt.date(int(m.group(3)), MESES[m.group(2).lower()], int(m.group(1))).isoformat()


def slug(texto):
    t = unicodedata.normalize("NFKD", texto.strip().lower())
    t = "".join(c for c in t if not unicodedata.combining(c))
    t = re.sub(r"[^a-z0-9]+", "_", t).strip("_")
    return SINONIMOS.get(t, t)


def leer_pagina():
    """Las ligas y las fechas que declara la página de datos abiertos del SAT. Si no responde, sigue sin ellas."""
    try:
        cuerpo, _ = descargar(PAGINA, intentos=2)
    except SystemExit as e:
        print(f"  aviso: {e}", file=sys.stderr)
        return {}, {}
    texto = cuerpo.decode("utf-8", errors="replace")
    ligas = {}
    for href in re.findall(r'href="([^"]+\.csv)"', texto, re.I):
        nombre = href.rsplit("/", 1)[-1].lower()
        if nombre not in ligas or "/Documents_" in href:
            ligas[nombre] = href
    plano = re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", re.sub(r"<script.*?</script>", "", texto, flags=re.S))))
    fechas = {}
    for clave, patron in [("69", r"Artículo 69 del Código Fiscal de la Federación\)"), ("69-b", r"Artículo 69-B del Código Fiscal de la Federación\)")]:
        m = re.search(r"\(" + patron + r"\s*(Información actualizada al [^.]+)", plano)
        if m:
            fechas[clave] = fecha_en_palabras(m.group(1))
    return ligas, fechas


def leer_69b(contenido):
    filas = list(csv.reader(io.StringIO(decodificar(contenido))))
    if len(filas) < 4:
        raise FormatoCambiado("el listado del 69-B no trae filas")
    corte = fecha_en_palabras(filas[0][0] if filas[0] else "")
    if not corte:
        raise FormatoCambiado(f"no se encontró «Información actualizada al…» en la primera línea: {filas[0][:1]}")
    encabezado = [c.strip() for c in filas[2][:20]]
    if encabezado[0] not in ("No", "No.") or encabezado[1:] != ENCABEZADO_69B:
        raise FormatoCambiado(f"el encabezado del 69-B cambió: {encabezado}")
    registros = []
    for f in filas[3:]:
        if not any(c.strip() for c in f):
            continue
        f = [c.strip() for c in (f + [""] * 20)[:20]]
        r = {"numero": f[0], "rfc": f[1].upper(), "nombre": f[2], "situacion": f[3]}
        raras = []
        for i, etapa in enumerate(ETAPAS):
            base = 4 + i * 4
            for j, campo in enumerate(("oficio_sat", "publicacion_sat", "oficio_dof", "publicacion_dof")):
                valor = f[base + j]
                clave = f"{etapa}_{campo}"
                if campo.startswith("publicacion") and valor:
                    iso = fecha_iso(valor)
                    if iso is None:
                        raras.append(f"{clave}: {valor}")
                    valor = iso or ""
                r[clave] = valor
        r["fechas_sin_interpretar"] = " | ".join(raras)
        registros.append(r)
    if not registros:
        raise FormatoCambiado("el listado del 69-B no trae registros")
    desconocidas = {r["situacion"] for r in registros} - set(SITUACIONES)
    if desconocidas:
        raise FormatoCambiado(f"situaciones nuevas en el 69-B: {sorted(desconocidas)}")
    return corte, registros


def leer_69(clave, contenido):
    filas = list(csv.reader(io.StringIO(decodificar(contenido))))
    if len(filas) < 2:
        raise FormatoCambiado(f"la lista {clave} del 69 no trae filas")
    columnas = [slug(c) for c in filas[0]]
    if columnas != ENCABEZADOS_69[clave]:
        raise FormatoCambiado(f"el encabezado de la lista {clave} del 69 cambió: {columnas}")
    registros = []
    for f in filas[1:]:
        if not any(c.strip() for c in f):
            continue
        f = [c.strip() for c in (f + [""] * len(columnas))[:len(columnas)]]
        r = dict(zip(columnas, f))
        r["rfc"] = r["rfc"].upper()
        raras = []
        for c in columnas:
            if c.startswith("fecha") and r[c]:
                iso = fecha_iso(r[c])
                if iso is None:
                    raras.append(f"{c}: {r[c]}")
                r[c] = iso or ""
        r["fechas_sin_interpretar"] = " | ".join(raras)
        registros.append(r)
    if not registros:
        raise FormatoCambiado(f"la lista {clave} del 69 no trae registros")
    return columnas + ["fechas_sin_interpretar"], registros


# ---------------------------------------------------------------------------------------------------------------------
# Escritura


def escribir(ruta, contenido):
    ruta.parent.mkdir(parents=True, exist_ok=True)
    datos = contenido.encode("utf-8") if isinstance(contenido, str) else contenido
    if ruta.exists() and ruta.read_bytes() == datos:
        return False
    ruta.write_bytes(datos)
    print(f"  escrito {ruta.relative_to(RAIZ)}")
    return True


def csv_texto(columnas, registros):
    salida = io.StringIO()
    w = csv.DictWriter(salida, fieldnames=columnas, lineterminator="\n", extrasaction="ignore")
    w.writeheader()
    w.writerows(registros)
    return salida.getvalue()


def json_por_renglon(cabecera, clave, filas):
    """JSON con un registro por renglón, para que el historial de git muestre qué cambió."""
    partes = [json.dumps(cabecera, ensure_ascii=False, indent=2)[:-2], f',\n  "{clave}": [\n']
    partes.append(",\n".join("    " + json.dumps(f, ensure_ascii=False, separators=(",", ":")) for f in filas))
    partes.append("\n  ]\n}\n")
    return "".join(partes)


def leer_json(ruta, omision=None):
    return json.loads(ruta.read_text(encoding="utf-8")) if ruta.exists() else omision


def leer_csv(ruta):
    with ruta.open(encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


def conteo(registros, campo):
    c = {}
    for r in registros:
        c[r[campo]] = c.get(r[campo], 0) + 1
    return dict(sorted(c.items(), key=lambda kv: -kv[1]))


# ---------------------------------------------------------------------------------------------------------------------
# Historial


def diferencias_69b(anteriores, nuevos):
    llave = lambda r: (r["rfc"], r["presuncion_oficio_sat"], r["nombre"])  # noqa: E731
    a = {llave(r): r for r in anteriores}
    n = {llave(r): r for r in nuevos}
    corto = lambda r: {"rfc": r["rfc"], "nombre": r["nombre"], "situacion": r["situacion"]}  # noqa: E731
    altas = [corto(n[k]) for k in sorted(n.keys() - a.keys())]
    bajas = [corto(a[k]) for k in sorted(a.keys() - n.keys())]
    cambios = [{"rfc": n[k]["rfc"], "nombre": n[k]["nombre"], "situacion_anterior": a[k]["situacion"],
                "situacion": n[k]["situacion"]} for k in sorted(a.keys() & n.keys()) if a[k]["situacion"] != n[k]["situacion"]]
    return altas, bajas, cambios


def diferencias_69(anteriores, nuevos):
    a = {r["rfc"] for r in anteriores}
    n = {r["rfc"] for r in nuevos}
    return sorted(n - a), sorted(a - n)


# ---------------------------------------------------------------------------------------------------------------------
# Derivados (docs/datos y README): salen sólo de datos/, así --revisar los puede reconstruir sin red.


def derivar_69b():
    d = leer_json(DATOS / "69-b.json")
    cab = {k: d[k] for k in ("conjunto", "fecha_de_corte", "fuente", "licencia", "advertencia")}
    cab["conteos"] = conteo(d["registros"], "situacion")
    cab["registros"] = len(d["registros"])
    cols = [c for c in COLUMNAS_69B if c != "numero"]
    cab["columnas"] = cols
    filas = [[r[c] for c in cols] for r in d["registros"]]
    return json_por_renglon(cab, "filas", filas)


def derivar_69():
    fuente = leer_json(DATOS / "fuente.json")
    supuestos, filas, vistos = [], [], set()
    for i, (clave, _, nombre, fraccion) in enumerate(SUPUESTOS_69):
        ruta = DATOS / "69" / f"{clave}.csv"
        if not ruta.exists():
            continue
        registros = leer_csv(ruta)
        meta = fuente["69"].get(clave, {})
        supuestos.append({"clave": clave, "nombre": nombre, "fraccion": fraccion, "registros": len(registros),
                          "fecha_del_archivo": meta.get("fecha_del_archivo"), "url": meta.get("url")})
        k = len(supuestos) - 1
        for r in registros:
            fila = (r["rfc"], r["nombre"], k, r.get("fecha_de_primera_publicacion") or r.get("fecha_de_publicacion") or "")
            if fila not in vistos:
                vistos.add(fila)
                filas.append(list(fila))
    if not supuestos:
        return None
    cab = {"conjunto": "Listas del artículo 69 del Código Fiscal de la Federación (SAT)",
           "fecha_declarada_por_el_sat": fuente.get("pagina", {}).get("fecha_declarada_69"),
           "fuente": {"pagina": PAGINA}, "licencia": LICENCIA, "advertencia": ADVERTENCIA,
           "supuestos": supuestos, "columnas": ["rfc", "nombre", "supuesto", "fecha_de_publicacion"]}
    return json_por_renglon(cab, "filas", filas)


def fecha_larga(iso):
    if not iso:
        return "sin fecha"
    a, m, d = iso.split("-")
    return f"{int(d)} de {list(MESES)[int(m) - 1]} de {a}"


def miles(n):
    return f"{n:,}"


def derivar_resumen_readme():
    d = leer_json(DATOS / "69-b.json")
    fuente = leer_json(DATOS / "fuente.json")
    c = conteo(d["registros"], "situacion")
    lineas = [f"Corte del SAT: **{fecha_larga(d['fecha_de_corte'])}** (descargado el "
              f"{fecha_larga(d['fuente']['descargado_el'])}).", "",
              "| Lista | Situación | Registros |", "| --- | --- | ---: |"]
    for s in SITUACIONES:
        lineas.append(f"| 69-B | {s} | {miles(c.get(s, 0))} |")
    lineas.append(f"| 69-B | **Total** | **{miles(len(d['registros']))}** |")
    for clave, _, nombre, fraccion in SUPUESTOS_69:
        meta = fuente.get("69", {}).get(clave)
        if meta:
            lineas.append(f"| 69, fracción {fraccion} | {nombre} (archivo del {fecha_larga(meta['fecha_del_archivo'])}) | "
                          f"{miles(meta['filas'])} |")
    return "\n".join(lineas)


def reemplazar_bloque(texto, clave, nuevo):
    patron = re.compile(rf"<!-- datos:{clave} -->.*?<!-- /datos:{clave} -->", re.S)
    if not patron.search(texto):
        raise SystemExit(f"README.md: falta el marcador <!-- datos:{clave} -->")
    return patron.sub(lambda _: f"<!-- datos:{clave} -->\n{nuevo}\n<!-- /datos:{clave} -->", texto)


def derivados():
    """(ruta, contenido) de cada archivo que sale de datos/."""
    yield DOCS_DATOS / "69-b.json", derivar_69b()
    d69 = derivar_69()
    if d69:
        yield DOCS_DATOS / "69.json", d69
    readme = RAIZ / "README.md"
    if readme.exists():
        yield readme, reemplazar_bloque(readme.read_text(encoding="utf-8"), "resumen", derivar_resumen_readme())


# ---------------------------------------------------------------------------------------------------------------------


def metadatos(url, contenido, cabeceras, descargado_el, manual):
    lm = cabeceras.get("last_modified")
    fecha_archivo = None
    if lm:
        try:
            fecha_archivo = dt.datetime.strptime(lm, "%a, %d %b %Y %H:%M:%S %Z").date().isoformat()
        except ValueError:
            pass
    return {"url": url, "descargado_el": descargado_el, "carga_manual": manual, "last_modified": lm,
            "etag": cabeceras.get("etag"), "fecha_del_archivo": fecha_archivo,
            "sha256": hashlib.sha256(contenido).hexdigest(), "bytes": len(contenido)}


def actualizar(args):
    # Fecha en la hora del centro de México (UTC−6; sin horario de verano desde 2022).
    hoy = (dt.datetime.now(dt.timezone.utc) - dt.timedelta(hours=6)).date().isoformat()
    fuente = leer_json(DATOS / "fuente.json", {"pagina": {}, "69-b": {}, "69": {}})
    indice = leer_json(HISTORIAL / "indice.json", {"69-b": [], "69": {}})
    ligas, fechas = ({}, {}) if args.sin_red_pagina else leer_pagina()
    fuente["pagina"] = {"url": PAGINA, "consultada_el": hoy if fechas else fuente["pagina"].get("consultada_el"),
                        "fecha_declarada_69": fechas.get("69") or fuente["pagina"].get("fecha_declarada_69"),
                        "fecha_declarada_69b": fechas.get("69-b") or fuente["pagina"].get("fecha_declarada_69b")}

    # 69-B
    if args.archivo_69b:
        contenido = pathlib.Path(args.archivo_69b).read_bytes()
        meta = metadatos(args.url_de_origen or URL_69B, contenido, {}, hoy, True)
    else:
        url = ligas.get("listado_completo_69-b.csv", URL_69B)
        contenido, cab = descargar(url)
        meta = metadatos(url, contenido, cab, hoy, False)
    corte, registros = leer_69b(contenido)
    anterior = leer_json(DATOS / "69-b.json")
    if anterior and len(registros) < len(anterior["registros"]) / 2:
        raise FormatoCambiado(f"el 69-B trae {len(registros)} registros; el corte anterior tenía {len(anterior['registros'])}")
    if anterior and corte < anterior["fecha_de_corte"]:
        raise SystemExit(f"El archivo es del corte {corte}, anterior al que ya está en datos/ ({anterior['fecha_de_corte']}). "
                         "No se escribe nada.")
    meta["fecha_de_corte"] = corte
    meta["registros"] = len(registros)
    if anterior and anterior["fuente"]["sha256"] == meta["sha256"]:
        print(f"69-B: sin cambios (corte {corte}).")
    else:
        print(f"69-B: corte {corte}, {len(registros)} registros.")
        entrada = {"corte": corte, "descargado_el": hoy, "sha256": meta["sha256"], "registros": len(registros),
                   "por_situacion": conteo(registros, "situacion")}
        if anterior:
            altas, bajas, cambios = diferencias_69b(anterior["registros"], registros)
            nombre = corte if not (HISTORIAL / "69-b" / f"{corte}.json").exists() else f"{corte}_{hoy}"
            escribir(HISTORIAL / "69-b" / f"{nombre}.json", json_por_renglon(
                {"conjunto": "Cambios del listado del artículo 69-B", "corte_anterior": anterior["fecha_de_corte"],
                 "corte": corte, "altas": len(altas), "bajas": len(bajas), "cambios_de_situacion": len(cambios)},
                "registros", [{"tipo": "alta", **x} for x in altas] + [{"tipo": "baja", **x} for x in bajas] +
                [{"tipo": "cambio", **x} for x in cambios]))
            entrada.update({"corte_anterior": anterior["fecha_de_corte"], "altas": len(altas), "bajas": len(bajas),
                            "cambios_de_situacion": len(cambios), "archivo": f"historial/69-b/{nombre}.json"})
        else:
            entrada["nota"] = "Primer corte de este repositorio."
        indice["69-b"].append(entrada)
        cabecera = {"conjunto": "Listado completo de contribuyentes del artículo 69-B del Código Fiscal de la Federación",
                    "fecha_de_corte": corte, "fuente": {**meta, "pagina": PAGINA}, "licencia": LICENCIA,
                    "advertencia": ADVERTENCIA, "columnas": COLUMNAS_69B}
        escribir(DATOS / "69-b.json", json_por_renglon(cabecera, "registros", registros))
        escribir(DATOS / "69-b.csv", csv_texto(COLUMNAS_69B, registros))
    fuente["69-b"] = meta

    # 69
    manuales = dict(a.split("=", 1) for a in (args.archivo_69 or []))
    errores = 0
    for clave, archivo, nombre, fraccion in ([] if args.sin_69 else SUPUESTOS_69):
        if clave in manuales:
            contenido = pathlib.Path(manuales[clave]).read_bytes()
            meta = metadatos(f"{BLOB}/Documents_AGR/{archivo}", contenido, {}, hoy, True)
        else:
            url = ligas.get(archivo.lower(), f"{BLOB}/Documents_AGR/{archivo}")
            contenido, cab = descargar(url)
            meta = metadatos(url, contenido, cab, hoy, False)
        ruta = DATOS / "69" / f"{clave}.csv"
        previos = leer_csv(ruta) if ruta.exists() else None
        try:
            columnas, registros = leer_69(clave, contenido)
            if previos and len(registros) < len(previos) / 2:
                raise FormatoCambiado(f"la lista {clave} trae {len(registros)} filas; la anterior tenía {len(previos)}")
        except FormatoCambiado as e:
            print(f"FORMATO CAMBIADO: {e}. No se escribió nada de esta lista.", file=sys.stderr)
            errores += 1
            continue
        meta.update({"nombre": nombre, "fraccion": fraccion, "filas": len(registros)})
        viejo = fuente["69"].get(clave)
        if viejo and viejo.get("sha256") == meta["sha256"]:
            print(f"69 {clave}: sin cambios.")
            fuente["69"][clave] = {**meta, "descargado_el": viejo["descargado_el"]}
            continue
        print(f"69 {clave}: {len(registros)} filas (archivo del {meta['fecha_del_archivo']}).")
        entrada = {"fecha_del_archivo": meta["fecha_del_archivo"], "descargado_el": hoy, "sha256": meta["sha256"],
                   "filas": len(registros), "rfc_distintos": len({r['rfc'] for r in registros})}
        if previos is not None:
            altas, bajas = diferencias_69(previos, registros)
            fecha = meta["fecha_del_archivo"] or hoy
            escribir(HISTORIAL / "69" / clave / f"{fecha}.json", json.dumps(
                {"lista": nombre, "fraccion": fraccion, "fecha_del_archivo_anterior": viejo and viejo.get("fecha_del_archivo"),
                 "fecha_del_archivo": fecha, "rfc_que_entraron": altas, "rfc_que_salieron": bajas},
                ensure_ascii=False, indent=1) + "\n")
            entrada.update({"rfc_que_entraron": len(altas), "rfc_que_salieron": len(bajas),
                            "archivo": f"historial/69/{clave}/{fecha}.json"})
        else:
            entrada["nota"] = "Primera versión en este repositorio."
        indice["69"].setdefault(clave, []).append(entrada)
        escribir(ruta, csv_texto(columnas, registros))
        fuente["69"][clave] = meta

    escribir(DATOS / "fuente.json", json.dumps(fuente, ensure_ascii=False, indent=2) + "\n")
    escribir(HISTORIAL / "indice.json", json.dumps(indice, ensure_ascii=False, indent=2) + "\n")
    for ruta, contenido in derivados():
        escribir(ruta, contenido)
    return 1 if errores else 0


def revisar():
    malos = [ruta.relative_to(RAIZ) for ruta, contenido in derivados()
             if not ruta.exists() or ruta.read_text(encoding="utf-8") != contenido]
    if malos:
        print("No salen de datos/: " + ", ".join(map(str, malos)) + ". Corra python3 herramientas/actualizar.py --solo-derivados.")
        return 1
    print("docs/datos/ y README al día con datos/.")
    return 0


def main():
    p = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    p.add_argument("--revisar", action="store_true")
    p.add_argument("--solo-derivados", action="store_true", help="regenera docs/datos/ y el README desde datos/, sin red")
    p.add_argument("--sin-69", action="store_true")
    p.add_argument("--sin-red-pagina", action="store_true", help="no consulta la página del SAT (sólo los archivos)")
    p.add_argument("--archivo-69b")
    p.add_argument("--url-de-origen", help="con --archivo-69b: la liga oficial de la que se bajó el archivo")
    p.add_argument("--archivo-69", action="append", metavar="CLAVE=RUTA")
    args = p.parse_args()
    if args.revisar:
        return revisar()
    if args.solo_derivados:
        for ruta, contenido in derivados():
            escribir(ruta, contenido)
        return 0
    try:
        return actualizar(args)
    except FormatoCambiado as e:
        print(f"FORMATO CAMBIADO: {e}. No se escribió nada; revise el archivo oficial.", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
