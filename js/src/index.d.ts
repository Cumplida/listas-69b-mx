export declare const RFC_GENERICOS: readonly string[];
export declare const SITUACIONES_69B: readonly string[];

export interface Registro {
  lista: '69-B' | '69';
  rfc: string;
  nombre: string;
  /** En el 69-B: Definitivo, Presunto, Desvirtuado o Sentencia Favorable. En el 69: el nombre del supuesto. */
  situacion: string;
  /** Sólo en el 69: clave y fracción del supuesto, y fecha de publicación (AAAA-MM-DD). */
  supuesto?: string;
  fraccion?: string;
  fecha_de_publicacion?: string;
  /** En el 69-B: <etapa>_oficio_sat, <etapa>_publicacion_sat, <etapa>_oficio_dof, <etapa>_publicacion_dof, fechas_sin_interpretar. */
  [campo: string]: string | undefined;
}

export interface Indice {
  porRfc: Map<string, Registro[]>;
  registros: Registro[];
  fuentes: object[];
}

export interface Resultado {
  revisados: number;
  repetidos: number;
  genericos: string[];
  coincidencias: { rfc: string; nombre: string; registros: Registro[] }[];
  sinCoincidencia: string[];
  porSituacion: Record<string, number>;
}

export declare function normalizarRfc(texto: string): string;
export declare function normalizarNombre(texto: string): string;
export declare function extraerRfcs(texto: string): { rfcs: string[]; repetidos: number; genericos: string[] };
export declare function crearIndice(...conjuntos: (object | null | undefined)[]): Indice;
export declare function cruzar(entrada: string | string[], indice: Indice): Resultado;
export declare function buscar(consulta: string, indice: Indice, opciones?: { limite?: number }): Registro[];
