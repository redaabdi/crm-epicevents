from rich.console import Console
from rich.table import Table
from rich.prompt import Prompt
from views.app_view import ask_new_field, ask_update_field

console = Console()


def show_events(events):
    if not events:
        console.print("Aucun évènement associé à la base.")
        return
    table = Table(title="Évènements", show_lines=True)
    table.add_column("Nom")
    table.add_column("Client associé")
    table.add_column("Date de début")
    table.add_column("Date de fin")
    table.add_column("Collaborateur support associé")
    table.add_column("Adresse")
    table.add_column("Invités")
    table.add_column("Notes")

    for e in events:
        table.add_row(
            e.name,
            e.contract.client.full_name,
            e.date_start.strftime("%d/%m/%Y %H:%M"),
            e.date_end.strftime("%d/%m/%Y %H:%M"),
            (
                e.support_collaborator.full_name
                if e.support_collaborator
                else "Non assigné"
            ),
            e.location,
            str(e.attendees),
            e.notes,
        )
    console.print(table)


def ask_new_event(contracts):
    name = ask_new_field("Nom de l'évènement")
    console.print("\n Contrats dont vous êtes responsable du client :")
    for i, c in enumerate(contracts, start=1):
        console.print(
            f"{i}. Contrat nº{c.id} ({c.client.full_name}) - "
            f"Créé le {c.date_created}"
        )
    choice = Prompt.ask(
        "Contrat lié à cet évènement :",
        choices=[str(i) for i in range(1, len(contracts) + 1)],
    )
    date_start = ask_new_field("Date de début", date=True)
    date_end = ask_new_field("Date de fin", date=True)
    location = ask_new_field("Adresse")
    attendees = ask_new_field("Nombre d'invités", integer=True)
    notes = ask_new_field("Notes (facultatif)", required=False)

    return {
        "name": name,
        "contract_id": contracts[int(choice) - 1].id,
        "date_start": date_start,
        "date_end": date_end,
        "location": location,
        "attendees": attendees,
        "notes": notes,
    }


def ask_choose_event(events, message):
    console.print(f"\n{message}")
    console.print("0. Annuler")
    for i, e in enumerate(events, start=1):
        console.print(
            f"{i}. Évènement {e.name} pour le client "
            f"{e.contract.client.full_name}"
        )
    choice = Prompt.ask(
        "Votre choix",
        choices=[str(i) for i in range(0, len(events) + 1)],
    )
    if choice == "0":
        return None
    return events[int(choice) - 1]


def ask_update_event_for_support(event):
    console.print(
        "\n[dim italic]Entrée = conserver la valeur actuelle.[/dim italic]"
    )
    name = ask_update_field("Nom de l'évènement", default_field=event.name)
    date_start = ask_update_field(
        "Date de début",
        default_field=event.date_start.strftime("%d/%m/%Y %H:%M"),
        date=True,
    )
    date_end = ask_update_field(
        "Date de fin",
        default_field=event.date_end.strftime("%d/%m/%Y %H:%M"),
        date=True,
    )
    location = ask_update_field("Adresse", default_field=event.location)
    attendees = ask_update_field(
        "Nombre d'invités", default_field=str(event.attendees), integer=True
    )
    notes = ask_update_field("Notes (facultatif)", default_field=event.notes)

    return {
        "name": name,
        "date_start": date_start,
        "date_end": date_end,
        "location": location,
        "attendees": attendees,
        "notes": notes,
    }


def ask_update_event_for_gestion(event, support_collaborators):
    console.print(
        "\n[dim italic]Entrée = conserver la valeur actuelle.[/dim italic]"
    )
    console.print("\nCollaborateurs de support :")
    console.print("0. Aucun support")
    for s in support_collaborators:
        console.print(f"{s.id}. {s.full_name} ({s.employee_number})")
    support_id = Prompt.ask(
        "Associer un collaborateur de support",
        choices=["0"] + [str(s.id) for s in support_collaborators],
        default=str(event.support_collaborator_id or 0),
    )

    return {
        "support_collaborator_id": int(support_id) or None,
    }
