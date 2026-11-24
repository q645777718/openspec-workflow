def add(a, b):
    return a + b


def safe_div(a, b):
    if not isinstance(a, (int, float)) or not isinstance(b, (int, float)):
        raise TypeError("numbers required")
    if b == 0:
        raise ValueError("division by zero")
    return a / b
