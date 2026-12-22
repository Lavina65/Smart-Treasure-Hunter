"""Sound, rule-based inference using only observations in visited cells."""
from world import neighbors


class KnowledgeBase:
    def __init__(self, size, start):
        self.size = size
        self.cells = {(r, c) for r in range(size) for c in range(size)}
        self.observations = {}
        self.no_pit = {start}
        self.no_wumpus = {start}
        self.pits = set()
        self.wumpus = set()
        self.frontier = set()

    @property
    def safe(self):
        # Both types of danger must be ruled out, not just one.
        return self.no_pit & self.no_wumpus

    @property
    def unsafe(self):
        return self.pits | self.wumpus

    def observe(self, cell, percepts):
        """Add a survived cell and use all accumulated evidence."""
        old_safe, old_unsafe = self.safe.copy(), self.unsafe.copy()
        self.observations[cell] = dict(percepts)
        self.no_pit.add(cell)
        self.no_wumpus.add(cell)
        adjacent = set(neighbors(cell, self.size))
        self.frontier.update(adjacent)

        # Absence of a percept rules out the corresponding hazard.
        if not percepts["breeze"]:
            self.no_pit.update(adjacent)
        if not percepts["stench"]:
            self.no_wumpus.update(adjacent)

        # Repeat until no new facts are learned.
        while True:
            before = (len(self.no_pit), len(self.no_wumpus),
                      len(self.pits), len(self.wumpus))

            # A breeze means at least one neighboring pit. If all but
            # one candidate have been ruled out, the last must be a pit.
            for visited, sensed in self.observations.items():
                if sensed["breeze"]:
                    possible = set(neighbors(visited, self.size)) - self.no_pit
                    if len(possible) == 1:
                        self.pits.update(possible)

            # Exactly one Wumpus exists. It must satisfy EVERY stench
            # observation and none of the negative observations.
            candidates = self.cells - self.no_wumpus - self.pits
            for visited, sensed in self.observations.items():
                if sensed["stench"]:
                    candidates &= set(neighbors(visited, self.size))
            self.no_wumpus.update(self.cells - candidates)
            if len(candidates) == 1:
                self.wumpus.update(candidates)

            # Hazards never share a cell (a known Wumpus is not a pit).
            self.no_pit.update(self.wumpus)
            self.no_wumpus.update(self.pits)
            after = (len(self.no_pit), len(self.no_wumpus),
                     len(self.pits), len(self.wumpus))
            if before == after:
                break

        return sorted(self.safe - old_safe), sorted(self.unsafe - old_unsafe)

    def status_grid(self):
        """Visited cells stay safe; doubtful frontier cells are yellow."""
        result = []
        safe, unsafe = self.safe, self.unsafe
        for r in range(self.size):
            row = []
            for c in range(self.size):
                cell = r, c
                if cell in self.observations:
                    status = "visited"
                elif cell in unsafe:
                    status = "unsafe"
                elif cell in safe:
                    status = "safe"
                elif cell in self.frontier:
                    status = "uncertain"
                else:
                    status = "unknown"
                row.append(status)
            result.append(row)
        return result
