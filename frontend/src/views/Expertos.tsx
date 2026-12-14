// Mi oferta como experto. Pregunta: ¿qué interés generan mis charlas, mentorías y retos?
import { useDatos } from "../api";
import { Barra, Cargando, Encabezado, ErrorCarga, Icono, Tarjeta } from "../components";
import { TIPO, pct } from "../types";

interface Evento { id_actividad: string; tema: string; tipo: string; experto: string; fecha: string | null; cupos: number | null; modalidad: string; competencias: string[]; estado: string; interes_proyectado: number; ocupacion_proyectada: number | null }
interface Resumen { eventos: Evento[]; temas_sugeridos: { competencia: string; nombre: string; estudiantes_con_brecha: number }[]; fecha_corte: string; aviso: string }

export default function Expertos() {
  const d = useDatos<Resumen>("/expertos/resumen", "expertos.json");
  if (d.cargando && !d.datos) return <Cargando />;
  if (d.error || !d.datos) return <ErrorCarga mensaje={d.error ?? "sin datos"} reintentar={d.recargar} />;
  const r = d.datos;
  const prog = r.eventos.filter((e) => e.estado === "programado");
  const hechos = r.eventos.filter((e) => e.estado !== "programado");
  return (
    <div className="stack">
      <Encabezado eyebrow="Mi oferta como experto" titulo="¿Qué interés generan mis charlas, mentorías y retos?"
        lead="El interés proyectado es el número de estudiantes a quienes Kairo les recomienda tu evento." />
      <Tarjeta titulo={`Próximos eventos (desde el ${r.fecha_corte})`} id="proximos">
        <div className="recs">
          {prog.map((e) => (
            <article key={e.id_actividad} className="rec">
              <div className="row"><span className="chip">{TIPO[e.tipo]}</span><span className="small muted right row" style={{ gap: "0.3rem" }}><Icono n="calendario" size={15} />{e.fecha} · {e.modalidad}</span></div>
              <h3>{e.tema}</h3>
              <div className="small muted">{e.experto}</div><div className="row" style={{ gap: "0.35rem" }}>{e.competencias.map((c) => <span key={c} className="chip">{c}</span>)}</div>
              <Barra gruesa etiqueta="Interés frente a cupos" valor={Math.min(1, e.ocupacion_proyectada ?? 0)} texto={`${e.interes_proyectado} / ${e.cupos}`}
                color={(e.ocupacion_proyectada ?? 0) > 1 ? "var(--accent)" : "var(--p-cloud)"} />
              {(e.ocupacion_proyectada ?? 0) > 1 && <span className="chip ambar" style={{ whiteSpace: "normal" }}>Demanda supera los cupos ({pct(e.ocupacion_proyectada)}): considera otra sesión</span>}
            </article>
          ))}
        </div>
        <p className="tiny muted">Interés proyectado = estudiantes a quienes Kairo recomienda el evento.</p>
      </Tarjeta>
      <div className="grid-2">
        <Tarjeta titulo="Temas que más necesitan los estudiantes" id="temas">
          <ol style={{ margin: 0, paddingLeft: "1.3rem", lineHeight: 1.9 }}>{r.temas_sugeridos.map((t) => <li key={t.competencia}>{t.nombre}: {t.estudiantes_con_brecha} estudiantes con brecha</li>)}</ol>
        </Tarjeta>
        <Tarjeta titulo="Eventos ya realizados" id="realizados">
          <ul style={{ margin: 0, paddingLeft: "1.3rem", lineHeight: 1.9 }}>{hechos.map((e) => <li key={e.id_actividad}>{e.fecha} · {TIPO[e.tipo]}: {e.tema}</li>)}</ul>
        </Tarjeta>
      </div>
      <p className="tiny muted">{r.aviso}</p>
    </div>
  );
}
