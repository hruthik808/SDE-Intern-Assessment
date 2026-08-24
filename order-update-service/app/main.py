import csv
import os
from pathlib import Path

from .validator import validate_event
from .sender import send_events


def read_order_updates(csv_path: str):
    path = Path(csv_path)
    events = []

    with path.open("r", newline="", encoding="utf-8") as file:
        reader = csv.DictReader(file)

        for row in reader:
            valid, error = validate_event(row)

            if not valid:
                print(
                    f"REJECTED: event_id={row.get('event_id')} "
                    f"reason={error}"
                )
                continue

            print(
                f"ACCEPTED: event_id={row['event_id']} "
                f"symbol={row['symbol']} "
                f"type={row['transaction_type']} "
                f"quantity={row['quantity']}"
            )

            events.append(row)

    if events:
        send_events(events)


if __name__ == "__main__":
    csv_path = os.getenv("ORDER_UPDATES_CSV", "../order_updates.csv")
    read_order_updates(csv_path)