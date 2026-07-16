"""
═══════════════════════════════════════════════════════════════════════════════
  portfolio_core.persistence — Historial de corridas (MongoDB Atlas + fallback)
═══════════════════════════════════════════════════════════════════════════════

Guarda y recupera corridas de optimización. Si hay MONGODB_URI usa MongoDB Atlas;
si no, cae a un almacén JSON local (data_cache/runs.json). El resto del sistema
no sabe cuál backend se usa: la interfaz es la misma.
"""
from __future__ import annotations

import json
import os
import uuid
from datetime import datetime, timezone
from pathlib import Path

DATA_DIR = Path(__file__).resolve().parent.parent / "data_cache"
DATA_DIR.mkdir(exist_ok=True)
RUNS_JSON = DATA_DIR / "runs.json"


class _JsonStore:
    """Almacén JSON local (fallback sin MongoDB)."""

    def __init__(self, path: Path = RUNS_JSON):
        self.path = path
        if not self.path.exists():
            self.path.write_text("[]", encoding="utf-8")

    def _read(self) -> list[dict]:
        try:
            return json.loads(self.path.read_text(encoding="utf-8"))
        except Exception:
            return []

    def _write(self, items: list[dict]) -> None:
        self.path.write_text(json.dumps(items, ensure_ascii=False, indent=2), encoding="utf-8")

    def guardar(self, doc: dict) -> str:
        items = self._read()
        items.insert(0, doc)
        self._write(items[:200])  # conserva las 200 más recientes
        return doc["id"]

    def listar(self, limite: int = 50) -> list[dict]:
        return [{k: v for k, v in d.items() if k != "resultado"} for d in self._read()[:limite]]

    def obtener(self, run_id: str) -> dict | None:
        for d in self._read():
            if d.get("id") == run_id:
                return d
        return None


class _MongoStore:
    """Almacén MongoDB Atlas."""

    def __init__(self, uri: str, db_name: str):
        from pymongo import MongoClient  # import perezoso

        self.client = MongoClient(uri, serverSelectionTimeoutMS=4000)
        self.col = self.client[db_name]["runs"]
        self.col.database.client.admin.command("ping")  # valida conexión temprano

    def guardar(self, doc: dict) -> str:
        self.col.insert_one({**doc, "_id": doc["id"]})
        return doc["id"]

    def listar(self, limite: int = 50) -> list[dict]:
        cur = self.col.find({}, {"resultado": 0, "_id": 0}).sort("creado", -1).limit(limite)
        return list(cur)

    def obtener(self, run_id: str) -> dict | None:
        return self.col.find_one({"id": run_id}, {"_id": 0})


def _get_store():
    """Selecciona el backend de persistencia según el entorno."""
    uri = os.getenv("MONGODB_URI", "").strip()
    if uri:
        try:
            return _MongoStore(uri, os.getenv("MONGODB_DB", "ernesto_investing_ai"))
        except Exception:
            pass  # Atlas no disponible -> fallback JSON
    return _JsonStore()


def guardar_corrida(modulo: str, parametros: dict, resultado: dict,
                    resumen: dict | None = None) -> str:
    """Persiste una corrida de optimización y devuelve su id."""
    doc = {
        "id": uuid.uuid4().hex[:12],
        "creado": datetime.now(timezone.utc).isoformat(),
        "modulo": modulo,
        "parametros": parametros,
        "resumen": resumen or {},
        "resultado": resultado,
    }
    return _get_store().guardar(doc)


def listar_corridas(limite: int = 50) -> list[dict]:
    """Lista metadatos de corridas recientes (sin el resultado completo)."""
    return _get_store().listar(limite)


def obtener_corrida(run_id: str) -> dict | None:
    """Recupera una corrida completa por id."""
    return _get_store().obtener(run_id)
