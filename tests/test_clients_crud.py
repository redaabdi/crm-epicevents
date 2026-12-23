from controllers import clients_controller
from models.models import Client
from sqlalchemy import select
from views import clients_view

NEW_CLIENT_DATA = {
    "full_name": "Kevin Casey",
    "email": "kevin@startup.io",
    "phone_number": "+678 123 456 78",
    "company_name": "Cool Startup LLC",
}


def test_create(session, collaborators, login_as, monkeypatch):

    login_as(collaborators["commercial"])
    monkeypatch.setattr(
        clients_view, "ask_new_client", lambda: NEW_CLIENT_DATA
    )

    clients_controller.create_client(session)

    created = session.scalar(
        select(Client).where(Client.email == NEW_CLIENT_DATA["email"])
    )
    assert created is not None


def test_create_duplicate_email(
    session, collaborators, client, login_as, monkeypatch
):
    
    login_as(collaborators["commercial"])
    data = {**NEW_CLIENT_DATA, "email": client.email}
    monkeypatch.setattr(clients_view, "ask_new_client", lambda: data)

    clients_controller.create_client(session)

    assert len(session.scalars(select(Client).where(Client.email == client.email)).all()) == 1


def test_read(session, collaborators, client, login_as, monkeypatch):

    login_as(collaborators["support"])
    shown = []
    monkeypatch.setattr(clients_view, "show_clients", shown.extend)

    clients_controller.display_all_clients(session)

    assert shown == [client]


def test_update(session, collaborators, client, login_as, monkeypatch):
    
    login_as(collaborators["commercial"])
    monkeypatch.setattr(
        clients_view, "ask_choose_client", lambda choices: client
    )
    monkeypatch.setattr(
        clients_view, "ask_update_client", lambda client: NEW_CLIENT_DATA
    )

    clients_controller.update_client(session)

    assert session.scalar(
        select(Client).where(Client.email == NEW_CLIENT_DATA["email"])
    )