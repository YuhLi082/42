def merge_sorted_lists(lists: list[list[int]]) -> list[int]:
    idx = [0] * len(lists)
    result = []

    while True:
        best = -1
        for k in range(len(lists)):
            if idx[k] < len(lists[k]):
                if best == -1 or lists[k][idx[k]] < lists[best][idx[best]]:
                    best = k
        if best == -1:
            break
        result.append(lists[best][idx[best]])
        idx[best] += 1
    return result
