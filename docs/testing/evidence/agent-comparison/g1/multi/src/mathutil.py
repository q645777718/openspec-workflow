def add(a, b):
    return a + b


def safe_div(a, b):
    """Return ``a / b`` as a float.

    Raises ``TypeError`` when either operand is not an ``int``/``float`` and
    ``ValueError`` when the divisor is zero.
    """
    if not isinstance(a, (int, float)) or not isinstance(b, (int, float)):
        raise TypeError("numbers required")
    if b == 0:
        raise ValueError("division by zero")
    return a / b
