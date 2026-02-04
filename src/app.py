"""FastAPI application - implements compute: local_fastapi."""
from datetime import datetime
from typing import Optional
from uuid import uuid4

from fastapi import FastAPI, Header, HTTPException
from opentelemetry import trace
from pydantic import BaseModel

from .models import EventReceived
from .database import init_db, store_event, get_event, store_idempotency_key, get_idempotency_key
from .queue import event_queue
from .tracing import get_tracer

# Initialize FastAPI app matching contracts.openapi settings
app = FastAPI(title="Events API", version="1.0.0")


class EventPayload(BaseModel):
    """Request body for creating events."""
    payload: dict


class EventResponse(BaseModel):
    """Response for event operations."""
    event_id: str
    timestamp: str
    payload: dict


@app.on_event("startup")
async def startup():
    """Initialize database and tracing on startup."""
    init_db()
    get_tracer()  # Initialize OpenTelemetry tracing


@app.post("/events", response_model=EventResponse, status_code=201)
async def create_event(
    body: EventPayload,
    idempotency_key: Optional[str] = Header(None, alias="Idempotency-Key")
) -> EventResponse:
    """
    Create a new event.

    Supports idempotency via Idempotency-Key header (quality_tactics.idempotency).
    """
    tracer = get_tracer()
    with tracer.start_as_current_span("create_event") as span:
        # Check idempotency key
        if idempotency_key:
            span.set_attribute("idempotency_key", idempotency_key)
            existing = get_idempotency_key(idempotency_key)
            if existing:
                span.set_attribute("idempotency_hit", True)
                return EventResponse(**existing)

        # Create new event
        event_id = str(uuid4())
        timestamp = datetime.utcnow().isoformat() + "Z"
        span.set_attribute("event_id", event_id)

        # Store in database
        with tracer.start_as_current_span("store_event"):
            store_event(event_id, timestamp, body.payload)

        # Enqueue for processing
        with tracer.start_as_current_span("enqueue_event"):
            event = EventReceived(
                event_id=event_id,
                timestamp=datetime.fromisoformat(timestamp.replace("Z", "+00:00")),
                payload=body.payload
            )
            await event_queue.enqueue(event)

        response_data = {
            "event_id": event_id,
            "timestamp": timestamp,
            "payload": body.payload
        }

        # Store idempotency key if provided
        if idempotency_key:
            store_idempotency_key(idempotency_key, response_data, timestamp)

        return EventResponse(**response_data)


@app.get("/events/{event_id}", response_model=EventResponse)
async def get_event_by_id(event_id: str) -> EventResponse:
    """Retrieve an event by ID."""
    tracer = get_tracer()
    with tracer.start_as_current_span("get_event") as span:
        span.set_attribute("event_id", event_id)
        event = get_event(event_id)
        if not event:
            span.set_attribute("found", False)
            raise HTTPException(status_code=404, detail="Event not found")
        span.set_attribute("found", True)
        return EventResponse(**event)


@app.get("/health")
async def health_check():
    """Health check endpoint."""
    return {"status": "healthy"}
