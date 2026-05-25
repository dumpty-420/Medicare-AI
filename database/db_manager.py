"""PostgreSQL database manager for MediCare AI."""

import psycopg2
import pandas as pd
from pathlib import Path
from sqlalchemy import create_engine, text
from config.settings import get_settings
from config.logger import get_logger

logger = get_logger(__name__)


def get_engine():
    """Get SQLAlchemy engine."""
    settings = get_settings()
    return create_engine(settings.postgres_url)


def execute_script(script_path: Path) -> None:
    """Execute a SQL script file."""
    settings = get_settings()
    conn = psycopg2.connect(
        host=settings.postgres_host,
        port=settings.postgres_port,
        dbname=settings.postgres_db,
        user=settings.postgres_user,
        password=settings.postgres_password,
    )
    try:
        with conn.cursor() as cur:
            cur.execute(script_path.read_text())
        conn.commit()
    finally:
        conn.close()


def query(sql: str, params=None):
    """Execute a SELECT query and return results as list of dicts."""
    settings = get_settings()
    conn = psycopg2.connect(
        host=settings.postgres_host,
        port=settings.postgres_port,
        dbname=settings.postgres_db,
        user=settings.postgres_user,
        password=settings.postgres_password,
    )
    try:
        with conn.cursor() as cur:
            cur.execute(sql, params)
            columns = [desc[0] for desc in cur.description]
            return [dict(zip(columns, row)) for row in cur.fetchall()]
    finally:
        conn.close()


def to_dataframe(sql: str, params=None) -> pd.DataFrame:
    """Execute a SELECT query and return as DataFrame."""
    engine = get_engine()
    with engine.connect() as conn:
        if params:
            return pd.read_sql(text(sql), conn, params=params)
        else:
            return pd.read_sql(text(sql), conn)


def execute(sql: str, params=None) -> None:
    """Execute a non-SELECT query."""
    settings = get_settings()
    conn = psycopg2.connect(
        host=settings.postgres_host,
        port=settings.postgres_port,
        dbname=settings.postgres_db,
        user=settings.postgres_user,
        password=settings.postgres_password,
    )
    try:
        with conn.cursor() as cur:
            cur.execute(sql, params)
        conn.commit()
    finally:
        conn.close()
