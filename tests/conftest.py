from decimal import Decimal

import pytest
from sqlalchemy import create_engine
from sqlalchemy.orm import Session

from controllers import authentication_controller
from models.models import Client, Collaborator, Contract, Department
from services.database import Base
from services.security import hash_password


@pytest.fixture
def session():
    """Base SQLite en mémoire : on ne touche pas à la base PostgreSQL."""
    engine = create_engine("sqlite://")
    Base.metadata.create_all(engine)
    with Session(engine) as session:
        yield session


@pytest.fixture
def collaborators(session):
    """Un collaborateur par département."""
    collaborators = {}
    for number, department in enumerate(("gestion", "commercial", "support"), 1):
        collaborators[department] = Collaborator(
            employee_number=str(number),
            full_name=f"Mr {department}",
            email=f"mr{department}@epicevents.com",
            password_hash=hash_password("secret"),
            department=Department(name=department),
        )
        session.add(collaborators[department])
    session.commit()
    return collaborators


@pytest.fixture
def client(session, collaborators):
    client = Client(
        full_name="Xavier Niel",
        email="xavier@liberty.com",
        phone_number="+33 6 53 32 33 00",
        company_name="Liberty",
        commercial_collaborator=collaborators["commercial"],
    )
    session.add(client)
    session.commit()
    return client


@pytest.fixture
def contract(session, client):
    contract = Contract(
        client=client,
        total_amount=Decimal("1000"),
        amount_remaining=Decimal("500"),
        is_signed=True,
    )
    session.add(contract)
    session.commit()
    return contract


@pytest.fixture
def login_as(monkeypatch):
    """Simule un utilisateur connecté, sans passer par le jeton."""

    def login(collaborator):
        monkeypatch.setattr(
            authentication_controller,
            "get_user_from_token",
            lambda session: collaborator,
        )

    return login
