import sys
from parser import parse_file
from pathfinder import allocate_paths
from simulator import create_drones, run_simulation
from visualizer import print_turn


def main() -> None:
    """Entry point for the Fly-in drone simulation.

    Reads a map file, allocates drone paths, runs the simulation,
    and prints the turn-by-turn output with colored visualization.
    """
    if len(sys.argv) != 2:
        print("Usage: python3 main.py <map_file>")
        sys.exit(1)
    filepath = sys.argv[1]
    try:
        graph, nb_drones = parse_file(filepath)
    except FileNotFoundError:
        print(f"Error: File '{filepath}' not found.")
        sys.exit(1)
    except ValueError as e:
        print(f"Error: {e}")
        sys.exit(1)

    start_zones = [z for z in graph.zones.values() if z.is_start]
    end_zones = [z for z in graph.zones.values() if z.is_end]

    if not start_zones:
        print("Error: No start_hub defined in map file.")
        sys.exit(1)
    if not end_zones:
        print("Error: No end_hub defined in map file.")
        sys.exit(1)

    start_zone = start_zones[0]
    end_zone = end_zones[0]

    paths = allocate_paths(graph, start_zone.name, end_zone.name, nb_drones)
    if not paths:
        print("Warning: No path found from start to end zone "
              "(graph may be disconnected).")
        sys.exit(1)
    drones = create_drones(start_zone, paths)
    logs = run_simulation(graph, drones, end_zone)

    for i, line in enumerate(logs):
        print_turn(i + 1, line, graph)
    print(f"\nTotal turns: {len(logs)}")


if __name__ == "__main__":
    main()
