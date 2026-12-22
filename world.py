"""The hidden environment. Only the simulation runner uses this class."""
import random


def neighbors(cell, size):
    """Orthogonal neighbors in a fixed order (no diagonals)."""
    r, c = cell
    return [(r + dr, c + dc) for dr, dc in
            [(-1, 0), (0, 1), (1, 0), (0, -1)]
            if 0 <= r + dr < size and 0 <= c + dc < size]


class WumpusWorld:
    def __init__(self, size=6, seed=None):
        if type(size) is not int or not 4 <= size <= 10:
            raise ValueError("Grid size must be an integer from 4 to 10.")
        self.size = size
        self.start = (size - 1, 0)
        self.seed = seed if seed is not None else random.SystemRandom().randrange(2**32)
        rng = random.Random(self.seed)
        cells = [(r, c) for r in range(size) for c in range(size)]

        # Protect home and its two neighbors so exploration can begin.
        protected = {self.start, *neighbors(self.start, size)}
        available = [cell for cell in cells if cell not in protected]
        hazards = rng.sample(available, int(size * size * 0.15) + 1)
        self._pits = set(hazards[:-1])
        self._wumpus = hazards[-1]
        self._gold = rng.choice([cell for cell in cells
                                 if cell != self.start and not self.is_dangerous(cell)])

    def sense(self, cell):
        """The three local percepts; not the actual hazard coordinates."""
        adjacent = neighbors(cell, self.size)
        return {
            "breeze": any(p in self._pits for p in adjacent),
            "stench": self._wumpus in adjacent,
            "glitter": cell == self._gold,
        }

    def is_dangerous(self, cell):
        """Environment's collision check, NOT used to plan an agent move."""
        return cell in self._pits or cell == self._wumpus

    def reveal(self):
        """A separate display-only grid. Never passed to the agent."""
        return [["P" if (r, c) in self._pits else
                 "W" if (r, c) == self._wumpus else
                 "G" if (r, c) == self._gold else
                 "H" if (r, c) == self.start else ""
                 for c in range(self.size)] for r in range(self.size)]
