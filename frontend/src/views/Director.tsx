// Tablero del programa. Pregunta: ¿qué cubre el pensum frente a la industria, qué oferta abrir y a quién apoyar?
// Es el "tablero alternativo" de B8: las mismas métricas que se exportan a Power BI.
import { useState } from "react";
import { useDatos } from "../api";
import { Barra, Cargando, Columnas, Encabezado, ErrorCarga, Guia, Kpi, Leyenda, Medidor, Pesas, PuntoPerfil, SeccionTitulo, Tarjeta } from "../components";
import { COLOR_PERFIL, PERFILES, TIPO, pct } from "../types";

interface Resumen {
  kpis: { estudiantes: number; con_interes: number; exploracion: number; consolidacion: number; afinidad_promedio_objetivo: number; trabajan: number; ofertas_laborales: number; actividades: number };
  cobertura_pensum: { perfil: string; nombre: string; cobertura: number; detalle: { competencia: string; nombre: string; requerido: number; pensum: number; brecha: number }[] }[];
  mercado_vs_programa: { competencia: string; nombre: string; demanda_mercado: number; formacion_programa: number }[];
  brechas: { competencia: string; nombre: string; estudiantes: number; porcentaje: number; brecha_promedio: number }[];
  intereses: ({ semestre: number; etapa: string } & Record<string, number | string>)[];
  disponibilidad: { total: number; poca_disponibilidad: number; trabajan: number; hogar: number; trabaja_y_hogar: number; horas_imputadas: number; por_rango: { rango: string; estudiantes: number }[] };
  demanda_oferta: { id_actividad: string; nombre: string; tipo: string; proveedor: string; recomendada: number; en_plan_semestre: number; cupos: number | null }[];
  apoyo: { id: string; semestre: number; perfil: string | null; afinidad: number; horas: number; motivos: string[] }[];
}

const POWERBI_URL = import.meta.env.VITE_POWERBI_URL as string | undefined;
const CLAVES = ["DATOS", "SOFT", "CIBER", "CLOUD", "SIN_DEFINIR"];
const num = (x: number) => (Number.isInteger(x) ? `${x}` : x.toFixed(2).replace(/0$/, "").replace(".", ","));

export default function Director({ verEstudiante }: { verEstudiante: (id: string) => void }) {
  const d = useDatos<Resumen>("/director/resumen", "director.json");
  const [perfilSel, setPerfilSel] = useState<string | null>(null);
  const [todasMercado, setTodasMercado] = useState(false);
  if (d.cargando && !d.datos) return <Cargando texto="Cargando el tablero del programa…" />;
  if (d.error || !d.datos) return <ErrorCarga mensaje={d.error ?? "sin datos"} reintentar={d.recargar} />;
  const r = d.datos;
  const k = r.kpis;
  const cob = r.cobertura_pensum.find((c) => c.perfil === perfilSel) ?? r.cobertura_pensum[r.cobertura_pensum.length - 1];
  const maxBrecha = Math.max(...r.brechas.map((b) => b.estudiantes), 1);
  const maxDemanda = Math.max(...r.demanda_oferta.map((a) => a.recomendada), 1);
  const mercado = [...r.mercado_vs_programa].sort((a, b) => b.demanda_mercado - a.demanda_mercado);
  const mercadoVista = todasMercado ? mercado : mercado.slice(0, 6);

  return (
    <div className="stack">
      <Encabezado eyebrow="Tablero del programa · Ingeniería de Sistemas (pensum ilustrativo)"
        titulo="¿Qué cubre el pensum frente a la industria, qué oferta abrir y a quién apoyar?" />
      <Guia pasos={[
        <><strong>Pensum frente a industria:</strong> qué tanto forma el programa lo que piden las ofertas laborales.</>,
        <><strong>Estudiantes:</strong> qué les interesa en cada semestre y cuánto tiempo libre tienen.</>,
        <><strong>Acción:</strong> qué oferta abrir y a qué estudiantes apoyar primero.</>,
      ]} />

      <div className="grid-4">
        <Kpi icono="personas" valor={k.estudiantes} etiqueta={<>estudiantes: {k.exploracion} explorando y {k.consolidacion} consolidando</>} />
        <Kpi icono="objetivo" valor={pct(k.con_interes / k.estudiantes)} etiqueta="ya tienen un perfil de interés definido" />
        <Kpi icono="director" valor={pct(k.afinidad_promedio_objetivo)} etiqueta="afinidad promedio con su perfil objetivo" />
        <Kpi icono="trabajo" valor={pct(k.trabajan / k.estudiantes)} etiqueta="estudian y trabajan al mismo tiempo" />
      </div>

      <SeccionTitulo num={1} titulo="¿El pensum forma lo que pide la industria?" />
      <div className="grid-12">
        <Tarjeta titulo="Cobertura por perfil" sub="Cuánto de lo que pide la industria cubre quien aprueba todo el pensum, sin actividades extra. Elige un perfil para ver su detalle." id="cobertura">
          <div className="grid-2" style={{ gap: "0.75rem" }}>
            {r.cobertura_pensum.map((c) => {
              const activo = c.perfil === cob.perfil;
              return (
                <button key={c.perfil} className="card plano clicable" aria-pressed={activo} onClick={() => setPerfilSel(c.perfil)}
                  style={{ display: "flex", flexDirection: "column", alignItems: "center", gap: "0.4rem", padding: "1rem 0.75rem", textAlign: "center", border: activo ? `2px solid ${COLOR_PERFIL[c.perfil]}` : "2px solid transparent", background: activo ? "var(--surface)" : undefined }}>
                  <Medidor valor={c.cobertura} etiqueta={`Cobertura para ${c.nombre}`} color={COLOR_PERFIL[c.perfil]} size={86} grosor={10} />
                  <span className="small" style={{ fontWeight: 650, color: "var(--ink)", lineHeight: 1.3 }}>{c.nombre}</span>
                </button>
              );
            })}
          </div>
        </Tarjeta>
        <Tarjeta titulo={`Dónde se queda corto el pensum: ${cob.nombre}`} id="brecha-pensum"
          sub="Por competencia: el nivel que alcanza el pensum frente al que pide la industria (escala 0 a 3). El tramo rojo es la brecha.">
          <Pesas max={3} colorA="var(--ink)" colorB="var(--accent)" etiquetaA="Lo que forma el pensum" etiquetaB="Lo que pide la industria" cortoA="forma" cortoB="pide" formato={num}
            filas={[...cob.detalle].sort((a, b) => b.brecha - a.brecha).map((x) => ({ clave: x.competencia, etiqueta: x.nombre, a: x.pensum, b: x.requerido }))} />
        </Tarjeta>
      </div>

      <Tarjeta titulo="Lo que pide el mercado frente a lo que forma el programa" id="mercado"
        sub="Ordenado por demanda: % de ofertas laborales que piden cada competencia, frente al nivel que alcanza el pensum (sobre 3, en %)."
        accion={<button className="btn sec chico" onClick={() => setTodasMercado(!todasMercado)} aria-expanded={todasMercado}>{todasMercado ? "Ver solo las 6 más pedidas" : `Ver las ${mercado.length} competencias`}</button>}>
        <div className="grid-2" style={{ columnGap: "3rem" }}>
          {[mercadoVista.slice(0, Math.ceil(mercadoVista.length / 2)), mercadoVista.slice(Math.ceil(mercadoVista.length / 2))].map((col, i) => (
            <div key={i}>
              <Pesas max={1} colorA="var(--ink)" colorB="var(--accent)" etiquetaA="Formación del programa" etiquetaB="Demanda del mercado" cortoA="programa" cortoB="mercado" leyenda={false} formato={(x) => pct(x)}
                filas={col.map((m) => ({ clave: m.competencia, etiqueta: m.nombre, a: m.formacion_programa, b: m.demanda_mercado }))} />
            </div>
          ))}
        </div>
        <Leyenda colorA="var(--ink)" colorB="var(--accent)" etiquetaA="Formación del programa" etiquetaB="Demanda del mercado" />
      </Tarjeta>

      <SeccionTitulo num={2} titulo="¿Qué les interesa a los estudiantes y cuánto tiempo tienen?" />
      <div className="grid-21">
        <Tarjeta titulo="Intereses por semestre" sub="Cada columna es un semestre; los colores muestran el perfil que le interesa a cada estudiante." id="intereses">
          <Columnas alto="15rem" datos={r.intereses.map((f) => ({
            clave: `${f.semestre}`, etiqueta: `Sem. ${f.semestre}`,
            partes: CLAVES.map((c) => ({ valor: Number(f[c] ?? 0), color: COLOR_PERFIL[c], nombre: PERFILES[c] ?? "Sin definir" })),
          }))} />
          <div className="bandas-etapa" aria-hidden="true">
            <span style={{ flex: r.intereses.filter((f) => f.semestre <= 4).length, borderColor: "var(--accent)", color: "var(--accent-ink)" }}>Exploración</span>
            <span style={{ flex: r.intereses.filter((f) => f.semestre > 4).length, borderColor: "var(--p-datos)", color: "var(--p-datos)" }}>Consolidación</span>
          </div>
          <div className="leyenda">{CLAVES.map((c) => <span key={c}><PuntoPerfil perfil={c} />{PERFILES[c] ?? "Sin definir"}</span>)}</div>
        </Tarjeta>

        <Tarjeta titulo="Tiempo libre por semana" sub="Pregunta 3 del reto: la carga debe ajustarse a quien estudia, trabaja y cuida su hogar." id="disp">
          <div className="grid-2" style={{ gap: "0.75rem", marginBottom: "0.5rem" }}>
            <div className="card plano kpi" style={{ padding: "0.9rem" }}><div><div className="valor" style={{ color: "var(--bad)" }}>{r.disponibilidad.poca_disponibilidad}</div><div className="etq">con 4 h o menos</div></div></div>
            <div className="card plano kpi" style={{ padding: "0.9rem" }}><div><div className="valor">{r.disponibilidad.trabaja_y_hogar}</div><div className="etq">trabajan y tienen hogar a cargo</div></div></div>
          </div>
          <Columnas alto="12rem" datos={r.disponibilidad.por_rango.map((x, i) => ({
            clave: x.rango, etiqueta: x.rango, partes: [{ valor: x.estudiantes, color: i < 2 ? "var(--bad)" : "var(--p-cloud)", nombre: "Estudiantes" }],
          }))} />
          <p className="tiny muted" style={{ marginTop: "0.75rem", marginBottom: 0 }}>{r.disponibilidad.horas_imputadas} estudiantes no respondieron sus horas: se supusieron 6 h/semana.</p>
        </Tarjeta>
      </div>

      <SeccionTitulo num={3} titulo="¿Qué oferta abrir y a quién apoyar?" />
      <div className="grid-2">
        <Tarjeta titulo="Brechas más frecuentes" sub="% de estudiantes en consolidación a quienes les falta cada competencia para su perfil." id="brechas">
          <div className="barras">
            {r.brechas.slice(0, 8).map((b) => <Barra key={b.competencia} etiqueta={b.nombre} valor={b.estudiantes} max={maxBrecha} texto={`${pct(b.porcentaje)} · ${b.estudiantes} est.`} color="var(--p-ciber)" titulo={`Brecha promedio: ${b.brecha_promedio}`} />)}
          </div>
        </Tarjeta>
        <Tarjeta titulo="Actividades con más demanda" sub="A cuántos estudiantes se les recomienda cada actividad y cuántos la tienen en su plan de este semestre." id="demanda">
          <div className="barras">
            {r.demanda_oferta.slice(0, 8).map((a) => (
              <div key={a.id_actividad} className="barra">
                <div className="cab"><span>{a.nombre} <span className="tiny muted">· {TIPO[a.tipo]}</span></span><span className="val">{a.recomendada}</span></div>
                <div className="pista" role="img" aria-label={`${a.nombre}: recomendada a ${a.recomendada}, en plan de ${a.en_plan_semestre}`}>
                  <div className="relleno" style={{ width: `${(a.recomendada / maxDemanda) * 100}%`, background: "#b9cde0" }} />
                  <div className="relleno" style={{ width: `${(a.en_plan_semestre / maxDemanda) * 100}%`, background: "var(--p-datos)" }} />
                </div>
              </div>
            ))}
          </div>
          <div className="leyenda"><span><span className="dot" style={{ background: "#b9cde0" }} />Recomendada a</span><span><span className="dot" style={{ background: "var(--p-datos)" }} />En su plan de este semestre</span></div>
        </Tarjeta>
      </div>

      <Tarjeta titulo="Estudiantes que necesitan apoyo" id="apoyo"
        sub="En consolidación y ordenados por prioridad: baja afinidad con su perfil, poco tiempo libre y carga de trabajo u hogar.">
        <div className="tabla-wrap">
          <table>
            <thead><tr><th>Estudiante</th><th className="num">Semestre</th><th>Perfil</th><th style={{ minWidth: "9rem" }}>Afinidad</th><th>Por qué</th><th /></tr></thead>
            <tbody>{r.apoyo.map((a) => (
              <tr key={a.id}>
                <td style={{ fontWeight: 650 }}>{a.id}</td><td className="num">{a.semestre}</td>
                <td><span className="row" style={{ gap: "0.4rem", flexWrap: "nowrap" }}><PuntoPerfil perfil={a.perfil} />{a.perfil ? PERFILES[a.perfil] : "Sin definir"}</span></td>
                <td><Barra etiqueta="" valor={a.afinidad} texto={pct(a.afinidad)} color={a.afinidad < 0.4 ? "var(--bad)" : "var(--warn)"} /></td>
                <td><div className="row" style={{ gap: "0.35rem" }}>{a.motivos.map((m) => <span key={m} className="chip">{m}</span>)}</div></td>
                <td><button className="btn sec chico" onClick={() => verEstudiante(a.id)}>Ver ruta</button></td>
              </tr>
            ))}</tbody>
          </table>
        </div>
      </Tarjeta>

      <Tarjeta pregunta="Analítica avanzada" titulo="Tablero en Power BI" id="powerbi">
        {POWERBI_URL ? (
          <iframe title="Tablero del programa en Power BI (datos simulados)" src={POWERBI_URL} style={{ width: "100%", height: "70vh", border: 0 }} allowFullScreen />
        ) : (
          <p style={{ margin: 0 }}>
            Las tablas del modelo dimensional se exportan a <code>analytics/powerbi/datos/</code> y la guía <code>analytics/powerbi/README.md</code> explica cómo armar
            el informe en Power BI Desktop en unos 30 minutos. Al publicarlo con "Publicar en la web" (solo datos simulados), basta con definir
            <code>VITE_POWERBI_URL</code> para verlo aquí. Mientras tanto, este tablero muestra las mismas métricas.
          </p>
        )}
      </Tarjeta>
    </div>
  );
}
