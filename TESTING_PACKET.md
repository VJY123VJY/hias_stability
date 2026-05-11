# HIAS Testing & Validation Packet
**Target:** QA / Site Operations
**Scope:** Final Integration Validation

## Test Case 1: Canonical Flow Verification
- **Step:** `curl -X POST http://localhost:8000/event -H "Content-Type: application/json" -d "{\"device_id\": \"gate_01\", \"type\": \"FACE_SCAN\", \"authorized\": true}"`
- **Expected:** JSON response with `status: processed`, `relay: RELAY_TRIGGER_SUCCESS`, and a `trace_id`.
- **Validation:** Check `truth_store.jsonl` for the new entry.

## Test Case 2: Integrity Verification
- **Step:** `curl http://localhost:8000/truth/verify`
- **Expected:** `{"verified": true, "corrupted_indices": [], "total_events": N}`.

## Test Case 3: Corruption & Recovery Simulation
- **Step 1:** Manually edit `truth_store.jsonl` and change one character in a hash.
- **Step 2:** Run `curl http://localhost:8000/truth/verify`.
- **Expected:** `verified: false`.
- **Step 3:** Run `python recovery.py --repair`.
- **Step 4:** Run `curl http://localhost:8000/truth/verify`.
- **Expected:** `verified: true`.

## Test Case 4: Event Replay
- **Step:** Get `trace_id` from Test Case 1. Run `curl http://localhost:8000/truth/replay/{trace_id}`.
- **Expected:** List of events associated with that specific trace.

## Test Case 5: Field Relay Test
- **Step:** `curl http://localhost:8000/system/relay-test/gate_02`
- **Expected:** Physical/Simulated relay trigger with latency report.
