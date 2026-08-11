
class StateTransition:
    def __init__(self,
            type_: str, target: str | None = None,
            data: str | None = None
        ):
        self.type = type_  # e.g., "push", "pop", "switch", "quit", "clear"
        self.target = target  # e.g., "editor", "menu"
        self.data = data  # Optional extra info

    def __repr__(self):
        return f"StateTransition(type={self.type}, target={self.target}, data={self.data})"


class BaseState:
    def __init__(self, app):
        self.app = app
        self.next_transitions = []

    def __repr__(self):
        return f"BaseState(app={self.app}, next_transitions={self.next_transitions})"

    def handle_events(self, events):
        pass

    def update(self, delta_time):
        pass

    def render(self, screen):
        pass
