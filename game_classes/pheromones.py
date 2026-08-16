

class Pheromones:
    def __init__(self):
        self.explore_grid = {
            # (x:int, y:int): 0:float
        }
        self.return_grid = {}

        self.cell_size = 5
        self.evaporation_rate = 0.03
        self.deposit_amount = 1.0

        self.max_amount = 100

    def deposit(self, x: int, y: int, is_exploring):
        x = round(x // self.cell_size) * self.cell_size
        y = round(y // self.cell_size) * self.cell_size

        if is_exploring:
            if not (x, y) in self.return_grid.keys():
                self.return_grid[(x, y)] = 0
            self.return_grid[(x, y)] += min(self.deposit_amount, self.max_amount)
        else:
            if not (x, y) in self.explore_grid.keys():
                self.explore_grid[(x, y)] = 0
            self.explore_grid[(x, y)] += min(self.deposit_amount, self.max_amount)

    def evaporate(self, sim_speed: int = 1):
        for grid in [self.explore_grid, self.return_grid]:
            to_remove = set()
            for (x, y) in grid:
                grid[(x, y)] -= self.evaporation_rate * sim_speed
                if grid[(x, y)] <= 0:
                    to_remove.add((x, y))
            for pos in to_remove:
                grid.pop(pos)
