import pygame
import pygame_gui
from game_states.state_helpers import BaseState, StateTransition


class MenuButton(pygame_gui.elements.UIButton):
    def __init__(self,
            text: str = "Button",
            pos: tuple[int, int] = (0, 0),
            size: tuple[int, int] = (200, 40),
            manager=pygame_gui.ui_manager,
            container=pygame_gui.elements.UIPanel,
            next_menu: str | None = None,
            state_transitions: list[StateTransition] | None = None,
        ):
        super().__init__(
            text=text,
            relative_rect=pygame.Rect(pos, size),
            manager=manager,
            container=container
        )
        self.next_menu = next_menu  # Used to store next menu instead of handling that logic on button click
        self.state_transitions = state_transitions  # Holds StateTransition object


back_menu_id = "back"  # This cannot be used as a menu name


class MenuState(BaseState):
    def __init__(self, app):
        super().__init__(app=app)

        self.menu_stack = []

        # Panels for each menu
        self.panel = pygame_gui.elements.UIPanel(
            relative_rect=pygame.Rect((440, 160), (400, 400)),
            manager=self.app.ui_manager
        )

        self.all_menu_buttons = {
            "main": {
                "play": self._add_button("Play", (100, 40), state_transitions=[StateTransition(type_="switch", target="game")]),
                "settings": self._add_button("Settings", (100, 120), next_menu="settings"),
                "quit": self._add_button("Quit", (100, 300), state_transitions=[StateTransition(type_="quit")])
            },
            "game_pause": {
                "resume": self._add_button("Resume", (100, 40), state_transitions=[StateTransition(type_="pop")]),
                "settings": self._add_button("Settings", (100, 120), next_menu="settings"),
                "main_menu": self._add_button("Main Menu", (100, 200), state_transitions=[StateTransition(type_="clear"), StateTransition("push", "menu", {"submenu": "main"})]),
                "quit": self._add_button("Quit", (100, 300), state_transitions=[StateTransition(type_="quit")])
            },
            "settings": {
                "fullscreen": self._add_button("Fullscreen", (100, 120), state_transitions=[StateTransition("setting_change", data="fullscreen")]),
                "windowed": self._add_button("Windowed", (100, 200), state_transitions=[StateTransition("setting_change", data="windowed")]),
                "back": self._add_button("Back", (100, 300), next_menu=back_menu_id)
            },
        }
        self.menu_push("main")

    def __repr__(self):
        return f"MenuState(menu_stack={self.menu_stack})"

    def _add_button(self,
            text: str = "Button",
            pos: tuple[int, int] = (0, 0),
            size: tuple[int, int] = (200, 50),
            next_menu: str = "",
            state_transitions: list[StateTransition] | None = None,
        ):
        return MenuButton(
            pos=pos,
            size=size,
            text=text,
            manager=self.app.ui_manager,
            container=self.panel,
            next_menu=next_menu,
            state_transitions=state_transitions
        )

    def menu_switch(self, menu_name):
        if self.menu_stack:
            self.menu_stack[-1] = menu_name
        else:
            self.menu_stack.append(menu_name)
        self._refresh_buttons()

    def menu_push(self, menu_name):
        self.menu_stack.append(menu_name)
        self._refresh_buttons()

    def menu_pop(self):
        if self.menu_stack:
            self.menu_stack.pop()
        self._refresh_buttons()

    def _refresh_buttons(self):
        # Hide all buttons
        for menu in self.all_menu_buttons.values():
            for button in menu.values():
                button.hide()

        if self.menu_stack:
            current = self.menu_stack[-1]
            for button in self.all_menu_buttons.get(current, {}).values():
                button.show()
        self.panel.show() if self.menu_stack else self.panel.hide()

    def handle_events(self, events):
        for event in events:
            if event.type == pygame.QUIT:
                self.next_transitions.append(StateTransition("quit"))
            elif event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
                if len(self.menu_stack) > 1:
                    self.menu_pop()
                else:
                    self.next_transitions.append(StateTransition("pop"))

            elif event.type == pygame_gui.UI_BUTTON_PRESSED:
                if hasattr(event, "ui_element"):
                    self._handle_button_event(event.ui_element)

            self.app.ui_manager.process_events(event)

    def _handle_button_event(self, button_element):
        if button_element.state_transitions:
            self.next_transitions = self.next_transitions + button_element.state_transitions
        elif not button_element.next_menu == back_menu_id:
            self.menu_push(button_element.next_menu)
        elif button_element.next_menu == back_menu_id:
            self.menu_pop()

    def update(self, time_delta):
        self.app.ui_manager.update(time_delta)

    def render(self, screen):
        if self.menu_stack:
            # Render based on the menu, allows game_state to be seen behind the pause menu
            if self.menu_stack[0] == "main":
                # Add main menu images and fun stuff here
                screen.fill("Dark blue")
        self.app.ui_manager.draw_ui(screen)
