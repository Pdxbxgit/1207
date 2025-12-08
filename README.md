# Constellation Deployment Planner

This repository provides a small reference implementation of the mixed-integer programming approach described in the prompt for planning phased deployment of a 72-plane, 1,584-satellite Walker constellation using three-drift launch templates.

## Running the optimizer

```bash
python main.py
```

The script will:

1. Load the physical and economic parameters from `config/` and the three-drift template library from `data/`.
2. Generate orbit planes and candidate launch tasks for each launch site based on site-specific launch cadence constraints.
3. Build and solve the MILP using PuLP (CBC solver by default).
4. Post-process the solution to produce deployment timelines and utility metrics and save them to `output/solution.json`.

All inputs are configured via JSON/CSV files so alternative constellations, launch site limitations, or template libraries can be explored without modifying the solver code.

## Environment

* **Python:** 3.9 or newer.
* **Dependencies:**
  * `pulp` (for solving the MILP with CBC). Install via `pip install -r requirements.txt`.
  * No other third-party packages are required; the greedy fallback runs with the Python standard library only.
* **Optional:** A virtual environment is recommended to isolate the `pulp` installation.

## Required configuration

The solver expects the following files to be present relative to the repository root:

* `config/constellation.json`: Orbital constants, Walker pattern size, mission horizon, and time step.
* `config/rocket.json`: Payload-to-separation-altitude slope and per-launch fixed cost.
* `config/satellite.json`: Dry mass, propulsion specific impulse, drag area/coefficients, and propellant price.
* `config/launch_sites.json`: Launch site geodetic coordinates plus maximum launches and minimum cadence for each site.
* `config/utility_model.json`: Parameters for the deployment-coverage utility curve (e.g., log-polynomial coefficients).
* `data/three_drift_library.csv`: Three-drift deployment template library enumerating RAAN offsets, drift/phase heights, arrival times, per-batch Δv/propellant, and batch capacities.

The included files mirror the values described in the prompt; adjust them to analyze alternative constellations, launch economics, or deployment template libraries without touching the Python code.
