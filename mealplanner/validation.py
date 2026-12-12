"""Input validation helpers. Each raises ValueError with a user-facing message."""


def require_non_negative_int(value, field_name, minimum=0):
    if value is None:
        raise ValueError(f"{field_name} must be a whole number.")

    try:
        if isinstance(value, bool):
            raise TypeError
        if isinstance(value, (int, float)):
            numeric = float(value)
        else:
            numeric = float(str(value).strip())
    except (TypeError, ValueError):
        raise ValueError(f"{field_name} must be a whole number.") from None

    if not numeric.is_integer():
        raise ValueError(f"{field_name} must be a whole number.")

    number = int(numeric)
    if number < minimum:
        raise ValueError(f"{field_name} must be a whole number greater than or equal to {minimum}.")

    return number


def require_positive_number(value, field_name, minimum=0.01):
    try:
        number = float(value)
    except (TypeError, ValueError):
        raise ValueError(f"{field_name} must be a positive number.") from None

    if number <= 0 or number < minimum:
        raise ValueError(f"{field_name} must be a positive number.")

    return number


def require_text(value, field_name, max_length=100):
    clean_value = (value or "").strip()

    if not clean_value:
        raise ValueError(f"{field_name} is required.")

    if len(clean_value) > max_length:
        raise ValueError(f"{field_name} is too long.")

    return clean_value
