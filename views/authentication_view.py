from rich.prompt import Prompt


def ask_credentials():
    email = Prompt.ask("Email")
    password = Prompt.ask("Mot de passe", password=True)
    return email, password
