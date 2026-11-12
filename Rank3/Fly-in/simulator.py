from models import Zone, ZoneType, Graph, Drone


def create_drones(start_zone: Zone,
                  paths: list[list[Zone]]) -> list[Drone]:
    """Create drone objects and assign paths to each.
    """
    drones: list[Drone] = []
    for i, path in enumerate(paths):
        drone = Drone(i + 1, start_zone)
        drone.path = path
        drones.append(drone)
    start_zone.current_drones = len(drones)
    return drones


def run_simulation(graph: Graph, drones: list[Drone],
                   end_zone: Zone) -> list[str]:
    """Run the turn-by-turn drone simulation.
    Each turn, every drone attempts to move to the next zone in its path.
    Movement is blocked if the target zone or connection is at capacity.
    Restricted zones require 2 turns: first turn enters transit, second
    arrives. The simulation ends when all drones are delivered or no
    movement is possible.
    """
    turn_logs: list[str] = []
    while not all(d.delivered for d in drones):
        turn_moves: list[str] = []
        for drone in drones:
            if drone.delivered:
                continue
            if drone.transit_target is not None:
                target = drone.transit_target
                if target.current_drones < target.max_drones or target.is_end:
                    if not drone.current_zone.is_start:
                        drone.current_zone.current_drones -= 1
                    target.current_drones += 1
                    drone.current_zone = target
                    drone.transit_target = None
                    drone.transit_turns_left = 0
                    turn_moves.append(f"D{drone.drone_id}-{target.name}")
                    if target.is_end:
                        drone.delivered = True
                continue
            next_index = drone.path_index + 1
            if next_index >= len(drone.path):
                continue
            next_zone = drone.path[next_index]
            conn = graph.get_connection(
                drone.current_zone.name, next_zone.name
            )
            if conn is not None:
                if conn.current_usage >= conn.max_link_capacity:
                    continue
            if next_zone.zone_type == ZoneType.RESTRICTED:
                conn_name = (
                    f"{drone.current_zone.name}-{next_zone.name}"
                    if conn is None
                    else f"{conn.zone_a.name}-{conn.zone_b.name}"
                )
                if conn is not None:
                    conn.current_usage += 1
                drone.transit_target = next_zone
                drone.transit_turns_left = 1
                drone.path_index = next_index
                turn_moves.append(f"D{drone.drone_id}-{conn_name}")
                continue
            if next_zone.current_drones >= next_zone.max_drones:
                if not next_zone.is_end:
                    continue
            if conn is not None:
                conn.current_usage += 1
            if drone.current_zone.is_start:
                pass
            else:
                drone.current_zone.current_drones -= 1
            next_zone.current_drones += 1
            drone.current_zone = next_zone
            drone.path_index = next_index
            turn_moves.append(f"D{drone.drone_id}-{next_zone.name}")
            if next_zone.is_end:
                drone.delivered = True
        for conn in graph.connections:
            conn.current_usage = 0
        if not turn_moves:
            break
        turn_logs.append(" ".join(turn_moves))
    return turn_logs
