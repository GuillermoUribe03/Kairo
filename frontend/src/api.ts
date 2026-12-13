// Cliente de datos con dos fuentes (ADR-0003):
// 1. API en vivo (/api/...), si responde.
// 2. Snapshot JSON precalculado por el mismo motor (snapshot/...), si no.
import { useEffect, useState } from "react";

export type Fuente = "api" | "snapshot";
// En GitHub Pages (vite build --mode pages) no hay backend: se usa el snapshot directamente.
const MODO = (import.meta.env.VITE_DATA_MODE as string | undefined) ?? (import.meta.env.MODE === "pages" ? "snapshot" : "auto");
const BASE = import.meta.env.BASE_URL;
let apiCaida = MODO === "snapshot";
const oyentes = new Set<(f: Fuente) => void>();
let ultimaFuente: Fuente = apiCaida ? "snapshot" : "api";

function avisar(f: Fuente) {
  ultimaFuente = f;
  oyentes.forEach((fn) => fn(f));
}

async function json<T>(url: string, ms: number): Promise<T> {
  const ctrl = new AbortController();
  const t = setTimeout(() => ctrl.abort(), ms);
  try {
    const r = await fetch(url, { signal: ctrl.signal });
    if (!r.ok) throw new Error(`HTTP ${r.status}`);
    const tipo = r.headers.get("content-type") ?? "";
    if (!tipo.includes("json")) throw new Error("respuesta no JSON");
    return (await r.json()) as T;
  } finally {
    clearTimeout(t);
  }
}

export async function obtener<T>(rutaApi: string, rutaSnapshot: string): Promise<{ datos: T; fuente: Fuente }> {
  if (!apiCaida) {
    try {
      const datos = await json<T>(`/api${rutaApi}`, 4000);
      avisar("api");
      return { datos, fuente: "api" };
    } catch {
      apiCaida = true; // a partir de aquí, se usa el snapshot
    }
  }
  const datos = await json<T>(`${BASE}snapshot/${rutaSnapshot}`, 10000);
  avisar("snapshot");
  return { datos, fuente: "snapshot" };
}

export function useFuente(): Fuente {
  const [f, setF] = useState<Fuente>(ultimaFuente);
  useEffect(() => {
    oyentes.add(setF);
    return () => {
      oyentes.delete(setF);
    };
  }, []);
  return f;
}

export type Estado<T> = { cargando: boolean; error: string | null; datos: T | null; fuente: Fuente | null };

export function useDatos<T>(rutaApi: string | null, rutaSnapshot: string): Estado<T> & { recargar: () => void } {
  const [estado, setEstado] = useState<Estado<T>>({ cargando: true, error: null, datos: null, fuente: null });
  const [n, setN] = useState(0);
  useEffect(() => {
    if (rutaApi === null) return;
    let vivo = true;
    setEstado((e) => ({ ...e, cargando: true, error: null }));
    obtener<T>(rutaApi, rutaSnapshot)
      .then(({ datos, fuente }) => vivo && setEstado({ cargando: false, error: null, datos, fuente }))
      .catch((err: Error) => vivo && setEstado({ cargando: false, error: err.message, datos: null, fuente: null }));
    return () => {
      vivo = false;
    };
  }, [rutaApi, rutaSnapshot, n]);
  return { ...estado, recargar: () => setN((x) => x + 1) };
}
