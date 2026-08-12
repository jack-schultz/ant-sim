import pygame


class Ant():
    def __init__(self, x, y, pheromone_grid):
        self.position = pygame.Vector2(x, y)  # Sub-pixel location tracking
        self.pheromone_grid = pheromone_grid

        self.speed = 1
        self.velocity = pygame.Vector2(1, 1).normalize() * self.speed

        self.radius = 5
        self.square_radius = self.radius * 2

        self.sensor_distance = 50  # How far the ant can sense walls
        self.turn_factor = 0.08  # The shorted the sensor_distance, the more turning an ant will need to prevent collision

        self.rect = pygame.Rect(self.position, (self.square_radius, self.square_radius))

    def update(self, walls: list[pygame.Rect]):
        self.position += self.velocity
        self.rect.center = self.position

        # Hard collision prevents an ant entering a wall by setting the relevant velocity axis to zero
        self._hard_collisions(walls)
        self._turn_from_walls(walls)
        self.rect.center = self.position

        self.pheromone_grid.deposit(round(self.position.x), round(self.position.y))

    def _turn_from_walls(self, walls):
        # Convert all python vectors to x, y floats for efficient calcs
        # Collision may have changed both position and velocity
        # so record them AFTER collision resolution
        pos_x = self.position.x
        pos_y = self.position.y

        # Avoidance vector which will be added to current velocity
        avoidance_x = 0.0
        avoidance_y = 0.0

        # Sensor information
        sensor = self.sensor_distance
        sensor_squared = sensor * sensor

        for wall in walls:
            # Point is within a rect inflated by sensor_distance
            if (
                pos_x < wall.left - sensor or
                pos_x > wall.right + sensor or
                pos_y < wall.top - sensor or
                pos_y > wall.bottom + sensor
            ):
                continue

            # Calc closest point on wall
            closest_x = max(wall.left, min(pos_x, wall.right))
            closest_y = max(wall.top, min(pos_y, wall.bottom))

            # Distance to wall
            dist_wall_x = pos_x - closest_x
            dist_wall_y = pos_y - closest_y

            # Checks if magnitude is zero to revent divide by zero error
            # Checks distance isn't more than sensor, if it is, the wall is too far away for the ant to see
            distance_sq = dist_wall_x * dist_wall_x + dist_wall_y * dist_wall_y
            if distance_sq == 0.0 or distance_sq > sensor_squared:
                continue

            distance = distance_sq ** 0.5

            # Stronger as we approach wall.
            strength = 1.0 - distance / sensor
            strength = strength ** 3

            # Equivalent to:
            # avoidance += away.normalize() * strength
            # without creating a Vector2 or calling normalize().
            factor = (strength / distance)

            # Apply turn factor to edit how well the ant is able to turn
            factor *= self.turn_factor

            avoidance_x += dist_wall_x * factor
            avoidance_y += dist_wall_y * factor

        avoidance_sq = (
            avoidance_x * avoidance_x +
            avoidance_y * avoidance_y
        )

        if avoidance_sq > 0.0:
            self.velocity.x += avoidance_x
            self.velocity.y += avoidance_y

            velocity_sq = (
                self.velocity.x * self.velocity.x +
                self.velocity.y * self.velocity.y
            )

            if velocity_sq > 0.0:
                factor = self.speed / (velocity_sq ** 0.5)

                self.velocity.x *= factor
                self.velocity.y *= factor

    def _hard_collisions(self, walls):
        for wall in walls:
            if not wall.colliderect(self.rect):
                continue

            dx_left = self.rect.right - wall.left
            dx_right = wall.right - self.rect.left
            dy_top = self.rect.bottom - wall.top
            dy_bottom = wall.bottom - self.rect.top

            if dx_left <= dx_right and dx_left <= dy_top and dx_left <= dy_bottom:
                self.rect.right = wall.left
                self.velocity.x = 0

            elif dx_right <= dy_top and dx_right <= dy_bottom:
                self.rect.left = wall.right
                self.velocity.x = 0

            elif dy_top <= dy_bottom:
                self.rect.bottom = wall.top
                self.velocity.y = 0

            else:
                self.rect.top = wall.bottom
                self.velocity.y = 0

            self.position.x = self.rect.centerx
            self.position.y = self.rect.centery
