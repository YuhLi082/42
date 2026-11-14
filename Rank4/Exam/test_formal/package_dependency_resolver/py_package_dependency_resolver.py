def package_dependency_resolver(packages: dict[str, list[str]]) -> list[str]:
    result = []
    remaining = sorted(packages)

    while remaining:
        temp = []
        for name in remaining:
            valid = True
            for dep in packages[name]:
                if dep in packages and dep not in result:
                    valid = False
            if valid:
                temp.append(name)
        if not temp:
            return []
        for name in temp:
            result.append(name)
            remaining.remove(name)
    return result
