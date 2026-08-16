import pygame
from game_states.state_helpers import BaseState, StateTransition
from game_classes.camera import Camera
from game_classes.ant import Ant
from game_classes.pheromones import Pheromones


START_SIM_SPEED = 1


class GameState(BaseState):
    def __init__(self, app):
        super().__init__(app=app)
        self.camera = Camera(self.app.screen_size, controls=dict(up=pygame.K_w, down=pygame.K_s, left=pygame.K_a, right=pygame.K_d))
        self.pheromones = Pheromones()

        self.sim_speed = START_SIM_SPEED

        self.display_pheromones = False
        self.display_ant_wander_vectors = False

        self.ants = []
        self.food = []
        self.walls = [
            pygame.Rect(0, 0, 100, 1000),
            pygame.Rect(0, 0, 1000, 100),
            pygame.Rect(900, 0, 100, 1000),
            pygame.Rect(0, 900, 1000, 100),
            pygame.Rect(400, 500, 300, 200),
            pygame.Rect(000, 800, 300, 200),
        ]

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
                if event.button == 1:
                    world_pos = self.camera.screen_to_world(event.pos)
                    self.ants.append(Ant(world_pos[0], world_pos[1], self.pheromones, True))
                if event.button == 3:
                    world_pos = self.camera.screen_to_world(event.pos)
                    self.ants.append(Ant(world_pos[0], world_pos[1], self.pheromones, False))
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_EQUALS:
                    self.sim_speed += 1
                elif event.key == pygame.K_MINUS:
                    self.sim_speed -= 1
                if event.key == pygame.K_p:
                    if self.display_pheromones:
                        self.display_pheromones = False
                    else:
                        self.display_pheromones = True

        self.camera.handle_frame_input()

        pressed = pygame.key.get_pressed()
        if pressed[pygame.K_k]:
            mouse_pos = pygame.mouse.get_pos()
            world_pos = self.camera.screen_to_world(mouse_pos)
            for _ in range(100):
                self.ants.append(Ant(world_pos[0], world_pos[1], self.pheromones))

    def update(self, delta_time):
        for _ in range(self.sim_speed):
            for ant in self.ants:
                ant.update(self.walls)

        self.pheromones.evaporate(sim_speed=self.sim_speed)

    def render(self, screen):
        screen.fill("light blue")

        for rect in self.walls:
            pygame.draw.rect(screen, "blue", self.camera.world_rect_to_screen(rect))

        if self.display_pheromones:
            for (x, y) in self.pheromones.explore_grid.keys():
                rect = pygame.Rect((x, y), (self.pheromones.cell_size, self.pheromones.cell_size))
                pygame.draw.rect(screen, "green", self.camera.world_rect_to_screen(rect))
            for (x, y) in self.pheromones.return_grid.keys():
                rect = pygame.Rect((x, y), (self.pheromones.cell_size, self.pheromones.cell_size))
                pygame.draw.rect(screen, "yellow", self.camera.world_rect_to_screen(rect))

        text_surface_a = self.app.font.render(f"Sim Speed: {self.sim_speed}, Ants: {len(self.ants)}, Pheromones: {len(self.pheromones.explore_grid)}", True, "white")
        screen.blit(text_surface_a, (10, 10))

        for ant in self.ants:
            screen_pos = self.camera.world_to_screen(ant.position)

            screen_radius = int(ant.radius * self.camera.zoom)
            pygame.draw.circle(screen, "red", screen_pos, screen_radius)

            if self.display_ant_wander_vectors:
                pygame.draw.line(screen, "red", screen_pos, (screen_pos[0] + (ant.wander_vector.x * 50), screen_pos[1] + (ant.wander_vector.y * 50)), 5)
