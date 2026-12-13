"""Kairo: un solo comando para levantar todo (ADR-0002).

    python run.py                 # entorno + datos + pipeline + frontend + servidor en http://localhost:8000
    python run.py --solo-pipeline # genera datos, corre el pipeline y exporta (sin servidor)
    python run.py --pruebas       # corre pytest y ruff
    python run.py --puerto 8080 --no-abrir

Funciona en Windows, macOS y Linux sin Docker ni make. Solo requiere Python 3.11+;
Node 18+ es opcional (sin Node se sirve el frontend compilado si existe, y la API con /docs).
"""

from __future__ import annotations

import argparse
import hashlib
import os
import shutil
import subprocess
import sys
import venv
import webbrowser
from pathlib import Path

ROOT = Path(__file__).resolve().parent
VENV = ROOT / ".venv"
PY_VENV = VENV / ("Scripts/python.exe" if os.name == "nt" else "bin/python")
REQ = ROOT / "requirements.txt"
FRONT = ROOT / "frontend"


def paso(msg: str) -> None:
    print(f"\n=== {msg}", flush=True)


def asegurar_entorno() -> None:
    """Crea .venv e instala dependencias si faltan; luego se re-ejecuta dentro del entorno."""
    if Path(sys.prefix).resolve() == VENV.resolve() or os.getenv("CI") or os.getenv("KAIRO_SIN_VENV"):
        return  # ya estamos en el entorno, o en CI/Docker con dependencias instaladas
    if sys.version_info < (3, 11):  # noqa: UP036 (mensaje claro si alguien usa un Python viejo)
        sys.exit("Kairo necesita Python 3.11 o superior.")
    if not PY_VENV.exists():
        paso("Creando entorno virtual .venv")
        venv.create(VENV, with_pip=True)
    marca = VENV / ".requirements.sha"
    huella = hashlib.sha256(REQ.read_bytes()).hexdigest()
    if not marca.exists() or marca.read_text() != huella:
        paso("Instalando dependencias de Python (una sola vez)")
        subprocess.check_call([str(PY_VENV), "-m", "pip", "install", "-q", "--disable-pip-version-check", "-r", str(REQ)])
        marca.write_text(huella)
    sys.exit(subprocess.call([str(PY_VENV), str(Path(__file__).resolve()), *sys.argv[1:]]))


def preparar_rutas() -> None:
    os.environ.setdefault("PYTHONIOENCODING", "utf-8")
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    for p in (ROOT / "backend", ROOT / "mock-apis"):
        sys.path.insert(0, str(p))
    os.environ["PYTHONPATH"] = os.pathsep.join([str(ROOT / "backend"), str(ROOT / "mock-apis"), os.environ.get("PYTHONPATH", "")])


def datos_y_pipeline() -> None:
    import logging
    import warnings

    warnings.filterwarnings("ignore", category=DeprecationWarning)
    logging.basicConfig(level=logging.INFO, format="  %(message)s")
    logging.getLogger("httpx").setLevel(logging.WARNING)
    paso("Generando fuentes simuladas (semilla 42)")
    subprocess.check_call([sys.executable, str(ROOT / "scripts" / "generate_data.py")])
    paso("Pipeline: extraer → transformar → integrar → requisitos → cargar → hechos → exportar")
    from kairo.pipeline.ejecutar import main as pipeline

    pipeline()


def construir_frontend(forzar: bool) -> None:
    npm = shutil.which("npm")
    dist = FRONT / "dist" / "index.html"
    if not npm:
        print("  Node/npm no está instalado: se usa el frontend compilado si existe." if dist.exists() else
              "  AVISO: sin Node/npm y sin frontend compilado. La API funciona en /docs.")
        return
    fuentes = [p for p in (FRONT / "src").rglob("*") if p.is_file()] + [FRONT / "index.html", FRONT / "package.json"]
    snapshot = FRONT / "public" / "snapshot" / "estudiantes.json"
    reciente = max(p.stat().st_mtime for p in [*fuentes, snapshot] if p.exists())
    if dist.exists() and not forzar and dist.stat().st_mtime >= reciente:
        print("  Frontend al día.")
        return
    paso("Compilando el frontend (React + Vite)")
    if not (FRONT / "node_modules").exists():
        subprocess.check_call([npm, "install", "--no-fund", "--no-audit"], cwd=FRONT, shell=os.name == "nt")
    subprocess.check_call([npm, "run", "build"], cwd=FRONT, shell=os.name == "nt")


def servir(puerto: int, abrir: bool) -> None:
    import uvicorn

    url = f"http://localhost:{puerto}"
    paso(f"Kairo listo en {url}  (API: {url}/docs · fuentes simuladas: {url}/mock)  Ctrl+C para detener")
    if abrir:
        webbrowser.open(url)
    uvicorn.run("kairo.api.main:app", host="127.0.0.1", port=puerto, log_level="warning")


def pruebas() -> int:
    paso("Pruebas (pytest)")
    codigo = subprocess.call([sys.executable, "-m", "pytest", "-q"], cwd=ROOT)
    paso("Linter (ruff)")
    return codigo or subprocess.call([sys.executable, "-m", "ruff", "check", "."], cwd=ROOT)


def main() -> None:
    parser = argparse.ArgumentParser(description="Kairo: un solo comando para levantar todo.")
    parser.add_argument("--solo-pipeline", action="store_true", help="genera datos y corre el pipeline, sin servidor")
    parser.add_argument("--pruebas", action="store_true", help="corre pytest y ruff")
    parser.add_argument("--sin-frontend", action="store_true", help="no compila el frontend")
    parser.add_argument("--reconstruir", action="store_true", help="fuerza compilar el frontend")
    parser.add_argument("--puerto", type=int, default=int(os.getenv("KAIRO_PUERTO", "8000")))
    parser.add_argument("--no-abrir", action="store_true", help="no abre el navegador")
    args = parser.parse_args()

    asegurar_entorno()
    preparar_rutas()
    if args.pruebas:
        sys.exit(pruebas())
    datos_y_pipeline()
    if args.solo_pipeline:
        return
    if not args.sin_frontend:
        construir_frontend(args.reconstruir)
    servir(args.puerto, not args.no_abrir)


if __name__ == "__main__":
    main()
