from decimal import Decimal
 
from controllers import contracts_controller
from models.models import Contract
from sqlalchemy import select
from views import contracts_view
 
NEW_CONTRACT_DATA = {
    "total_amount": Decimal("2000"),
    "amount_remaining": Decimal("800"),
    "is_signed": False,
}

 
def test_create(session, collaborators, client, login_as, monkeypatch):

    login_as(collaborators["gestion"])
    data = {**NEW_CONTRACT_DATA, "client": client}
    monkeypatch.setattr(
        contracts_view, "ask_new_contract", lambda clients: data
    )
 
    contracts_controller.create_contract(session)
 
    created = session.scalar(select(Contract).where(Contract.client == client))
    assert created is not None


def test_read(session, collaborators, contract, login_as, monkeypatch):

    login_as(collaborators["support"])
    shown = []
    monkeypatch.setattr(contracts_view, "show_contracts", shown.extend)
 
    contracts_controller.display_all_contracts(session)
 
    assert shown == [contract]
 
 
def test_read_not_signed(
    session, collaborators, contract, login_as, monkeypatch
):
    contract_not_signed = Contract(client=contract.client, **NEW_CONTRACT_DATA)
    session.add(contract_not_signed)
    session.commit()

    login_as(collaborators["commercial"])
    shown = []
    monkeypatch.setattr(contracts_view, "show_contracts", shown.extend)
 
    contracts_controller.display_contracts_user_not_signed(session)
 
    assert shown == [contract_not_signed]
 
 
def test_update(
    session, collaborators, contract, login_as, monkeypatch
):
    
    login_as(collaborators["commercial"])
    monkeypatch.setattr(
        contracts_view,
        "ask_choose_contract",
        lambda choices, message: contract,
    )
    monkeypatch.setattr(
        contracts_view,
        "ask_update_contract",
        lambda contract: NEW_CONTRACT_DATA,
    )
 
    contracts_controller.update_contract(session)
 
    assert contract.total_amount == Decimal("2000")
    assert contract.amount_remaining == Decimal("800")
 