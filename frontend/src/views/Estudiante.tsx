// Vista "Mi ruta". Pregunta principal: ¿Qué tan cerca estoy de mi perfil y qué hago ahora?
import { useEffect, useMemo, useState } from "react";
import { useDatos } from "../api";
import { Barra, Cargando, ErrorCarga, Medidor, PuntoPerfil, Tarjeta, Vacio } from "../components";
import { COLOR_PERFIL, PERFILES, TIPO, cop, pct, type EstudianteLista, type Recomendacion, type Ruta } from "../types";

const PERIODO: Record<Recomendacion["periodo"], { texto: string; clase: string }> = {
  este_semestre: { texto: "Este semestre", clase: "ok" },
  siguiente_semestre: { texto: "Más adelante", clase: "" },
  intersemestral: { texto: "Intersemestral", clase: "ambar" },
};

export default function Estudiante({ id, onCambiar }: { id: string | null; onCambiar: (id: string) => void }) {
  const lista = useDatos<EstudianteLista[]>("/estudiantes", "estudiantes.json");
  const actual = id ?? "EST-0010";
  const [horas, setHoras] = useState<number | null>(null);
  useEffect(() => setHoras(null), [actual]);
  const rutaApi = `/estudiantes/${actual}/ruta${horas != null ? `?horas=${horas}` : ""}`;
  const ruta = useDatos<Ruta>(rutaApi, `estudiantes/${actual}.json`);

  return (
    <div className="stack">
      <div className="row" style={{ alignItems: "flex-end" }}>
        <div>
          <div className="pregunta">Mi ruta</div>
          <h1 style={{ margin: 0 }}>¿Qué tan cerca estoy de mi perfil y qué hago ahora?</h1>
        </div>
        <div className="campo right" style={{ minWidth: "min(100%, 22rem)" }}>
          <label htmlFor="sel-est">Estudiante (seudónimo)</label>
          <select id="sel-est" value={actual} onChange={(e) => onCambiar(e.target.value)} disabled={!lista.datos}>
            {(lista.datos ?? [{ id: actual } as EstudianteLista]).map((e) => (
              <option key={e.id} value={e.id}>
                {e.id}{e.semestre ? ` · sem. ${e.semestre} · ${e.etapa === "exploracion" ? "explorando" : PERFILES[e.objetivo ?? ""] ?? "consolidando"}` : ""}
              </option>
            ))}
          </select>
        </div>
      </div>
      {ruta.cargando && !ruta.datos && <Cargando texto="Calculando tu ruta…" />}
      {ruta.error && <ErrorCarga mensaje={ruta.error} reintentar={ruta.recargar} />}
      {ruta.datos && <Contenido r={ruta.datos} enVivo={ruta.fuente === "api"} horas={horas} setHoras={setHoras} />}
    </div>
  );
}

function Contenido({ r, enVivo, horas, setHoras }: { r: Ruta; enVivo: boolean; horas: number | null; setHoras: (h: number | null) => void }) {
  const e = r.estudiante;
  const explorando = e.etapa === "exploracion";
  const recsPorId = useMemo(() => Object.fromEntries(r.recomendaciones.map((x) => [x.id_actividad, x])), [r]);
  return (
    <>
      {/* Primera pantalla: dónde estoy y qué hago ahora */}
      <div className="grid-3">
        <section className="card span-2" aria-labelledby="donde-t">
          <h2 id="donde-t" className="sr-only">Dónde estoy</h2>
          <div className="row" style={{ marginBottom: "0.75rem" }}>
            <span className="chip">{e.id}</span>
            <span className="chip">Semestre {e.semestre}</span>
            <span className={`chip ${explorando ? "ambar" : "ok"}`}>{explorando ? "Etapa de exploración" : "Etapa de consolidación"}</span>
            {e.trabaja && <span className="chip">Trabaja</span>}
            {e.hogar && <span className="chip">Hogar a cargo</span>}
            <span className="chip">{e.horas_disponibles} h/semana{e.horas_imputadas ? " (supuesto)" : ""}</span>
          </div>
          {r.objetivo.perfil ? (
            <div className="medidor">
              <Medidor valor={r.objetivo.afinidad ?? 0} etiqueta={`Afinidad con ${r.objetivo.nombre}`} color={COLOR_PERFIL[r.objetivo.perfil]} />
              <div>
                <div className="muted small">Afinidad con tu perfil objetivo</div>
                <div style={{ fontWeight: 700, fontSize: "1.1rem", color: "var(--ink)" }}>{r.objetivo.nombre}</div>
                {r.objetivo.inferido && (
                  <p className="small muted" style={{ margin: 0 }}>No has definido un perfil: usamos el que más se parece a lo que ya hiciste. Puedes explorar otros abajo.</p>
                )}
                {r.objetivo.brecha.length > 0 && (
                  <p className="small" style={{ margin: "0.25rem 0 0" }}>
                    Te falta sobre todo: {r.objetivo.brecha.slice(0, 3).map((b) => `${b.nombre} (+${b.falta})`).join(", ")}.
                  </p>
                )}
              </div>
            </div>
          ) : (
            <div>
              <div style={{ fontWeight: 700, fontSize: "1.1rem", color: "var(--ink)" }}>Estás explorando: este es tu mapa de perfiles</div>
              <p className="small muted">En los primeros semestres no necesitas elegir. Te sugerimos actividades variadas para que descubras qué te gusta.</p>
            </div>
          )}
          <div style={{ marginTop: "1rem" }}>
            <Barra etiqueta="Avance del pensum" valor={r.progreso.porcentaje} texto={`${pct(r.progreso.porcentaje)}`} color="var(--p-datos)"
              titulo={`${r.progreso.creditos_aprobados} de ${r.progreso.creditos_totales} créditos`} />
            <div className="tiny muted" style={{ marginTop: "0.3rem" }}>
              {r.progreso.creditos_aprobados} de {r.progreso.creditos_totales} créditos · {r.progreso.asignaturas_aprobadas} asignaturas aprobadas ·{" "}
              {r.progreso.actividades_completadas} actividades complementarias
            </div>
          </div>
        </section>
        <Tarjeta titulo="Tu mapa de perfiles" id="mapa">
          <div className="barras">
            {r.afinidades.map((a) => (
              <Barra key={a.perfil} etiqueta={<span className="row" style={{ gap: "0.35rem", flexWrap: "nowrap" }}><PuntoPerfil perfil={a.perfil} />{a.nombre}</span>}
                valor={a.afinidad} texto={pct(a.afinidad)} color={COLOR_PERFIL[a.perfil]} />
            ))}
          </div>
          <p className="tiny muted" style={{ marginTop: "0.5rem" }}>Afinidad = cuánto del nivel que pide la industria para ese perfil ya tienes cubierto.</p>
        </Tarjeta>
      </div>

      <Tarjeta pregunta="Qué hago ahora" titulo={`Tu plan: ${r.plan.horas_plan} de ${r.plan.horas_disponibles} h/semana`} id="plan"
        accion={<span className="tiny muted">{r.recomendaciones.length} sugerencias ordenadas por puntaje</span>}>
        {r.recomendaciones.length === 0 ? (
          <Vacio>No encontramos actividades que sumen a tu perfil ahora mismo. ¡Ya cubres lo que pide la industria!</Vacio>
        ) : (
          <div className="recs">
            {[...r.plan.este_semestre, ...r.plan.siguiente_semestre, ...r.plan.intersemestral].map((idA) => {
              const x = recsPorId[idA];
              return x ? <TarjetaRec key={idA} x={x} /> : null;
            })}
          </div>
        )}
        <Simulador e={r.estudiante} enVivo={enVivo} horas={horas} setHoras={setHoras} />
      </Tarjeta>

      <div className="grid-2">
        <Tarjeta pregunta="Mis competencias" titulo="Nivel actual frente a lo que pide tu perfil" id="comp">
          <div className="barras">
            {r.competencias.map((c) => (
              <Barra key={c.codigo} etiqueta={c.nombre} valor={c.nivel} max={3} marca={c.requerido}
                texto={c.requerido ? `${c.nivel} / ${c.requerido}` : `${c.nivel}`}
                color={c.requerido && c.nivel >= c.requerido ? "var(--ok)" : "var(--ink)"}
                titulo={c.evidencias.map((ev) => `${ev.nombre} (+${ev.aporte})`).join("\n") || "Sin evidencia todavía"} />
            ))}
          </div>
          <div className="leyenda">
            <span><span className="dot" style={{ background: "var(--ink)" }} />Tu nivel (0 a 3)</span>
            {r.objetivo.perfil && <span><span className="dot" style={{ background: "var(--accent-ink)", borderRadius: 2, width: 4 }} />Lo que pide {r.objetivo.nombre}</span>}
          </div>
          <details style={{ marginTop: "0.5rem" }}>
            <summary>¿De dónde sale cada nivel?</summary>
            <ul className="small">
              {r.competencias.filter((c) => c.evidencias.length).map((c) => (
                <li key={c.codigo}><strong>{c.nombre}:</strong> {c.evidencias.map((ev) => `${ev.nombre} (+${ev.aporte})`).join(", ")}</li>
              ))}
            </ul>
          </details>
        </Tarjeta>
        <CambioInteres r={r} />
      </div>

      {r.ofertas_compatibles.length > 0 && (
        <Tarjeta pregunta="Prácticas y empleo" titulo="Ofertas que más se parecen a tu perfil" id="ofertas">
          <div className="tabla-wrap">
            <table>
              <thead><tr><th>Cargo</th><th>Empresa</th><th>Nivel</th><th className="num">Coincidencia</th><th>Te falta</th></tr></thead>
              <tbody>
                {r.ofertas_compatibles.map((o) => (
                  <tr key={o.id_oferta}>
                    <td>{o.cargo}<div className="tiny muted">{o.ciudad}</div></td><td>{o.empresa}</td><td>{o.nivel}</td>
                    <td className="num">{pct(o.coincidencia)}</td><td className="small">{o.le_falta.join(", ") || "Nada: ¡postúlate!"}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </Tarjeta>
      )}

      {r.perfil_profesional && <PerfilProfesional p={r.perfil_profesional} id={e.id} />}
    </>
  );
}

function TarjetaRec({ x }: { x: Recomendacion }) {
  const p = PERIODO[x.periodo];
  return (
    <article className={`rec ${x.periodo}`}>
      <div className="row">
        <span className={`chip ${p.clase}`}>{p.texto}</span>
        <span className="chip">{TIPO[x.tipo] ?? x.tipo}</span>
        <span className="tiny muted right">{x.horas_semana} h/sem · {x.semanas} sem</span>
      </div>
      <h3>{x.nombre}</h3>
      <div className="tiny muted">{x.proveedor} · {x.modalidad}{x.horario_fijo ? " · horario fijo" : ""} · {cop(x.costo_cop)}{x.fecha ? ` · ${x.fecha}` : ""}</div>
      <p className="porque">{x.razones[0]}</p>
      {x.razones.length > 1 && <ul>{x.razones.slice(1).map((t) => <li key={t}>{t}</li>)}</ul>}
      <details>
        <summary>Cómo se calculó (puntaje {x.puntaje.toFixed(1)})</summary>
        <div className="formula">
          puntaje = cierre × etapa × modalidad × carga{x.ajuste_diversidad < 1 ? " × variedad" : ""}<br />
          {(x.cierre * 100).toFixed(2)} × {x.ajuste_etapa} × {x.ajuste_modalidad.toFixed(2)} × {x.ajuste_carga.toFixed(2)}
          {x.ajuste_diversidad < 1 ? ` × ${x.ajuste_diversidad.toFixed(2)}` : ""} = {x.puntaje.toFixed(2)}
        </div>
      </details>
    </article>
  );
}

function Simulador({ e, enVivo, horas, setHoras }: { e: Ruta["estudiante"]; enVivo: boolean; horas: number | null; setHoras: (h: number | null) => void }) {
  const [valor, setValor] = useState(horas ?? e.horas_disponibles);
  useEffect(() => setValor(horas ?? e.horas_disponibles), [horas, e.horas_disponibles]);
  return (
    <div className="card no-print" style={{ marginTop: "1rem", background: "#faf9f6" }}>
      <div className="campo">
        <label htmlFor="sim-horas">¿Y si tuvieras otro tiempo disponible? {valor} h/semana</label>
        <input id="sim-horas" type="range" min={0} max={20} step={1} value={valor} disabled={!enVivo}
          onChange={(ev) => setValor(Number(ev.target.value))} onMouseUp={() => setHoras(valor)} onKeyUp={() => setHoras(valor)} onTouchEnd={() => setHoras(valor)} />
      </div>
      <p className="tiny muted" style={{ margin: 0 }}>
        {enVivo
          ? "Mueve el control y el motor recalcula el plan: lo que no cabe baja en la lista y pasa al intersemestral."
          : "El simulador necesita la API en vivo (python run.py). En la demo estática se muestran los resultados precalculados."}
        {horas != null && enVivo && <button className="btn sec chico" style={{ marginLeft: "0.5rem" }} onClick={() => setHoras(null)}>Volver a mis horas</button>}
      </p>
    </div>
  );
}

function CambioInteres({ r }: { r: Ruta }) {
  const inicial = r.transferencia.find((t) => !t.es_actual)?.perfil ?? r.transferencia[0]?.perfil;
  const [sel, setSel] = useState(inicial);
  useEffect(() => setSel(inicial), [inicial]);
  const t = r.transferencia.find((x) => x.perfil === sel);
  const anterior = r.transferencia.find((x) => x.es_anterior);
  return (
    <Tarjeta pregunta="Si cambio de interés" titulo="Lo que ya ganaste se transfiere" id="cambio">
      {anterior && r.estudiante.interes && (
        <p className="small chip ambar" style={{ whiteSpace: "normal" }}>
          Antes te interesaba {anterior.nombre}. Gracias a lo que ya hiciste, llevas {pct(r.objetivo.afinidad)} del camino hacia {PERFILES[r.estudiante.interes]}.
        </p>
      )}
      <div className="campo" style={{ marginBottom: "0.75rem" }}>
        <label htmlFor="sel-perfil">Si me cambiara a…</label>
        <select id="sel-perfil" value={sel} onChange={(e) => setSel(e.target.value)}>
          {r.transferencia.map((x) => (
            <option key={x.perfil} value={x.perfil}>{x.nombre}{x.es_actual ? " (mi perfil actual)" : ""}</option>
          ))}
        </select>
      </div>
      {t && (
        <>
          <div className="medidor" style={{ marginBottom: "0.5rem" }}>
            <Medidor valor={t.afinidad} etiqueta={`Camino recorrido hacia ${t.nombre}`} color={COLOR_PERFIL[t.perfil]} />
            <p className="small" style={{ margin: 0 }}>Ya llevas <strong>{pct(t.afinidad)}</strong> del camino hacia {t.nombre}, sin empezar de cero.</p>
          </div>
          {t.transferibles.length ? (
            <div className="barras">
              {t.transferibles.map((c) => (
                <Barra key={c.competencia} etiqueta={c.nombre} valor={c.aporta} max={c.requerido} texto={`${c.aporta} de ${c.requerido}`} color={COLOR_PERFIL[t.perfil]} />
              ))}
            </div>
          ) : (
            <Vacio>Todavía no tienes competencias que este perfil pida. Una charla introductoria es un buen comienzo.</Vacio>
          )}
        </>
      )}
    </Tarjeta>
  );
}

function PerfilProfesional({ p, id }: { p: NonNullable<Ruta["perfil_profesional"]>; id: string }) {
  const descargar = () => {
    const md = [
      `# Perfil profesional ${id}`, "", p.titular, "", "## Competencias destacadas",
      ...p.competencias_destacadas.map((c) => `- ${c.nombre}: nivel ${c.nivel} de 3`), "", "## Certificaciones y diplomados",
      ...(p.certificaciones.length ? p.certificaciones.map((c) => `- ${c}`) : ["- (ninguna todavía)"]), "", "## Proyectos y retos",
      ...(p.proyectos_y_retos.length ? p.proyectos_y_retos.map((c) => `- ${c}`) : ["- (ninguno todavía)"]), "",
      `Afinidad principal: ${p.afinidad_principal.perfil} (${pct(p.afinidad_principal.afinidad)})`, "", `> ${p.aviso}`,
    ].join("\n");
    const url = URL.createObjectURL(new Blob([md], { type: "text/markdown;charset=utf-8" }));
    const a = Object.assign(document.createElement("a"), { href: url, download: `perfil-${id}.md` });
    a.click();
    URL.revokeObjectURL(url);
  };
  return (
    <Tarjeta pregunta="Para la industria" titulo="Mi perfil profesional" id="perfil"
      accion={<div className="row no-print"><button className="btn sec chico" onClick={descargar}>Descargar</button><button className="btn sec chico" onClick={() => window.print()}>Imprimir</button></div>}>
      <p><strong>{p.titular}</strong></p>
      <div className="grid-3 small">
        <div><h3>Competencias destacadas</h3><ul>{p.competencias_destacadas.map((c) => <li key={c.nombre}>{c.nombre} ({c.nivel} de 3)</li>)}</ul></div>
        <div><h3>Certificaciones</h3>{p.certificaciones.length ? <ul>{p.certificaciones.map((c) => <li key={c}>{c}</li>)}</ul> : <p className="muted">Aún ninguna: mira tu plan.</p>}</div>
        <div><h3>Proyectos y retos</h3>{p.proyectos_y_retos.length ? <ul>{p.proyectos_y_retos.map((c) => <li key={c}>{c}</li>)}</ul> : <p className="muted">Aún ninguno: los retos con empresas te dan experiencia.</p>}</div>
      </div>
      <p className="tiny muted">{p.aviso}</p>
    </Tarjeta>
  );
}
