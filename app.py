from contextlib import asynccontextmanager
import os
import psycopg
from psycopg.rows import dict_row
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
import uvicorn


def get_db_password() -> str:
    secret_path = os.getenv("DB_PASSWORD_FILE")
    if secret_path and os.path.exists(secret_path):
        with open(secret_path, "r", encoding="utf-8") as f:
            return f.read().strip()
    return os.getenv("DB_PASSWORD", "bicipass")


def get_conn():
    return psycopg.connect(
        host=os.getenv("DB_HOST", "db"),
        port=os.getenv("DB_PORT", "5432"),
        dbname=os.getenv("DB_NAME", "bicidb"),
        user=os.getenv("DB_USER", "biciuser"),
        password=get_db_password(),
        connect_timeout=3,
        row_factory=dict_row,
    )


@asynccontextmanager
async def lifespan(app: FastAPI):
    with get_conn() as conn:
        with conn.cursor() as cur:
            cur.execute("""
                CREATE TABLE IF NOT EXISTS reservas (
                    id SERIAL PRIMARY KEY,
                    usuario VARCHAR(100) NOT NULL,
                    estacion VARCHAR(100) NOT NULL,
                    creado_en TIMESTAMP DEFAULT NOW()
                );
            """)
            conn.commit()
    yield


app = FastAPI(lifespan=lifespan)


class ReservaIn(BaseModel):
    usuario: str
    estacion: str


@app.get("/health")
def health():
    return {"status": "ok"}


@app.get("/ready")
def ready():
    try:
        with get_conn() as conn:
            with conn.cursor() as cur:
                cur.execute("SELECT 1;")
                cur.fetchone()
        return {"status": "ready", "database": "connected"}
    except Exception as exc:
        raise HTTPException(status_code=503, detail=f"Database not ready: {exc}")


@app.get("/estaciones")
def listar_estaciones():
    return {
        "estaciones": [
            {"id": 1, "nombre": "Sol", "bicis_disponibles": 12},
            {"id": 2, "nombre": "Atocha", "bicis_disponibles": 8},
            {"id": 3, "nombre": "Retiro", "bicis_disponibles": 15},
        ]
    }


@app.get("/reservas")
def listar_reservas():
    with get_conn() as conn:
        with conn.cursor() as cur:
            cur.execute("SELECT id, usuario, estacion, creado_en FROM reservas ORDER BY id;")
            return {"reservas": cur.fetchall()}


@app.post("/reservas", status_code=201)
def crear_reserva(reserva: ReservaIn):
    with get_conn() as conn:
        with conn.cursor() as cur:
            cur.execute(
                "INSERT INTO reservas (usuario, estacion) VALUES (%s, %s) RETURNING id, usuario, estacion, creado_en;",
                (reserva.usuario, reserva.estacion),
            )
            nueva = cur.fetchone()
            conn.commit()
    return {"mensaje": "Reserva creada", "reserva": nueva}


if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8000)