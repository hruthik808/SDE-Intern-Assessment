# SDE Intern Assessment

## Overview

This project implements two small Python services:

1. **Order Update Service**
   - Reads order updates from a CSV file.
   - Validates each row.
   - Sends valid events to the Position Service.
   - Sends events in CSV order.
   - Limits event delivery to a maximum of 50 events per second.

2. **Position Maintaining Service**
   - Receives order events.
   - Maintains the net position for each symbol in memory.
   - BUY increases the position.
   - SELL decreases the position.
   - Prevents duplicate events using `event_id`.
   - Provides the current positions through `GET /position`.

The assessment requires the two services to run as separate processes and communicate through a defined interface. :contentReference[oaicite:1]{index=1}

---

## Project Structure

```text
SDE-Intern-Assessment/
│
├── order-update-service/
│   ├── app/
│   │   ├── __init__.py
│   │   ├── main.py
│   │   ├── models.py
│   │   ├── sender.py
│   │   └── validator.py
│   │
│   └── tests/
│       └── test_validator.py
│
├── position-service/
│   ├── app/
│   │   ├── __init__.py
│   │   ├── main.py
│   │   └── position_store.py
│   │
│   └── tests/
│       └── test_position.py
│
├── order_updates.csv
├── requirements.txt
└── README.md
```

---

## Architecture

```text
                 order_updates.csv
                        |
                        v
              +----------------------+
              | Order Update Service |
              |----------------------|
              | Read CSV             |
              | Validate events      |
              | Rate limit           |
              | Send events          |
              +----------+-----------+
                         |
                         | HTTP POST /events
                         v
              +----------------------+
              |  Position Service   |
              |----------------------|
              | Receive event        |
              | Check event_id       |
              | Update position      |
              +----------+-----------+
                         |
                         v
                    GET /position
```

### Communication Choice

HTTP was selected for communication between the two services.

It is simple to implement, requires no external infrastructure, and allows both services to run independently.

The assessment explicitly allows HTTP as an acceptable communication mechanism. :contentReference[oaicite:2]{index=2}

---

## Event Schema

Each accepted event contains:

```json
{
  "event_id": "evt-0001",
  "symbol": "RELIANCE",
  "transaction_type": "BUY",
  "quantity": 90
}
```

Validation rules:

- `event_id` must be a non-empty string.
- `symbol` must be a non-empty string.
- `transaction_type` must be exactly `BUY` or `SELL`.
- `quantity` must be a positive integer.
- Duplicate `event_id` values are ignored after the first valid event.

These rules are defined by the assessment event contract. :contentReference[oaicite:3]{index=3}

---

## Order Update Service

The Order Update Service:

- Reads the CSV incrementally.
- Validates every row.
- Skips invalid rows without stopping later processing.
- Sends valid events to the Position Service.
- Sends events in CSV order.
- Limits sending to a maximum of 50 events per second.
- Logs accepted, rejected, and successfully sent events.

These are requirements of the assessment. :contentReference[oaicite:4]{index=4}

---

## Position Maintaining Service

The Position Service:

- Receives events from the Order Update Service.
- Maintains positions in memory.
- Increases positions for `BUY`.
- Decreases positions for `SELL`.
- Tracks processed `event_id` values.
- Ignores duplicate events.
- Provides `GET /position`.

The assessment requires positions to remain available through the API while events are being processed. :contentReference[oaicite:5]{index=5}

---

## Input CSV

The sample input file is:

```csv
event_id,symbol,transaction_type,quantity
evt-0001,RELIANCE,BUY,90
evt-0002,TCS,SELL,75
evt-0003,INFY,BUY,50
evt-0004,HDFC,SELL,25
evt-0005,RELIANCE,SELL,30
evt-0006,TCS,BUY,20
```

The resulting positions are:

```text
RELIANCE = 90 - 30 = 60
TCS      = -75 + 20 = -55
INFY     = 50
HDFC     = -25
```

Therefore:

```json
{
  "RELIANCE": 60,
  "TCS": -55,
  "INFY": 50,
  "HDFC": -25
}
```

---

## Setup

### 1. Create and activate the virtual environment

From the project root:

```bat
python -m venv .venv
```

Activate it on Windows:

```bat
.venv\Scripts\activate
```

### 2. Install dependencies

```bat
pip install -r requirements.txt
```

---

## Running the Services

The Position Service should be started first.

### Step 1: Start Position Service

Open a terminal:

```bat
cd position-service
```

Run:

```bat
uvicorn app.main:app --host 127.0.0.1 --port 8000
```

The service runs at:

```text
http://127.0.0.1:8000
```

The API endpoint is:

```text
http://127.0.0.1:8000/position
```

### Step 2: Start Order Update Service

Open a second terminal.

From the project root:

```bat
cd order-update-service
```

Run:

```bat
python -m app.main
```

The service reads `order_updates.csv`, validates the events, and sends valid events to the Position Service.

Both services are independently runnable as required by the assessment. :contentReference[oaicite:6]{index=6}

---

## Configuration

The CSV input path can be configured using:

```text
ORDER_UPDATES_CSV
```

Example on Windows:

```bat
set ORDER_UPDATES_CSV=../order_updates.csv
```

If the environment variable is not set, the application uses:

```text
../order_updates.csv
```

The Position Service address and port are configurable through the service configuration.

The assessment requires the input file path, service address, and port to be configurable rather than tied to one machine-specific path. :contentReference[oaicite:7]{index=7}

---

## API

### POST /events

The Position Service receives events using:

```text
POST http://127.0.0.1:8000/events
```

Example request:

```json
{
  "event_id": "evt-0001",
  "symbol": "RELIANCE",
  "transaction_type": "BUY",
  "quantity": 90
}
```

For a new event:

```json
{
  "status": "accepted"
}
```

For a duplicate event:

```json
{
  "status": "duplicate"
}
```

---

### GET /position

Request:

```text
GET http://127.0.0.1:8000/position
```

Example response:

```json
{
  "RELIANCE": 60,
  "TCS": -55,
  "INFY": 50,
  "HDFC": -25
}
```

Negative and zero positions are valid according to the assessment. :contentReference[oaicite:8]{index=8}

---

## Duplicate Event Handling

The Position Service uses `event_id` for idempotency.

When an event is received for the first time, it is processed.

If the same `event_id` is received again, it is ignored and the service returns:

```json
{
  "status": "duplicate"
}
```

This prevents the same order from changing the position more than once.

The assessment specifies that the first valid event received for an `event_id` wins and later events with the same ID are ignored. :contentReference[oaicite:9]{index=9}

---

## Error Handling

Invalid CSV rows are rejected with a clear reason and skipped so that later rows can continue processing.

Examples of invalid input include:

- Blank `event_id`
- Blank `symbol`
- Invalid transaction type
- Zero quantity
- Negative quantity
- Non-integer quantity
- Blank quantity

Malformed input must not crash either service. :contentReference[oaicite:10]{index=10}

Connection and delivery errors from the HTTP communication are surfaced through the sender's HTTP error handling and terminal logs.

---

## Testing

### Order Update Service Tests

From the `order-update-service` directory:

```bat
python -m pytest tests
```

Expected result:

```text
7 passed
```

### Position Service Tests

From the `position-service` directory:

```bat
python -m pytest tests
```

Expected result:

```text
5 passed
```

The tests cover validation, BUY/SELL calculations, multiple symbols, negative positions, duplicate events, and invalid input cases.

The assessment requires automated tests covering position calculations, multiple symbols, duplicate IDs, invalid transaction types and quantities, blank IDs/symbols, continuing after invalid rows, and the `/position` response. :contentReference[oaicite:11]{index=11}

---

## Test Results

Current test results:

```text
Order Update Service:
7 passed

Position Service:
5 passed
```

The services were also tested together using the sample CSV. All six sample events were accepted and successfully sent to the Position Service.

The final position returned by:

```text
GET /position
```

is:

```json
{
  "RELIANCE": 60,
  "TCS": -55,
  "INFY": 50,
  "HDFC": -25
}
```

---

## Delivery Limitations

The implementation uses HTTP between the two local services.

There is no durable message queue or persistent delivery mechanism.

If the Position Service is completely restarted, its in-memory positions and processed `event_id` values are reset.

Durable delivery, exactly-once guarantees across restarts, and recovery after a complete process restart are explicitly outside the scope of the assessment. :contentReference[oaicite:12]{index=12}

---

## Known Limitations and Trade-offs

- Position data is stored only in memory.
- Idempotency state is also stored in memory.
- Data is lost when the Position Service restarts.
- No database persistence is implemented.
- No authentication or authorization is implemented.
- No frontend or dashboard is included.
- No distributed deployment or cloud infrastructure is used.
- Exactly-once delivery across service restarts is not implemented.

These items are outside the required scope of the assessment. :contentReference[oaicite:13]{index=13}

---

## AI Assistance

AI-assisted tools were used during development for guidance, debugging assistance, and documentation support.

The submitted code and design decisions are understood and can be explained.

---

## Summary

The solution provides:

- Two independently runnable services.
- CSV-based order processing.
- Event validation.
- HTTP inter-service communication.
- 50 events/second rate limiting.
- In-memory position tracking.
- Duplicate event protection using `event_id`.
- `GET /position` API.
- Automated tests.
- Configurable CSV input path and service configuration.