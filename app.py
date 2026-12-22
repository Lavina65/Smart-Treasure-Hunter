"""Flask routes. Run this file, then open http://127.0.0.1:5000."""
from flask import Flask, jsonify, render_template, request
from simulation import simulate, benchmark

app = Flask(__name__)


def parameters():
    data = request.get_json(silent=True)
    if not isinstance(data, dict):
        raise ValueError("Expected a JSON object.")
    size = data.get("size", 6)
    if type(size) is not int or not 4 <= size <= 10:
        raise ValueError("Grid size must be from 4 to 10.")
    seed = data.get("seed")
    if seed is not None and (type(seed) is not int or not 0 <= seed < 2**32):
        raise ValueError("Seed must be an integer from 0 to 4294967295.")
    return data, size, seed


@app.get("/")
def index():
    return render_template("index.html")


@app.post("/api/simulate")
def api_simulate():
    try:
        data, size, seed = parameters()
        mode = data.get("mode", "astar")
        if mode not in ("astar", "dfs", "compare"):
            raise ValueError("Choose A*, DFS or Compare both.")
        return jsonify(simulate(size, mode, seed))
    except ValueError as error:
        return jsonify(error=str(error)), 400


@app.post("/api/benchmark")
def api_benchmark():
    try:
        _, size, seed = parameters()
        return jsonify(benchmark(size, 100, seed))
    except ValueError as error:
        return jsonify(error=str(error)), 400


if __name__ == "__main__":
    # Local development server; no database or external APIs.
    app.run(host="127.0.0.1", port=5000, debug=False)
