import sqlite3
from pathlib import Path
from datetime import datetime, timezone

BASE_DATOS = Path(__file__).resolve().parent / "metricas_chatbot.db"


def conectar():
    return sqlite3.connect(BASE_DATOS, timeout=10)


def inicializar_metricas():
    with conectar() as conexion:
        conexion.execute("""
            CREATE TABLE IF NOT EXISTS metricas (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                fecha TEXT NOT NULL,
                servicio TEXT NOT NULL,
                mecanismo TEXT,
                intencion TEXT,
                resultado_visual TEXT,
                tiempo_ms REAL,
                codigo_http INTEGER
            )
        """)


def registrar_metrica(
    servicio,
    mecanismo=None,
    intencion=None,
    resultado_visual=None,
    tiempo_ms=None,
    codigo_http=200
):
    with conectar() as conexion:
        conexion.execute("""
            INSERT INTO metricas (
                fecha,
                servicio,
                mecanismo,
                intencion,
                resultado_visual,
                tiempo_ms,
                codigo_http
            )
            VALUES (?, ?, ?, ?, ?, ?, ?)
        """, (
            datetime.now(timezone.utc).isoformat(),
            servicio,
            mecanismo,
            intencion,
            resultado_visual,
            tiempo_ms,
            codigo_http
        ))



def consultar_metricas():
    with conectar() as conexion:
        return conexion.execute("""
            SELECT
                fecha,
                servicio,
                mecanismo,
                intencion,
                resultado_visual,
                tiempo_ms,
                codigo_http
            FROM metricas
            ORDER BY fecha ASC
        """).fetchall()
