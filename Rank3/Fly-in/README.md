# Fly-in

*This project has been created as part of the 42 curriculum by yuhli.*

## Description

Fly-in is a drone routing simulation system. Given a map of connected zones, it routes a fleet of drones from a start zone to an end zone in the fewest possible simulation turns.

The system parses a custom map file format, finds optimal paths using Dijkstra's algorithm, allocates drones across multiple paths based on zone capacities, and simulates turn-by-turn movement with colored terminal output.

## Instructions

### Installation

```bash
make install
```

### Run

```bash
make run MAP=<map_file>
# Example:
make run MAP=test_map.txt
```

### Debug

```bash
make debug MAP=<map_file>
```

### Lint

```bash
make lint
```

### Clean

```bash
make clean
```

## Map File Format

```
nb_drones: 5

start_hub: hub 0 0 [color=green]
end_hub: goal 10 10 [color=yellow]
hub: roof1 3 4 [zone=restricted color=red]
hub: corridorA 4 3 [zone=priority color=green max_drones=2]
connection: hub-roof1
connection: hub-corridorA [max_link_capacity=2]
```

Zone types:
- `normal` — 1 turn movement cost (default)
- `restricted` — 2 turns movement cost
- `priority` — 1 turn, prioritized in pathfinding
- `blocked` — inaccessible

## Algorithm

### Pathfinding: Dijkstra

Each zone has a movement cost based on its type. Dijkstra's algorithm finds the minimum-cost path from start to end, using a priority queue (min-heap) to always process the lowest-cost zone first.

### Multi-drone Allocation

1. Find the best path using Dijkstra
2. Calculate path capacity (minimum `max_drones` across all zones on the path)
3. Assign as many drones as the capacity allows
4. Temporarily reduce zone capacities to force next search onto a different path
5. Repeat until all drones are assigned or no path exists

### Simulation

Drones move simultaneously each turn. The simulator checks zone capacity before each move — if a zone is full, the drone waits. The simulation ends when all drones reach the end zone or no movement is possible.

## Visual Representation

Terminal output uses ANSI color codes to display each drone movement in the color of its destination zone. This makes it easy to visually track which path each drone is taking and identify bottlenecks.

Example output:
```
Turn 1:
D1-corridorA D2-corridorA D3-roof1
Turn 2:
D1-goal D2-goal D3-roof2
Turn 3:
D3-goal

Total turns: 3
```

## Example

### Input map (`example.txt`)

```
nb_drones: 3

start_hub: hub 0 0 [color=green]
end_hub: goal 10 10 [color=yellow]
hub: corridorA 4 3 [zone=priority color=green max_drones=2]
hub: roof1 3 4 [zone=restricted color=red]
hub: roof2 6 2 [zone=normal color=blue]

connection: hub-corridorA
connection: hub-roof1
connection: roof1-roof2
connection: roof2-goal
connection: corridorA-goal
```

### Expected output

```
Turn 1:
D1-corridorA D2-corridorA D3-roof1
Turn 2:
D1-goal D2-goal D3-roof2
Turn 3:
D3-goal

Total turns: 3
```

D1 and D2 take the priority path via `corridorA` (capacity 2), arriving in 2 turns.
D3 takes the alternate path via `roof1` (restricted, costs 2 turns) then `roof2`, arriving in 3 turns.

## Project Structure

```
main.py        — Entry point, connects all modules
parser.py      — Map file parser
models.py      — Core data structures (Zone, Connection, Drone, Graph)
pathfinder.py  — Dijkstra pathfinding and drone allocation
simulator.py   — Turn-by-turn simulation engine
visualizer.py  — Colored terminal output
```

## Resources

- [Dijkstra's algorithm — Freecodecamp](https://www.freecodecamp.org/chinese/news/dijkstras-shortest-path-algorithm-visual-introduction/)
- [Python heapq documentation](https://docs.python.org/3/library/heapq.html)
- [ANSI escape codes](https://en.wikipedia.org/wiki/ANSI_escape_code)
- [PEP 257 — Docstring Conventions](https://peps.python.org/pep-0257/)
- [mypy documentation](https://mypy.readthedocs.io/)

### AI Usage

Claude was used as a teaching assistant throughout this project:
- Guiding implementation step by step
- Debugging (capacity restoration bug, start zone occupancy issue)

All code was written and understood by the student. AI was not used to generate complete solutions blindly.