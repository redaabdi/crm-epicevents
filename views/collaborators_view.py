from rich.console import Console
from rich.prompt import Prompt
from rich.table import Table
from views.app_view import ask_new_field, ask_update_field

console = Console()


def show_collaborators(collaborators):
    if not collaborators:
        console.print("Aucun collaborateur.")
        return
    table = Table(title="Collaborateurs", show_lines=True)
    table.add_column("Numéro d'employé")
    table.add_column("Nom complet")
    table.add_column("Email")
    table.add_column("Département")
    for c in collaborators:
        table.add_row(
            c.employee_number, c.full_name, c.email, c.department.name
        )
    console.print(table)


def ask_new_collaborator(departments):
    employee_number = ask_new_field("Numéro d'employé")
    full_name = ask_new_field("Nom complet")
    email = ask_new_field("Email", lower=True)
    password = ask_new_field("Mot de passe", password=True)

    console.print("\nDépartement :")
    for i, d in enumerate(departments, start=1):
        console.print(f"{i}. {d.name}")
    choice = Prompt.ask(
        "Département",
        choices=[str(i) for i in range(1, len(departments) + 1)],
    )
    return {
        "employee_number": employee_number,
        "full_name": full_name,
        "email": email,
        "password": password,
        "department_id": departments[int(choice) - 1].id,
    }


def ask_choose_collaborator(collaborators):
    console.print("\nChoisissez parmi les collaborateurs :")
    console.print("0. Annuler")
    for i, c in enumerate(collaborators, start=1):
        console.print(
            f"{i}. {c.full_name} ({c.employee_number}) - {c.department.name}"
        )
    choice = Prompt.ask(
        "Votre choix",
        choices=[str(i) for i in range(0, len(collaborators) + 1)],
    )
    if choice == "0":
        return None
    return collaborators[int(choice) - 1]


def ask_update_collaborator(collaborator, departments):
    console.print(
        "\n[dim italic]Entrée = conserver la valeur actuelle.[/dim italic]"
    )
    employee_number = ask_update_field(
        "Numéro d'employé", default_field=collaborator.employee_number
    )
    full_name = ask_update_field(
        "Nom complet", default_field=collaborator.full_name
    )
    email = ask_update_field(
        "Email", default_field=collaborator.email, lower=True
    )
    password = ask_update_field(
        "Mot de passe", default_field="", password=True
    )

    console.print("\nDépartements :")
    for department in departments:
        console.print(f"{department.id}. {department.name}")
    department_id = Prompt.ask(
        "Département",
        choices=[str(department.id) for department in departments],
        default=str(collaborator.department.id),
    )
    return {
        "employee_number": employee_number,
        "full_name": full_name,
        "email": email,
        "password": password,
        "department_id": int(department_id),
    }
