// Talento por competencias. Pregunta: ¿qué estudiantes tienen las competencias que busco?
// Privacidad (Ley 1581 de 2012): solo con consentimiento, solo competencias y logros, nunca notas.
import { useMemo, useState } from "react";
import { useDatos } from "../api";
import { Barra, Cargando, ErrorCarga, Tarjeta, Vacio } from "../components";
import { COLOR_PERFIL, pct } from "../types";

// Minimización de datos: banda de avance en lugar del semestre exacto; sin interés, modalidad ni situación personal.
interface Talento { id: string; avance: string; competencias: Record<string, number>; afinidades: Record<string, number>; certificaciones: string[]; retos: string[] }
interface Resumen { talento: Talento[]; privacidad: { elegibles: number; con_consentimiento: number }; competencias: Record<string, string>; perfiles: Record<string, string>; aviso: string }

export default function Empresas() {
  const d = useDatos<Resumen>("/empresas/resumen", "empresas.json");
  const [perfil, setPerfil] = useState("DATOS");
  const [comps, setComps] = useState<string[]>([]);
  const [avance, setAvance] = useState("todos");
  const [reto, setReto] = useState({ titulo: "", competencias: "" });
  const [enviado, setEnviado] = useState(false);

  const resultados = useMemo(() => {
    if (!d.datos) return [];
    // Con competencias elegidas: cobertura = Σ mín(nivel, 2) ÷ (2 × n). Sin ellas: afinidad con el perfil.
    return d.datos.talento
      .filter((t) => avance === "todos" || t.avance === avance)
      .map((t) => {
        const score = comps.length ? comps.reduce((s, c) => s + Math.min(t.competencias[c] ?? 0, 2), 0) / (2 * comps.length) : t.afinidades[perfil];
        return { ...t, score };
      })
      .sort((a, b) => b.score - a.score)
      .slice(0, 12);
  }, [d.datos, perfil, comps, avance]);

  if (d.cargando && !d.datos) return <Cargando />;
  if (d.error || !d.datos) return <ErrorCarga mensaje={d.error ?? "sin datos"} reintentar={d.recargar} />;
  const r = d.datos;
  const toggle = (c: string) => setComps((xs) => (xs.includes(c) ? xs.filter((x) => x !== c) : [...xs, c]));

  return (
    <div className="stack">
      <div>
        <div className="pregunta">Talento por competencias</div>
        <h1>¿Qué estudiantes tienen las competencias que busco?</h1>
        <p className="small chip ok" style={{ whiteSpace: "normal" }}>
          Solo ves a {r.privacidad.con_consentimiento} de {r.privacidad.elegibles} estudiantes de semestre 5 en adelante: los que autorizaron compartir su perfil.
          Ves competencias y logros, nunca notas ni datos personales.
        </p>
      </div>
      <Tarjeta titulo="¿Qué buscas?" id="filtros">
        <div className="grid-3">
          <div className="campo">
            <label htmlFor="f-perfil">Perfil</label>
            <select id="f-perfil" value={perfil} onChange={(e) => { setPerfil(e.target.value); setComps([]); }}>
              {Object.entries(r.perfiles).map(([k, v]) => <option key={k} value={k}>{v}</option>)}
            </select>
          </div>
          <div className="campo">
            <label htmlFor="f-sem">Avance</label>
            <select id="f-sem" value={avance} onChange={(e) => setAvance(e.target.value)}>
              <option value="todos">Todos</option>
              {[...new Set(r.talento.map((t) => t.avance))].sort().map((b) => <option key={b} value={b}>{b}</option>)}
            </select>
          </div>
        </div>
        <fieldset style={{ border: 0, padding: 0, marginTop: "0.75rem" }}>
          <legend className="small" style={{ fontWeight: 600, color: "var(--ink)" }}>O elige competencias específicas (opcional)</legend>
          <div className="row">
            {Object.entries(r.competencias).map(([k, v]) => (
              <button key={k} className={`btn chico ${comps.includes(k) ? "" : "sec"}`} aria-pressed={comps.includes(k)} onClick={() => toggle(k)}>{v}</button>
            ))}
          </div>
        </fieldset>
      </Tarjeta>

      <Tarjeta titulo={comps.length ? "Mejores coincidencias por competencias" : `Mejores coincidencias para ${r.perfiles[perfil]}`} id="resultados">
        {resultados.length === 0 ? <Vacio>No hay estudiantes con consentimiento que cumplan el filtro.</Vacio> : (
          <div className="recs">
            {resultados.map((t) => (
              <article key={t.id} className="rec" style={{ borderLeftColor: COLOR_PERFIL[perfil] }}>
                <div className="row"><strong>{t.id}</strong><span className="chip">{t.avance}</span></div>
                <Barra etiqueta="Coincidencia" valor={t.score} texto={pct(t.score)} color={COLOR_PERFIL[perfil]} />
                <div className="tiny muted">Competencias con nivel 1 o más (escala 0 a 3): {Object.entries(t.competencias).filter(([, n]) => n >= 1).sort((a, b) => b[1] - a[1]).map(([c, n]) => `${r.competencias[c]} ${n}`).join(" · ")}</div>
                {t.certificaciones.length > 0 && <div className="tiny"><strong>Certificaciones:</strong> {t.certificaciones.join(", ")}</div>}
                {t.retos.length > 0 && <div className="tiny"><strong>Retos:</strong> {t.retos.join(", ")}</div>}
              </article>
            ))}
          </div>
        )}
      </Tarjeta>

      <Tarjeta pregunta="Pregunta 5" titulo="Propón un reto o publica una necesidad" id="reto">
        {enviado ? (
          <p role="status" className="chip ok" style={{ whiteSpace: "normal" }}>Recibido (simulado): en la versión real, la Unidad de Extensión revisaría el reto y Kairo lo recomendaría a los estudiantes con brecha en esas competencias.</p>
        ) : (
          <form className="grid-2" onSubmit={(e) => { e.preventDefault(); setEnviado(true); }}>
            <div className="campo"><label htmlFor="r-t">Título del reto</label><input id="r-t" type="text" required value={reto.titulo} onChange={(e) => setReto({ ...reto, titulo: e.target.value })} placeholder="Ej.: tablero de inventarios" /></div>
            <div className="campo"><label htmlFor="r-c">Competencias que exige</label><input id="r-c" type="text" required value={reto.competencias} onChange={(e) => setReto({ ...reto, competencias: e.target.value })} placeholder="Ej.: SQL, Power BI" /></div>
            <div><button className="btn" type="submit">Enviar propuesta (simulado)</button><p className="tiny muted">En el MVP no se guarda nada: no hay integraciones reales (B11).</p></div>
          </form>
        )}
      </Tarjeta>
      <p className="tiny muted">{r.aviso}</p>
    </div>
  );
}
