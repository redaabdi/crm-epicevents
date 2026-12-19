from services.database import SessionLocal
from views import app_view, authentication_view
from controllers import (
    authentication_controller,
    collaborators_controller,
    clients_controller,
    contracts_controller,
    events_controller,
)
from services.permissions import has_permission
from services import jwt_service


def run():
    with SessionLocal() as session:
        welcome_menu(session)


def welcome_menu(session):
    jwt_service.delete_token()
    options = [
        ("Se connecter", None, login_menu),
        ("Quitter l'application", None, quit_app),
    ]
    menu_engine("EPICEVENTS", options, session, requires_login=False)


def login_menu(session):
    email, password = authentication_view.ask_credentials()
    user = authentication_controller.authenticate(session, email, password)
    if user:
        jwt_service.save_token(jwt_service.create_token(user.id))
        main_menu(session)
    else:
        app_view.show_error("Email ou mot de passe incorrect.")
        return


def main_menu(session):
    options = [
        ("Gérer les collaborateurs", None, manage_collaborators_menu),
        ("Gérer les clients", None, manage_clients_menu),
        ("Gérer les contrats", None, manage_contracts_menu),
        ("Gérer les évènements", None, manage_events_menu),
        ("Se déconnecter", None, logout),
    ]
    menu_engine("EPICEVENTS", options, session)


def manage_collaborators_menu(session):
    options = [
        (
            "Afficher tout les collaborateur",
            None,
            collaborators_controller.display_collaborators,
        ),
        (
            "Créer un collaborateur",
            "create_collaborator",
            collaborators_controller.create_collaborator,
        ),
        (
            "Modifier un collaborateur",
            "update_collaborator",
            collaborators_controller.update_collaborator,
        ),
        (
            "Supprimer un collaborateur",
            "delete_collaborator",
            collaborators_controller.delete_collaborator,
        ),
        ("Retour", None, go_back),
    ]
    menu_engine("EPICEVENTS - COLLABORATORS", options, session)


def manage_clients_menu(session):
    options = [
        (
            "Afficher tout les clients",
            None,
            clients_controller.display_all_clients,
        ),
        ("Créer un client", "create_client", clients_controller.create_client),
        (
            "Modifier mon client",
            "update_client",
            clients_controller.update_client,
        ),
        ("Retour", None, go_back),
    ]
    menu_engine("EPICEVENTS - CLIENTS", options, session)


def manage_contracts_menu(session):
    options = [
        ("Afficher les contrats", None, display_contracts_menu),
        (
            "Créer un contrat",
            "create_contract",
            contracts_controller.create_contract,
        ),
        (
            "Modifier un contrat",
            "update_contract",
            contracts_controller.update_contract,
        ),
        ("Retour", None, go_back),
    ]
    menu_engine("EPICEVENTS - CONTRACTS", options, session)


def display_contracts_menu(session):
    options = [
        (
            "Afficher tous les contrats",
            None,
            contracts_controller.display_all_contracts,
        ),
        (
            "Afficher mes contrats",
            "read_my_contracts",
            contracts_controller.display_contracts_user,
        ),
        (
            "Afficher mes contrats non signés",
            "read_my_contracts",
            contracts_controller.display_contracts_user_not_signed,
        ),
        (
            "Afficher mes contrats non payés entièrement",
            "read_my_contracts",
            contracts_controller.display_contracts_user_not_paid,
        ),
        ("Retour", None, go_back),
    ]
    menu_engine("EPICEVENTS - CONTRACTS", options, session)


def manage_events_menu(session):
    options = [
        ("Afficher les évènements", None, display_events_menu),
        ("Créer un évènement", "create_event", events_controller.create_event),
        (
            "Modifier un évènement",
            "update_event",
            events_controller.update_event,
        ),
        ("Retour", None, go_back),
    ]
    menu_engine("EPICEVENTS - EVENTS", options, session)


def display_events_menu(session):
    options = [
        (
            "Afficher tous les évènements",
            None,
            events_controller.display_all_events,
        ),
        (
            "Afficher les évènements sans support associé",
            "read_events_no_support",
            events_controller.display_events_no_support,
        ),
        (
            "Afficher mes évènements",
            "read_my_events",
            events_controller.display_my_events,
        ),
        ("Retour", None, go_back),
    ]
    menu_engine("EPICEVENTS - EVENTS", options, session)


def menu_engine(title, options, session, requires_login=True):
    """options = liste de (libellé, permission requise ou None, fonction)."""
    while True:
        if requires_login:
            user = authentication_controller.get_user_from_token(session)
            if not user:
                return
        options_allowed = [
            option
            for option in options
            if option[1] is None or has_permission(user, option[1])
        ]
        selected = app_view.show_menu(
            title, [label for label, _, _ in options_allowed]
        )
        action = options_allowed[selected][2](session)
        if action == "BACK":
            return


def go_back(session):
    return "BACK"


def quit_app(session):
    jwt_service.delete_token()
    exit()


def logout(session):
    jwt_service.delete_token()
    print("Déconnexion réussie.")
    return "BACK"
