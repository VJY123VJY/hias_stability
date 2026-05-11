# HIAS Truth Layer Architecture

```mermaid
graph TD
    A[Device: Face/RFID] -->|POST /event| B[Controller Core]
    B --> C{Authorization Decision}
    C -->|Authorized| D[Relay Controller]
    D -->|RELAY_TRIGGER_REQUESTED| E[Physical Hardware]
    E -->|Success/Fail| D
    D -->|RELAY_TRIGGER_SUCCESS/FAILED| B
    B --> F[Truth Layer: Append Event]
    F -->|Hash Chaining| G[(truth_store.jsonl)]
    B --> H[SSE Manager]
    H -->|Broadcast| I[Dashboard UI]
    
    J[Admin/Op] -->|GET /truth/verify| K[Integrity Engine]
    K --> G
    J -->|python recovery.py| L[Recovery Engine]
    L --> G
```

## Component Breakdown
1. **Controller Core (`main.py`)**: The authoritative entry point for all events.
2. **Truth Layer (`truth_layer.py`)**: Handles immutable storage and cryptographic linking.
3. **Hardware (`hardware.py`)**: Interfaces with the relay pins and reports latency.
4. **SSE Manager (`sse_manager.py`)**: Provides real-time synchronization.
5. **Recovery (`recovery.py`)**: Tools for log repair and SOP management.
