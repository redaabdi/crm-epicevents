from controllers import collaborators_controller
from models.models import Collaborator
from services.security import verify_password
from sqlalchemy import select
from views import app_view, collaborators_view

NEW_COLLAB_DATA = {
    "employee_number": "100",
    "full_name": "Bill Boquet",
    "email": "bill@epicevents.com",
    "password": "motdepasse",
    "department_id" : 2
}

def test_create(session, collaborators, login_as, monkeypatch):

    login_as(collaborators["gestion"])
    monkeypatch.setattr(
        collaborators_view, "ask_new_collaborator", lambda departments: NEW_COLLAB_DATA
    )
    collaborators_controller.create_collaborator(session)
    created = session.scalar(select(Collaborator).where(Collaborator.email == NEW_COLLAB_DATA["email"]))
    
    assert created is not None


def test_read(session, collaborators, login_as, monkeypatch):
    login_as(collaborators["support"])
    shown = []
    monkeypatch.setattr(
        collaborators_view, "show_collaborators", shown.extend
    )

    collaborators_controller.display_collaborators(session)

    assert shown == list(collaborators.values())


def test_update(session, collaborators, login_as, monkeypatch):
    login_as(collaborators["gestion"])
    collaborator = collaborators["support"]
  
    monkeypatch.setattr(
        collaborators_view, "ask_choose_collaborator", lambda collaborators: collaborator
    )
    monkeypatch.setattr(
        collaborators_view, "ask_update_collaborator", lambda collaborator, departments: NEW_COLLAB_DATA
    )

    collaborators_controller.update_collaborator(session)

    assert session.scalar(select(Collaborator).where(Collaborator.email == NEW_COLLAB_DATA["email"])) == collaborator


def test_delete(session, collaborators, login_as, monkeypatch):
    login_as(collaborators["gestion"])
    collaborator = collaborators["support"]
    collaborator_id = collaborator.id
    monkeypatch.setattr(
        collaborators_view, "ask_choose_collaborator", lambda collaborators: collaborator
    )
    monkeypatch.setattr(app_view, "confirm", lambda message: True)

    collaborators_controller.delete_collaborator(session)

    assert session.get(Collaborator, collaborator_id) is None