from sqlalchemy import select
from sqlalchemy.orm import Session

from database import engine
from models import Department  # importer les modèles les enregistre dans Base

# Ajouter les trois départements s'ils n'existent pas encore
with Session(engine) as session:
    for name in ["commercial", "support", "gestion"]:
        existing = session.scalar(select(Department).where(Department.name == name))
        if existing is None:
            session.add(Department(name=name))
    session.commit()

print("Départements créés.")
