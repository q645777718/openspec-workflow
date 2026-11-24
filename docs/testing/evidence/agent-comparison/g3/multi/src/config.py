def get(d, key, default=None):
    return d.get(key, default)


def parse_kv(text):
    """Parse "a=1; b=2" into {"a": "1", "b": "2"}."""
    if not isinstance(text, str):
        raise TypeError("string required")

    result = {}
    for segment in text.split(";"):
        segment = segment.strip()
        if not segment:
            continue
        if "=" not in segment:
            raise ValueError("bad pair")
        key, value = segment.split("=", 1)
        result[key.strip()] = value.strip()
    return result
