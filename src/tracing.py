"""OpenTelemetry tracing - implements observability from architecture/selected.json.

Level 1 observability with traces, Phoenix local backend via OTLP HTTP.
Endpoint: http://localhost:6006/v1/traces
UI: http://localhost:6006
"""
from opentelemetry import trace
from phoenix.otel import register

PHOENIX_ENDPOINT = "http://localhost:6006/v1/traces"

# Global tracer provider
_tracer_provider = None
tracer: trace.Tracer = None


def setup_tracing(service_name: str = "events-api") -> trace.Tracer:
    """Initialize OpenTelemetry tracing with Phoenix OTEL registration."""
    global _tracer_provider

    # Use Phoenix's register function
    _tracer_provider = register(
        project_name="default",
        endpoint=PHOENIX_ENDPOINT
    )

    return trace.get_tracer(service_name)


def get_tracer() -> trace.Tracer:
    """Get the global tracer, initializing if needed."""
    global tracer
    if tracer is None:
        tracer = setup_tracing()
    return tracer
