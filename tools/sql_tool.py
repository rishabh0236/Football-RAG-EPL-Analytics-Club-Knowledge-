from sqlalchemy import create_engine
import pandas as pd

# -----------------------------
# DATABASE CONFIG
# -----------------------------

DB_USER = "postgres"
DB_PASSWORD = "1234"
DB_HOST = "localhost"
DB_PORT = "5432"
DB_NAME = "epl_db"

engine = create_engine(
    f"postgresql://{DB_USER}:{DB_PASSWORD}@{DB_HOST}:{DB_PORT}/{DB_NAME}"
)

# -----------------------------
# SQL TOOL
# -----------------------------

def run_sql_query(query):

    if not query.lower().startswith("select"):
        return {"error": "Only SELECT queries allowed"}

    try:
        df = pd.read_sql(query, engine)
        return df.to_dict(orient="records")

    except Exception as e:
        return {"error": str(e)}