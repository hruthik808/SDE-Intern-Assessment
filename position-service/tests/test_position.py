from app.position_store import PositionStore


def test_buy_increases_position():
    store = PositionStore()

    result = store.process_event(
        event_id="evt-0001",
        symbol="RELIANCE",
        transaction_type="BUY",
        quantity=90,
    )

    assert result is True
    assert store.get_positions() == {"RELIANCE": 90}


def test_sell_decreases_position():
    store = PositionStore()

    result = store.process_event(
        event_id="evt-0001",
        symbol="TCS",
        transaction_type="SELL",
        quantity=75,
    )

    assert result is True
    assert store.get_positions() == {"TCS": -75}


def test_multiple_symbols():
    store = PositionStore()

    store.process_event("evt-0001", "RELIANCE", "BUY", 90)
    store.process_event("evt-0002", "TCS", "SELL", 75)
    store.process_event("evt-0003", "INFY", "BUY", 50)

    assert store.get_positions() == {
        "RELIANCE": 90,
        "TCS": -75,
        "INFY": 50,
    }


def test_position_can_be_zero():
    store = PositionStore()

    store.process_event("evt-0001", "RELIANCE", "BUY", 90)
    store.process_event("evt-0002", "RELIANCE", "SELL", 90)

    assert store.get_positions() == {"RELIANCE": 0}


def test_duplicate_event_id_is_ignored():
    store = PositionStore()

    first_result = store.process_event(
        "evt-0001",
        "RELIANCE",
        "BUY",
        90,
    )

    second_result = store.process_event(
        "evt-0001",
        "RELIANCE",
        "BUY",
        90,
    )

    assert first_result is True
    assert second_result is False
    assert store.get_positions() == {"RELIANCE": 90}