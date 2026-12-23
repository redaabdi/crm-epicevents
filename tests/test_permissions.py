from models.models import Collaborator, Department
from services.permissions import has_permission, PERMISSIONS

def test_has_permissions():
    for department, permissions in PERMISSIONS.items():
        for permission in permissions:
            user = Collaborator(department=Department(name=department))
            assert has_permission(user, permission)