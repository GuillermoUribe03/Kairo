// Componentes reutilizables y accesibles (SVG propio, sin librerías de gráficas: ADR-0001).
import type { ReactNode } from "react";
import { COLOR_PERFIL } from "./types";

export function Tarjeta({ titulo, pregunta, children, className = "", id, accion }: { titulo?: string; pregunta?: string; children: ReactNode; className?: string; id?: string; accion?: ReactNode }) {
  return (
    <section className={`card ${className}`} id={id} aria-labelledby={titulo && id ? `${id}-t` : undefined}>
      {(titulo || accion) && (
        <div className="row" style={{ marginBottom: "0.5rem" }}>
          <div>
            {pregunta && <div className="pregunta">{pregunta}</div>}
            {titulo && <h2 id={id ? `${id}-t` : undefined} style={{ margin: 0 }}>{titulo}</h2>}
          </div>
          {accion && <div className="right">{accion}</div>}
        </div>
      )}
      {children}
    </section>
  );
}

export function Kpi({ valor, etiqueta, ayuda }: { valor: ReactNode; etiqueta: string; ayuda?: string }) {
  return (
    <div className="card kpi" title={ayuda}>
      <span className="valor">{valor}</span>
      <span className="etq">{etiqueta}</span>
    </div>
  );
}

export function Barra({ etiqueta, valor, max = 1, marca, color = "var(--ink)", texto, titulo }: { etiqueta: ReactNode; valor: number; max?: number; marca?: number | null; color?: string; texto?: string; titulo?: string }) {
  const ancho = Math.max(0, Math.min(100, (valor / max) * 100));
  return (
    <div className="barra" title={titulo}>
      <span>{etiqueta}</span>
      <div className="pista" role="img" aria-label={`${typeof etiqueta === "string" ? etiqueta : ""}: ${texto ?? valor}${marca != null ? `, referencia ${marca}` : ""}`}>
        <div className="relleno" style={{ width: `${ancho}%`, background: color }} />
        {marca != null && marca > 0 && <div className="marca" style={{ left: `calc(${Math.min(100, (marca / max) * 100)}% - 1px)` }} />}
      </div>
      <span className="val">{texto ?? valor}</span>
    </div>
  );
}

export function Medidor({ valor, etiqueta, color = "var(--ink)" }: { valor: number; etiqueta: string; color?: string }) {
  const r = 34;
  const c = 2 * Math.PI * r;
  return (
    <svg width="88" height="88" viewBox="0 0 88 88" role="img" aria-label={`${etiqueta}: ${Math.round(valor * 100)} %`}>
      <circle cx="44" cy="44" r={r} fill="none" stroke="#eceae4" strokeWidth="10" />
      <circle cx="44" cy="44" r={r} fill="none" stroke={color} strokeWidth="10" strokeLinecap="round" strokeDasharray={`${c * valor} ${c}`} transform="rotate(-90 44 44)" />
      <text x="44" y="49" textAnchor="middle" fontSize="16" fontWeight="700" fill="var(--ink)">{Math.round(valor * 100)}%</text>
    </svg>
  );
}

export function PuntoPerfil({ perfil }: { perfil: string | null }) {
  return <span className="dot" style={{ background: COLOR_PERFIL[perfil ?? "SIN_DEFINIR"] }} aria-hidden="true" />;
}

export function Cargando({ texto = "Cargando…" }: { texto?: string }) {
  return (
    <div role="status" aria-live="polite" className="stack">
      <span className="sr-only">{texto}</span>
      <div className="esqueleto" />
      <div className="esqueleto" style={{ minHeight: "12rem" }} />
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
  return <div className="estado small">{children}</div>;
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
