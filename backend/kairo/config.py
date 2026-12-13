"""Rutas y configuración, sobreescribibles con variables de entorno (ver .env.example)."""

from __future__ import annotations

import os
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
DATA_DIR = ROOT / "data"
SOURCES_DIR = DATA_DIR / "sources"
WAREHOUSE_PATH = Path(os.getenv("KAIRO_WAREHOUSE", DATA_DIR / "warehouse" / "kairo.db"))
POWERBI_DIR = ROOT / "analytics" / "powerbi"
SNAPSHOT_DIR = ROOT / "frontend" / "public" / "snapshot"
FRONTEND_DIST = ROOT / "frontend" / "dist"

# Si se define, el pipeline consume las fuentes por HTTP real (p. ej. http://localhost:8000/mock).
# Si no, usa la misma aplicación simulada en proceso (mismas rutas y formatos, sin abrir puertos).
MOCK_BASE_URL = os.getenv("KAIRO_MOCK_BASE_URL", "")
