# Smart Treasure Hunter — Interview guide

## 30-second project description

I built a Wumpus World simulator using Flask and a plain JavaScript frontend.
The agent explores a partially observable grid using local breeze, stench and
glitter percepts. I implemented a rule-based knowledge base that determines
which cells are provably safe, and implemented A* and DFS from scratch to
navigate to the nearest reachable unvisited safe cell. The agent collects gold,
returns home when possible, and safely stops when it cannot infer another
move. I also created a paired comparison interface and a benchmark that
evaluates both algorithms on 100 identical randomly generated maps.

## Technical explanation

### Knowledge base

The agent has two independent sets of negative facts: no_pit and no_wumpus,
plus confirmed pits, a confirmed Wumpus if inferred, and a record of visited
cells and their percepts. Safe = intersection of the two negative sets.
Unsafe = union of the two confirmed hazard sets. A frontier neighbor that is
not proven safe or unsafe is uncertain; other unclassified cells are unknown.

- No breeze at (2, 1) → no pit in any orthogonal neighbor.
- No stench at (2, 1) → no Wumpus in any orthogonal neighbor.
- Breeze and only one possible adjacent pit → that cell must be a pit.
- There is exactly one Wumpus; its possible position must belong to the
  intersection of all positive-stench neighbors and cannot be in any location
  ruled out by negative-stench observations.
- A survived cell is safe. Known pits cannot contain the Wumpus and vice versa.
- Repeat these rules until no set changes.

This is sound but not necessarily complete logical inference. It does not use
the hidden map, use probabilities, guess, or employ a machine learning model.

### A* (A-star)

Maintain an open priority queue sorted by f(n) = g(n) + h(n).

- g(n): known traveled cost from the current location to node n
- h(n): Manhattan distance to the target = |row1-row2| + |col1-col2|
- f(n): estimated total path cost

Pop the lowest-f node, explore its known-safe neighbors and update its best
cost/parent when a shorter path is found. Finish at the goal and trace
the parents back to reconstruct the path. Manhattan distance is admissible
and consistent on this four-direction unit-cost grid. A* therefore returns a
shortest route within the known-safe graph, not necessarily the shortest
route through the true hidden world.

Using a binary heap, the search takes O((V+E) log V) time on this grid,
and O(V) space up to constant-degree edge entries. V is the number of known
safe vertices, E is the number of safe adjacency edges. On a grid, E = O(V).

### DFS

Use a stack. Pop a cell and its current path; if not already visited by the
search, mark it seen and push its known-safe neighbors. It explores one
branch deeply before trying alternatives. A full graph DFS with adjacency
lists is O(V+E); this beginner-friendly implementation stores copies of
partial paths in the stack, so path-copying introduces extra time/space
overhead (worst-case O(V²) on a bounded-degree grid). DFS is complete on
this finite graph with a seen set, but is not guaranteed to find a
shortest path.

### Fair experiment

Both agents receive the same grid size and start and the same hidden world,
but separate knowledge bases. They use identical inference, score rules,
neighbor order and a shared breadth-first search to select the nearest
reachable unvisited safe target. The selected algorithm alone determines
the route. Different routes can encounter new information in different
orders, so the resulting knowledge bases need not remain identical.

Benchmark each algorithm on 100 paired maps. Average path length, total moves,
expanded nodes, computation time and score, and report successful and failed
missions. Compare success rate first, then score, nodes expanded and time.
The fastest algorithm is not necessarily the algorithm with the best score.

### Frontend

Flask serves HTML and two JSON endpoints. Vanilla JS uses fetch to request a
run or benchmark. Each frame contains agent location, percepts, cell
knowledge, decision and metrics. A timer increments the frame index;
pause stops the timer and Step advances the index by one. CSS colors show beliefs and a simple SVG polyline shows the trail.

## Likely interview questions

**Why did you choose Wumpus World?** It combines artificial intelligence
knowledge representation, reasoning under partial observability and search,
and is easy to visualize and evaluate experimentally.

**Why do you need a knowledge base?** Search alone does not tell us if a
cell is dangerous. The knowledge base transforms sensory facts into safe
movement constraints.

**What is partial observability?** The environment contains hidden state
that the agent cannot directly observe. It sees only local percepts in the
cell it occupies.

**What is the difference between uncertain and unsafe?** A possible hazard
is not a confirmed hazard. Uncertain means unresolved evidence; unsafe
means logical inference has established a hazard.

**How do you prevent cheating?** The agent has no world object, hidden map
or seed. The runner passes only local percepts. The hidden map is disclosed
separately for frontend visualization, and never used for planning.

**Why Manhattan distance?** Only vertical and horizontal unit-cost moves
are allowed. Manhattan distance never overestimates the shortest path.

**Why does A* sometimes expand fewer nodes?** The heuristic prioritizes
nodes that appear closer to the goal, while DFS can explore a long branch
unnecessarily. This is measured rather than assumed in the app.

**Can DFS be faster?** Yes. It has simpler stack operations and can reach
a goal quickly if it happens to explore the right branch. Timing and node
counts are measured separately in the benchmark.

**What determines the nearest target?** A shared BFS finds the closest
reachable unvisited safe cell by shortest graph distance. It does not
output the route that is used; A* or DFS does that.

**What if there is a breeze and no stench?** Adjacent Wumpus locations are
ruled out, but there may be one or more pits. The agent needs additional
evidence before treating those cells as safe.

**Is A* always the winner?** No. The app ranks empirically measured success
rate, score, node count and time; it can report either algorithm or a tie.

**What happens when all remaining moves are uncertain?** The agent stops.
It never enters a cell unless both pit and Wumpus are ruled out.

**What would you improve next?** Stronger inference using a constraint solver,
more configurable map density, trial confidence intervals and support for
carefully modeled risk-taking. The current project intentionally prioritizes
sound decisions and beginner-friendly code.
