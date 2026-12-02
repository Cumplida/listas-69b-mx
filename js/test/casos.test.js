import { test } from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { buscar, crearIndice, cruzar, extraerRfcs, normalizarNombre, normalizarRfc } from '../src/index.js';

const CASOS = JSON.parse(readFileSync(new URL('../../casos.json', import.meta.url), 'utf8'));
const indice = (con69) => crearIndice(CASOS.datos_69b, con69 ? CASOS.datos_69 : null);

test('normalizar', () => {
  for (const c of CASOS.normalizar_rfc) assert.equal(normalizarRfc(c.texto), c.resultado);
  for (const c of CASOS.normalizar_nombre) assert.equal(normalizarNombre(c.texto), c.resultado);
});

for (const c of CASOS.extraer) {
  test(`extraer: ${c.nombre}`, () => {
    const r = extraerRfcs(c.texto);
    assert.deepEqual(r.rfcs, c.rfcs);
    assert.equal(r.repetidos, c.repetidos);
    assert.deepEqual(r.genericos, c.genericos);
  });
}

for (const c of CASOS.cruzar) {
  test(`cruzar: ${c.nombre}`, () => {
    const r = cruzar(c.entrada, indice(c.con_69));
    assert.equal(r.revisados, c.revisados);
    assert.equal(r.repetidos, c.repetidos);
    assert.deepEqual(r.coincidencias.map((x) => ({ rfc: x.rfc, situaciones: x.registros.map((g) => `${g.lista} · ${g.situacion}`) })), c.coincidencias);
    assert.deepEqual(r.sinCoincidencia, c.sin_coincidencia);
    assert.deepEqual(r.porSituacion, c.por_situacion);
  });
}

test('cruzar acepta un arreglo', () => {
  const r = cruzar(['eje010101ab1', 'SIN123456ZZ9'], indice(false));
  assert.deepEqual(r.coincidencias.map((x) => x.rfc), ['EJE010101AB1']);
});

for (const c of CASOS.buscar) {
  test(`buscar: ${c.consulta}`, () => {
    assert.deepEqual(buscar(c.consulta, indice(c.con_69)).map((r) => r.rfc), c.rfcs);
  });
}

test('formato completo de datos (datos/69-b.json)', () => {
  const cols = CASOS.datos_69b.columnas;
  const completo = { fecha_de_corte: '2026-10-31', registros: CASOS.datos_69b.filas.map((f) => Object.fromEntries(cols.map((k, i) => [k, f[i]]))) };
  const r = cruzar('PRUE800101AB2', crearIndice(completo));
  assert.equal(r.coincidencias[0].registros[0].situacion, 'Presunto');
});
