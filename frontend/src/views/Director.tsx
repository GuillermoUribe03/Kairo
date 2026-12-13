// Tablero del programa. Pregunta: ¿qué cubre el pensum frente a la industria, qué oferta abrir y a quién apoyar?
// Es el "tablero alternativo" de B8: las mismas métricas que se exportan a Power BI.
import { useState } from "react";
import { useDatos } from "../api";
import { Barra, Cargando, ErrorCarga, Kpi, PuntoPerfil, Tarjeta } from "../components";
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

export default function Director({ verEstudiante }: { verEstudiante: (id: string) => void }) {
  const d = useDatos<Resumen>("/director/resumen", "director.json");
  const [perfilSel, setPerfilSel] = useState<string | null>(null);
  if (d.cargando && !d.datos) return <Cargando texto="Cargando el tablero del programa…" />;
  if (d.error || !d.datos) return <ErrorCarga mensaje={d.error ?? "sin datos"} reintentar={d.recargar} />;
  const r = d.datos;
  const k = r.kpis;
  const cob = r.cobertura_pensum.find((c) => c.perfil === perfilSel) ?? r.cobertura_pensum[r.cobertura_pensum.length - 1];
  const maxBrecha = Math.max(...r.brechas.map((b) => b.estudiantes), 1);
  const maxRango = Math.max(...r.disponibilidad.por_rango.map((x) => x.estudiantes), 1);
  const claves = ["DATOS", "SOFT", "CIBER", "CLOUD", "SIN_DEFINIR"];

  return (
    <div className="stack">
      <div>
        <div className="pregunta">Tablero del programa · Ingeniería de Sistemas (pensum ilustrativo)</div>
        <h1>¿Qué cubre el pensum frente a la industria, qué oferta abrir y a quién apoyar?</h1>
      </div>

      <div className="grid-4">
        <Kpi valor={k.estudiantes} etiqueta={`estudiantes (${k.exploracion} explorando, ${k.consolidacion} consolidando)`} />
        <Kpi valor={pct(k.con_interes / k.estudiantes)} etiqueta="con un perfil de interés definido" />
        <Kpi valor={pct(k.afinidad_promedio_objetivo)} etiqueta="afinidad promedio con su perfil objetivo" />
        <Kpi valor={pct(k.trabajan / k.estudiantes)} etiqueta="estudia y trabaja" />
      </div>

      <div className="grid-2">
        <Tarjeta pregunta="Pregunta 1 del reto" titulo="Cobertura del pensum por perfil" id="cobertura">
          <p className="small muted">Qué parte de lo que pide la industria cubre un egresado que aprueba todo el pensum, sin actividades complementarias.</p>
          <div className="barras">
            {r.cobertura_pensum.map((c) => (
              <button key={c.perfil} className="btn sec" style={{ display: "block", padding: "0.25rem 0.4rem", minHeight: 0, border: c.perfil === cob.perfil ? "2px solid var(--accent)" : "1px solid transparent", background: "transparent" }}
                onClick={() => setPerfilSel(c.perfil)} aria-pressed={c.perfil === cob.perfil}>
                <Barra etiqueta={<span className="row" style={{ gap: "0.35rem", flexWrap: "nowrap", color: "var(--text)", fontWeight: 400 }}><PuntoPerfil perfil={c.perfil} />{c.nombre}</span>}
                  valor={c.cobertura} texto={pct(c.cobertura)} color={COLOR_PERFIL[c.perfil]} />
              </button>
            ))}
          </div>
          <h3 style={{ marginTop: "1rem" }}>Brecha del pensum para {cob.nombre}</h3>
          <div className="barras">
            {cob.detalle.map((x) => (
              <Barra key={x.competencia} etiqueta={x.nombre} valor={x.pensum} max={3} marca={x.requerido} texto={`${x.pensum} / ${x.requerido}`}
                color={x.brecha > 0 ? "var(--bad)" : "var(--ok)"} />
            ))}
          </div>
          <div className="leyenda"><span><span className="dot" style={{ background: "var(--bad)" }} />Nivel que forma el pensum (rojo si no alcanza)</span><span>▮ Lo que pide la industria</span></div>
        </Tarjeta>

        <Tarjeta pregunta="Pregunta 1 del reto" titulo="Lo que pide el mercado frente a lo que forma el programa" id="mercado">
          <p className="small muted">% de ofertas que piden cada competencia frente al nivel que alcanza el pensum (sobre 3).</p>
          <div className="barras">
            {r.mercado_vs_programa.map((m) => (
              <div key={m.competencia}>
                <div className="small" style={{ fontWeight: 600 }}>{m.nombre}</div>
                <Barra etiqueta={<span className="tiny muted">Mercado</span>} valor={m.demanda_mercado} texto={pct(m.demanda_mercado)} color="var(--accent)" />
                <Barra etiqueta={<span className="tiny muted">Programa</span>} valor={m.formacion_programa} texto={pct(m.formacion_programa)} color="var(--ink)" />
              </div>
            ))}
          </div>
        </Tarjeta>
      </div>

      <div className="grid-2">
        <Tarjeta pregunta="Pregunta 2" titulo="Intereses por semestre" id="intereses">
          <div className="stack" style={{ gap: "0.4rem" }}>
            {r.intereses.map((fila) => {
              const total = claves.reduce((s, c) => s + Number(fila[c] ?? 0), 0);
              return (
                <div key={fila.semestre} className="row" style={{ flexWrap: "nowrap" }}>
                  <span className="small" style={{ width: "4.5rem", flex: "none" }}>Sem. {fila.semestre}</span>
                  <div className="apilada" style={{ flex: 1 }} role="img"
                    aria-label={`Semestre ${fila.semestre}: ${claves.map((c) => `${PERFILES[c] ?? "sin definir"} ${fila[c] ?? 0}`).join(", ")}`}>
                    {claves.map((c) => Number(fila[c] ?? 0) > 0 && (
                      <span key={c} style={{ width: `${(Number(fila[c]) / total) * 100}%`, background: COLOR_PERFIL[c] }} title={`${PERFILES[c] ?? "Sin definir"}: ${fila[c]}`} />
                    ))}
                  </div>
                  <span className="tiny muted" style={{ width: "2rem", textAlign: "right" }}>{total}</span>
                </div>
              );
            })}
          </div>
          <div className="leyenda">{claves.map((c) => <span key={c}><PuntoPerfil perfil={c} />{PERFILES[c] ?? "Sin definir"}</span>)}</div>
          <p className="tiny muted" style={{ marginTop: "0.5rem" }}>Semestres 1 a 4: exploración. Desde el 5: consolidación.</p>
        </Tarjeta>

        <Tarjeta pregunta="Pregunta 3" titulo="Disponibilidad de tiempo" id="disp">
          <div className="grid-2" style={{ marginBottom: "0.75rem" }}>
            <div className="kpi"><span className="valor">{r.disponibilidad.poca_disponibilidad}</span><span className="etq">con 4 h/semana o menos</span></div>
            <div className="kpi"><span className="valor">{r.disponibilidad.trabaja_y_hogar}</span><span className="etq">trabajan y tienen hogar a cargo</span></div>
          </div>
          <div className="barras">
            {r.disponibilidad.por_rango.map((x) => <Barra key={x.rango} etiqueta={x.rango} valor={x.estudiantes} max={maxRango} texto={`${x.estudiantes}`} color="var(--p-cloud)" />)}
          </div>
          <p className="tiny muted" style={{ marginTop: "0.5rem" }}>{r.disponibilidad.horas_imputadas} estudiantes sin dato de horas: se supusieron 6 h/semana (ver calidad de datos).</p>
        </Tarjeta>
      </div>

      <div className="grid-2">
        <Tarjeta pregunta="Qué oferta abrir" titulo="Brechas más frecuentes (consolidación)" id="brechas">
          <div className="barras">
            {r.brechas.map((b) => <Barra key={b.competencia} etiqueta={b.nombre} valor={b.estudiantes} max={maxBrecha} texto={`${pct(b.porcentaje)}`} color="var(--bad)" titulo={`Brecha promedio: ${b.brecha_promedio}`} />)}
          </div>
          <p className="tiny muted" style={{ marginTop: "0.5rem" }}>% de estudiantes en consolidación con brecha en la competencia, frente a su perfil objetivo.</p>
        </Tarjeta>
        <Tarjeta pregunta="Demanda proyectada" titulo="Actividades más recomendadas" id="demanda">
          <div className="tabla-wrap">
            <table>
              <thead><tr><th>Actividad</th><th className="num">Recomendada a</th><th className="num">En plan del semestre</th></tr></thead>
              <tbody>{r.demanda_oferta.map((a) => (
                <tr key={a.id_actividad}><td>{a.nombre}<div className="tiny muted">{TIPO[a.tipo]} · {a.proveedor}</div></td><td className="num">{a.recomendada}</td><td className="num">{a.en_plan_semestre}</td></tr>
              ))}</tbody>
            </table>
          </div>
        </Tarjeta>
      </div>

      <Tarjeta pregunta="Preguntas 3 y 5" titulo="Estudiantes que necesitan apoyo" id="apoyo">
        <p className="small muted">Consolidación, ordenados por prioridad: baja afinidad con su perfil, poco tiempo y carga de trabajo y hogar.</p>
        <div className="tabla-wrap">
          <table>
            <thead><tr><th>Estudiante</th><th className="num">Semestre</th><th>Perfil</th><th className="num">Afinidad</th><th>Motivos</th><th /></tr></thead>
            <tbody>{r.apoyo.map((a) => (
              <tr key={a.id}>
                <td>{a.id}</td><td className="num">{a.semestre}</td><td>{a.perfil ? PERFILES[a.perfil] : "—"}</td><td className="num">{pct(a.afinidad)}</td>
                <td className="small">{a.motivos.join(" · ")}</td>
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
          <p className="small">
            Las tablas del modelo dimensional se exportan a <code>analytics/powerbi/datos/</code> y la guía <code>analytics/powerbi/README.md</code> explica cómo armar
            el informe en Power BI Desktop en unos 30 minutos. Cuando se publique con "Publicar en la web" (solo datos simulados), basta con definir
            <code> VITE_POWERBI_URL</code> para verlo aquí. Mientras tanto, este tablero muestra las mismas métricas.
          </p>
        )}
      </Tarjeta>
    </div>
  );
}
