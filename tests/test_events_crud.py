from datetime import datetime

import pytest
from controllers import events_controller
from models.models import Event
from sqlalchemy import select
from views import events_view

NEW_EVENT_DATA = {
    "name": "General Assembly",
    "date_start": datetime(2027, 5, 5, 15, 0),
    "date_end": datetime(2027, 5, 5, 17, 0),
    "location": "Salle des fêtes de Mufflins",
    "attendees": 200,
    "notes": "Assemblée des actionnaires",
}


@pytest.fixture
def event(session, contract):
    """Un évènement sans support associé."""
    event = Event(
        name="Wedding",
        contract=contract,
        date_start=datetime(2027, 6, 4, 13, 0),
        date_end=datetime(2027, 6, 5, 2, 0),
        location="Candé-sur-Beuvron",
        attendees=75,
        notes="",
    )
    session.add(event)
    session.commit()
    return event


def test_create(
    session, collaborators, contract, login_as, monkeypatch
):
    login_as(collaborators["commercial"])
    data = {**NEW_EVENT_DATA, "contract_id": contract.id}
    monkeypatch.setattr(events_view, "ask_new_event", lambda contracts: data)

    events_controller.create_event(session)

    created = session.scalar(select(Event))
    assert created is not None

def test_read(session, collaborators, event, login_as, monkeypatch):

    login_as(collaborators["commercial"])
    shown = []
    monkeypatch.setattr(events_view, "show_events", shown.extend)

    events_controller.display_all_events(session)

    assert shown == [event]


def test_read_no_support(
    session, collaborators, event, login_as, monkeypatch
):
    login_as(collaborators["gestion"])
    shown = []
    monkeypatch.setattr(events_view, "show_events", shown.extend)

    events_controller.display_events_no_support(session)
    assert shown == [event]


def test_update_gestion(
    session, collaborators, event, login_as, monkeypatch
):
    
    login_as(collaborators["gestion"])
    support_collab = collaborators["support"]
    monkeypatch.setattr(
        events_view, "ask_choose_event", lambda choices, message: event
    )
    monkeypatch.setattr(
        events_view,
        "ask_update_event_for_gestion",
        lambda event, supports: {"support_collaborator_id": support_collab.id},
    )

    events_controller.update_event(session)

    assert event.support_collaborator == support_collab


def test_update_support(
    session, collaborators, event, login_as, monkeypatch
):
    event.support_collaborator = collaborators["support"]
    session.commit()
    login_as(collaborators["support"])
    monkeypatch.setattr(
        events_view, "ask_choose_event", lambda choices, message: event
    )
    monkeypatch.setattr(
        events_view,
        "ask_update_event_for_support",
        lambda event: NEW_EVENT_DATA,
    )

    events_controller.update_event(session)

    assert event.name == "General Assembly"
    assert event.attendees == 200