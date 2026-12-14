// Inicio: qué es Kairo, cómo funciona y por dónde empezar la demo.
import { Icono } from "../components";

const EJEMPLOS = [
  { id: "EST-0003", sem: 4, titulo: "Explora sin presión", situacion: ["Trabaja", "Exploración"], nota: "Recibe variedad: charlas con expertos y cursos cortos para descubrir qué le gusta." },
  { id: "EST-0010", sem: 6, titulo: "Quiere ser analista de datos", situacion: ["Consolidación", "10 h/semana"], nota: "Ve cuánto le falta para su perfil y qué certificaciones cierran esa brecha." },
  { id: "EST-0049", sem: 7, titulo: "Cambió de cloud a datos", situacion: ["Cambio de interés"], nota: "No empieza de cero: Kairo le muestra qué competencias ya ganadas se transfieren." },
  { id: "EST-0023", sem: 9, titulo: "Está por graduarse", situacion: ["Diplomado", "Ofertas"], nota: "Tiene un perfil profesional exportable y ofertas de empleo compatibles." },
  { id: "EST-0032", sem: 8, titulo: "Trabaja y cuida su hogar", situacion: ["0 h libres", "Hogar"], nota: "Sin tiempo en el semestre: sus sugerencias pasan al periodo intersemestral." },
  { id: "EST-0001", sem: 6, titulo: "Trabaja, 8 h a la semana", situacion: ["Trabaja", "Virtual"], nota: "Kairo le baja prioridad a lo presencial y a lo que tiene horario fijo." },
];

const ACTORES = [
  { id: "estudiante", titulo: "Estudiante", pregunta: "¿Qué tan cerca estoy de mi perfil y qué hago ahora?" },
  { id: "director", titulo: "Director de programa", pregunta: "¿Qué cubre el pensum frente a la industria y a quién apoyar?" },
  { id: "empresas", titulo: "Empresas", pregunta: "¿Qué estudiantes tienen las competencias que busco?" },
  { id: "academias", titulo: "Academias y aliados", pregunta: "¿Qué de mi catálogo tiene demanda?" },
  { id: "expertos", titulo: "Expertos", pregunta: "¿Qué interés generan mis charlas y retos?" },
  { id: "admin", titulo: "Unidad de Analítica", pregunta: "¿Qué tan confiables son los datos?" },
];

export default function Inicio({ ir }: { ir: (rol: string, p?: string) => void }) {
  return (
    <div className="stack">
      <section className="hero" aria-labelledby="hero-t">
        <div>
          <div className="eyebrow">Universidad Católica Luis Amigó · Demo con datos simulados</div>
          <h1 id="hero-t">El <em>momento justo</em> para tu futuro profesional</h1>
          <p className="lead">
            Kairo une tu pensum, los cursos y certificaciones, y lo que pide la industria en un mismo idioma: las competencias.
            Así sabes qué tan cerca estás del perfil que quieres y qué hacer ahora, con el tiempo que de verdad tienes.
          </p>
          <div className="row">
            <button className="btn acento" onClick={() => ir("estudiante", "EST-0010")}>Ver una ruta de estudiante <Icono n="flecha" size={18} /></button>
            <button className="btn claro" onClick={() => ir("director")}>Ver el tablero del programa</button>
          </div>
        </div>
        <div className="hero-ilustracion">
          <LineaKairos />
        </div>
      </section>

      <div className="cita-tiempo">
        <div className="card">
          <div className="eyebrow">Chronos</div>
          <h3>El tiempo que pasa</h3>
          <p className="muted" style={{ margin: 0 }}>Los semestres avanzan al ritmo del plan de estudios, que cambia despacio porque depende de registros y lineamientos.</p>
        </div>
        <div className="card" style={{ background: "var(--accent-soft)", borderColor: "transparent" }}>
          <div className="eyebrow">Kairós</div>
          <h3>El momento oportuno para actuar</h3>
          <p style={{ margin: 0, color: "var(--accent-ink)" }}>Una charla, un curso o una certificación en el semestre indicado cierran la distancia con lo que pide la industria hoy.</p>
        </div>
      </div>

      <section aria-labelledby="como-t" className="stack-s">
        <div className="eyebrow">Cómo funciona</div>
        <h2 id="como-t" style={{ marginTop: "-0.4rem" }}>Tres ideas sostienen todo Kairo</h2>
        <div className="grid-3">
          <div className="card">
            <div className="paso-num">1</div>
            <h3>Un lenguaje común</h3>
            <p className="muted" style={{ margin: 0 }}>12 competencias, de 0 a 3, describen por igual lo que aporta cada materia, cada curso y lo que exige cada empleo.</p>
          </div>
          <div className="card">
            <div className="paso-num">2</div>
            <h3>La industria define el perfil</h3>
            <p className="muted" style={{ margin: 0 }}>Lo que exige cada perfil sale de 152 ofertas laborales simuladas: si una habilidad aparece mucho, pesa más.</p>
          </div>
          <div className="card">
            <div className="paso-num">3</div>
            <h3>Sugerencias que caben en tu vida</h3>
            <p className="muted" style={{ margin: 0 }}>Cada recomendación explica por qué aparece y respeta tus horas libres, tu trabajo y tu modalidad.</p>
          </div>
        </div>
      </section>

      <section aria-labelledby="ej-t" className="stack-s">
        <div className="eyebrow">Empieza por aquí</div>
        <h2 id="ej-t" style={{ marginTop: "-0.4rem" }}>Conoce la ruta de seis estudiantes simulados</h2>
        <p className="muted" style={{ marginTop: "-0.4rem" }}>Cada caso muestra una pregunta distinta del reto. Elige uno para ver su ruta.</p>
        <div className="grid-3">
          {EJEMPLOS.map((e) => (
            <button key={e.id} className="card clicable persona" onClick={() => ir("estudiante", e.id)} aria-label={`Ver la ruta de ${e.id}: ${e.titulo}`}>
              <div className="row" style={{ flexWrap: "nowrap", gap: "0.9rem" }}>
                <span className="sem-badge" aria-hidden="true"><span>{e.sem}<small>sem.</small></span></span>
                <div>
                  <h3 style={{ margin: 0 }}>{e.titulo}</h3>
                  <span className="tiny muted">{e.id}</span>
                </div>
              </div>
              <p className="muted" style={{ margin: 0 }}>{e.nota}</p>
              <div className="row">{e.situacion.map((s) => <span key={s} className="chip">{s}</span>)}</div>
              <span className="ir">Ver su ruta <Icono n="flecha" size={16} /></span>
            </button>
          ))}
        </div>
      </section>

      <section aria-labelledby="act-t" className="stack-s">
        <div className="eyebrow">Una vista para cada actor</div>
        <h2 id="act-t" style={{ marginTop: "-0.4rem" }}>Cada vista responde una sola pregunta</h2>
        <div className="grid-3">
          {ACTORES.map((a) => (
            <button key={a.id} className="card clicable actor" onClick={() => ir(a.id)}>
              <span className="icono"><Icono n={a.id} size={24} /></span>
              <h3 style={{ margin: 0 }}>{a.titulo}</h3>
              <p className="muted" style={{ margin: 0 }}>{a.pregunta}</p>
              <span className="ir">Abrir vista <Icono n="flecha" size={16} /></span>
            </button>
          ))}
        </div>
      </section>
    </div>
  );
}

/** Ilustración: los semestres (chronos) y los momentos oportunos (kairós) para actuar. */
function LineaKairos() {
  const x0 = 40, x1 = 540, y = 190;
  const xs = (s: number) => x0 + ((s - 0.5) / 10) * (x1 - x0);
  const momentos = [
    { s: 2, t: "Charla con", t2: "un experto", arriba: true },
    { s: 4, t: "Curso corto", t2: "de 20 h", arriba: false },
    { s: 6, t: "Certificación", t2: "de la industria", arriba: true },
    { s: 8, t: "Reto con", t2: "una empresa", arriba: false },
    { s: 9.6, t: "Práctica o", t2: "primer empleo", arriba: true },
  ];
  return (
    <svg className="grafico" viewBox="0 0 580 345" role="img" aria-label="Línea de tiempo: semestres 1 a 4 de exploración y 5 a 10 de consolidación, con momentos oportunos como charlas, cursos, certificaciones, retos y prácticas.">
      <rect x={x0} y={y - 16} width={xs(4.5) - x0} height="32" rx="16" fill="rgba(227,162,59,0.22)" />
      <rect x={xs(4.5)} y={y - 16} width={x1 - xs(4.5)} height="32" rx="16" fill="rgba(80,140,200,0.25)" />
      <text x={(x0 + xs(4.5)) / 2} y={y + 140} textAnchor="middle" fontSize="15" fontWeight="700" style={{ fill: "#f0c47a" }}>Exploración</text>
      <text x={(xs(4.5) + x1) / 2} y={y + 140} textAnchor="middle" fontSize="15" fontWeight="700" style={{ fill: "#9cc3e6" }}>Consolidación</text>
      {Array.from({ length: 10 }, (_, i) => i + 1).map((s) => (
        <g key={s}>
          <circle cx={xs(s)} cy={y} r="11" fill={s === 6 ? "#e3a23b" : "#24395a"} stroke="rgba(244,239,230,0.5)" strokeWidth="1.5" />
          <text x={xs(s)} y={y + 4.5} textAnchor="middle" fontSize="12" fontWeight="700" style={{ fill: s === 6 ? "#16263f" : "#f4efe6" }}>{s}</text>
        </g>
      ))}
      {momentos.map((m) => {
        const yy = m.arriba ? y - 92 : y + 82;
        return (
          <g key={m.s}>
            <line x1={xs(m.s)} y1={m.arriba ? yy + 30 : y + 14} x2={xs(m.s)} y2={m.arriba ? y - 14 : yy - 6} stroke="#e3a23b" strokeWidth="2" strokeDasharray="3 4" />
            <circle cx={xs(m.s)} cy={m.arriba ? yy + 30 : yy - 6} r="4.5" fill="#e3a23b" />
            <text x={xs(m.s)} y={m.arriba ? yy : yy + 16} textAnchor="middle" fontSize="14" fontWeight="650" style={{ fill: "#f4efe6" }}>{m.t}</text>
            <text x={xs(m.s)} y={m.arriba ? yy + 17 : yy + 33} textAnchor="middle" fontSize="13" style={{ fill: "#b9c3d3" }}>{m.t2}</text>
          </g>
        );
      })}
      <text x={x0} y="24" fontSize="13" fontWeight="700" letterSpacing="1.5" style={{ fill: "#e3a23b" }}>CHRONOS: SEMESTRES · KAIRÓS: MOMENTOS PARA ACTUAR</text>
    </svg>
  );
}
