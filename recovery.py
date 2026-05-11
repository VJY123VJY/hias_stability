import json
import os
import shutil
from datetime import datetime
from truth_layer import TruthLayer, TRUTH_LOG_FILE

class RecoveryEngine:
    def __init__(self, log_file: str = TRUTH_LOG_FILE):
        self.log_file = log_file
        self.truth = TruthLayer(log_file)

    def perform_integrity_repair(self):
        """
        Phase 4 & 5: Startup Integrity Check & Partial-Write Handling
        Isolates corrupted events and restores a valid hash chain.
        """
        print(f"[{datetime.utcnow()}] STARTING INTEGRITY RECOVERY...")
        
        backup_file = f"{self.log_file}.bak_{int(datetime.utcnow().timestamp())}"
        shutil.copy(self.log_file, backup_file)
        print(f"Backup created at {backup_file}")
        
        valid_events = []
        expected_prev_hash = "0" * 64
        
        corrupted_count = 0
        
        if not os.path.exists(self.log_file):
            return {"status": "no_log_found"}

        with open(self.log_file, "r") as f:
            for line in f:
                try:
                    event = json.loads(line)
                    # Recalculate hash to verify
                    actual_hash = self.truth.calculate_hash(event)
                    
                    if event["current_hash"] == actual_hash and event["previous_hash"] == expected_prev_hash:
                        valid_events.append(event)
                        expected_prev_hash = event["current_hash"]
                    else:
                        corrupted_count += 1
                        print(f"Corrupted event detected: {event.get('trace_id', 'N/A')}")
                except Exception:
                    corrupted_count += 1
                    continue
        
        # Rewrite the log file with valid events only
        with open(self.log_file, "w") as f:
            for event in valid_events:
                f.write(json.dumps(event) + "\n")
        
        print(f"RECOVERY COMPLETE. Validated {len(valid_events)} events. Removed {corrupted_count} corrupted entries.")
        return {
            "status": "repaired",
            "valid_events": len(valid_events),
            "corrupted_removed": corrupted_count
        }

    def get_recovery_sop(self) -> str:
        return """
# HIAS RECOVERY SOP (Standard Operating Procedure)

## 1. System Recovery Flow
If the system fails to start or reports Truth Layer Corruption:

1. Stop the Controller service:
   `CTRL + C` or `systemctl stop hias-controller`

2. Run the Integrity Repair tool:
   `python recovery.py --repair`

3. Verify log health:
   `curl http://localhost:8000/truth/verify`

4. Restart the service:
   `python main.py`

## 2. Emergency Restore
If logs are unrecoverable, clear the store (WARNING: DATA LOSS):
`del truth_store.jsonl` (Windows)
`rm truth_store.jsonl` (Linux)

## 3. Deployment Health Check
Run diagnostic test:
`curl http://localhost:8000/system/relay-test/gate_01`
"""

if __name__ == "__main__":
    import sys
    engine = RecoveryEngine()
    if "--repair" in sys.argv:
        engine.perform_integrity_repair()
    else:
        print(engine.get_recovery_sop())
