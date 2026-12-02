// Herramienta en línea de listas-69b-mx. Todo ocurre en el navegador: el único dato que se descarga es el listado
// publicado (datos/69-b.json y, si se pide, datos/69.json) desde este mismo sitio. Ningún RFC se envía a ningún lado.
import { crearIndice, cruzar, buscar, extraerRfcs } from './lib/listas-69b.js';
import { sumarDiasHabiles } from './lib/dias-habiles-fiscales.js';

const SHEETJS = 'https://cdnjs.cloudflare.com/ajax/libs/xlsx/0.18.5/xlsx.full.min.js';
const SHEETJS_SRI = 'sha512-r22gChDnGvBylk90+2e/ycr3RVrDi8DIOkIGNhJlKfuyQM4tIRAI062MaV8sfjQKYVGjOBaZBOA87z+IhZE9DA==';
const MESES = ['enero', 'febrero', 'marzo', 'abril', 'mayo', 'junio', 'julio', 'agosto', 'septiembre', 'octubre', 'noviembre', 'diciembre'];
const ETAPAS = [
  ['presuncion', 'Presunción'],
  ['desvirtuado', 'Desvirtuado'],
  ['definitivo', 'Definitivo'],
  ['sentencia_favorable', 'Sentencia favorable'],
];
const TONO = { 'Definitivo': 'grave', 'Presunto': 'atencion', 'Desvirtuado': 'bien', 'Sentencia Favorable': 'bien' };
const ANCLA = { 'Definitivo': 's-definitivo', 'Presunto': 's-presunto', 'Desvirtuado': 's-desvirtuado', 'Sentencia Favorable': 's-sentencia' };

const $ = (id) => document.getElementById(id);
const estado = { d69b: null, d69: null, indice: null, indiceCon69: null, textoArchivo: '', nombreArchivo: '', ultimo: null };

function el(tag, cls, txt) {
  const n = document.createElement(tag);
  if (cls) n.className = cls;
  if (txt !== undefined) n.textContent = txt;
  return n;
}
function enlace(href, txt) { const a = el('a', '', txt); a.href = href; return a; }
const miles = (n) => n.toLocaleString('es-MX');
function fechaLarga(iso) {
  if (!iso) return '';
  const [a, m, d] = iso.split('-').map(Number);
  return `${d} de ${MESES[m - 1]} de ${a}`;
}
function hoyEnMexico() {
  return new Date(Date.now() - 6 * 3600 * 1000).toISOString().slice(0, 10);
}

async function cargarJson(ruta) {
  const r = await fetch(ruta, { cache: 'no-cache' });
  if (!r.ok) throw new Error(`No se pudo cargar ${ruta} (${r.status}).`);
  return r.json();
}

async function indiceActual() {
  if (!$('con69').checked) return estado.indice;
  if (!estado.indiceCon69) {
    if (!estado.d69) {
      $('corte').textContent = 'Descargando las listas del artículo 69…';
      estado.d69 = await cargarJson('datos/69.json');
      pintarCorte();
    }
    estado.indiceCon69 = crearIndice(estado.d69b, estado.d69);
  }
  return estado.indiceCon69;
}

function pintarCorte() {
  const d = estado.d69b;
  const p = $('corte');
  p.replaceChildren();
  p.append('Listado del 69-B con corte al ', el('strong', '', fechaLarga(d.fecha_de_corte)), ` · ${miles(d.registros)} registros · `,
    enlace('https://www.sat.gob.mx/minisitio/DatosAbiertos/contribuyentes_publicados.html', 'fuente: SAT'));
  if (estado.d69) {
    const fechas = estado.d69.supuestos.map((s) => s.fecha_del_archivo).filter(Boolean).sort();
    p.append(` · listas del 69 descargadas (archivos del SAT del ${fechaLarga(fechas[0])} al ${fechaLarga(fechas[fechas.length - 1])})`);
  }
  const det = $('datos-detalle');
  det.replaceChildren();
  const c = d.conteos;
  det.append(`Corte vigente del 69-B: ${fechaLarga(d.fecha_de_corte)} (archivo del SAT descargado el ${fechaLarga(d.fuente.descargado_el)}). `,
    `Definitivos: ${miles(c['Definitivo'] ?? 0)}; presuntos: ${miles(c['Presunto'] ?? 0)}; desvirtuados: ${miles(c['Desvirtuado'] ?? 0)}; `,
    `sentencias favorables: ${miles(c['Sentencia Favorable'] ?? 0)}. Licencia: datos abiertos del SAT; normalización CC BY 4.0, Cumplida.`);
}

// --- Plazo del octavo párrafo -----------------------------------------------------------------------------------------

function plazoOctavoParrafo(r) {
  if (r.lista !== '69-B' || r.situacion !== 'Definitivo') return null;
  const dof = r.definitivo_publicacion_dof;
  if (!dof) {
    return { sinFecha: true, texto: r.fechas_sin_interpretar };
  }
  const res = sumarDiasHabiles(dof, 30, { modo: 'tramite' });
  return { dof, vence: res.vence, vencido: res.vence < hoyEnMexico(), avisos: res.avisos };
}

// --- Fichas -----------------------------------------------------------------------------------------------------------

function fichaDeRegistro(r) {
  const f = el('article', 'ficha');
  const cab = el('header');
  cab.append(el('span', 'rfc', r.rfc));
  if (r.lista === '69-B') {
    const tono = TONO[r.situacion] ?? 'neutro';
    f.classList.add(tono);
    cab.append(el('span', `sello ${tono}`, `69-B · ${r.situacion}`));
  } else {
    f.classList.add('atencion');
    cab.append(el('span', 'sello neutro', `Artículo 69, fracción ${r.fraccion} · ${r.situacion}`));
  }
  f.append(cab, el('p', 'nombre', r.nombre));

  const dl = el('dl', 'fechas');
  const fila = (dt, dd) => { dl.append(el('dt', '', dt), el('dd', '', dd)); };
  if (r.lista === '69-B') {
    for (const [etapa, titulo] of ETAPAS) {
      const sat = r[`${etapa}_publicacion_sat`];
      const dof = r[`${etapa}_publicacion_dof`];
      if (!sat && !dof) continue;
      const partes = [];
      if (sat) partes.push(`página del SAT: ${fechaLarga(sat)}`);
      if (dof) partes.push(`DOF: ${fechaLarga(dof)}`);
      fila(titulo, partes.join(' · '));
    }
  } else {
    fila('Publicación', r.fecha_de_publicacion ? fechaLarga(r.fecha_de_publicacion) : 'sin fecha en el archivo del SAT');
  }
  if (dl.childElementCount) f.append(dl);

  const plazo = plazoOctavoParrafo(r);
  if (plazo) {
    const p = el('p', 'plazo');
    if (plazo.sinFecha) {
      p.append('El archivo del SAT no trae una fecha de publicación del listado definitivo en el DOF que se pueda leer; no se calcula el plazo del octavo párrafo.');
      if (plazo.texto) p.append(` Texto del SAT: «${plazo.texto}».`);
    } else {
      p.append('Plazo del octavo párrafo (30 días hábiles desde el día siguiente a la publicación en el DOF del ', fechaLarga(plazo.dof), '): ',
        el('strong', '', `${plazo.vencido ? 'venció el' : 'vence el'} ${fechaLarga(plazo.vence)}`), '.');
    }
    f.append(p);
    for (const a of plazo.avisos ?? []) f.append(el('p', 'aviso', a));
  }

  if (r.lista === '69-B') {
    const oficios = ETAPAS.flatMap(([etapa, titulo]) => {
      const o = r[`${etapa}_oficio_sat`] || r[`${etapa}_oficio_dof`];
      return o ? [`${titulo}: ${o}`] : [];
    });
    if (oficios.length || r.fechas_sin_interpretar) {
      const det = el('details');
      det.append(el('summary', '', 'Oficios del SAT'));
      for (const o of oficios) det.append(el('p', '', o));
      if (r.fechas_sin_interpretar) det.append(el('p', '', `Fechas que el SAT escribió de forma ambigua (no se interpretaron): ${r.fechas_sin_interpretar}`));
      f.append(det);
    }
    const que = el('p', 'nota');
    que.append(enlace(`#${ANCLA[r.situacion] ?? 't-situaciones'}`, `Qué significa «${r.situacion}»`));
    f.append(que);
  } else {
    const que = el('p', 'nota');
    que.append(enlace('#s-69', 'Qué son las listas del artículo 69'));
    f.append(que);
  }
  return f;
}

// --- Cruce ------------------------------------------------------------------------------------------------------------

function textoDeEntrada() {
  return [$('rfcs').value, estado.textoArchivo].filter(Boolean).join('\n');
}

async function revisar(ev) {
  ev?.preventDefault();
  const salida = $('resultado');
  salida.replaceChildren();
  const texto = textoDeEntrada();
  if (!texto.trim()) {
    salida.append(el('p', 'error', 'Pegue al menos un RFC o elija un archivo.'));
    return;
  }
  $('revisar').disabled = true;
  try {
    const indice = await indiceActual();
    const res = cruzar(texto, indice);
    estado.ultimo = res;
    if (!res.revisados) {
      salida.append(el('p', 'error', 'No se encontró ningún RFC con la forma que usa el SAT (3 o 4 letras, 6 cifras de fecha y 3 caracteres). Revise que la columna tenga los RFC completos.'));
      return;
    }
    const n = res.coincidencias.length;
    const listas = $('con69').checked ? 'las listas de los artículos 69-B y 69' : 'el listado del artículo 69-B';
    salida.append(el('p', 'veredicto', n === 0
      ? `Ninguno de los ${miles(res.revisados)} RFC aparece en ${listas}.`
      : `${miles(n)} de ${miles(res.revisados)} RFC ${n === 1 ? 'aparece' : 'aparecen'} en ${listas}.`));
    const extra = [];
    if (res.repetidos) extra.push(res.repetidos === 1 ? 'un RFC repetido se contó una vez' : `${miles(res.repetidos)} RFC repetidos se contaron una vez`);
    if (res.genericos.length) extra.push(`no se cruzan los RFC genéricos ${res.genericos.join(' y ')}`);
    salida.append(el('p', 'detalle', `Corte del SAT: ${fechaLarga(estado.d69b.fecha_de_corte)}.${extra.length ? ' ' + (extra.join('; ').charAt(0).toUpperCase() + extra.join('; ').slice(1)) + '.' : ''}`));
    if (n) {
      const ul = el('ul', 'conteos');
      for (const [s, k] of Object.entries(res.porSituacion)) ul.append(el('li', '', `${s}: ${miles(k)}`));
      salida.append(ul);
      for (const c of res.coincidencias) for (const r of c.registros) salida.append(fichaDeRegistro(r));
    }
    if (res.sinCoincidencia.length) {
      const det = el('details', 'lista');
      det.append(el('summary', '', `${miles(res.sinCoincidencia.length)} RFC no aparecen en ${listas} con este corte`));
      det.append(el('p', '', res.sinCoincidencia.join(', ')));
      det.append(el('p', '', 'Que un RFC no aparezca aquí sólo dice que no está en los archivos del SAT de esta fecha de corte.'));
      salida.append(det);
    }
    const acc = el('div', 'acciones');
    const bx = el('button', 'boton', 'Descargar el resultado en Excel'); bx.type = 'button'; bx.addEventListener('click', () => descargar('xlsx'));
    const bc = el('button', 'boton claro', 'Descargar en CSV'); bc.type = 'button'; bc.addEventListener('click', () => descargar('csv'));
    acc.append(bx, bc);
    salida.append(acc);
    salida.append(el('p', 'nota', 'Verifique siempre en la fuente oficial del SAT y en el DOF: la situación puede haber cambiado después del corte.'));
    salida.scrollIntoView({ behavior: 'smooth', block: 'start' });
  } catch (e) {
    salida.append(el('p', 'error', e.message));
  } finally {
    $('revisar').disabled = false;
    if (estado.d69b) pintarCorte();
  }
}

// --- Descarga del resultado -------------------------------------------------------------------------------------------

const COLUMNAS_SALIDA = ['RFC', 'Resultado', 'Lista', 'Situación', 'Nombre según el SAT',
  'Presunción: publicación página SAT', 'Presunción: publicación DOF', 'Desvirtuado: publicación DOF',
  'Definitivo: publicación página SAT', 'Definitivo: publicación DOF', 'Plazo del octavo párrafo del 69-B (vence)',
  'Sentencia favorable: publicación DOF', 'Artículo 69: fracción', 'Artículo 69: fecha de publicación',
  'Oficio de definitivos (SAT)', 'Fechas que el SAT escribió de forma ambigua', 'Corte del listado 69-B'];

function filasDeSalida() {
  const res = estado.ultimo;
  const corte = estado.d69b.fecha_de_corte;
  const filas = [];
  for (const c of res.coincidencias) {
    for (const r of c.registros) {
      const p = plazoOctavoParrafo(r);
      filas.push([c.rfc, 'Aparece', r.lista, r.situacion, r.nombre,
        r.presuncion_publicacion_sat ?? '', r.presuncion_publicacion_dof ?? '', r.desvirtuado_publicacion_dof ?? '',
        r.definitivo_publicacion_sat ?? '', r.definitivo_publicacion_dof ?? '', p && !p.sinFecha ? p.vence : '',
        r.sentencia_favorable_publicacion_dof ?? '', r.fraccion ?? '', r.fecha_de_publicacion ?? '',
        r.definitivo_oficio_sat ?? '', r.fechas_sin_interpretar ?? '', corte]);
    }
  }
  for (const rfc of res.sinCoincidencia) filas.push([rfc, 'No aparece', ...Array(COLUMNAS_SALIDA.length - 3).fill(''), corte]);
  return filas;
}

function guardar(blob, nombre) {
  const a = document.createElement('a');
  a.href = URL.createObjectURL(blob);
  a.download = nombre;
  document.body.append(a);
  a.click();
  setTimeout(() => { URL.revokeObjectURL(a.href); a.remove(); }, 1000);
}

async function descargar(formato) {
  if (!estado.ultimo) return;
  const nombre = `proveedores-69b-${hoyEnMexico()}`;
  const filas = filasDeSalida();
  if (formato === 'csv') {
    const campo = (v) => { const s = String(v ?? ''); return /[",\n;]/.test(s) ? `"${s.replace(/"/g, '""')}"` : s; };
    const texto = '﻿' + [COLUMNAS_SALIDA, ...filas].map((f) => f.map(campo).join(',')).join('\r\n') + '\r\n';
    guardar(new Blob([texto], { type: 'text/csv;charset=utf-8' }), `${nombre}.csv`);
    return;
  }
  const XLSX = await cargarSheetJs();
  const hoja = XLSX.utils.aoa_to_sheet([COLUMNAS_SALIDA, ...filas]);
  hoja['!cols'] = COLUMNAS_SALIDA.map((c, i) => ({ wch: i === 4 ? 48 : Math.max(12, Math.min(28, c.length)) }));
  const libro = XLSX.utils.book_new();
  XLSX.utils.book_append_sheet(libro, hoja, 'Resultado');
  const nota = XLSX.utils.aoa_to_sheet([
    ['Fuente', 'SAT, datos abiertos: https://www.sat.gob.mx/minisitio/DatosAbiertos/contribuyentes_publicados.html'],
    ['Corte del listado 69-B', estado.d69b.fecha_de_corte],
    ['Generado el', hoyEnMexico()],
    ['Herramienta', 'https://cumplida.github.io/listas-69b-mx/'],
    ['Advertencia', estado.d69b.advertencia],
  ]);
  XLSX.utils.book_append_sheet(libro, nota, 'Fuente');
  XLSX.writeFile(libro, `${nombre}.xlsx`);
}

// --- Lectura de archivos ----------------------------------------------------------------------------------------------

let promesaSheetJs = null;
function cargarSheetJs() {
  if (window.XLSX) return Promise.resolve(window.XLSX);
  promesaSheetJs ??= new Promise((ok, mal) => {
    const s = document.createElement('script');
    s.src = SHEETJS;
    s.integrity = SHEETJS_SRI;
    s.crossOrigin = 'anonymous';
    s.referrerPolicy = 'no-referrer';
    s.onload = () => ok(window.XLSX);
    s.onerror = () => { promesaSheetJs = null; mal(new Error('No se pudo cargar el lector de Excel (SheetJS). Guarde el archivo como CSV e inténtelo de nuevo.')); };
    document.head.append(s);
  });
  return promesaSheetJs;
}

function decodificar(buf) {
  try { return new TextDecoder('utf-8', { fatal: true }).decode(buf); } catch { return new TextDecoder('windows-1252').decode(buf); }
}

async function leerArchivo(archivo) {
  const nombre = $('archivo-nombre');
  nombre.hidden = false;
  nombre.textContent = `Leyendo ${archivo.name}…`;
  try {
    const buf = await archivo.arrayBuffer();
    let texto;
    if (/\.(xlsx|xlsm|xls|ods)$/i.test(archivo.name)) {
      const XLSX = await cargarSheetJs();
      const libro = XLSX.read(buf, { type: 'array', cellFormula: false, cellHTML: false });
      texto = libro.SheetNames.map((n) => XLSX.utils.sheet_to_csv(libro.Sheets[n], { blankrows: false })).join('\n');
    } else {
      texto = decodificar(buf);
    }
    estado.textoArchivo = texto;
    estado.nombreArchivo = archivo.name;
    const n = extraerRfcs(texto).rfcs.length;
    nombre.textContent = `${archivo.name}: ${miles(n)} RFC distintos encontrados.`;
    if (estado.indice) revisar();
  } catch (e) {
    estado.textoArchivo = '';
    nombre.textContent = `No se pudo leer ${archivo.name}: ${e.message}`;
  }
}

// --- Búsqueda individual ----------------------------------------------------------------------------------------------

let temporizador = null;
async function buscarAhora() {
  const caja = $('busqueda-resultado');
  const q = $('buscar').value.trim();
  caja.replaceChildren();
  if (!q || !estado.indice) return;
  const indice = await indiceActual();
  const r = buscar(q, indice, { limite: 30 });
  if (!r.length) {
    caja.append(el('p', 'detalle', q.replace(/[^A-Za-z0-9]/g, '').length < 3 ? 'Escriba al menos tres letras.' : `Sin resultados para «${q}» con el corte del ${fechaLarga(estado.d69b.fecha_de_corte)}.`));
    return;
  }
  if (r.length === 30) caja.append(el('p', 'detalle', 'Se muestran los primeros 30; escriba más del nombre para acotar.'));
  for (const x of r) caja.append(fichaDeRegistro(x));
}

// --- Arranque ---------------------------------------------------------------------------------------------------------

// El ejemplo toma del propio listado la persona moral más reciente en cada situación, y la mezcla con RFC inventados.
function ejemplo() {
  const d = estado.d69b;
  const i = (c) => d.columnas.indexOf(c);
  const tomar = (situacion, campo) => d.filas
    .filter((f) => f[i('situacion')] === situacion && f[i('rfc')].length === 12 && f[i(campo)])
    .sort((a, b) => (a[i(campo)] < b[i(campo)] ? 1 : -1))[0]?.[i('rfc')];
  const reales = [tomar('Definitivo', 'definitivo_publicacion_dof'), tomar('Presunto', 'presuncion_publicacion_sat')].filter(Boolean);
  return ['RFC', 'EJE010101AB1', reales[0], 'MUE020202CD3', reales[1], 'PRU991231AB2'].filter(Boolean).join('\n');
}

function conectar() {
  $('forma').addEventListener('submit', revisar);
  $('ejemplo').addEventListener('click', () => {
    if (!estado.d69b) return;
    $('rfcs').value = ejemplo(); estado.textoArchivo = ''; $('archivo-nombre').hidden = true; revisar();
  });
  $('elegir').addEventListener('click', () => $('archivo').click());
  $('archivo').addEventListener('change', (e) => { if (e.target.files[0]) leerArchivo(e.target.files[0]); });
  $('con69').addEventListener('change', () => { if (estado.ultimo) revisar(); });
  const zona = $('soltar');
  for (const t of ['dragenter', 'dragover']) zona.addEventListener(t, (e) => { e.preventDefault(); zona.classList.add('encima'); });
  for (const t of ['dragleave', 'drop']) zona.addEventListener(t, () => zona.classList.remove('encima'));
  zona.addEventListener('drop', (e) => { e.preventDefault(); const f = e.dataTransfer.files[0]; if (f) leerArchivo(f); });
  // Soltar el archivo en cualquier parte de la página no debe abrirlo en otra pestaña.
  window.addEventListener('dragover', (e) => e.preventDefault());
  window.addEventListener('drop', (e) => { e.preventDefault(); const f = e.dataTransfer?.files?.[0]; if (f) leerArchivo(f); });
  $('buscar').addEventListener('input', () => { clearTimeout(temporizador); temporizador = setTimeout(buscarAhora, 200); });
}

async function arrancar() {
  conectar();
  try {
    estado.d69b = await cargarJson('datos/69-b.json');
    estado.indice = crearIndice(estado.d69b);
    pintarCorte();
    $('revisar').disabled = false;
  } catch (e) {
    $('corte').replaceChildren(el('span', 'error', `${e.message} Recargue la página.`));
  }
}

arrancar();
