import sqlite3
import pandas as pd

DB_PATH = "chinook.db"

def run_query(query):
    conn = sqlite3.connect(DB_PATH)
    try:
        df = pd.read_sql_query(query, conn)
        return df
    except Exception as e:
        return str(e)
    finally:
        conn.close()


def get_schema():
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()

    schema = ""
    tables = cursor.execute("SELECT name FROM sqlite_master WHERE type='table';").fetchall()

    for table in tables:
        table_name = table[0]
        columns = cursor.execute(f"PRAGMA table_info({table_name});").fetchall()
        col_names = [col[1] for col in columns]
        schema += f"{table_name}({', '.join(col_names)})\n"

    conn.close()
    return schema

def get_db_structure():
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()

    structure = {}

    tables = cursor.execute(
        "SELECT name FROM sqlite_master WHERE type='table';"
    ).fetchall()

    for table in tables:
        table_name = table[0]

        columns = cursor.execute(f"PRAGMA table_info({table_name});").fetchall()
        col_names = [col[1] for col in columns]

        structure[table_name] = col_names

    conn.close()
    return structure