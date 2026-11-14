def list_palindromes(words):

    result = []

    for word in words:
        if word.lower() == word.lower()[::-1]:
            result.append(word)

    return sorted(result)



