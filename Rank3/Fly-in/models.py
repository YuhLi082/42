from enum import Enum


class ZoneType(Enum):
    """Enumeration of possible zone types in the drone network."""
    NORMAL = "normal"
    BLOCKED = "blocked"
    RESTRICTED = "restricted"
    PRIORITY = "priority"


class Zone:
    """Represents a zone (node) in the drone network graph."""

    def __init__(self, name: str, x: int, y: int,
                 zone_type: ZoneType, color: str = "none",
                 max_drones: int = 1, is_start: bool = False,
                 is_end: bool = False):
        """Initialize a Zone."""
        self.name = name
        self.x = x
        self.y = y
        self.zone_type = zone_type
        self.color = color
        self.max_drones = max_drones
        self.is_start = is_start
        self.is_end = is_end
        self.current_drones = 0

    def __repr__(self) -> str:
        """Return string representation of the Zone."""
        return (f"Zone({self.name}, {self.zone_type.value}, "
                f"{self.current_drones}/{self.max_drones})")


class Connection:
    """Represents a bidirectional connection (edge) between two zones."""

    def __init__(self, zone_a: Zone, zone_b: Zone, max_link_capacity: int = 1):
        """Initialize a Connection."""
        self.zone_a = zone_a
        self.zone_b = zone_b
        self.max_link_capacity = max_link_capacity
        self.current_usage = 0

    def __repr__(self) -> str:
        """Return string representation of the Connection."""
        return (f"Connection({self.zone_a.name}-{self.zone_b.name}, "
                f"{self.current_usage}/{self.max_link_capacity})")


class Drone:
    """Represents a drone navigating through the network."""

    def __init__(self, drone_id: int, start_zone: Zone):
        """Represents a drone navigating through the network."""
        self.drone_id = drone_id
        self.current_zone: Zone = start_zone
        self.path: list[Zone] = []
        self.path_index: int = 0
        self.delivered: bool = False
        self.transit_target: Zone | None = None
        self.transit_turns_left: int = 0

    def __repr__(self) -> str:
        """Return string representation of the Drone."""
        return (f"Drone(D{self.drone_id}, "
                f"{self.current_zone.name}, delivered={self.delivered})")


class Graph:
    """Represents the drone network as a graph of zones and connections."""

    def __init__(self) -> None:
        """Initialize an empty Graph."""
        self.zones: dict[str, Zone] = {}
        self.connections: list[Connection] = []

    def add_zone(self, zone: Zone) -> None:
        """Add a zone to the graph."""
        self.zones[zone.name] = zone

    def add_connection(self, connection: Connection) -> None:
        """Add a connection to the graph."""
        self.connections.append(connection)

    def get_zone(self, name: str) -> Zone | None:
        """Retrieve a zone by name."""
        return self.zones.get(name)

    def get_neighbors(self, zone_name: str) -> list[Zone]:
        """Get all zones directly connected to the given zone."""
        neighbors = []
        for conn in self.connections:
            if conn.zone_a.name == zone_name:
                neighbors.append(conn.zone_b)
            elif conn.zone_b.name == zone_name:
                neighbors.append(conn.zone_a)
        return neighbors

    def get_connection(self, zone_a: str, zone_b: str) -> Connection | None:
        """Find the connection between two zones."""
        for conn in self.connections:
            if (conn.zone_a.name == zone_a and conn.zone_b.name == zone_b) or \
               (conn.zone_a.name == zone_b and conn.zone_b.name == zone_a):
                return conn
        return None
