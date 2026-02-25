
#Испольщовалось в разработке до внедрения alembic

import psycopg2
from psycopg2 import sql
from app.config import get_settings

def init_db():
    settings = get_settings()

    conn = psycopg2.connect(
        dbname="postgres", 
        user=settings.POSTGRES_USER,
        password=settings.POSTGRES_PASSWORD,
        host=settings.POSTGRES_HOST,
        port=settings.POSTGRES_PORT,
    )
    conn.autocommit = True 
    cursor = conn.cursor()

    cursor.execute(
        sql.SQL("SELECT 1 FROM pg_database WHERE datname = %s"), [settings.POSTGRES_DB]
    )
    exists = cursor.fetchone()
    if not exists:
        db_name = sql.Identifier(settings.POSTGRES_DB)
        cursor.execute(
            sql.SQL("CREATE DATABASE {}").format(db_name)
        )
        print(f"Database {settings.POSTGRES_DB} created!")
    else:
        print(f"Database {settings.POSTGRES_DB} already exists.")

    cursor.close()
    conn.close()
if __name__ == "__main__":
    init_db()
