from rich.console import Console
from rich.table import Table
from rich.prompt import Prompt, Confirm
from views.app_view import ask_new_field, ask_update_field

console = Console()


def show_contracts(contracts):
    if not contracts:
        console.print("Aucun contrat associé à la base.")
        return
    table = Table(title="Contrats", show_lines=True)
    table.add_column("Client associé")
    table.add_column("Montant total")
    table.add_column("Montant restant à payer")
    table.add_column("Date de création")
    table.add_column("Signature")

    for c in contracts:
        table.add_row(
            c.client.full_name,
            f"{c.total_amount} €",
            f"{c.amount_remaining} €",
            c.date_created.strftime("%d/%m/%Y"),
            "Oui" if c.is_signed else "Non",
        )
        
    console.print(table)


def ask_new_contract(clients):
    console.print("\n Clients :")
    for i, c in enumerate(clients, start=1):
        console.print(
            f"{i}. {c.full_name} ({c.company_name}) - "
            f"{c.date_created.strftime('%d/%m/%Y')}"
        )
    choice = Prompt.ask(
        "Client concerné par le contrat :",
        choices=[str(i) for i in range(1, len(clients) + 1)],
    )
    total_amount = ask_new_field("Montant total à payer", decimal=True)
    amount_remaining = ask_new_field("Montant restant à payer", decimal=True)
    is_signed = Confirm.ask("Contrat signé ?", default=False)

    return {
        "client": clients[int(choice) - 1],
        "total_amount": total_amount,
        "amount_remaining": amount_remaining,
        "is_signed": is_signed,
    }


def ask_choose_contract(contracts, message):
    console.print(f"\n{message}")
    console.print("0. Annuler")
    for i, c in enumerate(contracts, start=1):
        console.print(
            f"{i}. Contrat nº{c.id} ({c.client.full_name}) - "
            f"Créé le {c.date_created}"
        )
    choice = Prompt.ask(
        "Votre choix",
        choices=[str(i) for i in range(0, len(contracts) + 1)],
    )
    if choice == "0":
        return None
    return contracts[int(choice) - 1]


def ask_update_contract(contract):
    console.print(
        "\n[dim italic]Entrée = conserver la valeur actuelle.[/dim italic]"
    )
    total_amount = ask_update_field(
        "total_amount", default_field=str(contract.total_amount), decimal=True
    )
    amount_remaining = ask_update_field(
        "amount_remaining",
        default_field=contract.amount_remaining,
        decimal=True,
    )
    is_signed = Confirm.ask("Contrat signé ?", default=str(contract.is_signed))

    return {
        "total_amount": total_amount,
        "amount_remaining": amount_remaining,
        "is_signed": is_signed,
    }
