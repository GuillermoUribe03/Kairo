// Vista "Mi ruta". Pregunta principal: ¿Qué tan cerca estoy de mi perfil y qué hago ahora?
import { useEffect, useMemo, useState } from "react";
import { useDatos } from "../api";
import { Barra, Cargando, Encabezado, ErrorCarga, Icono, Medidor, Nota, PuntoPerfil, Radar, Tarjeta, Vacio } from "../components";
import { COLOR_PERFIL, PERFILES, TIPO, cop, formaCorta, pct, urlEsco, type EstudianteLista, type Recomendacion, type Ruta } from "../types";

const PERIODO: Record<Recomendacion["periodo"], { texto: string; clase: string; ayuda: string }> = {
  este_semestre: { texto: "Este semestre", clase: "ok", ayuda: "Cabe en tus horas de este semestre." },
  siguiente_semestre: { texto: "Más adelante", clase: "", ayuda: "Buena opción para el próximo semestre." },
  intersemestral: { texto: "Intersemestral", clase: "ambar", ayuda: "Exige más horas de las que tienes: mejor en vacaciones." },
};

const num = (x: number) => (Number.isInteger(x) ? `${x}` : x.toFixed(1).replace(".", ","));

export default function Estudiante({ id, onCambiar }: { id: string | null; onCambiar: (id: string) => void }) {
  const lista = useDatos<EstudianteLista[]>("/estudiantes", "estudiantes.json");
  const actual = id ?? "EST-0010";
  const [horas, setHoras] = useState<number | null>(null);
  useEffect(() => setHoras(null), [actual]);
  const rutaApi = `/estudiantes/${actual}/ruta${horas != null ? `?horas=${horas}` : ""}`;
  const ruta = useDatos<Ruta>(rutaApi, `estudiantes/${actual}.json`);

  return (
    <div className="stack">
      <Encabezado eyebrow="Mi ruta" titulo="¿Qué tan cerca estoy de mi perfil y qué hago ahora?"
        lead="Arriba ves dónde estás; abajo, qué hacer este semestre y por qué.">
        <div className="campo" style={{ minWidth: "min(100%, 24rem)" }}>
          <label htmlFor="sel-est">Ver la ruta de (seudónimo)</label>
          <select id="sel-est" value={actual} onChange={(e) => onCambiar(e.target.value)} disabled={!lista.datos}>
            {(lista.datos ?? [{ id: actual } as EstudianteLista]).map((e) => (
              <option key={e.id} value={e.id}>
                {e.id}{e.semestre ? ` · semestre ${e.semestre} · ${e.etapa === "exploracion" ? "explorando" : PERFILES[e.objetivo ?? ""] ?? "consolidando"}` : ""}
              </option>
            ))}
          </select>
        </div>
      </Encabezado>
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
  const lista = (ids: string[]) => ids.map((i) => recsPorId[i]).filter(Boolean) as Recomendacion[];
  const carriles = { este_semestre: lista(r.plan.este_semestre), siguiente_semestre: lista(r.plan.siguiente_semestre), intersemestral: lista(r.plan.intersemestral) };
  const primero = carriles.este_semestre[0] ?? carriles.siguiente_semestre[0] ?? carriles.intersemestral[0];
  const mejor = [...r.afinidades].sort((a, b) => b.afinidad - a.afinidad)[0];
  const colorObj = r.objetivo.perfil ? COLOR_PERFIL[r.objetivo.perfil] : "var(--ink)";

  return (
    <>
      {/* 1. Dónde estoy */}
      <div className="grid-21">
        <section className="card" aria-labelledby="donde-t">
          <div className="medidor" style={{ flexWrap: "wrap", alignItems: "center" }}>
            {r.objetivo.perfil ? (
              <Medidor valor={r.objetivo.afinidad ?? 0} etiqueta={`Afinidad con ${r.objetivo.nombre}`} color={colorObj} size={150} grosor={14} />
            ) : (
              <Medidor valor={mejor?.afinidad ?? 0} etiqueta={`Perfil más cercano: ${mejor?.nombre}`} color={COLOR_PERFIL[mejor?.perfil ?? "SIN_DEFINIR"]} size={150} grosor={14} />
            )}
            <div style={{ flex: "1 1 16rem" }}>
              {r.objetivo.perfil ? (
                <>
                  <div className="eyebrow">Tu perfil objetivo</div>
                  <h2 id="donde-t" style={{ fontSize: "clamp(1.4rem, 1.1rem + 1vw, 1.9rem)" }}>{r.objetivo.nombre}</h2>
                  <p className="muted" style={{ marginBottom: "0.6rem" }}>
                    Ya cubres el <strong>{pct(r.objetivo.afinidad)}</strong> de lo que la industria pide para este perfil.
                    {r.objetivo.inferido && " No elegiste un perfil: usamos el que más se parece a lo que ya hiciste."}
                  </p>
                  {r.objetivo.brecha.length > 0 && (
                    <div className="row">
                      <span className="small" style={{ fontWeight: 650 }}>Te falta sobre todo:</span>
                      {r.objetivo.brecha.slice(0, 3).map((b) => <span key={b.competencia} className="chip bad">{b.nombre} +{num(b.falta)}</span>)}
                    </div>
                  )}
                </>
              ) : (
                <>
                  <div className="eyebrow">Etapa de exploración</div>
                  <h2 id="donde-t" style={{ fontSize: "clamp(1.4rem, 1.1rem + 1vw, 1.9rem)" }}>Estás descubriendo qué te gusta</h2>
                  <p className="muted" style={{ margin: 0 }}>
                    En los primeros semestres no necesitas elegir. Hoy el perfil más cercano a lo que has hecho es <strong>{mejor?.nombre}</strong>, y
                    tus sugerencias mezclan perfiles para que pruebes de todo.
                  </p>
                </>
              )}
            </div>
          </div>

          <div className="row" style={{ marginTop: "1.25rem" }}>
            <span className={`chip ${explorando ? "ambar" : "ok"}`}>{explorando ? "Exploración" : "Consolidación"}</span>
            <span className="chip"><Icono n="reloj" size={15} />{num(e.horas_disponibles)} h libres por semana{e.horas_imputadas ? " (supuesto)" : ""}</span>
            {e.trabaja && <span className="chip"><Icono n="trabajo" size={15} />Trabaja</span>}
            {e.hogar && <span className="chip"><Icono n="personas" size={15} />Hogar a cargo</span>}
            {e.modalidad_preferida && <span className="chip">Prefiere {e.modalidad_preferida}</span>}
          </div>

          <div style={{ marginTop: "1.5rem" }}>
            <div className="row" style={{ justifyContent: "space-between", marginBottom: "0.5rem" }}>
              <span className="small" style={{ fontWeight: 650, color: "var(--ink)" }}>Tu carrera: semestre {e.semestre} de 10</span>
              <span className="tiny muted">{r.progreso.creditos_aprobados} de {r.progreso.creditos_totales} créditos ({pct(r.progreso.porcentaje)})</span>
            </div>
            <div className="linea" role="img" aria-label={`Semestre ${e.semestre} de 10. Semestres 1 a 4: exploración; 5 a 10: consolidación.`}>
              {Array.from({ length: 10 }, (_, i) => i + 1).map((s) => (
                <div key={s} className={`sem ${s <= 4 ? "explora" : ""} ${s < e.semestre ? "hecho" : ""} ${s === e.semestre ? "actual" : ""}`}>
                  <i />{s}
                </div>
              ))}
            </div>
            <div className="row tiny muted" style={{ marginTop: "0.4rem", justifyContent: "space-between" }}>
              <span>◂ Exploración (1 a 4)</span>
              <span>{r.progreso.asignaturas_aprobadas} materias aprobadas · {r.progreso.actividades_completadas} actividades extra</span>
              <span>Consolidación (5 a 10) ▸</span>
            </div>
          </div>
        </section>

        <Tarjeta titulo="Tu mapa de perfiles" sub="Qué parte de lo que pide la industria ya tienes, perfil por perfil." id="mapa">
          <div className="barras">
            {[...r.afinidades].sort((a, b) => b.afinidad - a.afinidad).map((a) => (
              <div key={a.perfil}>
                <Barra gruesa etiqueta={<><PuntoPerfil perfil={a.perfil} />{a.nombre}{a.perfil === r.objetivo.perfil && <span className="chip oscuro" style={{ fontSize: "0.75rem", padding: "0 0.5rem" }}>objetivo</span>}</>}
                  valor={a.afinidad} texto={pct(a.afinidad)} color={COLOR_PERFIL[a.perfil]} />
                {r.esco_perfiles?.[a.perfil] && (
                  <div className="tiny muted" style={{ marginTop: "0.3rem" }}>
                    En ESCO:{" "}
                    {r.esco_perfiles[a.perfil].map((o, i) => (
                      <span key={o.uri}>{i > 0 && " · "}<a href={urlEsco(o.uri)} target="_blank" rel="noreferrer" title={`${o.etiqueta} (código ESCO ${o.codigo})`}>{formaCorta(o.etiqueta)}</a></span>
                    ))}
                  </div>
                )}
              </div>
            ))}
          </div>
          <p className="tiny muted" style={{ margin: "1rem 0 0" }}>Cada perfil está enlazado con su ocupación en ESCO, la clasificación europea de competencias y ocupaciones.</p>
        </Tarjeta>
      </div>

      {/* 2. Qué hago ahora */}
      <Tarjeta pregunta="Qué hago ahora" titulo="Tu plan, ordenado por momento" id="plan"
        sub={<>Usas <strong>{num(r.plan.horas_plan)} de {num(r.plan.horas_disponibles)} h</strong> semanales. Lo que no cabe se mueve a más adelante o al intersemestral.</>}>
        {!primero ? (
          <Vacio>No encontramos actividades que sumen a tu perfil ahora mismo. ¡Ya cubres lo que pide la industria!</Vacio>
        ) : (
          <div className="stack" style={{ gap: "1.25rem" }}>
            <PasoDestacado x={primero} />
            <div className="carriles">
              {(Object.keys(carriles) as Recomendacion["periodo"][]).map((k) => {
                const items = carriles[k].filter((x) => x !== primero);
                if (!items.length) return null;
                return (
                  <div className="carril" key={k}>
                    <div className="carril-cab"><span className={`chip ${PERIODO[k].clase}`}>{PERIODO[k].texto}</span><span className="small muted" style={{ fontWeight: 400 }}>{PERIODO[k].ayuda}</span><span className="cuenta">{items.length} {items.length === 1 ? "actividad" : "actividades"}</span></div>
                    <div className="carril-items">{items.map((x) => <TarjetaRec key={x.id_actividad} x={x} />)}</div>
                  </div>
                );
              })}
            </div>
          </div>
        )}
        <Simulador e={r.estudiante} enVivo={enVivo} horas={horas} setHoras={setHoras} />
      </Tarjeta>

      {/* 3. Competencias y cambio de interés */}
      <div className="grid-2">
        <Tarjeta pregunta="Mis competencias" titulo={r.objetivo.perfil ? "Lo que tienes frente a lo que pide tu perfil" : "Lo que ya sabes hacer"} id="comp"
          sub="Cada eje es una competencia; cuanto más lejos del centro, más nivel (0 a 3).">
          <Radar ejes={r.competencias.map((c) => ({ nombre: c.nombre, nivel: c.nivel, requerido: c.requerido }))} color={colorObj === "var(--ink)" ? "var(--p-datos)" : colorObj}
            etiquetaReq={r.objetivo.nombre ? `Lo que pide ${r.objetivo.nombre}` : undefined} />
          <details style={{ marginTop: "0.5rem" }}>
            <summary>¿De dónde sale cada nivel?</summary>
            <ul>
              {r.competencias.filter((c) => c.evidencias.length).map((c) => (
                <li key={c.codigo}><strong>{c.nombre} ({num(c.nivel)}):</strong> {c.evidencias.map((ev) => `${ev.nombre} (+${num(ev.aporte)})`).join(", ")}</li>
              ))}
            </ul>
          </details>
        </Tarjeta>
        <CambioInteres r={r} />
      </div>

      {r.ofertas_compatibles.length > 0 && (
        <Tarjeta pregunta="Prácticas y empleo" titulo="Ofertas que más se parecen a tu perfil" id="ofertas" sub="Comparamos tus competencias con las que pide cada oferta simulada.">
          <div className="grid-3">
            {r.ofertas_compatibles.map((o) => (
              <article key={o.id_oferta} className="card plano" style={{ display: "flex", gap: "1rem", alignItems: "flex-start" }}>
                <Medidor valor={o.coincidencia} etiqueta={`Coincidencia con ${o.cargo}`} color="var(--ok)" size={72} grosor={8} />
                <div style={{ minWidth: 0 }}>
                  <h3 style={{ margin: 0 }}>{o.cargo}</h3>
                  <div className="small muted">{o.empresa} · {o.nivel}</div>
                  <div className="tiny muted row" style={{ gap: "0.25rem" }}><Icono n="ubicacion" size={14} />{o.ciudad}</div>
                  <p className="small" style={{ margin: "0.4rem 0 0" }}>{o.le_falta.length ? <>Te falta: {o.le_falta.join(", ")}</> : <strong style={{ color: "var(--ok)" }}>Cumples todo: ¡postúlate!</strong>}</p>
                </div>
              </article>
            ))}
          </div>
        </Tarjeta>
      )}

      {r.perfil_profesional && <PerfilProfesional p={r.perfil_profesional} id={e.id} />}
    </>
  );
}

function Meta({ x }: { x: Recomendacion }) {
  return (
    <div className="meta">
      <span><Icono n="reloj" size={15} />{num(x.horas_semana)} h/sem · {Math.max(1, Math.round(x.semanas))} sem</span>
      <span>{x.modalidad}{x.horario_fijo ? ", horario fijo" : ""}</span>
      <span><Icono n="moneda" size={15} />{cop(x.costo_cop)}</span>
      {x.fecha && <span><Icono n="calendario" size={15} />{x.fecha}</span>}
    </div>
  );
}

function Salto({ x }: { x: Recomendacion }) {
  return (
    <div className="salto">
      <PuntoPerfil perfil={x.perfil_beneficiado} />
      <span className="small muted" style={{ flex: 1 }}>Afinidad con {PERFILES[x.perfil_beneficiado] ?? x.perfil_beneficiado}</span>
      <span style={{ whiteSpace: "nowrap", fontSize: "1.05rem" }}><span className="de">{pct(x.afinidad_antes)}</span> → <span className="a">{pct(x.afinidad_despues)}</span></span>
    </div>
  );
}

function Porque({ x }: { x: Recomendacion }) {
  return (
    <details>
      <summary>¿Por qué te la sugerimos?</summary>
      <ul>{x.razones.map((t) => <li key={t}>{t}</li>)}</ul>
      <div className="formula">
        puntaje = cierre × etapa × modalidad × carga{x.ajuste_diversidad < 1 ? " × variedad" : ""}<br />
        {(x.cierre * 100).toFixed(2)} × {x.ajuste_etapa} × {x.ajuste_modalidad.toFixed(2)} × {x.ajuste_carga.toFixed(2)}
        {x.ajuste_diversidad < 1 ? ` × ${x.ajuste_diversidad.toFixed(2)}` : ""} = <strong>{x.puntaje.toFixed(2)}</strong>
      </div>
    </details>
  );
}

function PasoDestacado({ x }: { x: Recomendacion }) {
  return (
    <article className="paso-destacado" aria-labelledby="paso-t">
      <div>
        <div className="row"><span className="chip ambar"><Icono n="chispa" size={15} />Tu próximo paso</span><span className="chip oscuro" style={{ background: "rgba(244,239,230,0.12)" }}>{TIPO[x.tipo] ?? x.tipo}</span></div>
        <h3 id="paso-t">{x.nombre}</h3>
        <p className="muted" style={{ marginBottom: "0.6rem" }}>{x.proveedor}</p>
        <div className="meta" style={{ color: "#cfd6e2", display: "flex", flexWrap: "wrap", gap: "0.4rem 1rem", fontSize: "0.95rem" }}>
          <span className="row" style={{ gap: "0.3rem" }}><Icono n="reloj" size={16} />{num(x.horas_semana)} h/semana durante {Math.max(1, Math.round(x.semanas))} semanas</span>
          <span>{x.modalidad}</span><span>{cop(x.costo_cop)}</span>{x.fecha && <span>{x.fecha}</span>}
        </div>
      </div>
      <div>
        <div className="small" style={{ color: "#cfd6e2" }}>Tu afinidad con {PERFILES[x.perfil_beneficiado]} sube de</div>
        <div style={{ fontSize: "clamp(1.8rem, 1.4rem + 1.5vw, 2.6rem)", fontWeight: 800, lineHeight: 1.1, margin: "0.2rem 0 0.6rem", fontVariantNumeric: "tabular-nums" }}>
          {pct(x.afinidad_antes)} <span style={{ color: "var(--accent)" }}>→ {pct(x.afinidad_despues)}</span>
        </div>
        {x.sube.length > 0 && <div className="small" style={{ color: "#cfd6e2", marginBottom: "0.4rem" }}>Mejora: {x.sube.map((s) => `${s.nombre} (${num(s.de)} → ${num(s.a)})`).join(", ")}</div>}
        <Porque x={x} />
      </div>
    </article>
  );
}

function TarjetaRec({ x }: { x: Recomendacion }) {
  return (
    <article className={`rec ${x.periodo}`}>
      <div className="row"><span className="chip">{TIPO[x.tipo] ?? x.tipo}</span></div>
      <h3>{x.nombre}</h3>
      <Meta x={x} />
      <Salto x={x} />
      <Porque x={x} />
    </article>
  );
}

function Simulador({ e, enVivo, horas, setHoras }: { e: Ruta["estudiante"]; enVivo: boolean; horas: number | null; setHoras: (h: number | null) => void }) {
  const [valor, setValor] = useState(horas ?? e.horas_disponibles);
  useEffect(() => setValor(horas ?? e.horas_disponibles), [horas, e.horas_disponibles]);
  return (
    <div className="card plano no-print" style={{ marginTop: "1.25rem" }}>
      <div className="grid-12" style={{ alignItems: "center" }}>
        <div>
          <div className="eyebrow">Simulador</div>
          <label htmlFor="sim-horas" style={{ fontSize: "1.1rem" }}>¿Y si tuvieras otro tiempo? <span style={{ color: "var(--accent-ink)" }}>{valor} h/semana</span></label>
        </div>
        <div>
          <input id="sim-horas" type="range" min={0} max={20} step={1} value={valor} disabled={!enVivo}
            onChange={(ev) => setValor(Number(ev.target.value))} onMouseUp={() => setHoras(valor)} onKeyUp={() => setHoras(valor)} onTouchEnd={() => setHoras(valor)} />
          <p className="small muted" style={{ margin: 0 }}>
            {enVivo
              ? "Mueve el control: el motor recalcula tu plan al instante."
              : "El simulador necesita la API en vivo (python run.py). Aquí ves los resultados precalculados."}
            {horas != null && enVivo && <button className="btn sec chico" style={{ marginLeft: "0.75rem" }} onClick={() => setHoras(null)}>Volver a mis horas</button>}
          </p>
        </div>
      </div>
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
    <Tarjeta pregunta="Si cambio de interés" titulo="Lo que ya ganaste no se pierde" id="cambio" sub="Elige otro perfil y mira cuánto camino ya llevas gracias a lo que hiciste.">
      {anterior && r.estudiante.interes && (
        <div style={{ marginBottom: "1rem" }}>
          <Nota>Antes te interesaba {anterior.nombre}. Gracias a lo que ya hiciste, llevas {pct(r.objetivo.afinidad)} del camino hacia {PERFILES[r.estudiante.interes]}.</Nota>
        </div>
      )}
      <div className="row" role="radiogroup" aria-label="Si me cambiara a…" style={{ marginBottom: "1.25rem" }}>
        {r.transferencia.map((x) => (
          <button key={x.perfil} role="radio" aria-checked={sel === x.perfil} className={`btn chico ${sel === x.perfil ? "" : "sec"}`} onClick={() => setSel(x.perfil)}>
            <PuntoPerfil perfil={x.perfil} />{x.nombre}{x.es_actual ? " (actual)" : ""}
          </button>
        ))}
      </div>
      {t && (
        <>
          <div className="medidor" style={{ marginBottom: "1.25rem" }}>
            <Medidor valor={t.afinidad} etiqueta={`Camino recorrido hacia ${t.nombre}`} color={COLOR_PERFIL[t.perfil]} size={110} grosor={12} />
            <p style={{ margin: 0, fontSize: "1.05rem" }}>Ya llevas <strong>{pct(t.afinidad)}</strong> del camino hacia <strong>{t.nombre}</strong>, sin empezar de cero.</p>
          </div>
          {t.transferibles.length ? (
            <>
              <div className="small" style={{ fontWeight: 650, color: "var(--ink)", marginBottom: "0.6rem" }}>Competencias que te llevas:</div>
              <div className="barras">
                {t.transferibles.map((c) => (
                  <Barra key={c.competencia} etiqueta={c.nombre} valor={c.aporta} max={c.requerido} texto={`${num(c.aporta)} de ${num(c.requerido)}`} color={COLOR_PERFIL[t.perfil]} />
                ))}
              </div>
            </>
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
    <Tarjeta pregunta="Para la industria" titulo="Mi perfil profesional" id="perfil" sub={p.titular}
      accion={<div className="row no-print"><button className="btn chico" onClick={descargar}><Icono n="descarga" size={16} />Descargar</button><button className="btn sec chico" onClick={() => window.print()}>Imprimir</button></div>}>
      <div className="grid-3">
        <div className="card plano">
          <h3>Competencias destacadas</h3>
          <div className="barras">{p.competencias_destacadas.map((c) => <Barra key={c.nombre} etiqueta={c.nombre} valor={c.nivel} max={3} texto={`${num(c.nivel)} de 3`} color="var(--ok)" />)}</div>
        </div>
        <div className="card plano"><h3>Certificaciones</h3>{p.certificaciones.length ? <ul style={{ margin: 0, paddingLeft: "1.2rem" }}>{p.certificaciones.map((c) => <li key={c}>{c}</li>)}</ul> : <p className="muted">Aún ninguna: mira tu plan.</p>}</div>
        <div className="card plano"><h3>Proyectos y retos</h3>{p.proyectos_y_retos.length ? <ul style={{ margin: 0, paddingLeft: "1.2rem" }}>{p.proyectos_y_retos.map((c) => <li key={c}>{c}</li>)}</ul> : <p className="muted">Aún ninguno: los retos con empresas te dan experiencia.</p>}</div>
      </div>
      <p className="tiny muted" style={{ marginTop: "1rem", marginBottom: 0 }}>{p.aviso}</p>
    </Tarjeta>
  );
}
