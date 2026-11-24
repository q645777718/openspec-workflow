def lower(s):
    return s.lower()


def initials(name):
    """Return the uppercase first letters of the whitespace-separated tokens.

    Empty tokens are ignored, so empty or whitespace-only input yields "".
    """
    if not isinstance(name, str):
        raise TypeError("string required")
    return "".join(token[0].upper() for token in name.split())
