export default function Inicio({ ir }: { ir: (rol: string, p?: string) => void }) {
  const ejemplos = [
    { id: "EST-0003", texto: "Semestre 4, explorando, trabaja", nota: "Exploración: variedad y encuentros con expertos" },
    { id: "EST-0010", texto: "Semestre 6, quiere datos", nota: "Consolidación: cerrar la brecha con su perfil" },
    { id: "EST-0049", texto: "Semestre 7, pasó de cloud a datos", nota: "Cambio de interés: lo ganado se transfiere" },
    { id: "EST-0023", texto: "Semestre 9, con un diplomado", nota: "Perfil profesional exportable y ofertas compatibles" },
    { id: "EST-0032", texto: "Semestre 8, trabaja, hogar, 0 h libres", nota: "Carga ajustada: todo va al intersemestral" },
    { id: "EST-0001", texto: "Semestre 6, trabaja, 8 h/semana", nota: "Penaliza lo presencial y con horario fijo" },
  ];
  return (
    <div className="stack">
      <section className="card" style={{ background: "var(--ink)", color: "#fff", borderColor: "var(--ink)" }}>
        <h1 style={{ color: "#fff" }}>Kairo</h1>
        <p style={{ fontSize: "1.1rem", color: "#f2d3a2" }}>El momento justo para tu futuro profesional.</p>
        <p style={{ maxWidth: "60ch", opacity: 0.92 }}>
          Los griegos tenían dos palabras para el tiempo: <em>chronos</em>, el que pasa (los semestres), y <em>kairós</em>, el momento oportuno
          para actuar. Kairo conecta tu pensum, la oferta complementaria y lo que pide la industria en un mismo lenguaje de competencias, para que
          sepas qué hacer ahora, según tu etapa y el tiempo que de verdad tienes.
        </p>
        <div className="row">
          <button className="btn" style={{ background: "var(--accent)", color: "var(--ink)", borderColor: "var(--accent)" }} onClick={() => ir("estudiante", "EST-0010")}>
            Ver una ruta de estudiante
          </button>
          <button className="btn sec" onClick={() => ir("director")}>Ver el tablero del programa</button>
        </div>
      </section>

      <div className="grid-3">
        <section className="card">
          <h2>1. Un lenguaje común</h2>
          <p className="small">12 competencias (escala 0 a 3) describen lo que aporta cada asignatura, cada curso o certificación y lo que exige cada perfil.</p>
        </section>
        <section className="card">
          <h2>2. La industria define el perfil</h2>
          <p className="small">Lo que exige cada perfil sale de la frecuencia de cada habilidad en 152 ofertas laborales simuladas, no de una tabla fija.</p>
        </section>
        <section className="card">
          <h2>3. Recomendaciones que caben en tu vida</h2>
          <p className="small">Cada sugerencia explica por qué se recomienda y respeta tus horas, tu trabajo y tu modalidad.</p>
        </section>
      </div>

      <section className="card">
        <h2>Prueba con estos estudiantes simulados</h2>
        <div className="grid-3">
          {ejemplos.map((e) => (
            <button key={e.id} className="btn sec" style={{ flexDirection: "column", alignItems: "flex-start", textAlign: "left" }} onClick={() => ir("estudiante", e.id)}>
              <span>{e.id}: {e.texto}</span>
              <span className="tiny muted" style={{ fontWeight: 400 }}>{e.nota}</span>
            </button>
          ))}
        </div>
      </section>

      <section className="card">
        <h2>Una vista para cada actor</h2>
        <div className="grid-3 small">
          <p><strong>Estudiante:</strong> progreso, competencias, afinidad, brecha y qué hacer ahora.</p>
          <p><strong>Director:</strong> cobertura del pensum frente a la industria, intereses, disponibilidad y a quién apoyar.</p>
          <p><strong>Empresas:</strong> talento por competencias, solo con consentimiento y sin notas.</p>
          <p><strong>Academias:</strong> demanda proyectada de su catálogo y competencias sin oferta.</p>
          <p><strong>Expertos:</strong> interés proyectado en charlas, mentorías y retos.</p>
          <p><strong>Analítica:</strong> calidad de cada fuente y linaje de los datos.</p>
        </div>
      </section>
    </div>
  );
}
