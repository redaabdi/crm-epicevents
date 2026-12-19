from sqlalchemy import select
from sqlalchemy.orm import joinedload
from models.models import Client
from views import app_view, clients_view
from controllers import authentication_controller
from services.permissions import has_permission


def display_all_clients(session):
    user = authentication_controller.get_user_from_token(session)
    if not user:
        return
    clients = session.scalars(
        select(Client)
        .options(
            joinedload(Client.commercial_collaborator)
        )  # eviter lazyloading
        .order_by(Client.id)
    ).all()

    clients_view.show_clients(clients)


def create_client(session):
    user = authentication_controller.get_user_from_token(session)
    if not user:
        return
    if not has_permission(user, "create_client"):
        return

    data = clients_view.ask_new_client()

    already_exists = session.scalar(
        select(Client).where(
            (Client.email == data["email"])
            | (Client.phone_number == data["phone_number"])
        )
    )
    if already_exists:
        app_view.show_error(
            "Cet email ou ce numéro de téléphone est déjà pris."
        )
        return

    client = Client(
        full_name=data["full_name"],
        email=data["email"],
        phone_number=data["phone_number"],
        company_name=data["company_name"],
        commercial_collaborator_id=user.id,
    )
    session.add(client)
    session.commit()
    app_view.show_success(f"Client « {client.full_name} » créé.")


def update_client(session):
    user = authentication_controller.get_user_from_token(session)
    if not user:
        return
    if not has_permission(user, "update_client"):
        return

    clients_user = session.scalars(
        select(Client).where(Client.commercial_collaborator == user)
    ).all()
    client = clients_view.ask_choose_client(clients_user)
    if not client:
        return

    data = clients_view.ask_update_client(client)

    already_exists = session.scalar(
        select(Client).where(
            (
                (Client.email == data["email"])
                | (Client.phone_number == data["phone_number"])
            )
            & (Client.id != client.id)
        )
    )
    if already_exists:
        app_view.show_error(
            "Cet email ou ce numéro de téléphone est déjà utilisé."
        )
        return

    client.full_name = data["full_name"]
    client.email = data["email"]
    client.phone_number = data["phone_number"]
    client.company_name = data["company_name"]

    session.commit()
    app_view.show_success(f"Client « {client.full_name} » modifié.")
