import os
import time
from typing import Any

import httpx


POSITION_SERVICE_URL = "http://127.0.0.1:8000/events"
MIN_INTERVAL_SECONDS = 1 / 50


def send_event(event: dict[str, Any]) -> dict[str, Any]:
    response = httpx.post(
        POSITION_SERVICE_URL,
        json=event,
        timeout=5.0,
    )

    response.raise_for_status()

    return response.json()


def send_events(events):
    last_sent_time = 0.0

    for event in events:
        elapsed = time.monotonic() - last_sent_time

        if elapsed < MIN_INTERVAL_SECONDS:
            time.sleep(MIN_INTERVAL_SECONDS - elapsed)

        result = send_event(event)

        print(
            f"SENT: event_id={event['event_id']} "
            f"status={result.get('status')}"
        )

        last_sent_time = time.monotonic()