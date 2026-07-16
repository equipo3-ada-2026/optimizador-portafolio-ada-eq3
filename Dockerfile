# ═══════════════════════════════════════════════════════════════════════
#  Backend FastAPI — imagen Docker (alternativa a Render/ngrok)
#  build:  docker build -t ernesto-api .
#  run:    docker run -p 8000:8000 --env-file .env ernesto-api
# ═══════════════════════════════════════════════════════════════════════
FROM python:3.12-slim

WORKDIR /app

# Dependencias (capa cacheable)
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Código (motor + backend + dataset offline)
COPY portfolio_core ./portfolio_core
COPY backend ./backend
COPY data_cache ./data_cache

EXPOSE 8000
CMD ["sh", "-c", "uvicorn backend.main:app --host 0.0.0.0 --port ${PORT:-8000}"]
