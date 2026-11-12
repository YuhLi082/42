from models import Graph


COLORS: dict[str, str] = {
    "red":    "\033[31m",
    "green":  "\033[32m",
    "yellow": "\033[33m",
    "blue":   "\033[34m",
    "gray":   "\033[90m",
    "reset":  "\033[0m",
}


def get_color(color_name: str) -> str:
    """Get the ANSI escape code for a color name."""
    return COLORS.get(color_name, "")


def print_turn(turn: int, line: str, graph: Graph) -> None:
    """Print a simulation turn with colored drone movements.
    Each drone movement is printed in the color of its destination zone."""
    print(f"Turn {turn}:")
    moves = line.split()
    for move in moves:
        zone_name = move.split("-")[1]
        zone = graph.get_zone(zone_name)
        if zone is not None:
            color = get_color(zone.color)
            print(f"{color}{move}{COLORS['reset']}", end=" ")
    print()
