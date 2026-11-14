def palindrome_spliter(s1):
    cuts = 0
    while s1:
        for i in range(len(s1), 0, -1):
            left = s1[:i]
            if left == left[::-1]:
                s1 = s1[i:]
                if s1:
                    cuts += 1
                break
    return cuts



