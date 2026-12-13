// Catálogo y demanda. Pregunta: ¿qué de mi catálogo tiene demanda y qué competencias no tienen oferta?
import { useState } from "react";
import { useDatos } from "../api";
import { Barra, Cargando, ErrorCarga, Tarjeta } from "../components";
import { TIPO, cop } from "../types";

interface Item { id_actividad: string; nombre: string; tipo: string; proveedor: string; modalidad: string; horas_totales: number; semanas: number; horas_semana: number; costo_cop: number; competencias: string[]; demanda_proyectada: number; en_plan_semestre: number }
interface Resumen { catalogo: Item[]; oportunidades: { competencia: string; nombre: string; estudiantes_con_brecha: number; actividades_que_la_cubren: number }[]; aviso: string }

export default function Academias() {
  const d = useDatos<Resumen>("/academias/resumen", "academias.json");
  const [tipo, setTipo] = useState("todos");
  if (d.cargando && !d.datos) return <Cargando />;
  if (d.error || !d.datos) return <ErrorCarga mensaje={d.error ?? "sin datos"} reintentar={d.recargar} />;
  const r = d.datos;
  const items = r.catalogo.filter((i) => tipo === "todos" || i.tipo === tipo);
  const max = Math.max(...r.catalogo.map((i) => i.demanda_proyectada), 1);
  return (
    <div className="stack">
      <div>
        <div className="pregunta">Catálogo y demanda</div>
        <h1>¿Qué de mi catálogo tiene demanda y qué competencias no tienen oferta?</h1>
      </div>
      <Tarjeta pregunta="Oportunidad" titulo="Competencias con brecha y poca oferta" id="oportunidades">
        <div className="grid-3">
          {r.oportunidades.map((o) => (
            <div key={o.competencia} className="card" style={{ boxShadow: "none" }}>
              <strong>{o.nombre}</strong>
              <div className="small">{o.estudiantes_con_brecha} estudiantes con brecha · {o.actividades_que_la_cubren} actividades la cubren</div>
            </div>
          ))}
        </div>
      </Tarjeta>
      <Tarjeta titulo="Demanda proyectada de tu catálogo" id="catalogo"
        accion={<div className="campo"><label htmlFor="f-tipo" className="sr-only">Tipo</label>
          <select id="f-tipo" value={tipo} onChange={(e) => setTipo(e.target.value)}>
            <option value="todos">Todos los tipos</option>{["curso", "certificacion", "diplomado"].map((t) => <option key={t} value={t}>{TIPO[t]}</option>)}
          </select></div>}>
        <p className="small muted">Demanda proyectada = estudiantes a quienes Kairo recomienda la actividad. "En plan" = la tienen en su plan de este semestre.</p>
        <div className="tabla-wrap">
          <table>
            <thead><tr><th>Actividad</th><th>Competencias</th><th className="num">Duración</th><th className="num">Costo</th><th style={{ minWidth: "9rem" }}>Demanda</th><th className="num">En plan</th></tr></thead>
            <tbody>{items.map((i) => (
              <tr key={i.id_actividad}>
                <td>{i.nombre}<div className="tiny muted">{TIPO[i.tipo]} · {i.proveedor} · {i.modalidad}</div></td>
                <td className="small">{i.competencias.join(", ")}</td>
                <td className="num small">{i.horas_totales} h<div className="tiny muted">{i.horas_semana} h/sem</div></td>
                <td className="num small">{cop(i.costo_cop)}</td>
                <td><Barra etiqueta="" valor={i.demanda_proyectada} max={max} texto={`${i.demanda_proyectada}`} color="var(--p-datos)" /></td>
                <td className="num">{i.en_plan_semestre}</td>
              </tr>
            ))}</tbody>
          </table>
        </div>
        <p className="tiny muted">Duraciones aproximadas. Las certificaciones son nombres públicos; la oferta de academias aliadas es simulada.</p>
      </Tarjeta>
      <p className="tiny muted">{r.aviso}</p>
    </div>
  );
}
