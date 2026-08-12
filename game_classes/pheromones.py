

class Pheromones:
    def __init__(self):
        self.explore_grid = {
            # (x:int, y:int): 0:float
        }
        self.return_grid = {}

        self.grid_size = 5
        self.evaporation_rate = 0.03
        self.deposit_amount = 1.0

        self.max_amount = 100

    def deposit(self, x: int, y: int):
        x = round(x // self.grid_size) * self.grid_size
        y = round(y // self.grid_size) * self.grid_size

        if not (x, y) in self.explore_grid.keys():
            self.explore_grid[(x, y)] = 0
        self.explore_grid[(x, y)] += min(self.deposit_amount, self.max_amount)

    def evaporate(self, sim_speed: int = 1):
        to_remove = set()
        for (x, y) in self.explore_grid:
            self.explore_grid[(x, y)] -= self.evaporation_rate * sim_speed
            if self.explore_grid[(x, y)] <= 0:
                to_remove.add((x, y))
        for pos in to_remove:
            self.explore_grid.pop(pos)
