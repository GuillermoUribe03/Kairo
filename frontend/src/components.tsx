// Componentes reutilizables y accesibles (SVG propio, sin librerías de gráficas: ADR-0001).
import type { ReactNode } from "react";
import { COLOR_PERFIL } from "./types";

/* ---------- Iconos (trazo simple, 24×24) ---------- */
const RUTAS: Record<string, ReactNode> = {
  inicio: <path d="M3 11l9-7 9 7v9a1 1 0 0 1-1 1h-5v-6H9v6H4a1 1 0 0 1-1-1z" />,
  estudiante: <><path d="M2 9l10-5 10 5-10 5z" /><path d="M6 11v5c0 1.5 3 3 6 3s6-1.5 6-3v-5" /></>,
  director: <><path d="M4 20V10M10 20V4M16 20v-7M22 20H2" /></>,
  empresas: <><rect x="3" y="7" width="18" height="13" rx="2" /><path d="M8 7V5a2 2 0 0 1 2-2h4a2 2 0 0 1 2 2v2M3 13h18" /></>,
  academias: <><path d="M4 19V5a2 2 0 0 1 2-2h13v16H6a2 2 0 0 0-2 2z" /><path d="M4 19a2 2 0 0 1 2-2h13v4H6a2 2 0 0 1-2-2zM9 7h6" /></>,
  expertos: <><circle cx="12" cy="8" r="4" /><path d="M4 21c0-4 3.6-7 8-7s8 3 8 7" /></>,
  admin: <><ellipse cx="12" cy="5" rx="8" ry="3" /><path d="M4 5v14c0 1.7 3.6 3 8 3s8-1.3 8-3V5M4 12c0 1.7 3.6 3 8 3s8-1.3 8-3" /></>,
  reloj: <><circle cx="12" cy="12" r="9" /><path d="M12 7v5l3 2" /></>,
  objetivo: <><circle cx="12" cy="12" r="9" /><circle cx="12" cy="12" r="5" /><circle cx="12" cy="12" r="1" /></>,
  trabajo: <><rect x="3" y="7" width="18" height="13" rx="2" /><path d="M8 7V5a2 2 0 0 1 2-2h4a2 2 0 0 1 2 2v2" /></>,
  personas: <><circle cx="9" cy="8" r="3.5" /><path d="M2 20c0-3.5 3-6 7-6s7 2.5 7 6" /><path d="M16 4.5a3.5 3.5 0 0 1 0 7M18 14c2.5.6 4 2.8 4 6" /></>,
  flecha: <path d="M5 12h14M13 6l6 6-6 6" />,
  info: <><circle cx="12" cy="12" r="9" /><path d="M12 11v6M12 7.5v.5" /></>,
  escudo: <path d="M12 3l8 3v6c0 5-3.5 8-8 9-4.5-1-8-4-8-9V6z" />,
  chispa: <path d="M12 3v4M12 17v4M3 12h4M17 12h4M6 6l2.5 2.5M15.5 15.5L18 18M6 18l2.5-2.5M15.5 8.5L18 6" />,
  calendario: <><rect x="3" y="5" width="18" height="16" rx="2" /><path d="M3 10h18M8 3v4M16 3v4" /></>,
  moneda: <><circle cx="12" cy="12" r="9" /><path d="M15 9.5c-.5-1-1.6-1.5-3-1.5-1.7 0-3 .8-3 2s1.3 1.7 3 2 3 .8 3 2-1.3 2-3 2c-1.4 0-2.5-.5-3-1.5M12 6v2M12 16v2" /></>,
  ubicacion: <><path d="M12 21s7-6 7-11a7 7 0 0 0-14 0c0 5 7 11 7 11z" /><circle cx="12" cy="10" r="2.5" /></>,
  descarga: <path d="M12 4v11M7 10l5 5 5-5M4 20h16" />,
};

export function Icono({ n, size = 20, color = "currentColor" }: { n: keyof typeof RUTAS | string; size?: number; color?: string }) {
  return (
    <svg width={size} height={size} viewBox="0 0 24 24" fill="none" stroke={color} strokeWidth="1.9" strokeLinecap="round" strokeLinejoin="round" aria-hidden="true">
      {RUTAS[n] ?? RUTAS.info}
    </svg>
  );
}

/* ---------- Estructura ---------- */
export function Encabezado({ eyebrow, titulo, lead, children }: { eyebrow: string; titulo: string; lead?: ReactNode; children?: ReactNode }) {
  return (
    <header className="vista-head">
      <div>
        <div className="eyebrow">{eyebrow}</div>
        <h1>{titulo}</h1>
        {lead && <p className="lead">{lead}</p>}
      </div>
      {children && <div>{children}</div>}
    </header>
  );
}

/** Tres pasos numerados que explican cómo leer la vista. */
export function Guia({ pasos, etiqueta = "Cómo leer esta vista" }: { pasos: ReactNode[]; etiqueta?: string }) {
  return (
    <ol className="guia" aria-label={etiqueta}>
      {pasos.map((p, i) => <li key={i}><span>{p}</span></li>)}
    </ol>
  );
}

export function Tarjeta({ titulo, pregunta, sub, children, className = "", id, accion }: { titulo?: string; pregunta?: string; sub?: ReactNode; children: ReactNode; className?: string; id?: string; accion?: ReactNode }) {
  return (
    <section className={`card ${className}`} id={id} aria-labelledby={titulo && id ? `${id}-t` : undefined}>
      {(titulo || accion) && (
        <div className="card-head">
          <div style={{ flex: "1 1 18rem" }}>
            {pregunta && <div className="eyebrow">{pregunta}</div>}
            {titulo && <h2 id={id ? `${id}-t` : undefined}>{titulo}</h2>}
            {sub && <p className="sub">{sub}</p>}
          </div>
          {accion && <div>{accion}</div>}
        </div>
      )}
      {children}
    </section>
  );
}

export function SeccionTitulo({ num, titulo }: { num?: number | string; titulo: string }) {
  return (
    <div className="seccion-titulo">
      {num != null && <span className="num" aria-hidden="true">{num}</span>}
      <h2>{titulo}</h2>
    </div>
  );
}

export function Kpi({ valor, etiqueta, icono = "info", color, ayuda }: { valor: ReactNode; etiqueta: ReactNode; icono?: string; color?: string; ayuda?: string }) {
  return (
    <div className="card kpi" title={ayuda}>
      <span className="icono" style={color ? { color, background: "var(--surface-2)" } : undefined}><Icono n={icono} size={24} /></span>
      <div>
        <div className="valor">{valor}</div>
        <div className="etq">{etiqueta}</div>
      </div>
    </div>
  );
}

export function Nota({ children, tono = "", icono = "info" }: { children: ReactNode; tono?: "" | "ok"; icono?: string }) {
  return <div className={`nota ${tono}`} role="note"><Icono n={icono} size={20} /><div>{children}</div></div>;
}

/* ---------- Gráficos ---------- */
export function Barra({ etiqueta, valor, max = 1, marca, color = "var(--ink)", texto, titulo, gruesa }: { etiqueta: ReactNode; valor: number; max?: number; marca?: number | null; color?: string; texto?: string; titulo?: string; gruesa?: boolean }) {
  const ancho = Math.max(0, Math.min(100, (valor / max) * 100));
  return (
    <div className={`barra ${gruesa ? "gruesa" : ""}`} title={titulo}>
      {(etiqueta || texto) && (
        <div className="cab">
          <span>{etiqueta}</span>
          <span className="val">{texto ?? valor}</span>
        </div>
      )}
      <div className="pista" role="img" aria-label={`${typeof etiqueta === "string" ? etiqueta : ""}: ${texto ?? valor}${marca != null ? `, referencia ${marca}` : ""}`}>
        <div className="relleno" style={{ width: `${ancho}%`, background: color }} />
        {marca != null && marca > 0 && <div className="marca" style={{ left: `calc(${Math.min(100, (marca / max) * 100)}% - 2px)` }} />}
      </div>
    </div>
  );
}

export function Medidor({ valor, etiqueta, color = "var(--ink)", size = 96, grosor = 10, claro = false }: { valor: number; etiqueta: string; color?: string; size?: number; grosor?: number; claro?: boolean }) {
  const r = size / 2 - grosor / 2 - 2;
  const c = 2 * Math.PI * r;
  const m = size / 2;
  return (
    <svg width={size} height={size} viewBox={`0 0 ${size} ${size}`} role="img" aria-label={`${etiqueta}: ${Math.round(valor * 100)} %`}>
      <circle cx={m} cy={m} r={r} fill="none" stroke={claro ? "rgba(244,239,230,0.15)" : "#e6dfd2"} strokeWidth={grosor} />
      <circle cx={m} cy={m} r={r} fill="none" stroke={color} strokeWidth={grosor} strokeLinecap="round" strokeDasharray={`${c * Math.max(0, Math.min(1, valor))} ${c}`} transform={`rotate(-90 ${m} ${m})`} />
      <text x={m} y={m + size * 0.075} textAnchor="middle" fontSize={size * 0.22} fontWeight="800" fill={claro ? "var(--on-ink)" : "var(--ink)"}>{Math.round(valor * 100)}%</text>
    </svg>
  );
}

/** Gráfico de pesas: compara dos valores por fila (por ejemplo, lo que forma el pensum frente a lo que pide la industria). */
export function Pesas({ filas, max, colorA, colorB, etiquetaA, etiquetaB, cortoA, cortoB, leyenda = true, formato = (x: number) => `${x}` }: {
  filas: { clave: string; etiqueta: ReactNode; a: number; b: number }[]; max: number; colorA: string; colorB: string; etiquetaA: string; etiquetaB: string; cortoA: string; cortoB: string; leyenda?: boolean; formato?: (x: number) => string;
}) {
  return (
    <>
      <div className="pesas">
        {filas.map((f) => {
          const pa = (Math.min(f.a, max) / max) * 100;
          const pb = (Math.min(f.b, max) / max) * 100;
          const falta = f.a < f.b;
          return (
            <div className="pesa" key={f.clave} role="img" aria-label={`${typeof f.etiqueta === "string" ? f.etiqueta : f.clave}: ${etiquetaA} ${formato(f.a)}, ${etiquetaB} ${formato(f.b)}`}>
              <div className="cab"><span>{f.etiqueta}</span><span className="val"><span style={{ color: colorA === "var(--accent)" ? "var(--accent-ink)" : colorA, fontWeight: 700 }}>{cortoA} {formato(f.a)}</span> · <span style={{ color: colorB === "var(--accent)" ? "var(--accent-ink)" : colorB, fontWeight: 700 }}>{cortoB} {formato(f.b)}</span></span></div>
              <div className="pista">
                <div className="tramo" style={{ left: `${Math.min(pa, pb)}%`, width: `${Math.abs(pb - pa)}%`, background: falta ? "rgba(192,86,76,0.45)" : "rgba(43,122,87,0.4)" }} />
                <div className="punto" style={{ left: `${pb}%`, background: colorB }} />
                <div className="punto" style={{ left: `${pa}%`, background: colorA }} />
              </div>
            </div>
          );
        })}
      </div>
      {leyenda && <Leyenda colorA={colorA} colorB={colorB} etiquetaA={etiquetaA} etiquetaB={etiquetaB} />}
    </>
  );
}

export function Leyenda({ colorA, colorB, etiquetaA, etiquetaB }: { colorA: string; colorB: string; etiquetaA: string; etiquetaB: string }) {
  return (
    <>
      <div className="leyenda">
        <span><span className="dot" style={{ background: colorA }} />{etiquetaA}</span>
        <span><span className="dot" style={{ background: colorB }} />{etiquetaB}</span>
        <span><span style={{ width: 22, height: 5, borderRadius: 4, background: "rgba(192,86,76,0.45)", display: "inline-block" }} />Brecha</span>
      </div>
    </>
  );
}

/** Radar de competencias: nivel actual frente a lo que pide el perfil (escala 0 a 3). */
export function Radar({ ejes, color = "var(--p-datos)", etiquetaNivel = "Tu nivel", etiquetaReq }: {
  ejes: { nombre: string; nivel: number; requerido: number | null }[]; color?: string; etiquetaNivel?: string; etiquetaReq?: string;
}) {
  const W = 520, H = 440, cx = W / 2, cy = H / 2 + 4, R = 145, n = ejes.length;
  const pt = (i: number, v: number) => {
    const a = -Math.PI / 2 + (i * 2 * Math.PI) / n;
    return [cx + Math.cos(a) * R * (v / 3), cy + Math.sin(a) * R * (v / 3)];
  };
  const poly = (vals: number[]) => vals.map((v, i) => pt(i, v).join(",")).join(" ");
  const hayReq = ejes.some((e) => e.requerido);
  const partir = (t: string) => {
    if (t.length <= 14) return [t];
    const p = t.split(" ");
    const out: string[] = [""];
    p.forEach((w) => { if ((out[out.length - 1] + " " + w).trim().length > 15 && out[out.length - 1]) out.push(w); else out[out.length - 1] = (out[out.length - 1] + " " + w).trim(); });
    return out;
  };
  return (
    <figure style={{ margin: 0 }}>
      <svg className="grafico" viewBox={`0 0 ${W} ${H}`} role="img" aria-label={`Radar de competencias. ${ejes.map((e) => `${e.nombre}: ${e.nivel}${e.requerido ? ` de ${e.requerido}` : ""}`).join("; ")}`}>
        {[1, 2, 3].map((k) => <polygon key={k} points={poly(ejes.map(() => k))} fill={k === 3 ? "var(--surface-2)" : "none"} stroke="#ddd4c4" strokeWidth="1" />)}
        {ejes.map((_, i) => { const [x, y] = pt(i, 3); return <line key={i} x1={cx} y1={cy} x2={x} y2={y} stroke="#ddd4c4" />; })}
        {[1, 2, 3].map((k) => <text key={k} x={cx + 4} y={cy - (R * k) / 3 + 4} fontSize="11">{k}</text>)}
        {hayReq && <polygon points={poly(ejes.map((e) => e.requerido ?? 0))} fill="rgba(227,162,59,0.12)" stroke="var(--accent-ink)" strokeWidth="2" strokeDasharray="6 4" />}
        <polygon points={poly(ejes.map((e) => e.nivel))} fill={color} fillOpacity="0.22" stroke={color} strokeWidth="2.5" />
        {ejes.map((e, i) => { const [x, y] = pt(i, e.nivel); return <circle key={i} cx={x} cy={y} r="4" fill={color} />; })}
        {ejes.map((e, i) => {
          const a = -Math.PI / 2 + (i * 2 * Math.PI) / n;
          const x = cx + Math.cos(a) * (R + 22), y = cy + Math.sin(a) * (R + 22);
          const anchor = Math.abs(Math.cos(a)) < 0.2 ? "middle" : Math.cos(a) > 0 ? "start" : "end";
          const lineas = partir(e.nombre);
          const dy = Math.sin(a) < -0.5 ? -(lineas.length - 1) * 15 : Math.abs(Math.sin(a)) <= 0.5 ? -((lineas.length - 1) * 15) / 2 : 0;
          const falta = e.requerido != null && e.nivel < e.requerido;
          return (
            <text key={i} x={x} y={y + 5 + dy} textAnchor={anchor} fontSize="13.5" style={{ fill: falta ? "var(--bad)" : "var(--text)", fontWeight: falta ? 700 : 500 }}>
              {lineas.map((l, j) => <tspan key={j} x={x} dy={j ? 15 : 0}>{l}</tspan>)}
            </text>
          );
        })}
      </svg>
      <figcaption className="leyenda" style={{ justifyContent: "center" }}>
        <span><span className="dot" style={{ background: color }} />{etiquetaNivel} (0 a 3)</span>
        {hayReq && <span><span style={{ width: 22, height: 0, borderTop: "2.5px dashed var(--accent-ink)", display: "inline-block" }} />{etiquetaReq}</span>}
        {hayReq && <span style={{ color: "var(--bad)", fontWeight: 650 }}>En rojo: competencias con brecha</span>}
      </figcaption>
    </figure>
  );
}

/** Columnas verticales, opcionalmente apiladas por categoría. */
export function Columnas({ datos, max, alto = "13rem" }: { datos: { clave: string; etiqueta: string; partes: { valor: number; color: string; nombre: string }[] }[]; max?: number; alto?: string }) {
  const tope = max ?? Math.max(1, ...datos.map((d) => d.partes.reduce((s, p) => s + p.valor, 0)));
  return (
    <div className="columnas" style={{ height: alto }}>
      {datos.map((d) => {
        const total = d.partes.reduce((s, p) => s + p.valor, 0);
        return (
          <div className="columna" key={d.clave} role="img" aria-label={`${d.etiqueta}: ${total}${d.partes.length > 1 ? ` (${d.partes.map((p) => `${p.nombre} ${p.valor}`).join(", ")})` : ""}`}>
            <span className="v">{total}</span>
            <div className="barra-v" style={{ height: `${(total / tope) * 100}%` }}>
              {d.partes.map((p) => p.valor > 0 && <span key={p.nombre} style={{ height: `${(p.valor / total) * 100}%`, background: p.color }} title={`${p.nombre}: ${p.valor}`} />)}
            </div>
            <span className="e">{d.etiqueta}</span>
          </div>
        );
      })}
    </div>
  );
}

export function PuntoPerfil({ perfil }: { perfil: string | null }) {
  return <span className="dot" style={{ background: COLOR_PERFIL[perfil ?? "SIN_DEFINIR"] }} aria-hidden="true" />;
}

/* ---------- Estados ---------- */
export function Cargando({ texto = "Cargando…" }: { texto?: string }) {
  return (
    <div role="status" aria-live="polite" className="stack">
      <span className="sr-only">{texto}</span>
      <div className="esqueleto" style={{ minHeight: "5rem", maxWidth: "40rem" }} />
      <div className="grid-21"><div className="esqueleto" style={{ minHeight: "16rem" }} /><div className="esqueleto" style={{ minHeight: "16rem" }} /></div>
    </div>
  );
}

export function ErrorCarga({ mensaje, reintentar }: { mensaje: string; reintentar?: () => void }) {
  return (
    <div className="card error estado" role="alert">
      <p><strong>No pudimos cargar estos datos.</strong></p>
      <p className="small">{mensaje}. Si estás en local, ejecuta <code>python run.py</code>; la demo también funciona con el snapshot.</p>
      {reintentar && <button className="btn sec" onClick={reintentar}>Reintentar</button>}
    </div>
  );
}

export function Vacio({ children }: { children: ReactNode }) {
  return <div className="estado">{children}</div>;
}

export function Pestanas<T extends string>({ opciones, valor, onCambio, etiqueta }: { opciones: { id: T; texto: string }[]; valor: T; onCambio: (v: T) => void; etiqueta: string }) {
  return (
    <div className="tabs" role="tablist" aria-label={etiqueta}>
      {opciones.map((o) => (
        <button key={o.id} role="tab" aria-selected={valor === o.id} onClick={() => onCambio(o.id)}>
          {o.texto}
        </button>
      ))}
    </div>
  );
}
