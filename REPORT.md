# Architecture-Driven Demo Report

## Overview

This repository demonstrates an **architecture-as-source-of-truth** approach where:
- Architecture decisions are defined in a single JSON file
- Contracts and documentation are generated from that definition
- Runtime code must comply with generated contracts
- Verification enforces compliance

## What Was Done

### 1. Generated Artifacts (from `architecture/selected.json`)

| File | Purpose |
|------|---------|
| `ARCHITECTURE.md` | Generated architecture documentation |
| `interfaces/events/EventReceived.v1.schema.json` | JSON schema for the EventReceived event |

### 2. Runtime Code Implementation

| File | Purpose |
|------|---------|
| `src/app.py` | FastAPI application with Events API endpoints |
| `src/models.py` | Pydantic models matching the event schema |
| `src/database.py` | SQLite data layer for events and idempotency keys |
| `src/queue.py` | In-process async queue for event processing |

### 3. Tests

| File | Purpose |
|------|---------|
| `tests/test_app.py` | Async tests for all API endpoints |

## Architecture Pipeline

```
┌─────────────────────────────────┐
│  architecture/selected.json    │  ← Source of truth
└───────────────┬─────────────────┘
                │
                ▼
┌─────────────────────────────────┐
│  python tools/materialize_arch.py │  ← Generate artifacts
└───────────────┬─────────────────┘
                │
                ▼
┌─────────────────────────────────┐
│  Generated Artifacts:           │
│  • ARCHITECTURE.md              │
│  • interfaces/**                │
└───────────────┬─────────────────┘
                │
                ▼
┌─────────────────────────────────┐
│  python tools/verify.py         │  ← Verify compliance
└───────────────┬─────────────────┘
                │
                ▼
┌─────────────────────────────────┐
│  Runtime Code (src/**)          │  ← Must comply with contracts
│  Tests (tests/**)               │
└─────────────────────────────────┘
```

## How to Use the Pipeline

### Step 1: Define Architecture
Edit `architecture/selected.json` to define:
- **decisions**: compute, integration, data choices
- **contracts**: API specs, event schemas
- **quality_tactics**: idempotency, caching, etc.

### Step 2: Generate Artifacts
```bash
python tools/materialize_arch.py
```
This generates `ARCHITECTURE.md` and contract files from the JSON definition.

### Step 3: Verify Compliance
```bash
python tools/verify.py
```
Checks that generated artifacts haven't been manually modified.

### Step 4: Implement Runtime Code
Write code in `src/**` that complies with the generated contracts.

### Step 5: Run Tests
```bash
python -m pytest
```

### Step 6: Run the Application
```bash
uvicorn src.app:app --reload
```
Access at `http://127.0.0.1:8000` (Swagger UI at `/docs`).

## Architecture Decisions

From `architecture/selected.json`:

| Decision | Choice | Rationale |
|----------|--------|-----------|
| Compute | `local_fastapi` | Local Python demo, no cloud |
| Integration | `inprocess_queue` | Simple async queue, no external broker |
| Data | `sqlite` | Local file-based DB, no setup required |

## Quality Tactics

| Tactic | Implementation |
|--------|----------------|
| Idempotency | `Idempotency-Key` header with 24h TTL |

## Key Rules

1. **Never hand-edit generated artifacts** - They are overwritten by `materialize_arch.py`
2. **To change architecture** - Edit `selected.json`, then regenerate
3. **If verification fails** - Fix runtime code, not generated files
4. **After any change** - Always run `verify.py` and `pytest`

## API Endpoints

| Method | Path | Description |
|--------|------|-------------|
| GET | `/health` | Health check |
| POST | `/events` | Create a new event |
| GET | `/events/{event_id}` | Retrieve an event by ID |

## Files Structure

```
arch-demo/
├── architecture/
│   └── selected.json        # Source of truth
├── tools/
│   ├── materialize_arch.py  # Generates artifacts
│   └── verify.py            # Verifies compliance
├── interfaces/
│   └── events/
│       └── EventReceived.v1.schema.json
├── src/
│   ├── __init__.py
│   ├── app.py               # FastAPI app
│   ├── models.py            # Pydantic models
│   ├── database.py          # SQLite layer
│   └── queue.py             # Async queue
├── tests/
│   ├── __init__.py
│   └── test_app.py          # API tests
├── ARCHITECTURE.md          # Generated
├── CLAUDE.md                # Operating rules
└── REPORT.md                # This file
```
