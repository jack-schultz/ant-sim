import pygame


class Ant():
    def __init__(self, x, y):
        self.position = pygame.Vector2(x, y)  # Sub-pixel location tracking
        self.radius = 50

    def draw(self, surface):
        pygame.draw.circle(surface, "green", self.position, self.radius)
