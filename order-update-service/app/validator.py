from typing import Any


VALID_TRANSACTION_TYPES = {"BUY", "SELL"}


def validate_event(row: dict[str, Any]) -> tuple[bool, str]:
    event_id = row.get("event_id")
    symbol = row.get("symbol")
    transaction_type = row.get("transaction_type")
    quantity = row.get("quantity")

    if event_id is None or not str(event_id).strip():
        return False, "event_id must be a non-empty string"

    if symbol is None or not str(symbol).strip():
        return False, "symbol must be a non-empty string"

    if transaction_type not in VALID_TRANSACTION_TYPES:
        return False, "transaction_type must be exactly BUY or SELL"

    if quantity is None or not str(quantity).strip():
        return False, "quantity must be a positive integer"

    quantity_text = str(quantity).strip()

    try:
        quantity_value = int(quantity_text)
    except (TypeError, ValueError):
        return False, "quantity must be a positive integer"

    if str(quantity_value) != quantity_text:
        return False, "quantity must be a positive integer"

    if quantity_value <= 0:
        return False, "quantity must be a positive integer"

    return True, ""