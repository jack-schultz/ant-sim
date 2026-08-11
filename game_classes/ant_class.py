import pygame


class Ant():
    def __init__(self, x, y):
        self.position = pygame.Vector2(x, y)  # Sub-pixel location tracking

        self.speed = 1
        self.velocity = pygame.Vector2(1, 1).normalize() * self.speed

        self.radius = 5
        self.square_radius = self.radius * 2

        # How far the ant can sense walls
        self.sensor_distance = 10

        self.rect = pygame.Rect(self.position, (self.square_radius, self.square_radius))

    def move(self, walls: list[pygame.Rect]):
        self.position += self.velocity
        self.rect.center = self.position

        px = self.position.x
        py = self.position.y

        vx = self.velocity.x
        vy = self.velocity.y

        sensor = self.sensor_distance
        sensor_sq = sensor * sensor

        avoidance_x = 0.0
        avoidance_y = 0.0

        for wall in walls:

            # ---------------------------------------------------------
            # Hard collision
            # ---------------------------------------------------------
            if wall.colliderect(self.rect):
                dx_left = self.rect.right - wall.left
                dx_right = wall.right - self.rect.left
                dy_top = self.rect.bottom - wall.top
                dy_bottom = wall.bottom - self.rect.top

                if dx_left <= dx_right and dx_left <= dy_top and dx_left <= dy_bottom:
                    self.rect.right = wall.left

                elif dx_right <= dy_top and dx_right <= dy_bottom:
                    self.rect.left = wall.right

                elif dy_top <= dy_bottom:
                    self.rect.bottom = wall.top

                else:
                    self.rect.top = wall.bottom

                self.position.x = self.rect.centerx
                self.position.y = self.rect.centery

                px = self.position.x
                py = self.position.y

            # ---------------------------------------------------------
            # Sensor broad-phase
            # ---------------------------------------------------------
            if (
                    px < wall.left - sensor or
                    px > wall.right + sensor or
                    py < wall.top - sensor or
                    py > wall.bottom + sensor
            ):
                continue

            # ---------------------------------------------------------
            # Closest point on wall
            # ---------------------------------------------------------
            closest_x = max(wall.left, min(px, wall.right))
            closest_y = max(wall.top, min(py, wall.bottom))

            dx = px - closest_x
            dy = py - closest_y

            distance_sq = dx * dx + dy * dy

            if distance_sq == 0.0 or distance_sq > sensor_sq:
                continue

            # Moving toward wall?
            #
            # to_wall = (-dx, -dy)
            #
            # velocity dot to_wall > 0
            # vx * -dx + vy * -dy > 0
            #
            # Therefore:
            # vx * dx + vy * dy < 0
            if vx * dx + vy * dy >= 0.0:
                continue

            distance = distance_sq ** 0.5

            # Stronger as we approach wall.
            strength = 1.0 - distance / sensor

            # Equivalent to:
            #
            # avoidance += away.normalize() * strength
            #
            # without creating a Vector2 or calling normalize().
            factor = strength / distance

            avoidance_x += dx * factor
            avoidance_y += dy * factor

        # -------------------------------------------------------------
        # Apply accumulated avoidance
        # -------------------------------------------------------------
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

        self.rect.center = self.position
