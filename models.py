from pydantic import BaseModel, Field
from typing import Optional, List, Dict, Any
from datetime import datetime
from enum import Enum

class RelayState(str, Enum):
    REQUESTED = "RELAY_TRIGGER_REQUESTED"
    SUCCESS = "RELAY_TRIGGER_SUCCESS"
    FAILED = "RELAY_TRIGGER_FAILED"

class EventType(str, Enum):
    FACE_SCAN = "FACE_SCAN"
    RFID_SCAN = "RFID_SCAN"
    SYSTEM_BOOT = "SYSTEM_BOOT"
    RECOVERY_TRIGGER = "RECOVERY_TRIGGER"

class TruthEvent(BaseModel):
    event_id: str
    trace_id: str
    timestamp: datetime = Field(default_factory=datetime.utcnow)
    event_type: EventType
    device_id: str
    payload: Dict[str, Any]
    relay_state: Optional[RelayState] = None
    relay_latency_ms: Optional[float] = None
    previous_hash: str
    current_hash: str
    signature: str

class SystemStatus(BaseModel):
    status: str
    uptime: float
    truth_integrity: bool
    last_event: Optional[datetime]
    relay_ready: bool
