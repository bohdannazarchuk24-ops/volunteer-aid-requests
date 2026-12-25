ACTIVE_STATUSES = ("Open", "Claimed", "InProgress")
MAX_ACTIVE_REQUESTS = 3

TRANSITIONS: dict[tuple[str, str], str] = {
    ("Open", "claim"): "Claimed",
    ("Open", "cancel"): "Cancelled",
    ("Open", "expire"): "Expired",
    ("Claimed", "startWork"): "InProgress",
    ("Claimed", "release"): "Open",
    ("Claimed", "cancel"): "Cancelled",
    ("InProgress", "fulfill"): "Fulfilled",
    ("InProgress", "pause"): "Claimed",
}


class DomainError(Exception):
    def __init__(self, code: int, message: str):
        super().__init__(message)
        self.code = code
        self.message = message


def next_state(current_status: str, event: str) -> str:
    target = TRANSITIONS.get((current_status, event))
    if target is None:
        raise DomainError(409, f"Transition '{event}' is not allowed from '{current_status}'.")
    return target
