def constellation_mapper(stars: list[tuple[int, int]], dim: int) -> list[str]:
    result = []
    for row in range(dim):
        line = ""
        for col in range(dim):
            if (row, col) in stars:
                line += "*"
            else:
                line += "."
        result.append(line)
    return result
