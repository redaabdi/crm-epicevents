
import sys
import os
import sentry_sdk
from sqlalchemy import select
from controllers.app_controller import run
from controllers.collaborators_controller import create_collaborator
from models.models import Department, Collaborator
from views import app_view
from services.database import Base, SessionLocal, engine

DEPARTMENTS = ("gestion", "commercial", "support")


def create_user():
    Base.metadata.create_all(engine)
    with SessionLocal() as session:
        existing = set(session.scalars(select(Department.name)).all())
        if not existing :
            for name in DEPARTMENTS:
                if name not in existing:
                    session.add(Department(name=name))
            session.commit()
        if session.scalar(select(Collaborator.id).limit(1)) is not None:
            app_view.show_error(
                "Un collaborateur existe déjà : "
                "connectez-vous pour en créer d'autres."
            )
            return
        create_collaborator(session, first_user=True)


def main():
    sentry_sdk.init(
        dsn=os.getenv("SENTRY_DSN"),
        data_collection={
            "stack_frame_variables": False,
        },
    )
    if len(sys.argv) > 1 and sys.argv[1] == "createuser":
        create_user()
    else:
        run()


if __name__ == "__main__":
    main()
