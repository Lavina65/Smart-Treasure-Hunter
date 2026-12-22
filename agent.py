"""The agent sees only its position, local percepts, and knowledge base."""
from time import perf_counter_ns
from algorithms import astar, dfs, nearest_target
from knowledge_base import KnowledgeBase


class Agent:
    def __init__(self, size, start, algorithm):
        if algorithm not in ("astar", "dfs"):
            raise ValueError("Invalid search algorithm.")
        self.size, self.start, self.position = size, start, start
        self.algorithm = algorithm
        self.search = astar if algorithm == "astar" else dfs
        self.kb = KnowledgeBase(size, start)
        self.route = []
        self.target = None
        self.moves = self.expanded = self.compute_ns = self.outbound = 0
        self.gold = False
        self.status = "exploring"
        self.sensors = {}
        self.reason = ""
        self.detail = ""

    def observe_and_plan(self, percepts):
        """Update facts, then return the next safe cell (or None to stop)."""
        self.sensors = dict(percepts)
        new_safe, new_unsafe = self.kb.observe(self.position, percepts)
        r, c = self.position
        facts = []
        if not percepts["breeze"] and not percepts["stench"]:
            facts.append(f"No breeze or stench at ({r}, {c}); all neighbors are safe.")
        else:
            if percepts["breeze"]:
                facts.append("Breeze: at least one neighboring cell contains a pit.")
            else:
                facts.append("No breeze: neighboring cells have no pits.")
            if percepts["stench"]:
                facts.append("Stench: the Wumpus is in a neighboring cell.")
            else:
                facts.append("No stench: neighboring cells have no Wumpus.")
        if new_safe:
            facts.append("New safe cells: " + ", ".join(map(str, new_safe)) + ".")
        if new_unsafe:
            facts.append("Confirmed hazards: " + ", ".join(map(str, new_unsafe)) + ".")
        self.detail = " ".join(facts)

        # Stop exploring immediately when glitter is sensed.
        if percepts["glitter"] and not self.gold:
            self.gold = True
            self.status = "returning"
            self.route = []
            self.target = None
            self.reason = "Gold found! Planning a safe route home."

        if self.gold and self.position == self.start:
            self.status = "success"
            self.target = None
            self.reason = "Gold collected and safely returned home."
            return None

        if not self.route:
            self.target = self.start if self.gold else nearest_target(
                self.position, self.kb.safe, self.kb.observations, self.size)
            if self.target is None:
                self.status = "failure"
                self.reason = "No reachable unvisited safe cell remains. Refusing to guess."
                return None

            begin = perf_counter_ns()
            path, expanded = self.search(self.position, self.target, self.kb.safe, self.size)
            self.compute_ns += perf_counter_ns() - begin
            self.expanded += expanded
            self.route = path[1:]
            if not self.route:
                self.status = "failure"
                self.reason = "No route through proven safe cells."
                return None
            name = "A*" if self.algorithm == "astar" else "DFS"
            prefix = "Gold found! " if percepts["glitter"] and self.gold else ""
            purpose = "home" if self.gold else f"nearest reachable unvisited safe cell {self.target}"
            self.reason = (f"{prefix}{name} planned a {len(self.route)}-move route to "
                           f"{purpose}. Next: {self.route[0]}.")
        else:
            self.reason = f"Continuing the safe route to {self.target}. Next: {self.route[0]}."

        return self.route[0]

    def move(self, cell):
        """Move only to the next cell of the proven-safe route."""
        if cell not in self.kb.safe or cell != self.route[0]:
            raise RuntimeError("Attempted an unproven or invalid move.")
        self.position = cell
        self.route.pop(0)
        self.moves += 1
        if not self.gold:
            self.outbound += 1

    def metrics(self):
        # Gold safely returned earns 1000; failure costs 100; each move costs 1.
        score = (1000 if self.status == "success" else
                 -100 if self.status == "failure" else 0) - self.moves
        return {
            "path_length": self.outbound,
            "moves": self.moves,
            "nodes_expanded": self.expanded,
            "time_ms": self.compute_ns / 1_000_000,
            "status": self.status,
            "success": self.status == "success",
            "gold": self.gold,
            "score": score,
        }

    def snapshot(self):
        """A plain JSON-friendly copy for the frontend replay timeline."""
        return {
            "position": self.position,
            "target": self.target,
            "knowledge": self.kb.status_grid(),
            "observations": [{"cell": cell, **percepts}
                             for cell, percepts in sorted(self.kb.observations.items())],
            "sensors": dict(self.sensors),
            "reason": self.reason,
            "detail": self.detail,
            "metrics": self.metrics(),
        }
