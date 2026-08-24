from fastapi import FastAPI
from pydantic import BaseModel

from app.position_store import PositionStore


app = FastAPI(title="Position Maintaining Service")

store = PositionStore()


class OrderEvent(BaseModel):
    event_id: str
    symbol: str
    transaction_type: str
    quantity: int


@app.post("/events")
def receive_event(event: OrderEvent):
    processed = store.process_event(
        event_id=event.event_id,
        symbol=event.symbol,
        transaction_type=event.transaction_type,
        quantity=event.quantity,
    )

    if processed:
        return {
            "status": "accepted",
            "event_id": event.event_id,
        }

    return {
        "status": "duplicate",
        "event_id": event.event_id,
    }


@app.get("/position")
def get_position():
    return store.get_positions()