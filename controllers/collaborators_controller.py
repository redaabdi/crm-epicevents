from sqlalchemy import select
from models.models import Collaborator, Department
from services.security import hash_password
from services.permissions import has_permission
from views import app_view, collaborators_view
from controllers import authentication_controller
from sqlalchemy.orm import joinedload
from sqlalchemy.exc import IntegrityError
import sentry_sdk

def display_collaborators(session):
    user = authentication_controller.get_user_from_token(session)
    if not user:
        return
    collaborators = session.scalars(
        select(Collaborator)
        .options(joinedload(Collaborator.department))
        .order_by(Collaborator.id)
    ).all()

    collaborators_view.show_collaborators(collaborators)


def create_collaborator(session, first_user=False):
    if not first_user:
        user = authentication_controller.get_user_from_token(session)
        if not user:
            return
        if not has_permission(user, "create_collaborator"):
            return
        departments = session.scalars(
            select(Department).order_by(Department.name)
        ).all()
    else:
        departments = session.scalars(
            select(Department).where(Department.name == "gestion")
        ).all()

    data = collaborators_view.ask_new_collaborator(departments)

    already_exists = session.scalar(
        select(Collaborator).where(
            (Collaborator.email == data["email"])
            | (Collaborator.employee_number == data["employee_number"])
        )
    )
    if already_exists:
        app_view.show_error("Cet email ou ce numéro d'employé existe déjà.")
        return

    collaborator = Collaborator(
        employee_number=data["employee_number"],
        full_name=data["full_name"],
        email=data["email"],
        password_hash=hash_password(data["password"]),
        department_id=data["department_id"],
    )
    session.add(collaborator)
    session.commit()
    app_view.show_success(f"Collaborateur « {collaborator.full_name} » créé.")
    sentry_sdk.capture_message(f"Collaborateur créé. Identifiant : {collaborator.id}", level="info")


def update_collaborator(session):
    user = authentication_controller.get_user_from_token(session)
    if not user:
        return
    if not has_permission(user, "update_collaborator"):
        return

    collaborators = session.scalars(
        select(Collaborator).options(joinedload(Collaborator.department))
    ).all()
    collaborator = collaborators_view.ask_choose_collaborator(collaborators)
    if not collaborator:
        return
    departments = session.scalars(
        select(Department).order_by(Department.id)
    ).all()
    data = collaborators_view.ask_update_collaborator(
        collaborator, departments
    )

    already_exists = session.scalar(
        select(Collaborator).where(
            (
                (Collaborator.email == data["email"])
                | (Collaborator.employee_number == data["employee_number"])
            )
            & (Collaborator.id != collaborator.id)
        )
    )
    if already_exists:
        app_view.show_error(
            "Cet email ou ce numéro d'employé est déjà utilisé."
        )
        return

    collaborator.employee_number = data["employee_number"]
    collaborator.full_name = data["full_name"]
    collaborator.email = data["email"]
    collaborator.department_id = data["department_id"]
    if data["password"]:
        collaborator.password_hash = hash_password(data["password"])

    session.commit()
    app_view.show_success(
        f"Collaborateur « {collaborator.full_name} » modifié."
    )
    sentry_sdk.capture_message(f"Collaborateur modifié. Identifiant : {collaborator.id}", level="info")


def delete_collaborator(session):
    user = authentication_controller.get_user_from_token(session)
    if not user:
        return
    if not has_permission(user, "delete_collaborator"):
        return

    collaborators = session.scalars(
        select(Collaborator).options(joinedload(Collaborator.department))
    ).all()
    collaborator = collaborators_view.ask_choose_collaborator(collaborators)
    if not collaborator:
        return

    if not app_view.confirm(f"Supprimer « {collaborator.full_name} » ?"):
        return

    try:
        collaborator_id = collaborator.id
        session.delete(collaborator)
        session.commit()
    except IntegrityError:
        session.rollback()
        app_view.show_error(
            "Suppression impossible : ce collaborateur est lié à des clients."
        )
        return
    sentry_sdk.capture_message(f"Collaborateur supprimé. Identifiant : {collaborator_id}", level="info")
    app_view.show_success("Collaborateur supprimé.")
