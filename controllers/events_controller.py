from sqlalchemy import select
from sqlalchemy.orm import joinedload
from models.models import Contract, Client, Event, Collaborator, Department
from views import app_view, events_view
from controllers import authentication_controller
from services.permissions import has_permission


def display_all_events(session):
    user = authentication_controller.get_user_from_token(session)
    if not user:
        return

    events = session.scalars(
        select(Event)
        .options(
            joinedload(Event.contract).joinedload(Contract.client),
            joinedload(Event.support_collaborator),
        )
        .order_by(Event.id)
    ).all()

    events_view.show_events(events)


def display_events_no_support(session):
    user = authentication_controller.get_user_from_token(session)
    if not user:
        return
    if not has_permission(user, "read_events_no_support"):
        return
    events_no_support = session.scalars(
        select(Event)
        .options(joinedload(Event.contract).joinedload(Contract.client))
        .where(Event.support_collaborator_id.is_(None))
        .order_by(Event.id)
    ).all()

    events_view.show_events(events_no_support)


def display_my_events(session):
    user = authentication_controller.get_user_from_token(session)
    if not user:
        return
    if not has_permission(user, "read_my_events"):
        return
    my_events = session.scalars(
        select(Event)
        .options(joinedload(Event.contract).joinedload(Contract.client))
        .where(Event.support_collaborator_id == user.id)
        .order_by(Event.id)
    ).all()

    events_view.show_events(my_events)


def create_event(session):
    user = authentication_controller.get_user_from_token(session)
    if not user:
        return
    if not has_permission(user, "create_event"):
        return

    signed_contracts_of_my_clients = session.scalars(
        select(Contract)
        .options(joinedload(Contract.client))
        .where(
            Contract.client.has(Client.commercial_collaborator_id == user.id),
            Contract.is_signed.is_(True),
            ~Contract.event.has(),
        )
        .order_by(Contract.id)
    ).all()

    if not signed_contracts_of_my_clients:
        app_view.show_error("Aucun contrat signé disponible.")
        return
    
    data = events_view.ask_new_event(signed_contracts_of_my_clients)

    event = Event(
        name=data["name"],
        contract_id=data["contract_id"],
        date_start=data["date_start"],
        date_end=data["date_end"],
        support_collaborator_id=None,
        location=data["location"],
        attendees=data["attendees"],
        notes=data["notes"],
    )
    session.add(event)
    session.commit()
    app_view.show_success(f"Évènement « {event.name} » créé.")


def update_event(session):
    user = authentication_controller.get_user_from_token(session)
    if not user:
        return
    if not has_permission(user, "update_event"):
        return

    if user.department.name == "gestion":
        all_events = session.scalars(
            select(Event).options(
                joinedload(Event.contract).joinedload(Contract.client)
            )
        ).all()
        event = events_view.ask_choose_event(
            all_events, "Choisissez parmi tout les évènements  :"
        )
        if not event:
            return
        supports = session.scalars(
            select(Collaborator)
            .join(Collaborator.department)
            .where(Department.name == "support")
        ).all()
        data = events_view.ask_update_event_for_gestion(event, supports)
        event.support_collaborator_id = data["support_collaborator_id"]
    elif user.department.name == "support":
        events_user = session.scalars(
            select(Event)
            .options(joinedload(Event.contract).joinedload(Contract.client))
            .where(Event.support_collaborator == user)
        ).all()
        event = events_view.ask_choose_event(
            events_user,
            "Choisissez parmi les évènements dont vous êtes responsables :",
        )
        if not event:
            return
        data = events_view.ask_update_event_for_support(event)
        event.name = data["name"]
        event.date_start = data["date_start"]
        event.date_end = data["date_end"]
        event.location = data["location"]
        event.attendees = data["attendees"]
        event.notes = data["notes"]

    session.commit()
    app_view.show_success(f"Évènement « {event.name} » mis à jour.")
