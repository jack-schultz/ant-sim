# /// script
# dependencies = [
#  "pygame-ce",
#  "pygame-gui",
#  "python-i18n",
# ]
# ///

import asyncio
import sys
import pygame
import pygame_gui
from game_states.menu_state import MenuState
from game_states.game_state import GameState

WIDTH, HEIGHT = 1280, 720  # Use 320x180 or multiples


class App:
    def __init__(self):
        pygame.init()
        self.font = pygame.font.SysFont("Arial", 36)

        self.clock = pygame.time.Clock()
        if sys.platform in ('emscripten','wasi'):
            self.screen = pygame.display.set_mode((WIDTH, HEIGHT))
        else:
            self.screen = pygame.display.set_mode((WIDTH, HEIGHT), pygame.SCALED | pygame.RESIZABLE, vsync=1)

        self.screen_size = (WIDTH, HEIGHT)
        self.ui_manager = pygame_gui.UIManager((WIDTH, HEIGHT))
        self.grid_size = 16

        self.fps = 60

        self.state_instances = {
            "menu": MenuState(app=self),
            "game": GameState(app=self),
        }
        self.state_stack = [self.state_instances["menu"]]
        self.running = True

    def __repr__(self):
        return f"App(state_stack={self.state_stack})"

    async def run(self):
        while self.running:
            self._handle_events()
            self._handle_state_transitions()
            self._update()
            self._render()
            await asyncio.sleep(0)  # Yield to web

        pygame.quit()

    def _handle_events(self):
        events = pygame.event.get()
        self.state_stack[-1].handle_events(events)

    def _handle_state_transitions(self):
        current_state = self.state_stack[-1]
        transitions = current_state.next_transitions

        if len(transitions) < 1:
            return

        for transition in transitions:
            # Run custom actions from transition.data
            if transition.data:
                if transition.target:
                    state = self.state_instances[transition.target]
                else:
                    state = self.state_stack[-1]

                # Custom actions depending on transition.data
                if "submenu" in transition.data:
                    state.menu_switch(transition.data["submenu"])

            if transition.type == "quit":
                self.running = False

            elif transition.type == "switch":
                state = self.state_instances[transition.target]
                self.state_stack[-1] = state

            elif transition.type == "push":
                state = self.state_instances[transition.target]
                self.state_stack.append(state)  # Add the new state to front of stack

            elif transition.type == "setting_change":
                if "fullscreen" in transition.data:
                    self.screen = pygame.display.set_mode(self.screen_size, pygame.FULLSCREEN)
                if "windowed" in transition.data:
                    self.screen = pygame.display.set_mode(self.screen_size, pygame.SCALED | pygame.RESIZABLE, vsync=1)

            elif transition.type == "pop":
                # Pops the top-most state
                if len(self.state_stack) > 1:
                    self.state_stack.pop()

            elif transition.type == "clear":
                # Removes all states
                self.state_stack.clear()

            # Call a method on the 2nd-top-most state. Can be used in menus to run a method when a button is pressed. Used for Save and Load buttons
            elif transition.type == "call":
                method = getattr(self.state_stack[-2], transition.target)
                if callable(method):
                    method(**transition.data)

        # Always reset transition after all handled
        self.state_stack[-1].next_transitions = []

    def _update(self):
        caption = f"{int(self.clock.get_fps()):02d} FPS"
        pygame.display.set_caption(caption)
        time_delta = self.clock.tick(self.fps) / 1000.0
        self.state_stack[-1].update(time_delta)

    def _render(self):
        self.screen.fill("hot pink")  # This is the background behind every state, this should not be seen.

        for state in self.state_stack:
            state.render(self.screen)

        pygame.display.flip()


app = App()
asyncio.run(app.run())
