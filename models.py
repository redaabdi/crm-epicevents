from datetime import datetime
from decimal import Decimal
from typing import Optional

from sqlalchemy import ForeignKey, Numeric, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from database import Base


class Department(Base):
    __tablename__ = "departments"

    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(unique=True)

    collaborators: Mapped[list["Collaborator"]] = relationship(back_populates="department")


class Collaborator(Base):
    __tablename__ = "collaborators"

    id: Mapped[int] = mapped_column(primary_key=True)
    employee_number: Mapped[str] = mapped_column(unique=True)
    full_name: Mapped[str]
    email: Mapped[str] = mapped_column(unique=True)
    password_hash: Mapped[str]
    department_id: Mapped[int] = mapped_column(ForeignKey("departments.id"))

    department: Mapped["Department"] = relationship(back_populates="collaborators")
    clients: Mapped[list["Client"]] = relationship(back_populates="commercial_collaborator")
    events: Mapped[list["Event"]] = relationship(back_populates="support_collaborator")


class Client(Base):
    __tablename__ = "clients"

    id: Mapped[int] = mapped_column(primary_key=True)
    full_name: Mapped[str]
    email: Mapped[str] = mapped_column(unique=True)
    phone_number: Mapped[str] = mapped_column(unique=True)
    company_name: Mapped[str]
    date_created: Mapped[datetime] = mapped_column(default=datetime.now)
    date_updated: Mapped[datetime] = mapped_column(
        default=datetime.now, onupdate=datetime.now
    )
    commercial_collaborator_id: Mapped[int] = mapped_column(ForeignKey("collaborators.id"))

    commercial_collaborator: Mapped["Collaborator"] = relationship(back_populates="clients")
    contracts: Mapped[list["Contract"]] = relationship(back_populates="client")
    events: Mapped[list["Event"]] = relationship(back_populates="client")

class Contract(Base):
    __tablename__ = "contracts"

    id: Mapped[int] = mapped_column(primary_key=True)
    client_id: Mapped[int] = mapped_column(ForeignKey("clients.id"))
    commercial_collaborator_id: Mapped[int] = mapped_column(ForeignKey("collaborators.id"))
    total_amount: Mapped[Decimal] = mapped_column(Numeric(11, 2))
    amount_remaining: Mapped[Decimal] = mapped_column(Numeric(11, 2))
    date_created: Mapped[datetime] = mapped_column(default=datetime.now)
    is_signed: Mapped[bool] = mapped_column(default=False)

    client: Mapped["Client"] = relationship(back_populates="contracts")
    commercial_collaborator: Mapped["Collaborator"] = relationship(back_populates="contracts")
    event: Mapped["Event"] = relationship(back_populates="contract")


class Event(Base):
    __tablename__ = "events"

    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str]
    contract_id: Mapped[int] = mapped_column(ForeignKey("contracts.id"))
    client_id: Mapped[int] = mapped_column(ForeignKey("clients.id"))
    date_start: Mapped[datetime]
    date_end: Mapped[datetime]
    support_collaborator_id: Mapped[Optional[int]] = mapped_column(ForeignKey("collaborators.id"))
    location: Mapped[str]
    attendees: Mapped[int]
    notes: Mapped[Optional[str]] = mapped_column(Text)
    

    contract: Mapped["Contract"] = relationship(back_populates="event")
    client: Mapped["Client"] = relationship(back_populates="events")
    support_collaborator: Mapped[Optional["Collaborator"]] = relationship(back_populates="events")
