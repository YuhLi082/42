def palindrome_partitioner(s: str) -> int:
    if not s or s == s[::-1]:
        return 0
    result = len(s) - 1
    for i in range(1, len(s)):
        left = s[:i]
        if left == left[::-1]:
            cuts = 1 + palindrome_partitioner(s[i:])
            if cuts < result:
                result = cuts
    return result
