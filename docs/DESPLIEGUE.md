# Guía de despliegue — Ernesto Investing AI

Tres formas de ejecutar/desplegar el sistema. Todo el código vive en un único repositorio.

## 1) Local con Docker (un comando)
Requiere Docker Desktop.
```bash
docker compose up --build
```
- Frontend: http://localhost:8080
- API + docs: http://localhost:8000/docs

## 2) Local sin Docker (desarrollo)
```bash
# Backend
python -m venv .venv
.venv/Scripts/activate            # Windows (source .venv/bin/activate en Linux/Mac)
pip install -r requirements.txt
uvicorn backend.main:app --reload --port 8000
# Frontend (otra terminal)
cd frontend && npm install && npm run dev
```
O con un solo comando: `powershell -File run.ps1` (Windows) / `bash run.sh`.

## 3) Despliegue en la nube (producción)

### Backend → Render
1. Crear un servicio Web en https://render.com conectando el repo (usa `render.yaml`).
2. Variables: `PYTHON_VERSION=3.12.5`, `USE_LIVE_DATA=true` (datos reales), `CORS_ORIGINS=<URL del frontend>`.
   Secretos (opcionales): `GEMINI_API_KEY`, `MONGODB_URI`.
3. Start command (ya en `render.yaml`): `uvicorn backend.main:app --host 0.0.0.0 --port $PORT`.
4. Anota la URL: `https://<servicio>.onrender.com`.

### Frontend → Vercel  (o GitHub Pages)
- **Vercel:** importar el repo, root `frontend/` (usa `frontend/vercel.json`). Definir la variable
  `VITE_API_URL` = URL del backend de Render. Deploy → URL `https://<proyecto>.vercel.app`.
- **GitHub Pages:** el workflow `.github/workflows/deploy-pages.yml` publica el build. Definir la variable
  de repositorio `VITE_API_URL` (Settings → Secrets and variables → Actions → Variables) con la URL del backend.

### Base de datos → MongoDB Atlas (opcional)
- Crear un cluster free (M0), un usuario y permitir la IP (0.0.0.0/0 para pruebas).
- Copiar la cadena de conexión en `MONGODB_URI` del backend. Sin esto, el historial usa un JSON local.

### Asesor IA → Google Gemini (opcional)
- Obtener la clave en https://aistudio.google.com/apikey y ponerla en `GEMINI_API_KEY` del backend.
  Sin clave, el asesor funciona con un modo determinista de respaldo.

## Checklist final (equipo)
- [ ] Backend desplegado y `/api/health` responde 200.
- [ ] Frontend desplegado apuntando al backend (`VITE_API_URL`).
- [ ] `CORS_ORIGINS` del backend incluye la URL del frontend.
- [ ] Pegar las URLs vivas en `README.md` (tabla "Despliegue") y en `docs/credenciales_template.txt`.
- [ ] Registrar los enlaces en la Google Sheet del curso y enviar el correo de credenciales.
