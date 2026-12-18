from sqlalchemy import select

from models.models import Collaborator
from services.security import verify_password
from services import jwt_service
from views import app_view


def authenticate(session, email, password):
    collaborator = session.scalar(
        select(Collaborator).where(Collaborator.email == email.strip().lower())
    )
    if collaborator and verify_password(collaborator.password_hash, password):
        return collaborator
    return None


def get_user_from_token(session):
    token = jwt_service.load_token()
    if token :
        collaborator_id = jwt_service.get_user_if_token_valid(token)
        if collaborator_id :
            user_token = session.get(Collaborator, collaborator_id)
            return user_token
    app_view.show_error("Session expirée, reconnectez-vous.")
    return None

