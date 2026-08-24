from app.validator import validate_event


def test_valid_buy_event():
    row = {
        "event_id": "evt-0001",
        "symbol": "RELIANCE",
        "transaction_type": "BUY",
        "quantity": "90",
    }

    valid, error = validate_event(row)

    assert valid is True
    assert error == ""


def test_valid_sell_event():
    row = {
        "event_id": "evt-0002",
        "symbol": "TCS",
        "transaction_type": "SELL",
        "quantity": "75",
    }

    valid, error = validate_event(row)

    assert valid is True
    assert error == ""


def test_empty_event_id_is_invalid():
    row = {
        "event_id": "",
        "symbol": "RELIANCE",
        "transaction_type": "BUY",
        "quantity": "90",
    }

    valid, error = validate_event(row)

    assert valid is False
    assert error != ""


def test_invalid_transaction_type():
    row = {
        "event_id": "evt-0003",
        "symbol": "RELIANCE",
        "transaction_type": "HOLD",
        "quantity": "90",
    }

    valid, error = validate_event(row)

    assert valid is False
    assert error != ""


def test_zero_quantity_is_invalid():
    row = {
        "event_id": "evt-0004",
        "symbol": "RELIANCE",
        "transaction_type": "BUY",
        "quantity": "0",
    }

    valid, error = validate_event(row)

    assert valid is False
    assert error != ""


def test_negative_quantity_is_invalid():
    row = {
        "event_id": "evt-0005",
        "symbol": "RELIANCE",
        "transaction_type": "BUY",
        "quantity": "-10",
    }

    valid, error = validate_event(row)

    assert valid is False
    assert error != ""


def test_non_integer_quantity_is_invalid():
    row = {
        "event_id": "evt-0006",
        "symbol": "RELIANCE",
        "transaction_type": "BUY",
        "quantity": "abc",
    }

    valid, error = validate_event(row)

    assert valid is False
    assert error != ""