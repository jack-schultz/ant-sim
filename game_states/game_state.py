import pygame
from game_states.state_helpers import BaseState, StateTransition
from game_classes.camera_class import Camera
from game_classes.ant_class import Ant


class GameState(BaseState):
    def __init__(self, app):
        super().__init__(app=app)
        self.camera = Camera(self.app.screen_size, controls=dict(up=pygame.K_w, down=pygame.K_s, left=pygame.K_a, right=pygame.K_d))

        self.ants = []
        self.food = []

        self.background_rect = pygame.Rect(0, 0, 1000, 1000)

    def __repr__(self):
        return f"GameState(camera={self.camera}, ants={self.ants}, food={self.food})"

    def handle_events(self, events):
        for event in events:
            self.camera.handle_event_input(event)

            if event.type == pygame.QUIT:
                self.next_transitions = [StateTransition("quit")]
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    self.next_transitions.append(StateTransition("push", "menu", {"submenu": "game_pause"}))


            # === Game Events ===
            if event.type == pygame.MOUSEBUTTONDOWN:
                self.ants.append(Ant(100, 100))

        self.camera.handle_frame_input()

    def update(self, delta_time):
        pass

    def render(self, screen):
        screen.fill("light blue")

        pygame.draw.rect(screen, "blue", self.camera.world_rect_to_screen(self.background_rect))
        for ant in self.ants:
            screen_pos = self.camera.world_to_screen(ant.position)

            screen_radius = int(ant.radius * self.camera.zoom)
            pygame.draw.circle(screen, "green", screen_pos, screen_radius)
