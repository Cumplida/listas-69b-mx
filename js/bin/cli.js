#!/usr/bin/env node
// listas-69b — cruza un archivo de RFC (CSV, TXT o lo que venga por la entrada estándar) contra las listas del SAT.
import { readFileSync, existsSync } from 'node:fs';
import { fileURLToPath } from 'node:url';
import { dirname, join } from 'node:path';
import { crearIndice, cruzar, buscar } from '../src/index.js';

const AYUDA = `Uso:
  listas-69b <archivo|->            cruza los RFC del archivo (o de la entrada estándar) contra el 69-B
  listas-69b --buscar "texto"       busca un RFC o un nombre
Opciones:
  --con-69          también contra las listas del artículo 69 (créditos firmes, no localizados, etc.)
  --datos <ruta>    usa ese archivo de datos (repetible); por omisión, los de docs/datos/ del repositorio o,
                    si no están, los publicados en https://cumplida.github.io/listas-69b-mx/datos/
  --csv             imprime el resultado como CSV (un renglón por RFC y lista)
Los RFC se cruzan en esta computadora: sólo se descargan los datos publicados, nunca se envía un RFC.`;

const PUBLICADOS = 'https://cumplida.github.io/listas-69b-mx/datos/';
const LOCAL = join(dirname(fileURLToPath(import.meta.url)), '..', '..', 'docs', 'datos');

async function cargar(nombre) {
  const local = join(LOCAL, nombre);
  if (existsSync(local)) return JSON.parse(readFileSync(local, 'utf8'));
  const r = await fetch(PUBLICADOS + nombre);
  if (!r.ok) throw new Error(`No se pudo descargar ${PUBLICADOS + nombre}: ${r.status}`);
  return r.json();
}

function campoCsv(v) {
  const s = String(v ?? '');
  return /[",\n]/.test(s) ? `"${s.replace(/"/g, '""')}"` : s;
}

async function main(argv) {
  if (!argv.length || argv.includes('-h') || argv.includes('--help')) { console.log(AYUDA); return 0; }
  const datos = [];
  let con69 = false; let csv = false; let consulta = null; let archivo = null;
  for (let i = 0; i < argv.length; i++) {
    const a = argv[i];
    if (a === '--con-69') con69 = true;
    else if (a === '--csv') csv = true;
    else if (a === '--datos') datos.push(JSON.parse(readFileSync(argv[++i], 'utf8')));
    else if (a === '--buscar') consulta = argv[++i] ?? '';
    else archivo = a;
  }
  if (!datos.length) {
    datos.push(await cargar('69-b.json'));
    if (con69) datos.push(await cargar('69.json'));
  }
  const indice = crearIndice(...datos);
  const corte = indice.fuentes.find((f) => f.lista === '69-B')?.fechaDeCorte;

  if (consulta !== null) {
    const r = buscar(consulta, indice);
    if (!r.length) { console.log(`Sin resultados para «${consulta}».`); return 0; }
    for (const x of r) console.log(`${x.rfc}  ${x.lista}  ${x.situacion}  ${x.nombre}`);
    return 0;
  }
  if (!archivo) { console.error(AYUDA); return 2; }
  const texto = archivo === '-' ? readFileSync(0, 'utf8') : readFileSync(archivo, 'utf8');
  const res = cruzar(texto, indice);
  if (csv) {
    const cols = ['rfc', 'aparece', 'lista', 'situacion', 'nombre_segun_el_sat', 'presuncion_publicacion_dof', 'definitivo_publicacion_dof', 'fecha_de_publicacion'];
    console.log(cols.join(','));
    for (const c of res.coincidencias) {
      for (const r of c.registros) {
        console.log([c.rfc, 'sí', r.lista, r.situacion, r.nombre, r.presuncion_publicacion_dof, r.definitivo_publicacion_dof, r.fecha_de_publicacion].map(campoCsv).join(','));
      }
    }
    for (const rfc of res.sinCoincidencia) console.log([rfc, 'no', '', '', '', '', '', ''].join(','));
    return 0;
  }
  console.log(`RFC revisados: ${res.revisados}${res.repetidos ? ` (${res.repetidos} repetidos se contaron una vez)` : ''}. Corte del 69-B: ${corte ?? 'desconocido'}.`);
  console.log(`Aparecen en las listas: ${res.coincidencias.length}.`);
  for (const [s, n] of Object.entries(res.porSituacion)) console.log(`  ${s}: ${n}`);
  for (const c of res.coincidencias) {
    for (const r of c.registros) {
      const fechas = r.lista === '69-B'
        ? [['presunción, DOF', r.presuncion_publicacion_dof], ['definitivo, DOF', r.definitivo_publicacion_dof]].filter(([, f]) => f).map(([e, f]) => `${e} ${f}`).join('; ')
        : `publicado ${r.fecha_de_publicacion || 'sin fecha'}`;
      console.log(`${c.rfc}  ${r.lista} · ${r.situacion}  ${r.nombre}${fechas ? `  (${fechas})` : ''}`);
    }
  }
  console.log('Verifique siempre en la fuente oficial del SAT: la situación puede haber cambiado después del corte.');
  return 0;
}

main(process.argv.slice(2)).then((c) => process.exit(c), (e) => { console.error(e.message); process.exit(1); });
