"""Connect the hidden world to the agent, and compare identical worlds."""
import random
from agent import Agent
from world import WumpusWorld, neighbors

ALGORITHMS = ("astar", "dfs")


def run_agent(world, algorithm, record=True):
    # The agent does NOT receive a world object or a map seed.
    agent = Agent(world.size, world.start, algorithm)
    frames = []
    while True:
        next_cell = agent.observe_and_plan(world.sense(agent.position))
        if record:
            frames.append(agent.snapshot())
        if next_cell is None:
            break

        # The environment validates the action AFTER it has been selected.
        # Invalid/unsafe choices indicate a bug in the inference or search.
        if next_cell not in neighbors(agent.position, world.size):
            raise RuntimeError("Non-adjacent movement.")
        if world.is_dangerous(next_cell):
            raise RuntimeError("Inference bug: agent chose a real hazard.")
        agent.move(next_cell)

    return {"frames": frames, "metrics": agent.metrics()}


def simulate(size, mode, seed=None):
    world = WumpusWorld(size, seed)
    algorithms = ALGORITHMS if mode == "compare" else (mode,)
    runs = {name: run_agent(world, name) for name in algorithms}
    result = {"size": size, "seed": world.seed, "start": world.start,
              "hidden": world.reveal(), "runs": runs}
    if mode == "compare":
        measured = {name: {**run["metrics"], "success_rate": 100 * run["metrics"]["success"]}
                    for name, run in runs.items()}
        result["verdict"] = choose_winner(measured)
    return result


def choose_winner(results):
    """Measure completion first, then score, search effort and time."""
    a, d = results["astar"], results["dfs"]
    criteria = [
        ("success_rate", 1, "higher mission success rate"),
        ("score", 1, "higher score"),
        ("nodes_expanded", -1, "fewer nodes expanded"),
        ("time_ms", -1, "lower pathfinding time"),
    ]
    for key, direction, reason in criteria:
        difference = (a[key] - d[key]) * direction
        if abs(difference) > 1e-9:
            name = "A*" if difference > 0 else "DFS"
            return {"winner": name, "reason": reason}
    return {"winner": "Tie", "reason": "all ranking metrics are equal"}


def benchmark(size, count=100, seed=None):
    master = seed if seed is not None else random.SystemRandom().randrange(2**32)
    rng = random.Random(master)
    rows = []
    for _ in range(count):
        world = WumpusWorld(size, rng.randrange(2**32))
        # Both run on the SAME world; neither mutates this environment.
        row = {"seed": world.seed}
        for name in ALGORITHMS:
            row[name] = run_agent(world, name, record=False)["metrics"]
        rows.append(row)

    keys = ("path_length", "moves", "nodes_expanded", "time_ms", "score")
    averages = {}
    for name in ALGORITHMS:
        metrics = [row[name] for row in rows]
        averages[name] = {key: sum(m[key] for m in metrics) / count for key in keys}
        successes = sum(m["success"] for m in metrics)
        averages[name].update(successes=successes, failures=count - successes,
                              success_rate=100 * successes / count)
    return {"size": size, "count": count, "seed": master, "averages": averages,
            "rows": rows, "verdict": choose_winner(averages)}
