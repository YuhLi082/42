def array_rotation_detector(arr1: list, arr2: list) -> bool:
    if len(arr1) != len(arr2):
        return False
    if arr1 == arr2:
        return True
    rotation = arr1[:]
    for i in range(len(arr2)):
        result = rotation.pop()
        rotation.insert(0, result)
        if rotation == arr2:
            return True
    return False
