# Alternativa opcional a "python run.py" (ADR-0002): docker compose up --build → http://localhost:8000
# Etapa 1: compila el frontend (en Docker la API está en vivo, así que no necesita el snapshot).
FROM node:20-slim AS frontend
WORKDIR /app/frontend
COPY frontend/package.json frontend/package-lock.json ./
RUN npm ci
COPY frontend/ ./
RUN npm run build

# Etapa 2: genera datos, corre el pipeline y sirve API + fuentes simuladas + frontend.
FROM python:3.12-slim
WORKDIR /app
ENV PYTHONUNBUFFERED=1 PYTHONIOENCODING=utf-8 PYTHONPATH=/app/backend:/app/mock-apis KAIRO_SIN_VENV=1
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY . .
RUN python run.py --solo-pipeline
COPY --from=frontend /app/frontend/dist ./frontend/dist
# El snapshot (respaldo si la API falla) se genera en esta etapa: se copia dentro de dist.
RUN cp -r frontend/public/snapshot frontend/dist/snapshot
EXPOSE 8000
CMD ["python", "-m", "uvicorn", "kairo.api.main:app", "--host", "0.0.0.0", "--port", "8000"]
