from models import Zone, ZoneType, Graph
import heapq


def get_zone_cost(zone: Zone) -> int:
    """Return the movement cost to enter a zone based on its type.
    """
    if zone.zone_type == ZoneType.NORMAL:
        return 1
    elif zone.zone_type == ZoneType.PRIORITY:
        return 1
    elif zone.zone_type == ZoneType.RESTRICTED:
        return 2
    elif zone.zone_type == ZoneType.BLOCKED:
        return 999
    else:
        return 999


def find_path(graph: Graph, start_name: str, end_name: str) -> list[Zone]:
    """Find the minimum-cost path from start to end using Dijkstra's algorithm.
    """
    distances: dict[str, int] = {}
    previous: dict[str, str | None] = {}
    for zone_name in graph.zones:
        distances[zone_name] = 999999
        previous[zone_name] = None
    distances[start_name] = 0
    heap: list[tuple[int, str]] = []
    heapq.heappush(heap, (0, start_name))
    while heap:
        current_cost, current_name = heapq.heappop(heap)
        if current_name == end_name:
            break
        if current_cost > distances[current_name]:
            continue
        for neighbor in graph.get_neighbors(current_name):
            if neighbor.zone_type == ZoneType.BLOCKED:
                continue

            new_cost = current_cost + get_zone_cost(neighbor)
            if new_cost < distances[neighbor.name]:
                distances[neighbor.name] = new_cost
                previous[neighbor.name] = current_name
                heapq.heappush(heap, (new_cost, neighbor.name))
    if distances[end_name] == 999999:
        return []
    path: list[Zone] = []
    current: str | None = end_name
    while current is not None:
        zone = graph.get_zone(current)
        if zone is not None:
            path.append(zone)
        current = previous[current]
    path.reverse()
    return path


def path_capacity(path: list[Zone]) -> int:
    """Calculate the maximum number of drones that can use a path.
    Determined by the minimum max_drones value among all intermediate zones,
    excluding start and end zones.
    """
    capacities = []
    for zone in path:
        if zone.is_start or zone.is_end:
            continue
        capacities.append(zone.max_drones)
    if not capacities:
        return 1
    return min(capacities)


def allocate_paths(graph: Graph, start_name: str,
                   end_name: str, nb_drones: int) -> list[list[Zone]]:
    """Allocate paths to all drones.
    Finds available paths and assigns drones. Uses capacity to distribute
    drones across multiple paths when possible. All drones get a path
    for runtime queuing in the simulator.
    """
    original_capacity: dict[str, int] = {
        name: zone.max_drones for name, zone in graph.zones.items()
    }
    result: list[list[Zone]] = []
    remaining = nb_drones
    while remaining > 0:
        path = find_path(graph, start_name, end_name)
        if not path:
            break
        capacity = path_capacity(path)
        if capacity <= 0:
            break
        to_assign = min(capacity, remaining)
        for _ in range(to_assign):
            result.append(path)
        remaining -= to_assign
        for zone in path:
            if not zone.is_start and not zone.is_end:
                zone.max_drones -= to_assign
    for name, zone in graph.zones.items():
        zone.max_drones = original_capacity[name]
    if result and len(result) < nb_drones:
        fallback = result[0]
        while len(result) < nb_drones:
            result.append(fallback)
    return result
