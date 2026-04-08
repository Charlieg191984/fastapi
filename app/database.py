from sqlalchemy import create_engine
from sqlalchemy.orm import declarative_base, sessionmaker
import time
import psycopg
from .config import settings


SQLALCHEMY_DATABASE_URL = f"postgresql://{settings.database_username}:{settings.database_password}@{settings.database_hostname}:{settings.database_port}/{settings.database_name}"

engine = create_engine(SQLALCHEMY_DATABASE_URL, echo=True, pool_size=10, max_overflow=20)
SessionLocal = sessionmaker(bind=engine, autoflush=False, autocommit=False)

Base = declarative_base()

def get_db():
  session = SessionLocal()
  try:
    yield session
  finally:
    session.close()

""" while True:
  try: 
    conn = psycopg.connect("dbname=fastapi user=postgres password=545011362 host=localhost port=5433", row_factory=psycopg.rows.dict_row)
    cursor = conn.cursor()
    print("Database connection was successful!")
    break
  except Exception as error:
    print("Database connection failed!")
    print("Error: ", error)
    time.sleep(2) """