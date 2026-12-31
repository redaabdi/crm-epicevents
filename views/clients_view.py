from rich.console import Console
from rich.table import Table
from rich.prompt import Prompt
from views.app_view import ask_new_field, ask_update_field

console = Console()


def show_clients(clients):
    if not clients:
        console.print("Aucun client.")
        return
    table = Table(title="Clients", show_lines=True)

    for column in (
        "Nom complet",
        "Entreprise",
        "Collaborateur commercial associé",
        "Email",
        "Numéro de téléphone",
        "Créé le",
        "Mis à jour le",
    ):
        table.add_column(column)

    for c in clients:
        table.add_row(
            c.full_name,
            c.company_name,
            c.commercial_collaborator.full_name,
            c.email,
            c.phone_number,
            c.date_created.strftime("%d/%m/%Y"),
            c.date_updated.strftime("%d/%m/%Y"),
        )
    console.print(table)


def ask_new_client():
    full_name = ask_new_field("Nom complet")
    email = ask_new_field("Email", lower=True)
    phone_number = ask_new_field("Phone number")
    company_name = ask_new_field("Company name")

    return {
        "full_name": full_name,
        "email": email,
        "phone_number": phone_number,
        "company_name": company_name,
    }


def ask_choose_client(clients):
    console.print("\nChoisissez parmi vos clients :")
    console.print("0. Annuler")
    for i, c in enumerate(clients, start=1):
        console.print(f"{i}. {c.full_name} ({c.company_name}) - {c.email}")
    choice = Prompt.ask(
        "Votre choix",
        choices=[str(i) for i in range(0, len(clients) + 1)],
    )
    if choice == "0":
        return None
    return clients[int(choice) - 1]


def ask_update_client(client):
    console.print(
        "\n[dim italic]Entrée = conserver la valeur actuelle.[/dim italic]"
    )
    full_name = ask_update_field("Nom complet", default_field=client.full_name)
    email = ask_update_field("Email", default_field=client.email, lower=True)
    phone_number = ask_update_field(
        "Phone number", default_field=client.phone_number
    )
    company_name = ask_update_field(
        "Company name", default_field=client.company_name
    )

    return {
        "full_name": full_name,
        "email": email,
        "phone_number": phone_number,
        "company_name": company_name,
    }
