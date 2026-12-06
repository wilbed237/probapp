"""Accès base de données : PostgreSQL cloud (Supabase/Neon) si DATABASE_URL est défini,
sinon SQLite local (pour tester). Les identifiants viennent des secrets, jamais du code."""
import os
import pandas as pd
from datetime import datetime
from sqlalchemy import create_engine, text


def get_url() -> str:
    url = os.environ.get("DATABASE_URL")
    if not url:
        try:
            import streamlit as st
            url = st.secrets.get("DATABASE_URL")
        except Exception:
            url = None
    if not url:
        return "sqlite:///local.db"
    if url.startswith("postgres://"):
        url = url.replace("postgres://", "postgresql+psycopg2://", 1)
    elif url.startswith("postgresql://"):
        url = url.replace("postgresql://", "postgresql+psycopg2://", 1)
    return url


_engine = None


def engine():
    global _engine
    if _engine is None:
        _engine = create_engine(get_url(), pool_pre_ping=True)
        init_db(_engine)
    return _engine


def is_cloud() -> bool:
    return not get_url().startswith("sqlite")


def init_db(eng):
    pk = "INTEGER PRIMARY KEY AUTOINCREMENT" if eng.dialect.name == "sqlite" else "SERIAL PRIMARY KEY"
    with eng.begin() as c:
        c.execute(text(f"""CREATE TABLE IF NOT EXISTS datasets (
            id {pk}, name TEXT NOT NULL, source TEXT NOT NULL,
            nature TEXT, created_at TEXT NOT NULL)"""))
        c.execute(text(f"""CREATE TABLE IF NOT EXISTS observations (
            id {pk}, dataset_id INTEGER NOT NULL, value DOUBLE PRECISION NOT NULL,
            label TEXT, collected_at TEXT NOT NULL)"""))


def save_dataset(name: str, source: str, nature: str, values, labels=None) -> int:
    now = datetime.utcnow().isoformat(timespec="seconds")
    labels = labels if labels is not None else [None] * len(values)
    with engine().begin() as c:
        c.execute(text("INSERT INTO datasets(name,source,nature,created_at) VALUES(:n,:s,:t,:d)"),
                  dict(n=name, s=source, t=nature, d=now))
        did = c.execute(text("SELECT MAX(id) FROM datasets")).scalar()
        c.execute(text("INSERT INTO observations(dataset_id,value,label,collected_at) VALUES(:i,:v,:l,:d)"),
                  [dict(i=did, v=float(v), l=None if l is None else str(l), d=now)
                   for v, l in zip(values, labels)])
    return did


def list_datasets() -> pd.DataFrame:
    return pd.read_sql(text("""SELECT d.id, d.name, d.source, d.nature, d.created_at,
        (SELECT COUNT(*) FROM observations o WHERE o.dataset_id=d.id) AS n
        FROM datasets d ORDER BY d.id DESC"""), engine())


def load_values(dataset_id: int) -> pd.DataFrame:
    return pd.read_sql(text("SELECT value,label,collected_at FROM observations WHERE dataset_id=:i ORDER BY id"),
                       engine(), params={"i": int(dataset_id)})


def delete_dataset(dataset_id: int):
    with engine().begin() as c:
        c.execute(text("DELETE FROM observations WHERE dataset_id=:i"), {"i": int(dataset_id)})
        c.execute(text("DELETE FROM datasets WHERE id=:i"), {"i": int(dataset_id)})
