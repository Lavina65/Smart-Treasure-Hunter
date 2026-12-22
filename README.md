# Smart Treasure Hunter

A small full-stack Wumpus World simulator built using Python, Flask, HTML,
CSS and vanilla JavaScript. It demonstrates rule-based AI and compares A*
and DFS pathfinding. No database, pathfinding libraries or external APIs.

## Run on Windows

1. Extract the ZIP file and open the extracted `Smart-Treasure-Hunter` folder
   in VS Code (the folder containing `app.py`).
2. Ensure Python 3.10+ is installed.
3. Open Terminal → New Terminal and run:

   ```powershell
   py -m pip install -r requirements.txt
   py app.py
   ```

   If your computer uses the `python` command instead of `py`, use
   `python -m pip install -r requirements.txt` and `python app.py`.

4. Open **http://127.0.0.1:5000** in Chrome or your preferred browser.
5. Leave the terminal running while using the app. Press Ctrl+C to stop it.

Alternatively, double-click `run.bat`. It installs Flask and starts the
server. The first installation requires internet access. The app itself can
run entirely offline afterwards.

On macOS/Linux use `python3 -m pip install -r requirements.txt` then
`python3 app.py`. If your system requires a virtual environment, create one
using `python3 -m venv .venv`, activate it, and install inside it.

## How to use the app

- Choose a grid size from 4 × 4 to 10 × 10 and select A*, DFS or Compare both.
- The grid automatically updates when the size or algorithm changes.
- **New map** generates a random map.
- **Start / Pause / Step** control the simulation animation. The speed slider
  changes the time between moves. Restart runs the same map again after it ends.
- **Reveal map** displays true pit, Wumpus and treasure locations. It does not
  alter the agent's knowledge or decisions.
- Switch algorithms to rerun the same current map. Compare mode shows both
  agents at the same step. A finished agent waits for the other.
- **Run 100 random maps** generates a fresh paired benchmark at the currently
  selected grid size. Export the detailed per-map data using the CSV button.

### Demo tip

Choose a 6 × 6 grid and Compare both. Click Start or advance one move at a
time with Step to demonstrate the inference. If no safe route remains,
generate a new map with New map.

## Project structure

```text
Smart-Treasure-Hunter/
├── app.py                 Flask app and JSON endpoints
├── world.py               Random hidden world and local percepts
├── knowledge_base.py      Logical inference rules and cell classification
├── algorithms.py          A*, DFS and shared closest-target selection
├── agent.py               Agent planning, movement and metrics
├── simulation.py          Runner and paired benchmark
├── requirements.txt       Flask dependency
├── README.md              Setup and project explanation
├── INTERVIEW_GUIDE.md     Technical explanation and sample questions
├── run.bat                Windows launcher
├── templates/
│   └── index.html         Dashboard structure
├── static/
│   ├── style.css          Cave theme, fog, grid and responsive layout
│   └── script.js          AJAX requests, animation, controls, charts, CSV
└── tests/
    ├── test_world.py
    ├── test_inference.py
    ├── test_algorithms.py
    └── test_api.py
```

## Backend flow

1. The environment generates a map. Approximately 15% of cells are pits.
   Exactly one Wumpus and one gold cell are placed without overlap. The start
   and its immediate neighbors are protected from hazards to enable initial
   exploration. Gold is not placed at the start.
2. The simulation runner sends only the current cell's breeze, stench and
   glitter booleans to the agent. The agent does not receive the map or seed.
3. The knowledge base stores observations, logically eliminates impossible
   hazards, and marks proven hazards and safe cells. An uncertain adjacent
   cell is not automatically considered unsafe.
4. A shared breadth-first search chooses the nearest reachable unvisited safe
   target based on actual known-safe route distance, with deterministic ties.
   BFS is only used to pick the target; the selected A* or DFS algorithm
   computes the path to it.
5. The agent walks one cell at a time along that known-safe route, senses each
   visited cell, and updates knowledge. Gold collection interrupts a route
   and triggers a return to the starting position.
6. If no reachable unvisited safe cell exists, the agent stops rather than
   guessing. The runner checks moves against the hidden environment only
   after the agent has independently chosen them.
7. The backend saves a snapshot at step zero and after each action. JavaScript
   displays the snapshots; revealing the map has no influence on the runner.

## Metrics and comparison

- **Path length:** actual moves during exploration before collecting gold (or
  until exploration terminates without gold). The start counts as zero moves.
- **Total moves:** all actual cell-to-cell moves, including returning home.
- **Nodes expanded:** number of non-stale nodes removed from A*'s priority
  queue or DFS's stack across every route search, including goal nodes.
  Shared BFS target selection is not included.
- **Search time:** elapsed wall-clock time for A* or DFS calls, in milliseconds.
  Excludes animation, world generation, shared target selection and inference.
  Small timings naturally fluctuate with system load.
- **Success:** collected gold AND returned home. Failure means no safe route
  remains.
- **Score:** 1000 for successful return, -100 for failure, minus one per move.
  In-progress score is minus moves so far.
- **Winner:** rank by success rate, then higher score, fewer expanded nodes,
  and finally lower search time. In the benchmark these metrics are averages
  over all 100 maps, including failures. An exact tie is possible.
- Each metric is charted against its corresponding counterpart (each pair
  has its own scale).

## Testing

From the project root after installing Flask:

```bash
python -m unittest discover -s tests -v
```

The suite checks grid generation and reproducibility, sensor behavior,
inference rules, A*/DFS paths, API validation, same-map comparisons,
benchmark calculations and winner selection. It also runs both agents on
700 seeded maps across every supported size and verifies that their safe and
unsafe classifications agree with the actual world and each move is adjacent
and previously known safe.

## Limitations / design choices

- Random maps are not guaranteed solvable through the available observations.
  A failure is meaningful, not necessarily a bug. The agent never takes risks.
- The inference engine uses sound rules, not a complete SAT solver. It may
  leave a cell unknown even if a more advanced reasoner could prove it safe.
- No arrows, shooting, diagonal movement or risk-taking are implemented.
- Runs are precomputed in Python for consistent animation; the speed
  controls change the animation, not the speed of backend search.
- Map reveal is an educational feature; the hidden grid is included in the
  API response for the viewer. The decision logic itself receives only
  observations. This is not a competitive multiplayer game.
- The Flask development server is intended for local demonstrations, not
  production deployment.
