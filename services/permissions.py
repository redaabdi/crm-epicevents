PERMISSIONS = {
    "gestion": {
        "create_collaborator",
        "update_collaborator",
        "delete_collaborator",
        "create_contract",
        "update_contract",
        "update_event",
        "read_events_no_support",
    },
    "commercial": {
        "create_client",
        "update_client",
        "update_contract",
        "create_event",
        "read_my_contracts",
    },
    "support": {"update_event", "read_my_events"},
}


def has_permission(user, permission):
    return permission in PERMISSIONS.get(user.department.name, set())
