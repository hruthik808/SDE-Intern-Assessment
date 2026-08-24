import threading


class PositionStore:
    def __init__(self):
        self._positions = {}
        self._processed_event_ids = set()
        self._lock = threading.Lock()

    def process_event(
        self,
        event_id: str,
        symbol: str,
        transaction_type: str,
        quantity: int,
    ) -> bool:
        with self._lock:
            if event_id in self._processed_event_ids:
                return False

            self._processed_event_ids.add(event_id)

            if symbol not in self._positions:
                self._positions[symbol] = 0

            if transaction_type == "BUY":
                self._positions[symbol] += quantity
            elif transaction_type == "SELL":
                self._positions[symbol] -= quantity

            return True

    def get_positions(self) -> dict[str, int]:
        with self._lock:
            return self._positions.copy()