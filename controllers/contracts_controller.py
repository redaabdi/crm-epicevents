from sqlalchemy import select
from sqlalchemy.orm import joinedload
from models.models import Contract, Client
from views import app_view, contracts_view
from controllers import authentication_controller
from services.permissions import has_permission
import sentry_sdk


def display_all_contracts(session):
    user = authentication_controller.get_user_from_token(session)
    if not user:
        return
    contracts = session.scalars(
        select(Contract)
        .options(joinedload(Contract.client))  # eviter lazyloading
        .order_by(Contract.id)
    ).all()

    contracts_view.show_contracts(contracts)


def display_contracts_user(session):
    user = authentication_controller.get_user_from_token(session)
    if not user:
        return
    if not has_permission(user, "read_my_contracts"):
        return
    contracts_user = session.scalars(
        select(Contract)
        .options(joinedload(Contract.client))
        .where(
            Contract.client.has(Client.commercial_collaborator_id == user.id)
        )
        .order_by(Contract.id)
    ).all()

    contracts_view.show_contracts(contracts_user)


def display_contracts_user_not_signed(session):
    user = authentication_controller.get_user_from_token(session)
    if not user:
        return
    if not has_permission(user, "read_my_contracts"):
        return
    contracts_user_not_signed = session.scalars(
        select(Contract)
        .options(joinedload(Contract.client))
        .where(
            Contract.client.has(Client.commercial_collaborator_id == user.id)
            & Contract.is_signed.is_(False)
        )
        .order_by(Contract.id)
    ).all()

    contracts_view.show_contracts(contracts_user_not_signed)


def display_contracts_user_not_paid(session):
    user = authentication_controller.get_user_from_token(session)
    if not user:
        return
    if not has_permission(user, "read_my_contracts"):
        return

    contracts_user_not_paid = session.scalars(
        select(Contract)
        .options(joinedload(Contract.client))
        .where(
            Contract.client.has(Client.commercial_collaborator_id == user.id)
            & (Contract.amount_remaining > 0)
        )
        .order_by(Contract.id)
    ).all()

    contracts_view.show_contracts(contracts_user_not_paid)


def create_contract(session):
    user = authentication_controller.get_user_from_token(session)
    if not user:
        return
    if not has_permission(user, "create_contract"):
        return

    clients = session.scalars(select(Client).order_by(Client.id)).all()

    if not clients:
        app_view.show_error("Aucun client disponible.")
        return

    data = contracts_view.ask_new_contract(clients)

    contract = Contract(
        client_id=data["client"].id,
        total_amount=data["total_amount"],
        amount_remaining=data["amount_remaining"],
        is_signed=data["is_signed"],
    )
    session.add(contract)
    session.commit()
    app_view.show_success(
        f"Contrat pour « {contract.client.full_name} » créé."
    )
    if contract.is_signed :
        sentry_sdk.capture_message(f"Contrat signé. Identifiant du contrat : {contract.id}", level="info")


def update_contract(session):
    user = authentication_controller.get_user_from_token(session)
    if not user:
        return
    if not has_permission(user, "update_contract"):
        return

    if user.department.name == "gestion":
        all_contracts = session.scalars(select(Contract)).all()
        contract = contracts_view.ask_choose_contract(
            all_contracts, "Choisissez parmi tout les contrats  :"
        )
    elif user.department.name == "commercial":
        contracts_user = session.scalars(
            select(Contract).where(
                Contract.client.has(
                    Client.commercial_collaborator_id == user.id
                )
            )
        ).all()
        contract = contracts_view.ask_choose_contract(
            contracts_user, "Choisissez parmi les contrats de vos clients  :"
        )

    if not contract:
        return

    was_signed = contract.is_signed
    data = contracts_view.ask_update_contract(contract)

    contract.total_amount = data["total_amount"]
    contract.amount_remaining = data["amount_remaining"]
    contract.is_signed = data["is_signed"]
    if not was_signed and contract.is_signed :
        sentry_sdk.capture_message(f"Contrat signé. Identifiant du contrat : {contract.id}", level="info")

    session.commit()
    app_view.show_success(
        f"Contrat pour « {contract.client.full_name} »  mis à jour."
    )
