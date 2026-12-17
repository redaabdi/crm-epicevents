from getpass import getpass

from sqlalchemy import select

from database import Base, SessionLocal, engine
from models.models import Collaborator, Department
from security import hash_password

Base.metadata.create_all(engine)
#Departements et un collaborateur = essentiel pour commencer
with SessionLocal() as session:
    for name in ("gestion", "commercial", "support"):
        session.add(Department(name=name))
        session.commit()

    # Le collaborateur de gestion
    gestion = session.scalar(select(Department).where(Department.name == "gestion"))
    session.add(
        Collaborator(
            employee_number="E001",
            full_name="Super collab",
            email="supercollab@epicevents.com",
            password_hash=hash_password("supercollab@epicevents.com"),
            department=gestion,
        )
    )
    session.commit()