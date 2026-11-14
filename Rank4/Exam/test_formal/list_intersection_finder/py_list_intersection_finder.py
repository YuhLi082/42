def list_intersection_finder(lists: list[list[int]]) -> list[int]:
    if not lists:
        return []
    result = set(lists[0])
    for i in range(1, len(lists)):
        result &= set(lists[i])
    return sorted(result)
