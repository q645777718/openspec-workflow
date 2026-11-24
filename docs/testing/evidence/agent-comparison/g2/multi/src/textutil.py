def lower(s):
    return s.lower()


def initials(name):
    if not isinstance(name, str):
        raise TypeError("string required")
    return "".join(token[0].upper() for token in name.split() if token)
