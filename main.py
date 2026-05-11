import uuid
import time
from datetime import datetime
from fastapi import FastAPI, Request, BackgroundTasks, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from sse_starlette.sse import EventSourceResponse

from models import TruthEvent, EventType, RelayState, SystemStatus
from truth_layer import TruthLayer
from hardware import RelayController
from sse_manager import sse_manager

app = FastAPI(title="HIAS Controller Core - Truth Layer")
truth = TruthLayer()
relay = RelayController()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

START_TIME = time.time()

@app.get("/health")
def health_check():
    # Phase 6: Field diagnosis in under 30 seconds
    return {"status": "healthy", "timestamp": datetime.utcnow().isoformat()}

@app.get("/system/status", response_model=SystemStatus)
def get_system_status():
    # Phase 6: Operational status
    integrity = truth.verify_integrity()
    last_event = truth.get_last_event()
    
    return SystemStatus(
        status="OPERATIONAL",
        uptime=time.time() - START_TIME,
        truth_integrity=integrity["verified"],
        last_event=datetime.fromisoformat(last_event["timestamp"]) if last_event else None,
        relay_ready=True
    )

@app.post("/event")
async def process_event(payload: dict, background_tasks: BackgroundTasks):
    """
    Phase 1: Canonical Event Pipeline
    Device -> Controller -> Decision -> Relay Attempt -> Truth Append -> SSE Broadcast -> UI
    """
    trace_id = str(uuid.uuid4())
    device_id = payload.get("device_id", "UNKNOWN")
    event_type = payload.get("type", EventType.FACE_SCAN)
    
    # 1. Decision Logic (Simplified for stabilization)
    authorized = payload.get("authorized", True) # In production, this calls the AI model
    
    relay_state = None
    latency = None
    
    # 2. Relay Attempt (If authorized)
    if authorized:
        relay_state, latency = relay.trigger_relay(device_id)
    
    # 3. Truth Append
    event = TruthEvent(
        event_id=str(uuid.uuid4()),
        trace_id=trace_id,
        event_type=event_type,
        device_id=device_id,
        payload=payload,
        relay_state=relay_state,
        relay_latency_ms=latency,
        previous_hash="", # Set by truth layer
        current_hash="",  # Set by truth layer
        signature="HIAS_SIG_VALID" # Placeholder for hardware signature
    )
    
    stored_event = truth.append_event(event)
    
    # 4. SSE Broadcast
    await sse_manager.broadcast(stored_event.dict())
    
    return {"status": "processed", "trace_id": trace_id, "relay": relay_state}

@app.get("/truth/stream")
async def truth_stream(request: Request):
    return EventSourceResponse(sse_manager.subscribe(request))

@app.get("/truth/verify")
def verify_truth():
    # Phase 4: Full hash-chain verification
    return truth.verify_integrity()

@app.get("/truth/replay/{trace_id}")
def replay_trace(trace_id: str):
    # Phase 7: Event Replay
    events = truth.replay_trace(trace_id)
    if not events:
        raise HTTPException(status_code=404, detail="Trace ID not found")
    return events

@app.get("/system/relay-test/{gate}")
async def test_relay(gate: str):
    # Phase 6: Field testing
    state, latency = relay.trigger_relay(gate)
    return {"gate": gate, "state": state, "latency_ms": latency}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
