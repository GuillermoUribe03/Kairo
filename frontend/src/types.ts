export type Etapa = "exploracion" | "consolidacion";

export interface EstudianteLista {
  id: string;
  semestre: number;
  etapa: Etapa;
  interes: string | null;
  objetivo: string | null;
  afinidad_objetivo: number | null;
  trabaja: boolean;
  horas_disponibles: number;
}

export interface Recomendacion {
  id_actividad: string;
  nombre: string;
  tipo: string;
  proveedor: string;
  modalidad: string;
  horario_fijo: boolean;
  horas_semana: number;
  semanas: number;
  costo_cop: number;
  fecha: string | null;
  puntaje: number;
  cierre: number;
  ajuste_etapa: number;
  ajuste_modalidad: number;
  ajuste_carga: number;
  ajuste_diversidad: number;
  perfil_beneficiado: string;
  afinidad_antes: number;
  afinidad_despues: number;
  sube: { competencia: string; nombre: string; de: number; a: number }[];
  periodo: "este_semestre" | "siguiente_semestre" | "intersemestral";
  razones: string[];
}

export interface Ruta {
  estudiante: {
    id: string;
    semestre: number;
    etapa: Etapa;
    interes: string | null;
    interes_anterior: string | null;
    horas_disponibles: number;
    horas_imputadas: boolean;
    trabaja: boolean;
    hogar: boolean;
    modalidad_preferida: string | null;
    consentimiento: boolean;
    tiene_encuesta: boolean;
    promedio: number | null;
  };
  progreso: {
    creditos_aprobados: number;
    creditos_totales: number;
    porcentaje: number;
    asignaturas_aprobadas: number;
    asignaturas_en_curso: number;
    actividades_completadas: number;
  };
  competencias: {
    codigo: string;
    nombre: string;
    nivel: number;
    requerido: number | null;
    evidencias: { origen: string; id: string; nombre: string; aporte: number }[];
  }[];
  afinidades: { perfil: string; nombre: string; afinidad: number }[];
  objetivo: {
    perfil: string | null;
    nombre: string | null;
    inferido: boolean;
    afinidad: number | null;
    brecha: { competencia: string; nombre: string; falta: number }[];
  };
  recomendaciones: Recomendacion[];
  plan: { horas_disponibles: number; horas_plan: number; este_semestre: string[]; siguiente_semestre: string[]; intersemestral: string[] };
  transferencia: {
    perfil: string;
    nombre: string;
    afinidad: number;
    transferibles: { competencia: string; nombre: string; aporta: number; requerido: number }[];
    es_actual: boolean;
    es_anterior: boolean;
  }[];
  ofertas_compatibles: { id_oferta: string; cargo: string; empresa: string; nivel: string; ciudad: string; coincidencia: number; le_falta: string[] }[];
  /** Ocupaciones ESCO v1.2.0 enlazadas con cada perfil (ADR-0008). */
  esco_perfiles?: Record<string, OcupacionEsco[]>;
  perfil_profesional: null | {
    titular: string;
    competencias_destacadas: { nombre: string; nivel: number }[];
    certificaciones: string[];
    proyectos_y_retos: string[];
    otras_actividades: string[];
    afinidad_principal: { perfil: string; afinidad: number };
    aviso: string;
  };
}

export interface OcupacionEsco { uri: string; etiqueta: string; codigo: string }
export interface ConceptoEsco { uri: string; etiqueta: string; tipo: string | null }

/** ESCO da la forma masculina y la femenina ("científico de datos/científica de datos"): se muestra la primera y el título conserva ambas. */
export const formaCorta = (etiqueta: string) => etiqueta.split("/")[0].trim();
/** Enlace al portal de ESCO en español para un concepto. */
export const urlEsco = (uri: string) =>
  `https://esco.ec.europa.eu/es/classification/${uri.includes("/occupation/") ? "occupation" : "skill"}?uri=${encodeURIComponent(uri)}`;

export const PERFILES: Record<string, string> = {
  DATOS: "Analista o científico de datos",
  SOFT: "Desarrollador de software",
  CIBER: "Especialista en ciberseguridad",
  CLOUD: "Ingeniero cloud y DevOps",
};

export const COLOR_PERFIL: Record<string, string> = {
  DATOS: "var(--p-datos)",
  SOFT: "var(--p-soft)",
  CIBER: "var(--p-ciber)",
  CLOUD: "var(--p-cloud)",
  SIN_DEFINIR: "var(--p-none)",
};

export const TIPO: Record<string, string> = {
  charla: "Charla",
  mentoria: "Mentoría",
  curso: "Curso",
  reto: "Reto",
  certificacion: "Certificación",
  diplomado: "Diplomado",
};

export const pct = (x: number | null | undefined, d = 0) => (x == null ? "—" : `${(x * 100).toFixed(d)} %`);
export const cop = (x: number) => (x === 0 ? "Gratis" : x.toLocaleString("es-CO", { style: "currency", currency: "COP", maximumFractionDigits: 0 }));
