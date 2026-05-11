# HIAS Truth Layer - Handover Packet
**Target Audience:** New Developers / System Controllers
**Date:** 2026-05-11
**Version:** 1.0 (Canonical Lock)

## 1. System Overview
The HIAS Truth Layer is a deterministic, immutable audit system for physical access control. It ensures that every hardware action (Relay Trigger) is preceded by a verified decision and succeeded by a permanent, hash-chained record.

## 2. Runtime Architecture
- **Framework:** FastAPI (Python 3.10+)
- **Storage:** JSONL-based Append-Only Store (`truth_store.jsonl`)
- **Communication:** SSE (Server-Sent Events) for UI synchronization
- **Hardware Interface:** Simulated/GPIO Relay Controller

## 3. Deployment Topology
- **Host:** Raspberry Pi / Controller Node
- **Port:** 8000 (Controller API)
- **Dependencies:** `fastapi`, `uvicorn`, `sse-starlette`, `pydantic`

## 4. Event Lifecycle (Canonical Pipeline)
1. **DEVICE:** Scans Face/RFID -> Sends POST `/event` to Controller.
2. **CONTROLLER:** Receives event, generates `trace_id`.
3. **DECISION:** Validates authorization (Internal logic).
4. **RELAY:** If authorized, triggers physical relay (Requested -> Success/Fail).
5. **TRUTH APPEND:** Appends immutable record with previous/current hash chain.
6. **SSE BROADCAST:** Pushes event to Dashboard in real-time.
7. **UI:** Updates logs and visual status.

## 5. Truth Layer Logic
- **Hash-Chaining:** Each event contains `previous_hash` and `current_hash`.
- **SHA-256:** Standard cryptographic hashing for integrity.
- **Verification:** `/truth/verify` scans the entire chain for consistency.

## 6. Relay Logic
- **States:** `RELAY_TRIGGER_REQUESTED`, `RELAY_TRIGGER_SUCCESS`, `RELAY_TRIGGER_FAILED`.
- **Latency:** Measured in milliseconds for audit performance monitoring.

## 7. COSEC Integration Notes
- COSEC events should be mapped to the `/event` endpoint with `device_id` and `type`.

## 8. Startup Procedure
```bash
python main.py
```

## 9. Shutdown Procedure
- Graceful stop: `CTRL + C`
- The system flushes current writes before exit.

## 10. Recovery SOP
1. Identify corruption via `/truth/verify`.
2. Run `python recovery.py --repair`.
3. Backup is automatically created as `.bak`.

## 11. Known Risks
- File system latency on low-end SD cards.
- Network disconnection during SSE broadcast (handled by 15s retry logic).

## 12. Known Limitations
- Single-threaded file writes (ensures order but limits high-concurrency throughput).
- No encryption on the local JSONL file (intended for sovereign local audit).

## 13. Pending Technical Debt
- Hardware signature verification (RSA-256) currently uses placeholders.
- Log rotation implementation for multi-year deployments.

## 14. Device Mapping
- `gate_01`: Main Entrance
- `gate_02`: Server Room
- `gate_03`: Lab Access

## 15. Port Usage
- `8000`: Primary Controller API
- `8001`: (Optional) Monitoring Dashboard

## 16. API Reference
- `POST /event`: Ingest new scan event.
- `GET /truth/verify`: Check system integrity.
- `GET /truth/replay/{trace_id}`: Reconstruct specific event history.
- `GET /health`: Basic uptime check.

## 17. Failure Cases
- **Hash Mismatch:** Caused by manual file editing or partial disk writes.
- **Relay Timeout:** Physical hardware failure.

## 18. FAQ for New Developers
- **Q:** How do I add a new event type?
- **A:** Update `models.py:EventType` and redeploy.

## 19. Common Debug Commands
- `tail -f truth_store.jsonl`
- `curl http://localhost:8000/system/status`

## 20. "What Breaks If..."
- **Storage fills up:** Writing fails; system enters safe-stop mode.
- **JSONL is corrupted:** Start-up integrity check will fail; requires `recovery.py`.
