import { useEffect, useState } from "react";
import { useFuente } from "./api";
import Estudiante from "./views/Estudiante";
import Director from "./views/Director";
import Empresas from "./views/Empresas";
import Academias from "./views/Academias";
import Expertos from "./views/Expertos";
import Admin from "./views/Admin";
import Inicio from "./views/Inicio";
import { Icono } from "./components";

// Selector de rol para la demo, sin autenticación real (B8, B11).
const ROLES = [
  { id: "inicio", texto: "Inicio", corto: "Inicio" },
  { id: "estudiante", texto: "Estudiante", corto: "Estudiante" },
  { id: "director", texto: "Director de programa", corto: "Director" },
  { id: "empresas", texto: "Empresas y reclutadores", corto: "Empresas" },
  { id: "academias", texto: "Academias y aliados", corto: "Academias" },
  { id: "expertos", texto: "Expertos", corto: "Expertos" },
  { id: "admin", texto: "Unidad de Analítica (admin)", corto: "Datos" },
] as const;
type Rol = (typeof ROLES)[number]["id"];

function leerHash(): { rol: Rol; param: string | null } {
  const [, rol, param] = window.location.hash.split("/");
  const valido = ROLES.some((r) => r.id === rol) ? (rol as Rol) : "inicio";
  return { rol: valido, param: param ? decodeURIComponent(param) : null };
}

export default function App() {
  const [{ rol, param }, setRuta] = useState(leerHash);
  const fuente = useFuente();

  useEffect(() => {
    const f = () => setRuta(leerHash());
    window.addEventListener("hashchange", f);
    return () => window.removeEventListener("hashchange", f);
  }, []);

  useEffect(() => {
    const nombre = ROLES.find((r) => r.id === rol)?.texto ?? "";
    document.title = rol === "inicio" ? "Kairo: el momento justo para tu futuro profesional" : `${nombre} · Kairo`;
    window.scrollTo(0, 0);
  }, [rol]);

  const ir = (r: string, p?: string) => {
    window.location.hash = `#/${r}${p ? `/${encodeURIComponent(p)}` : ""}`;
  };

  return (
    <>
      <a className="skip" href="#contenido">Saltar al contenido</a>
      <header className="header">
        <div className="header-inner">
          <a className="brand" href="#/inicio" aria-label="Kairo, ir al inicio">
            <svg width="30" height="30" viewBox="0 0 32 32" aria-hidden="true">
              <circle cx="16" cy="16" r="14" fill="none" stroke="#f4efe6" strokeWidth="2.5" />
              <path d="M16 7v9l6 4" stroke="#e3a23b" strokeWidth="3" fill="none" strokeLinecap="round" />
            </svg>
            Kairo <small>el momento justo para tu futuro profesional</small>
          </a>
          <span className="spacer" />
          <nav className="nav" aria-label="Ver Kairo como">
            {ROLES.map((r) => (
              <a key={r.id} href={`#/${r.id}`} aria-current={rol === r.id ? "page" : undefined} title={r.texto}>
                <Icono n={r.id} size={18} />{r.corto}
              </a>
            ))}
          </nav>
          <span className={`badge-fuente ${fuente}`} title={fuente === "api" ? "Datos calculados en vivo por la API" : "Datos del snapshot precalculado por el mismo motor"}>
            {fuente === "api" ? "En vivo" : "Snapshot"}
          </span>
        </div>
      </header>
      <div className="aviso-sim" role="note">Demo con datos simulados: no representan personas, notas ni empresas reales.</div>
      <main id="contenido" tabIndex={-1}>
        {rol === "inicio" && <Inicio ir={ir} />}
        {rol === "estudiante" && <Estudiante id={param} onCambiar={(id) => ir("estudiante", id)} />}
        {rol === "director" && <Director verEstudiante={(id) => ir("estudiante", id)} />}
        {rol === "empresas" && <Empresas />}
        {rol === "academias" && <Academias />}
        {rol === "expertos" && <Expertos />}
        {rol === "admin" && <Admin />}
      </main>
      <footer>
        Kairo · Reto técnico de la Unidad de Estrategia del Dato y Analítica, Universidad Católica Luis Amigó. Datos simulados con fines
        de demostración. Tratamiento de datos alineado con la Ley 1581 de 2012 (Habeas Data): IDs seudonimizados y consentimiento para compartir perfiles.
      </footer>
    </>
  );
}
