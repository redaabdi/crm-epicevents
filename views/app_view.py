from rich.console import Console
from rich.prompt import Prompt, Confirm
from decimal import Decimal, InvalidOperation
from datetime import datetime

console = Console()


def show_error(message):
    console.print(f"[red]{message}[/red]")


def show_success(message):
    console.print(f"[green]{message}[/green]")


def confirm(message):
    return Confirm.ask(message, default=False)


def show_menu(title, labels):
    space = " " * ((32 - len(title)) // 2)
    console.print("\n[bold blue]================================[/bold blue]")
    console.print(f"[bold blue]{space}{title}[/bold blue]")
    console.print("[bold blue]================================[/bold blue]\n")

    index = 1
    for label in labels:
        console.print(f"{index}. {label}")
        index += 1
    console.print(
        "\n[dim italic]Les options affichées dépendent\n"
        "de vos droits.[/dim italic]\n"
    )
    choice = Prompt.ask(
        "Votre choix",
        choices=[str(index) for index in range(1, len(labels) + 1)],
    )
    return int(choice) - 1


def ask_new_field(
    message,
    required=True,
    password=False,
    decimal=False,
    lower=False,
    date=False,
    integer=False,
):
    while True:
        if password:
            field = Prompt.ask(message, password=True)
        else:
            field = Prompt.ask(message)
        if required and not field:
            show_error("Le champ ne peut pas être vide")
            continue
        if decimal:
            try:
                field = Decimal(field)
            except InvalidOperation:
                show_error("Le champ doit être un nombre décimal")
                continue
        if date:
            try:
                field = datetime.strptime(field, "%d/%m/%Y %H:%M")
            except ValueError:
                show_error("Format attendu : JJ/MM/AAAA HH:MM")
                continue
        if integer:
            try:
                field = int(field)
            except ValueError:
                show_error("Le champ doit être un nombre entier")
                continue
        return field.lower() if lower else field


def ask_update_field(
    message,
    default_field,
    password=False,
    decimal=False,
    lower=False,
    date=False,
    integer=False,
):
    while True:
        if password:
            field = Prompt.ask(message, password=True, default=default_field)
        else:
            field = Prompt.ask(message, default=default_field)
        if decimal:
            try:
                field = Decimal(field)
            except InvalidOperation:
                show_error("Le champ doit être un nombre décimal")
                continue
        if date:
            try:
                field = datetime.strptime(field, "%d/%m/%Y %H:%M")
            except ValueError:
                show_error("Format attendu : JJ/MM/AAAA HH:MM")
                continue
        if integer:
            try:
                field = int(field)
            except ValueError:
                show_error("Le champ doit être un nombre entier")
                continue
        return field.lower() if lower else field
