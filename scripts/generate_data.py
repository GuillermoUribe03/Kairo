"""Generador reproducible de las fuentes simuladas de Kairo.

TODOS LOS DATOS SON SIMULADOS. No hay personas, notas ni empresas reales.
Los nombres de certificaciones son públicos y sus duraciones son APROXIMADAS.

Cada fuente se guarda en ``data/sources/<fuente>.json`` con su propio formato
y con problemas de calidad introducidos a propósito (ver docs/05-datos-y-fuentes.md).

Uso:  python scripts/generate_data.py [--seed 42]
"""

from __future__ import annotations

import argparse
import json
import random
from datetime import date, timedelta
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "data" / "sources"
FECHA_CORTE = date(2026, 12, 13)
"""Fecha de corte fija: solo se acredita lo ocurrido antes de ella (reproducible)."""
PERIODO_ACTUAL = "2026-2"
AVISO = "DATOS SIMULADOS con fines de demostración (Kairo). No representan personas ni registros reales."

# ---------------------------------------------------------------------------
# 1. Taxonomía de competencias (referencia, sin problemas de calidad)
# ---------------------------------------------------------------------------
COMPETENCIAS = [
    ("PROG", "Programación", "Escribir y depurar programas", ["python", "java", "c#", "programación", "algoritmos", "poo", "programacion orientada a objetos", "go"]),
    ("BD", "Bases de datos", "Modelar y consultar datos", ["sql", "bases de datos", "postgresql", "mysql", "modelado de datos", "nosql", "mongodb"]),
    ("EST", "Estadística y análisis", "Analizar datos con métodos estadísticos", ["estadística", "análisis de datos", "excel avanzado", "pandas", "r", "probabilidad"]),
    ("ML", "Machine learning", "Construir modelos predictivos", ["machine learning", "aprendizaje automático", "scikit-learn", "deep learning", "inteligencia artificial", "ia generativa"]),
    ("WEB", "Desarrollo web", "Construir aplicaciones web", ["javascript", "react", "html", "css", "desarrollo web", "typescript", "node.js", "angular"]),
    ("RED", "Redes", "Diseñar y operar redes", ["redes", "tcp/ip", "ccna", "enrutamiento", "networking"]),
    ("SEG", "Seguridad", "Proteger sistemas e información", ["ciberseguridad", "seguridad informática", "pentesting", "siem", "iso 27001", "hacking ético"]),
    ("NUBE", "Nube", "Desplegar y operar servicios en la nube", ["aws", "azure", "google cloud", "nube", "cloud computing", "kubernetes", "docker", "terraform"]),
    ("ISW", "Ingeniería de software y ágil", "Construir software con métodos y calidad", ["scrum", "git", "pruebas unitarias", "metodologías ágiles", "ci/cd", "arquitectura de software", "devops"]),
    ("BI", "Visualización y BI", "Comunicar datos con tableros", ["power bi", "tableau", "visualización de datos", "dashboards", "inteligencia de negocios"]),
    ("COM", "Comunicación", "Comunicar ideas con claridad", ["comunicación asertiva", "inglés", "presentaciones", "trabajo en equipo", "escritura técnica"]),
    ("GP", "Gestión de proyectos", "Planear y coordinar proyectos", ["gestión de proyectos", "pmp", "planeación", "liderazgo", "jira"]),
]

PERFILES = [
    ("DATOS", "Analista o científico de datos"),
    ("SOFT", "Desarrollador de software"),
    ("CIBER", "Especialista en ciberseguridad"),
    ("CLOUD", "Ingeniero cloud y DevOps"),
]

# Enlace con ESCO v1.2.0 (Comisión Europea). Verificado contra la API oficial el 2026-12-14 (ADR-0008).
# Correspondencia aproximada: cada competencia de Kairo agrupa uno o dos conceptos ESCO.
ESCO_BASE = "http://data.europa.eu/esco/"
ESCO_COMPETENCIAS = {
    "PROG": [("skill/21d2f96d-35f7-4e3f-9745-c533d2dd6e97", "programación informática", "conocimiento")],
    "BD": [("skill/43ae58b9-5e56-4524-b45a-b422777a0576", "base de datos", "conocimiento"), ("skill/598de5b0-5b58-4ea7-8058-a4bc4d18c742", "SQL", "conocimiento")],
    "EST": [("skill/7ee4c2ea-b349-4bd2-81a3-ec31475d4833", "estadística", "conocimiento"), ("skill/2b92a5b2-6758-4ee3-9fb4-b6387a55cc8f", "realizar un análisis de datos", "capacidad")],
    "ML": [("skill/3a2d5b45-56e4-4f5a-a55a-4a4a65afdc43", "aprendizaje automático", "conocimiento")],
    "WEB": [("skill/69bbd53f-fbb0-4476-b4b2-ef7844464e28", "programación web", "conocimiento")],
    "RED": [("skill/02058de6-4b98-449f-8a45-8588b0eb2446", "ingeniería de redes", "conocimiento"), ("skill/6e4f75b4-c60f-4623-a9ba-760c8245753b", "protocolos de comunicación de las TIC", "conocimiento")],
    "SEG": [("skill/8088750d-8388-4170-a76f-48354c469c44", "ciberseguridad", "conocimiento")],
    "NUBE": [("skill/bd14968e-e409-45af-b362-3495ed7b10e0", "tecnologías en la nube", "conocimiento")],
    "ISW": [("skill/dba46f87-0831-49cd-a1c7-340a653c0221", "metodología ágil de desarrollo de software", "conocimiento"), ("skill/f0de4973-0a70-4644-8fd4-3a97080476f4", "DevOps", "conocimiento")],
    "BI": [("skill/143769cb-b61e-47d8-a61e-eedfbec1016c", "inteligencia empresarial", "conocimiento"), ("skill/c3e36d05-8ae8-447f-bb2b-6f9409f85389", "proporcionar presentaciones visuales de datos", "capacidad")],
    "COM": [("skill/15d76317-c71a-4fa2-aadc-2ecc34e627b7", "comunicación", "conocimiento")],
    "GP": [("skill/7111b95d-0ce3-441a-9d92-4c75d05c4388", "gestión de proyectos", "conocimiento")],
}
ESCO_PERFILES = {
    "DATOS": [("occupation/258e46f9-0075-4a2e-adae-1ff0477e0f30", "científico de datos/científica de datos", "2511.4"), ("occupation/d3edb8f8-3a06-47a0-8fb9-9b212c006aa2", "analista de datos", "2511.3")],
    "SOFT": [("occupation/f2b15a0e-e65a-438a-affb-29b9d50b77d1", "desarrollador de software/desarrolladora de software", "2512.4")],
    "CIBER": [("occupation/0464b062-cea6-4164-b10d-956c61956ae7", "administrador de seguridad de TIC/administradora de seguridad de TIC", "2529.6"), ("occupation/76ef0a87-6afe-4560-b5d0-9a086abe45c5", "hacker ético/hacker ética", "2529.4")],
    "CLOUD": [("occupation/349ee6f6-c295-4c38-9b98-48765b55280e", "ingeniero de sistemas en la nube/ingeniera de sistemas en la nube", "2512.1"), ("occupation/cc867bee-ab5c-427f-9244-f7a204d9574b", "ingeniero de DevOps en la nube/ingeniera de DevOps en la nube", "2512.7")],
}

# Probabilidad de que una oferta de cada perfil pida cada competencia.
# El motor NO usa esta tabla: deriva los requisitos contando las ofertas generadas.
DEMANDA = {
    "DATOS": {"PROG": 0.85, "BD": 0.85, "EST": 0.9, "ML": 0.55, "BI": 0.7, "COM": 0.45, "NUBE": 0.25, "ISW": 0.15, "GP": 0.15},
    "SOFT": {"PROG": 0.95, "WEB": 0.75, "BD": 0.65, "ISW": 0.8, "NUBE": 0.35, "COM": 0.4, "SEG": 0.15, "GP": 0.15},
    "CIBER": {"SEG": 0.95, "RED": 0.85, "NUBE": 0.45, "PROG": 0.4, "COM": 0.45, "GP": 0.25, "BD": 0.2, "ISW": 0.15},
    "CLOUD": {"NUBE": 0.95, "ISW": 0.7, "RED": 0.6, "PROG": 0.6, "SEG": 0.4, "BD": 0.3, "COM": 0.35, "GP": 0.2},
}

# Variantes "sucias" de cómo escriben las empresas una misma habilidad.
VARIANTES = {
    "python": ["Python", "python", "Python 3", "programación en Python", "PYTHON (deseable)", "Pyhton"],
    "java": ["Java", "java 17", "Java SE"],
    "sql": ["SQL", "sql", "Consultas SQL", "SQL Server", "manejo de SQL"],
    "postgresql": ["PostgreSQL", "Postgres", "postgresql"],
    "estadística": ["Estadística", "estadistica", "conocimientos en estadística"],
    "análisis de datos": ["Análisis de datos", "analisis de datos", "Data analysis"],
    "machine learning": ["Machine Learning", "ML", "machine-learning", "Aprendizaje automático"],
    "power bi": ["Power BI", "PowerBI", "power bi", "MS Power BI"],
    "javascript": ["JavaScript", "javascript", "JS", "Javascript ES6"],
    "react": ["React", "React.js", "reactjs"],
    "redes": ["Redes", "redes de datos", "Networking"],
    "ccna": ["CCNA", "Cisco CCNA"],
    "ciberseguridad": ["Ciberseguridad", "ciber seguridad", "Cybersecurity", "seguridad informatica"],
    "aws": ["AWS", "Amazon Web Services", "aws"],
    "azure": ["Azure", "Microsoft Azure"],
    "docker": ["Docker", "docker", "contenedores Docker"],
    "kubernetes": ["Kubernetes", "K8s"],
    "scrum": ["Scrum", "SCRUM", "metodología scrum"],
    "git": ["Git", "git/GitHub", "control de versiones Git"],
    "inglés": ["Inglés B1", "inglés intermedio", "English B2"],
    "comunicación asertiva": ["Comunicación asertiva", "buena comunicación"],
    "gestión de proyectos": ["Gestión de proyectos", "gestion de proyectos", "Project management"],
}

# ---------------------------------------------------------------------------
# 2. Pensum ILUSTRATIVO de Ingeniería de Sistemas (simulado)
#    (semestre, código, nombre, créditos, aportes por competencia)
# ---------------------------------------------------------------------------
PENSUM = [
    (1, "IS-101", "Fundamentos de programación", 4, {"PROG": 0.5}),
    (1, "IS-102", "Cálculo diferencial", 4, {"EST": 0.25}),
    (1, "IS-103", "Introducción a la ingeniería de sistemas", 2, {"GP": 0.25, "COM": 0.25}),
    (1, "IS-104", "Lectoescritura académica", 2, {"COM": 0.5}),
    (1, "IS-105", "Matemáticas discretas", 3, {"PROG": 0.25}),
    (2, "IS-201", "Programación orientada a objetos", 4, {"PROG": 0.5, "ISW": 0.25}),
    (2, "IS-202", "Cálculo integral", 4, {"EST": 0.25}),
    (2, "IS-203", "Álgebra lineal", 3, {"EST": 0.25}),
    (2, "IS-204", "Arquitectura de computadores", 3, {"RED": 0.25}),
    (2, "IS-205", "Ética y humanismo", 2, {"COM": 0.25}),
    (3, "IS-301", "Estructuras de datos", 4, {"PROG": 0.5}),
    (3, "IS-302", "Bases de datos I", 4, {"BD": 0.75}),
    (3, "IS-303", "Probabilidad y estadística", 3, {"EST": 0.5}),
    (3, "IS-304", "Física mecánica", 3, {}),
    (3, "IS-305", "Comunicación oral y escrita", 2, {"COM": 0.25}),
    (4, "IS-401", "Bases de datos II", 4, {"BD": 0.75}),
    (4, "IS-402", "Desarrollo web I", 4, {"WEB": 0.75, "PROG": 0.25}),
    (4, "IS-403", "Sistemas operativos", 3, {"RED": 0.25, "NUBE": 0.25}),
    (4, "IS-404", "Estadística inferencial", 3, {"EST": 0.5}),
    (4, "IS-405", "Ingeniería de requisitos", 3, {"ISW": 0.5}),
    (5, "IS-501", "Ingeniería de software I", 4, {"ISW": 0.5, "PROG": 0.25}),
    (5, "IS-502", "Redes de computadores I", 4, {"RED": 0.75}),
    (5, "IS-503", "Desarrollo web II", 4, {"WEB": 0.75}),
    (5, "IS-504", "Investigación de operaciones", 3, {"EST": 0.25}),
    (5, "IS-505", "Electiva complementaria I", 2, {}),
    (6, "IS-601", "Ingeniería de software II", 4, {"ISW": 0.5}),
    (6, "IS-602", "Redes de computadores II", 4, {"RED": 0.5, "SEG": 0.25}),
    (6, "IS-603", "Inteligencia artificial", 4, {"ML": 0.5, "PROG": 0.25}),
    (6, "IS-604", "Gestión de proyectos", 3, {"GP": 0.5}),
    (6, "IS-605", "Electiva complementaria II", 2, {}),
    (7, "IS-701", "Seguridad informática", 4, {"SEG": 0.5}),
    (7, "IS-702", "Bodegas de datos", 4, {"BD": 0.5, "BI": 0.5}),
    (7, "IS-703", "Computación en la nube", 3, {"NUBE": 0.5}),
    (7, "IS-704", "Metodologías ágiles", 3, {"ISW": 0.5, "GP": 0.25}),
    (7, "IS-705", "Emprendimiento", 2, {"COM": 0.25, "GP": 0.25}),
    (8, "IS-801", "Arquitectura de software", 4, {"ISW": 0.25, "PROG": 0.25}),
    (8, "IS-802", "Auditoría de sistemas", 3, {"SEG": 0.25, "GP": 0.25}),
    (8, "IS-803", "Electiva profesional I", 3, {}),
    (8, "IS-804", "Proyecto de grado I", 3, {"COM": 0.25, "GP": 0.25}),
    (9, "IS-901", "Gerencia de TI", 3, {"GP": 0.25}),
    (9, "IS-902", "Proyecto de grado II", 4, {"COM": 0.25, "ISW": 0.25}),
    (9, "IS-903", "Electiva profesional II", 3, {}),
    (10, "IS-1001", "Práctica profesional", 8, {"COM": 0.5, "ISW": 0.25, "PROG": 0.25}),
    (10, "IS-1002", "Seminario de grado", 2, {"COM": 0.25}),
]

# ---------------------------------------------------------------------------
# 3. Oferta formativa (cursos, diplomados, certificaciones)
#    Nombres públicos de certificaciones; duraciones APROXIMADAS.
#    (id, nombre, proveedor, tipo, duración texto, h/semana o None, modalidad, horario_fijo, costo COP, competencias)
# ---------------------------------------------------------------------------
OFERTA = [
    ("OF-01", "Google Data Analytics Professional Certificate", "Google (Coursera)", "certificacion", "6 meses", 10, "virtual", False, 0, ["Análisis de datos", "SQL", "visualización de datos"]),
    ("OF-02", "AWS Certified Cloud Practitioner (preparación)", "AWS Academy", "certificacion", "40 horas", 5, "virtual", False, 0, ["nube"]),
    ("OF-03", "Microsoft Azure Fundamentals AZ-900", "Microsoft Learn", "certificacion", "4 semanas", 4, "virtual", False, 0, ["Nube"]),
    ("OF-04", "Microsoft Power BI Data Analyst PL-300", "Microsoft Learn", "certificacion", "2 meses", 6, "virtual", False, 0, ["Visualización y BI", "bases de datos"]),
    ("OF-05", "Cisco CCNA: Introducción a redes", "Cisco Networking Academy", "certificacion", "70 horas", 6, "hibrida", True, 0, ["redes"]),
    ("OF-06", "Cisco CyberOps Associate", "Cisco Networking Academy", "certificacion", "3 meses", 6, "virtual", False, 0, ["Seguridad", "redes"]),
    ("OF-07", "Google Cybersecurity Professional Certificate", "Google (Coursera)", "certificacion", "6 meses", 7, "virtual", False, 0, ["seguridad", "Redes"]),
    ("OF-08", "Microsoft Azure AI Fundamentals AI-900", "Microsoft Learn", "certificacion", "20 horas", 4, "virtual", False, 0, ["machine learning", "nube"]),
    ("OF-09", "Scrum Foundation Professional Certificate (SFPC)", "CertiProf", "certificacion", "16 horas", None, "virtual", False, 0, ["Ingeniería de software y ágil", "gestión de proyectos"]),
    ("OF-10", "IBM Data Science Professional Certificate", "IBM (Coursera)", "certificacion", "5 meses", 8, "virtual", False, 0, ["machine learning", "Programación", "estadística"]),
    ("OF-11", "AWS Certified Solutions Architect Associate (preparación)", "AWS Academy", "certificacion", "3 meses", 8, "virtual", False, 0, ["nube", "redes", "seguridad"]),
    ("OF-12", "Meta Front-End Developer Professional Certificate", "Meta (Coursera)", "certificacion", "7 meses", 7, "virtual", False, 0, ["desarrollo web", "programación"]),
    ("OF-13", "Curso de Python para análisis de datos", "Academia aliada (simulada)", "curso", "32 horas", 4, "virtual", False, 150000, ["programación", "Estadística y análisis"]),
    ("OF-14", "Curso de SQL práctico", "Academia aliada (simulada)", "curso", "4 semanas", 5, "virtual", False, 120000, ["bases de datos"]),
    ("OF-15", "Curso de Git y GitHub", "Santander Open Academy (nombre ilustrativo)", "curso", "12 horas", None, "virtual", False, 0, ["Ingeniería de software y ágil"]),
    ("OF-16", "Curso de React desde cero", "Academia aliada (simulada)", "curso", "6 semanas", 5, "virtual", False, 180000, ["desarrollo web"]),
    ("OF-17", "Curso de Docker y contenedores", "Academia aliada (simulada)", "curso", "20 horas", 5, "virtual", False, 160000, ["Nube", "ingeniería de software y ágil"]),
    ("OF-18", "Curso de Linux para administradores", "Unidad de Extensión (simulada)", "curso", "1 mes", 6, "presencial", True, 200000, ["redes", "nube"]),
    ("OF-19", "Curso de hacking ético introductorio", "Academia aliada (simulada)", "curso", "30 horas", 5, "hibrida", True, 250000, ["seguridad"]),
    ("OF-20", "Curso de estadística aplicada con R", "Unidad de Extensión (simulada)", "curso", "5 semanas", 4, "presencial", True, 150000, ["estadística"]),
    ("OF-21", "Curso de comunicación efectiva en equipos técnicos", "Unidad de Extensión (simulada)", "curso", "10 horas", None, "virtual", False, 0, ["comunicación"]),
    ("OF-22", "Curso de inglés técnico para TI", "Santander Open Academy (nombre ilustrativo)", "curso", "2 meses", 3, "virtual", False, 0, ["Comunicación"]),
    ("OF-23", "Curso de introducción a la ciencia de datos", "Santander Open Academy (nombre ilustrativo)", "curso", "15 horas", None, "virtual", False, 0, ["Estadística y análisis", "machine learning"]),
    ("OF-24", "Curso de JavaScript moderno", "Academia aliada (simulada)", "curso", "24 horas", 4, "virtual", False, 140000, ["desarrollo web", "programación"]),
    ("OF-25", "Curso de Terraform e infraestructura como código", "Academia aliada (simulada)", "curso", "3 semanas", 6, "virtual", False, 220000, ["nube", "Ingeniería de software y ágil"]),
    ("OF-26", "Curso de Power BI básico", "Unidad de Extensión (simulada)", "curso", "16 horas", 4, "hibrida", True, 100000, ["visualización y bi"]),
    ("OF-27", "Curso de gestión ágil de proyectos con Jira", "Academia aliada (simulada)", "curso", "12 horas", None, "virtual", False, 90000, ["gestión de proyectos"]),
    ("OF-28", "Diplomado en analítica de datos", "Unidad de Extensión (simulada)", "diplomado", "120 horas", 8, "hibrida", True, 1800000, ["estadística y análisis", "Bases de datos", "visualización y BI"]),
    ("OF-29", "Diplomado en ciberseguridad", "Unidad de Extensión (simulada)", "diplomado", "4 meses", 8, "presencial", True, 2200000, ["seguridad", "redes"]),
    ("OF-30", "Diplomado en desarrollo full stack", "Unidad de Extensión (simulada)", "diplomado", "160 horas", 10, "virtual", True, 2000000, ["desarrollo web", "programación", "bases de datos"]),
    ("OF-31", "Diplomado en DevOps y nube", "Unidad de Extensión (simulada)", "diplomado", "3 meses", 8, "virtual", True, 2100000, ["nube", "ingeniería de software y ágil"]),
    ("OF-32", "Diplomado en inteligencia artificial aplicada", "Unidad de Extensión (simulada)", "diplomado", "5 meses", 8, "hibrida", True, 2400000, ["machine learning", "programación"]),
    ("OF-33", "Diplomado en gerencia de proyectos de TI", "Unidad de Extensión (simulada)", "diplomado", "100 horas", 6, "presencial", True, 1600000, ["gestión de proyectos", "comunicación"]),
]

TEMAS_EVENTOS = [
    # (tipo, tema, competencias, horas, semanas, modalidad, horario_fijo)
    ("charla", "Cómo se trabaja con datos en una fintech", ["análisis de datos", "machine learning"], 2, 1, "virtual", True),
    ("charla", "Un día como desarrollador backend", ["programación", "ingeniería de software y ágil"], 2, 1, "virtual", True),
    ("charla", "Ciberseguridad en el sector salud", ["seguridad"], 2, 1, "presencial", True),
    ("charla", "De soporte técnico a ingeniero cloud", ["nube", "redes"], 2, 1, "virtual", True),
    ("charla", "IA generativa en la industria: mitos y realidades", ["machine learning"], 2, 1, "hibrida", True),
    ("charla", "Diseño de tableros que la gerencia sí lee", ["visualización y bi", "comunicación"], 2, 1, "virtual", True),
    ("charla", "Front-end moderno: lo que piden las empresas", ["desarrollo web"], 2, 1, "virtual", True),
    ("charla", "Cómo es un equipo ágil por dentro", ["ingeniería de software y ágil", "gestión de proyectos"], 2, 1, "presencial", True),
    ("charla", "Redes que no se caen: experiencias de un operador", ["redes"], 2, 1, "virtual", True),
    ("charla", "Hoja de vida y LinkedIn para perfiles TI", ["comunicación"], 2, 1, "virtual", True),
    ("mentoria", "Mentoría: primeros pasos en ciencia de datos", ["estadística y análisis", "programación"], 6, 3, "virtual", False),
    ("mentoria", "Mentoría: preparar una entrevista técnica", ["programación", "comunicación"], 4, 2, "virtual", False),
    ("mentoria", "Mentoría: ruta hacia ciberseguridad", ["seguridad", "redes"], 6, 3, "virtual", False),
    ("mentoria", "Mentoría: certificarse en nube", ["nube"], 6, 3, "virtual", False),
    ("reto", "Reto: tablero de deserción estudiantil", ["visualización y bi", "estadística y análisis", "bases de datos"], 40, 4, "hibrida", False),
    ("reto", "Reto: API para reservas de laboratorios", ["programación", "desarrollo web", "bases de datos"], 48, 6, "virtual", False),
    ("reto", "Reto: análisis de vulnerabilidades de una app", ["seguridad", "redes"], 32, 4, "presencial", True),
    ("reto", "Reto: migrar un servicio a contenedores", ["nube", "ingeniería de software y ágil"], 40, 5, "virtual", False),
    ("reto", "Reto: modelo de predicción de demanda", ["machine learning", "estadística y análisis"], 48, 6, "virtual", False),
    ("reto", "Reto: tablero de proyectos de extensión", ["gestión de proyectos", "visualización y bi"], 24, 3, "hibrida", False),
]

SECTORES = ["fintech", "salud", "retail", "educación", "manufactura", "telecomunicaciones", "gobierno", "logística"]
CIUDADES = ["Medellín", "Medellín", "Medellín", "Bogotá", "Remoto", "Envigado", "Itagüí"]
NIVELES = ["practicante", "practicante", "junior", "junior", "semi-senior"]
CARGOS = {
    "DATOS": ["Analista de datos", "Practicante de analítica", "Científico de datos junior", "Analista BI"],
    "SOFT": ["Desarrollador backend", "Desarrollador full stack", "Practicante de desarrollo", "Desarrollador front-end"],
    "CIBER": ["Analista SOC", "Practicante de ciberseguridad", "Analista de seguridad", "Auditor de TI junior"],
    "CLOUD": ["Ingeniero DevOps junior", "Practicante cloud", "Administrador de infraestructura", "Ingeniero de plataformas"],
}
EMPRESAS = [f"Empresa simulada {i:02d}" for i in range(1, 31)]

INTERESES_TEXTO = {
    "DATOS": ["Ciencia de datos", "datos", "análisis de datos", "me gusta el análisis de datos y la IA", "Data science", "inteligencia artificial", "BI"],
    "SOFT": ["Desarrollo de software", "desarrollo", "programar apps", "Desarrollo web", "software", "quiero ser desarrollador"],
    "CIBER": ["Ciberseguridad", "seguridad informática", "hacking ético", "seguridad", "ciber seguridad"],
    "CLOUD": ["Cloud", "nube", "DevOps", "infraestructura en la nube", "AWS"],
    None: ["no sé", "", "todavía no sé", "N/A", "explorando", None],
}


def _fmt_codigo(codigo: str, rng: random.Random) -> str:
    """Introduce formatos mezclados de código de asignatura (problema intencional)."""
    pref, num = codigo.split("-")
    variante = rng.random()
    if variante < 0.70:
        return codigo
    if variante < 0.80:
        return f"{pref.lower()}{num}"
    if variante < 0.90:
        return f"{pref} {num}"
    return f"{pref}_{num}"


def _indice_periodo(periodo: str) -> int:
    anio, sem = periodo.split("-")
    return int(anio) * 2 + int(sem) - 1


def _periodo(indice: int) -> str:
    return f"{indice // 2}-{indice % 2 + 1}"


def generar_academica(rng: random.Random, eventos_pasados: list[str]) -> tuple[dict, dict[str, int]]:
    """Sistema académico. Cada semestre del pensum se cursa en un periodo distinto:
    periodo(s) = índice(periodo_actual) - (semestre_actual - s)."""
    estudiantes = []
    historial = []
    extension = []
    idx_actual = _indice_periodo(PERIODO_ACTUAL)
    catalogo = [o[0] for o in OFERTA] + eventos_pasados  # solo eventos ya ocurridos
    for i in range(1, 201):
        eid = f"EST-{i:04d}"
        semestre = rng.choices(range(1, 11), weights=[14, 12, 12, 11, 11, 10, 9, 8, 7, 6])[0]
        estudiantes.append({"id_estudiante": eid, "programa": "Ingeniería de Sistemas", "semestre_actual": semestre,
                            "periodo_ingreso": _periodo(idx_actual - (semestre - 1))})
        habilidad = rng.gauss(3.8, 0.45)
        for sem, codigo, _nombre, _cr, _ap in PENSUM:
            if sem > semestre:
                continue
            periodo = _periodo(idx_actual - (semestre - sem))
            if sem == semestre:
                historial.append({"id_estudiante": eid, "codigo_asignatura": _fmt_codigo(codigo, rng), "periodo": periodo, "nota": None, "estado": "EN CURSO"})
                continue
            nota = round(min(5.0, max(1.0, rng.gauss(habilidad, 0.5))), 1)
            if rng.random() < 0.01:  # valores fuera de rango (problema intencional)
                nota = rng.choice([5.8, -1.0, 50.0])
            registro = {"id_estudiante": eid, "codigo_asignatura": _fmt_codigo(codigo, rng), "periodo": periodo, "nota": nota, "estado": "APROBADA" if nota >= 3.0 else "REPROBADA"}
            historial.append(registro)
            if rng.random() < 0.03:  # duplicados (problema intencional)
                dup = dict(registro)
                dup["codigo_asignatura"] = _fmt_codigo(codigo, rng)
                historial.append(dup)
        # actividades complementarias ya completadas (registro de extensión)
        n_act = rng.choices([0, 1, 2, 3], weights=[40, 30, 20, 10])[0] + (1 if semestre >= 6 and rng.random() < 0.5 else 0)
        for act in rng.sample(catalogo, n_act):
            extension.append({"id_estudiante": eid, "id_actividad": act, "estado": "COMPLETADA"})
    asignaturas = [{"codigo": c, "nombre": n, "semestre": s, "creditos": cr, "aportes_competencias": ap} for s, c, n, cr, ap in PENSUM]
    return {"aviso": AVISO, "periodo_actual": PERIODO_ACTUAL,
            "programas": [{"codigo": "ISIS", "nombre": "Ingeniería de Sistemas", "pensum": "ilustrativo (simulado)"}],
            "asignaturas": asignaturas, "estudiantes": estudiantes, "historial": historial, "extension": extension}, {e["id_estudiante"]: e["semestre_actual"] for e in estudiantes}


def generar_encuestas(rng: random.Random, semestres: dict[str, int]) -> dict:
    respuestas = []
    perfiles = [p for p, _ in PERFILES]
    for eid, sem in semestres.items():
        if rng.random() < 0.05:
            continue  # sin encuesta (problema: estudiante sin datos)
        p_sin_interes = 0.45 if sem <= 4 else 0.08
        interes = None if rng.random() < p_sin_interes else rng.choice(perfiles)
        anterior = rng.choice([p for p in perfiles if p != interes]) if interes and sem >= 5 and rng.random() < 0.15 else None
        trabaja = rng.random() < (0.25 + 0.05 * sem)
        hogar = rng.random() < 0.25
        horas = max(0, int(rng.gauss(10 - 4 * trabaja - 2 * hogar, 3)))
        horas_txt = rng.choice([str(horas), f"{horas} horas", f"{horas}h", str(horas)])
        if rng.random() < 0.06:
            horas_txt = ""
        if rng.random() < 0.01:
            horas_txt = "80"  # fuera de rango
        modalidad = rng.choice(["virtual", "Virtual ", "VIRTUAL", "híbrida", "hibrido", "presencial", "Presencial"]) if not trabaja else rng.choice(["virtual", "Virtual", "híbrida"])
        if rng.random() < 0.06:
            modalidad = ""
        respuestas.append({
            "estudiante": eid,
            "interes_profesional": rng.choice(INTERESES_TEXTO[interes]),
            "interes_anterior": rng.choice(INTERESES_TEXTO[anterior][:3]) if anterior else None,
            "horas_semana_disponibles": horas_txt,
            "trabaja": rng.choice(["Sí", "si", "SI", "S"]) if trabaja else rng.choice(["No", "no", "NO"]) if rng.random() > 0.05 else "",
            "responsabilidades_hogar": "Sí" if hogar else "No",
            "modalidad_preferida": modalidad,
            "autoriza_compartir_con_empresas": rng.random() < 0.7,
            "fecha_respuesta": (date(2026, 8, 1) + timedelta(days=rng.randint(0, 60))).isoformat(),
        })
    return {"aviso": AVISO, "encuesta": "Intereses y disponibilidad 2026-2", "respuestas": respuestas}


def _duracion_variable(horas: int, semanas: int, rng: random.Random) -> str:
    return rng.choice([f"{horas} horas", f"{semanas} semanas", f"{horas} h"])


def generar_oferta(rng: random.Random) -> dict:
    items = []
    for oid, nombre, prov, tipo, dur, hsem, mod, fijo, costo, comps in OFERTA:
        items.append({"codigo": oid, "titulo": nombre, "proveedor": prov, "tipo_oferta": tipo, "duracion": dur,
                      "dedicacion_semanal_horas": hsem, "modalidad": mod, "horario_fijo": fijo,
                      "costo_cop": costo, "competencias": comps, "duracion_aproximada": True})
    return {"aviso": AVISO, "fuente": "Catálogo consolidado de academias y aliados", "items": items}


def generar_eventos(rng: random.Random) -> tuple[dict, list[str]]:
    """Eventos entre agosto de 2026 y marzo de 2027: los anteriores al corte ya ocurrieron."""
    eventos = []
    pasados = []
    base = date(2026, 8, 1)
    for j, (tipo, tema, comps, horas, semanas, mod, fijo) in enumerate(TEMAS_EVENTOS, start=1):
        fecha = base + timedelta(days=rng.randint(0, 230))
        if fecha + timedelta(weeks=semanas) < FECHA_CORTE:
            pasados.append(f"EV-{j:02d}")
        fecha_txt = rng.choice([fecha.isoformat(), fecha.strftime("%d/%m/%Y"), fecha.strftime("%d-%m-%Y"), fecha.strftime("%Y/%m/%d")])
        eventos.append({"id": f"EV-{j:02d}", "tipo": tipo, "tema": tema,
                        "experto": f"Experto {j:02d} (sector {rng.choice(SECTORES)})",
                        "fecha": fecha_txt, "cupos": rng.choice([30, 40, 50, 80, 100]) if tipo == "charla" else rng.choice([8, 10, 15, 20]),
                        "inscritos": 0, "horas_totales": horas, "semanas": semanas, "modalidad": mod, "horario_fijo": fijo,
                        "competencias": comps})
    return {"aviso": AVISO, "fecha_corte": FECHA_CORTE.isoformat(), "eventos": eventos}, pasados


def generar_mercado(rng: random.Random) -> dict:
    comp_skills = {c[0]: c[3] for c in COMPETENCIAS}
    ofertas = []
    n = 0
    for perfil, _ in PERFILES:
        for _ in range(38):
            n += 1
            habilidades = []
            for comp, prob in DEMANDA[perfil].items():
                if rng.random() < prob:
                    for skill in rng.sample(comp_skills[comp], k=min(len(comp_skills[comp]), rng.choice([1, 1, 2]))):
                        habilidades.append(rng.choice(VARIANTES.get(skill, [skill])))
            if rng.random() < 0.05:
                habilidades.append(rng.choice(["Excel", "proactividad", "licencia de conducción"]))  # no mapeables
            ofertas.append({"id_oferta": f"OL-{n:04d}", "cargo": rng.choice(CARGOS[perfil]), "empresa": rng.choice(EMPRESAS),
                            "nivel": rng.choice(NIVELES), "ciudad": rng.choice(CIUDADES),
                            "habilidades": ", ".join(habilidades), "publicada": (date(2026, 7, 1) + timedelta(days=rng.randint(0, 120))).isoformat()})
    rng.shuffle(ofertas)
    return {"aviso": AVISO, "ofertas": ofertas}


def generar_taxonomia() -> dict:
    return {"aviso": "Taxonomía de referencia de Kairo: 12 competencias y 4 perfiles propios, enlazados con ESCO v1.2.0 "
                     "(Comisión Europea). Cada enlace se verificó contra la API oficial de ESCO; la correspondencia es aproximada.",
            "esco": {"version": "v1.2.0", "verificado": "2026-12-14", "portal": "https://esco.ec.europa.eu/es"},
            "escala": {"0": "Sin evidencia", "1": "Básico", "2": "Intermedio", "3": "Avanzado"},
            "competencias": [{"codigo": c, "nombre": n, "descripcion": d, "sinonimos": s,
                              "esco": [{"uri": ESCO_BASE + u, "etiqueta": e, "tipo": t} for u, e, t in ESCO_COMPETENCIAS[c]]}
                             for c, n, d, s in COMPETENCIAS],
            "perfiles": [{"codigo": p, "nombre": n,
                          "esco": [{"uri": ESCO_BASE + u, "etiqueta": e, "codigo_esco": k} for u, e, k in ESCO_PERFILES[p]]}
                         for p, n in PERFILES]}


def main(seed: int = 42, out: Path = OUT) -> None:
    rng = random.Random(seed)
    out.mkdir(parents=True, exist_ok=True)
    eventos, eventos_pasados = generar_eventos(rng)
    academica, semestres = generar_academica(rng, eventos_pasados)
    fuentes = {
        "taxonomia-competencias": generar_taxonomia(),
        "api-academica": academica,
        "api-encuestas": generar_encuestas(rng, semestres),
        "api-oferta-formativa": generar_oferta(rng),
        "api-eventos": eventos,
        "api-mercado-laboral": generar_mercado(rng),
    }
    for nombre, contenido in fuentes.items():
        (out / f"{nombre}.json").write_bytes(json.dumps(contenido, ensure_ascii=False, indent=1).encode("utf-8"))  # LF en todo SO
    print(f"Fuentes simuladas generadas en {out} (semilla {seed}).")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--seed", type=int, default=42)
    main(parser.parse_args().seed)
