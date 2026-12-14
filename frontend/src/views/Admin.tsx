// Panel de datos. Pregunta: ¿qué tan confiables son los datos y de dónde viene cada uno?
import { useState } from "react";
import { useDatos } from "../api";
import { Cargando, Encabezado, ErrorCarga, Kpi, Pestanas, Tarjeta } from "../components";

interface Calidad { fuente: string; leidos: number; cargados: number; corregidos: number; imputados: number; descartados: number; no_mapeados: number; nulos: number; duplicados: number; fuera_de_rango: number }
interface Resumen {
  calidad: Calidad[];
  detalle: { fuente: string; regla: string; campo: string; accion: string; registros: number; ejemplo: string }[];
  linaje: { tabla: string; fuente: string; endpoint: string; transformaciones: string }[];
  tablas: Record<string, number>;
  meta: Record<string, string>;
}

const ACCION: Record<string, string> = { corregido: "ok", imputado: "warn", descartado: "bad", no_mapeado: "warn" };

export default function Admin() {
  const d = useDatos<Resumen>("/admin/resumen", "admin.json");
  const [tab, setTab] = useState<"calidad" | "detalle" | "linaje" | "tablas">("calidad");
  if (d.cargando && !d.datos) return <Cargando />;
  if (d.error || !d.datos) return <ErrorCarga mensaje={d.error ?? "sin datos"} reintentar={d.recargar} />;
  const r = d.datos;
  return (
    <div className="stack">
      <Encabezado eyebrow="Panel de datos · Unidad de Analítica" titulo="¿Qué tan confiables son los datos y de dónde viene cada uno?"
        lead={<>Última ejecución del pipeline: {r.meta.generado} · fecha de corte {r.meta.fecha_corte}. {r.meta.aviso}</>} />
      <div className="grid-4">
        <Kpi icono="admin" valor={r.calidad.length} etiqueta="fuentes simuladas consumidas" />
        <Kpi icono="descarga" valor={r.calidad.reduce((s, c) => s + c.leidos, 0)} etiqueta="registros leídos" />
        <Kpi icono="chispa" valor={r.calidad.reduce((s, c) => s + c.corregidos, 0)} etiqueta="correcciones aplicadas" />
        <Kpi icono="escudo" valor={r.calidad.reduce((s, c) => s + c.descartados, 0)} etiqueta="registros descartados" />
      </div>
      <Pestanas etiqueta="Secciones del panel" valor={tab} onCambio={setTab}
        opciones={[{ id: "calidad", texto: "Calidad por fuente" }, { id: "detalle", texto: "Reglas aplicadas" }, { id: "linaje", texto: "Linaje" }, { id: "tablas", texto: "Modelo dimensional" }]} />
      {tab === "calidad" && (
        <Tarjeta titulo="Calidad por fuente" id="calidad">
          <div className="tabla-wrap">
            <table>
              <thead><tr><th>Fuente</th><th className="num">Leídos</th><th className="num">Cargados</th><th className="num">Corregidos</th><th className="num">Imputados</th><th className="num">Descartados</th><th className="num">No mapeados</th><th className="num">Duplicados</th><th className="num">Fuera de rango</th></tr></thead>
              <tbody>{r.calidad.map((c) => (
                <tr key={c.fuente}><td>{c.fuente}</td><td className="num">{c.leidos}</td><td className="num">{c.cargados}</td><td className="num">{c.corregidos}</td>
                  <td className="num">{c.imputados}</td><td className="num">{c.descartados}</td><td className="num">{c.no_mapeados}</td><td className="num">{c.duplicados}</td><td className="num">{c.fuera_de_rango}</td></tr>
              ))}</tbody>
            </table>
          </div>
          <p className="tiny muted">Un registro puede tener varias correcciones (por ejemplo, código y modalidad), por eso "corregidos" puede superar a "leídos".</p>
        </Tarjeta>
      )}
      {tab === "detalle" && (
        <Tarjeta titulo="Reglas de calidad aplicadas" id="detalle">
          <div className="tabla-wrap">
            <table>
              <thead><tr><th>Fuente</th><th>Regla</th><th>Campo</th><th>Acción</th><th className="num">Registros</th><th>Ejemplo</th></tr></thead>
              <tbody>{r.detalle.map((x, i) => (
                <tr key={i}><td className="small">{x.fuente}</td><td>{x.regla}</td><td className="small">{x.campo}</td>
                  <td><span className={`chip ${ACCION[x.accion] ?? ""}`}>{x.accion.replace("_", " ")}</span></td><td className="num">{x.registros}</td><td className="small"><code>{x.ejemplo}</code></td></tr>
              ))}</tbody>
            </table>
          </div>
        </Tarjeta>
      )}
      {tab === "linaje" && (
        <Tarjeta titulo="Linaje: de qué fuente sale cada tabla" id="linaje">
          <div className="tabla-wrap">
            <table>
              <thead><tr><th>Tabla</th><th>Fuente</th><th>Endpoint</th><th>Transformaciones</th></tr></thead>
              <tbody>{r.linaje.map((l) => <tr key={l.tabla}><td><code>{l.tabla}</code></td><td className="small">{l.fuente}</td><td className="small">{l.endpoint}</td><td className="small">{l.transformaciones}</td></tr>)}</tbody>
            </table>
          </div>
        </Tarjeta>
      )}
      {tab === "tablas" && (
        <Tarjeta titulo="Tablas del almacén (SQLite)" id="tablas">
          <div className="tabla-wrap">
            <table>
              <thead><tr><th>Tabla</th><th className="num">Filas</th></tr></thead>
              <tbody>{Object.entries(r.tablas).map(([t, n]) => <tr key={t}><td><code>{t}</code></td><td className="num">{n}</td></tr>)}</tbody>
            </table>
          </div>
        </Tarjeta>
      )}
    </div>
  );
}
