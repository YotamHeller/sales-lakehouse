from decimal import Decimal, InvalidOperation
import re


def destination(env):
    if env not in ("dev", "prod"):
        raise ValueError("Unknown target")
    return f"databricksmaster.sales_lab_{env}"


def headers(names):
    clean = [re.sub(r"[^a-z0-9]+", "_", n.strip().lower()).strip("_") for n in names]
    if not all(clean) or len(set(clean)) != len(clean) or "item_weight" not in clean:
        raise ValueError("Expected unique headers including Item_Weight")
    return clean


def weight(value):

    # Handle missing values
    if value is None or not value.strip():
        return None

    value = value.strip()

    # Validate numeric format
    if not re.fullmatch(r"[0-9]+(?:\.[0-9]+)?", value):
        raise ValueError("Invalid Item_Weight format")

    try:
        number = Decimal(value)

        if (
            number.is_finite()
            and 0 < number < 10**12
            and number == number.quantize(Decimal("0.000001"))
        ):
            return number

    except InvalidOperation:
        pass

    raise ValueError("Invalid Item_Weight")
