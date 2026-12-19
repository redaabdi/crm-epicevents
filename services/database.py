import os

from dotenv import load_dotenv
from sqlalchemy import create_engine
from sqlalchemy.engine import URL
from sqlalchemy.orm import DeclarativeBase, sessionmaker

# Lit le fichier .env
load_dotenv()

# Adresse de connexion à PostgreSQL
url = URL.create(
    drivername="postgresql+psycopg2",
    username=os.getenv("DB_USER"),
    password=os.getenv("DB_PASSWORD"),
    host=os.getenv("DB_HOST"),
    port=int(os.getenv("DB_PORT", 5432)),
    database=os.getenv("DB_NAME"),
)

# Point d'entrée vers la base
engine = create_engine(url)

SessionLocal = sessionmaker(bind=engine)


class Base(DeclarativeBase):
    """Classe mère de tous les modèles."""
