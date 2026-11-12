from models import Zone, ZoneType, Connection, Graph

VALID_ZONE_TYPES = {"normal", "blocked", "restricted", "priority"}


def parse_metadata(meta_str: str) -> dict[str, str]:
    """Parse metadata string into a dictionary.
    """
    result: dict[str, str] = {}
    parts = meta_str.split()
    for part in parts:
        key, value = part.split("=")
        result[key] = value
    return result


def parse_zone_line(line: str, is_start: bool = False,
                    is_end: bool = False) -> Zone:
    """Parse a zone definition line into a Zone object.
    """
    parts = line.split()
    name = parts[1]
    x = int(parts[2])
    y = int(parts[3])
    metadata: dict[str, str] = {}
    if "[" in line:
        meta_str = line[line.index("[") + 1: line.index("]")]
        metadata = parse_metadata(meta_str)
    zone_type_str = metadata.get("zone", "normal")
    if zone_type_str not in VALID_ZONE_TYPES:
        raise ValueError(
            f"Invalid zone type '{zone_type_str}' for zone '{name}'. "
            f"Must be one of: {', '.join(VALID_ZONE_TYPES)}"
        )
    color = metadata.get("color", "none")
    max_drones_str = metadata.get("max_drones", "1")
    if not max_drones_str.isdigit() or int(max_drones_str) <= 0:
        raise ValueError(
            f"Invalid max_drones '{max_drones_str}' for zone '{name}'. "
            f"Must be a positive integer."
        )
    max_drones = int(max_drones_str)
    zone_type = ZoneType(zone_type_str)
    return Zone(name, x, y, zone_type, color, max_drones, is_start, is_end)


def parse_connection_line(line: str, graph: Graph) -> Connection:
    """Parse a connection definition line into a Connection object.
    """
    parts = line.split()
    zone_names = parts[1].split("-")
    zone_a_name = zone_names[0]
    zone_b_name = zone_names[1]
    zone_a = graph.get_zone(zone_a_name)
    zone_b = graph.get_zone(zone_b_name)
    if zone_a is None or zone_b is None:
        raise ValueError(f"Zone not found in connection: {line}")
    metadata: dict[str, str] = {}
    if "[" in line:
        meta_str = line[line.index("[") + 1: line.index("]")]
        metadata = parse_metadata(meta_str)
    cap_str = metadata.get("max_link_capacity", "1")
    if not cap_str.isdigit() or int(cap_str) <= 0:
        raise ValueError(
            f"Invalid max_link_capacity '{cap_str}' in connection: {line}"
        )
    max_link_capacity = int(cap_str)
    return Connection(zone_a, zone_b, max_link_capacity)


def parse_file(filepath: str) -> tuple[Graph, int]:
    """Parse a map file into a Graph and drone count.
    """
    graph = Graph()
    nb_drones = 0
    seen_connections: set[tuple[str, str]] = set()
    with open(filepath) as f:
        for line_num, line in enumerate(f, 1):
            line = line.strip()
            if not line or line.startswith('#'):
                continue
            try:
                if line.startswith("nb_drones:"):
                    nb_drones = int(line.split()[1])
                elif line.startswith("start_hub:"):
                    zone = parse_zone_line(line, is_start=True)
                    graph.add_zone(zone)
                elif line.startswith("end_hub:"):
                    zone = parse_zone_line(line, is_end=True)
                    graph.add_zone(zone)
                elif line.startswith("hub:"):
                    zone = parse_zone_line(line)
                    graph.add_zone(zone)
                elif line.startswith("connection:"):
                    parts = line.split()
                    names = parts[1].split("-")
                    a, b = names[0], names[1]
                    pair = (a, b)
                    pair_rev = (b, a)
                    if pair in seen_connections \
                            or pair_rev in seen_connections:
                        raise ValueError(
                            f"Duplicate connection '{a}-{b}'"
                        )
                    seen_connections.add((a, b))
                    conn = parse_connection_line(line, graph)
                    graph.add_connection(conn)
            except ValueError as e:
                raise ValueError(f"Line {line_num}: {e}") from e
    if nb_drones == 0:
        raise ValueError("Missing or invalid nb_drones definition.")
    return graph, nb_drones
