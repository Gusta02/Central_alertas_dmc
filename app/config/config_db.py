from sqlalchemy import create_engine
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
import os
from urllib.parse import quote_plus
from dotenv import load_dotenv

load_dotenv()

DRIVER = os.getenv("DRIVER", "").strip()  # Ex: ODBC Driver 17 for SQL Server
SERVER = os.getenv("SERVER", "").strip()
DATABASE = os.getenv("DATABASE", "").strip()
UID = os.getenv("UID", "").strip()
PWD = os.getenv("PASSWORD", "").strip()


# Codificando driver para URL
driver_encoded = quote_plus(DRIVER)

DATABASE_URL = f"mssql+pyodbc://{UID}:{PWD}@{SERVER}/{DATABASE}?driver={driver_encoded}&timeout=30"

# Configuração do engine com pool robusto
engine = create_engine(
    DATABASE_URL,
    echo=False,
    pool_pre_ping=True,     # Verifica conexão antes de usar
    pool_recycle=1800       # 30 minutos; reconecta se conexão estiver ociosa há mais tempo
)

# Cada request terá sua própria sessão
SessionLocal = sessionmaker(
    autocommit=False,
    autoflush=False,
    bind=engine
)

Base = declarative_base()

# Dependency para rotas FastAPI
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
