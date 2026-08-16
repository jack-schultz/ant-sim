import math
import pygame
import random


class Ant():
    def __init__(self, x, y, pheromones, is_exploring:bool = True):
        self.position = pygame.Vector2(x, y)  # Sub-pixel location tracking
        self.pheromones = pheromones
        self.is_exploring = is_exploring

        self.speed = 1
        self.velocity = pygame.Vector2(1, 0)
        self.velocity.rotate_ip(random.randint(0, 360))
        self.velocity *= self.speed

        self.radius = 5
        self.square_radius = self.radius * 2

        self.sensor_distance = 50  # How far the ant can sense walls
        self.turn_factor = 0.08  # The shorted the sensor_distance, the more turning an ant will need to prevent collision

        self.wander_strength = 0.1  # What % of wander_vector is added to velocity
        self.wander_amount = 5  # How many degrees the wander_vector changes by each frame

        self.wander_vector = pygame.Vector2(1, 0)
        self.wander_vector.rotate_ip(random.randint(0, 360))

        self.rect = pygame.Rect(self.position, (self.square_radius, self.square_radius))

    def update(self, walls: list[pygame.Rect]):
        self.position += self.velocity
        self.rect.center = self.position

        # Hard collision prevents an ant entering a wall by setting the relevant velocity axis to zero
        self._hard_collisions(walls)
        self._turn_from_walls(walls)

        self._wander()
        self._turn_toward_pheromones()

        self.rect.center = self.position

        self.pheromones.deposit(round(self.position.x), round(self.position.y), self.is_exploring)

    def _wander(self):
        self.wander_vector.rotate_ip(random.randint(-self.wander_amount, self.wander_amount))
        self.velocity += self.wander_vector * self.wander_strength
        self.velocity.scale_to_length(self.speed)

    def turn_toward_vector(self, vector_x, vector_y):
        turn_sq = (
                vector_x * vector_x +
                vector_y * vector_y
        )

        if turn_sq > 0.0:
            self.velocity.x += vector_x
            self.velocity.y += vector_y
            velocity_sq = (
                    self.velocity.x * self.velocity.x +
                    self.velocity.y * self.velocity.y
            )

            if velocity_sq > 0.0:
                factor = self.speed / (velocity_sq ** 0.5)
                self.velocity.x *= factor
                self.velocity.y *= factor

    def _turn_toward_pheromones(self):
        pos_x = self.position.x
        pos_y = self.position.y

        vel_x = self.velocity.x
        vel_y = self.velocity.y

        # Turn vector which will be added to current velocity
        turn_x = 0.0
        turn_y = 0.0

        # Sensor information
        sensor = self.sensor_distance

        pheromone_grid = self.pheromones.return_grid
        if self.is_exploring:
            pheromone_grid = self.pheromones.explore_grid

        cell_size = self.pheromones.cell_size
        min_x = int((pos_x - sensor) // cell_size) * cell_size
        max_x = int((pos_x + sensor) // cell_size) * cell_size
        min_y = int((pos_y - sensor) // cell_size) * cell_size
        max_y = int((pos_y + sensor) // cell_size) * cell_size
        for gx in range(min_x, max_x + cell_size, cell_size):
            for gy in range(min_y, max_y + cell_size, cell_size):
                strength = pheromone_grid.get((gx, gy))
                if not strength:
                    continue

                vec_x = gx - pos_x
                vec_y = gy - pos_y

                print("x", vec_x, self.velocity.x)
                print("y", vec_y, self.velocity.y)

                # Angle between current velocity and vector to cell
                angle = math.atan2(vec_x, vec_y) - math.atan2(vel_x, vel_y)
                if abs(angle) > 2:
                    continue
                else:
                    turn_x += vec_x
                    turn_y += vec_y

        self.turn_toward_vector(turn_x, turn_y)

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

        self.turn_toward_vector(avoidance_x, avoidance_y)

    def _hard_collisions(self, walls):
        for wall in walls:
            if not wall.colliderect(self.rect):
                continue

            dx_left = self.rect.right - wall.left
            dx_right = wall.right - self.rect.left
            dy_top = self.rect.bottom - wall.top
            dy_bottom = wall.bottom - self.rect.top

            if dx_left <= dx_right and dx_left <= dy_top and dx_left <= dy_bottom:
                self.rect.right = wall.left - 1
                self.velocity.x = -self.velocity.x

            elif dx_right <= dy_top and dx_right <= dy_bottom:
                self.rect.left = wall.right + 1
                self.velocity.x = -self.velocity.x

            elif dy_top <= dy_bottom:
                self.rect.bottom = wall.top - 1
                self.velocity.y = -self.velocity.y

            else:
                self.rect.top = wall.bottom + 1
                self.velocity.y = -self.velocity.y

            self.wander_vector.rotate_ip(180)

            self.position.x = self.rect.centerx
            self.position.y = self.rect.centery
