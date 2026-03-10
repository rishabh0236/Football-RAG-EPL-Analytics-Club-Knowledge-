from sqlalchemy import create_engine

engine = create_engine(
    "postgresql://postgres:1234@localhost:5432/epl_db"
)

conn = engine.connect()

print("Connected successfully!")

conn.close()