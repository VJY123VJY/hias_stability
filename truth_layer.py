import hashlib
import json
import os
from datetime import datetime
from typing import List, Optional, Dict, Any
from models import TruthEvent, RelayState

TRUTH_LOG_FILE = "truth_store.jsonl"

class TruthLayer:
    def __init__(self, log_file: str = TRUTH_LOG_FILE):
        self.log_file = log_file
        self._ensure_log_exists()

    def _ensure_log_exists(self):
        if not os.path.exists(self.log_file):
            with open(self.log_file, "w") as f:
                pass

    def get_last_event(self) -> Optional[Dict]:
        if not os.path.exists(self.log_file) or os.path.getsize(self.log_file) == 0:
            return None
        
        with open(self.log_file, "rb") as f:
            try:
                f.seek(-2, os.SEEK_END)
                while f.read(1) != b"\n":
                    f.seek(-2, os.SEEK_CUR)
            except OSError:
                f.seek(0)
            last_line = f.readline().decode()
            return json.loads(last_line)

    def calculate_hash(self, event_data: Dict) -> str:
        # Exclude current_hash from the hash calculation
        data_to_hash = {k: v for k, v in event_data.items() if k != "current_hash"}
        event_string = json.dumps(data_to_hash, sort_keys=True)
        return hashlib.sha256(event_string.encode()).hexdigest()

    def append_event(self, event: TruthEvent) -> TruthEvent:
        last_event = self.get_last_event()
        event.previous_hash = last_event["current_hash"] if last_event else "0" * 64
        
        event_dict = event.dict()
        event_dict["timestamp"] = event.timestamp.isoformat()
        
        # Calculate current hash
        event.current_hash = self.calculate_hash(event_dict)
        event_dict["current_hash"] = event.current_hash
        
        with open(self.log_file, "a") as f:
            f.write(json.dumps(event_dict) + "\n")
        
        return event

    def verify_integrity(self) -> Dict[str, Any]:
        results = {
            "verified": True,
            "corrupted_indices": [],
            "total_events": 0,
            "error": None
        }
        
        expected_prev_hash = "0" * 64
        try:
            with open(self.log_file, "r") as f:
                for i, line in enumerate(f):
                    event = json.loads(line)
                    results["total_events"] += 1
                    
                    # Verify hash chain
                    if event["previous_hash"] != expected_prev_hash:
                        results["verified"] = False
                        results["corrupted_indices"].append(i)
                    
                    # Verify current hash
                    actual_hash = self.calculate_hash(event)
                    if event["current_hash"] != actual_hash:
                        results["verified"] = False
                        if i not in results["corrupted_indices"]:
                            results["corrupted_indices"].append(i)
                    
                    expected_prev_hash = event["current_hash"]
        except Exception as e:
            results["verified"] = False
            results["error"] = str(e)
            
        return results

    def replay_trace(self, trace_id: str) -> List[Dict]:
        events = []
        with open(self.log_file, "r") as f:
            for line in f:
                event = json.loads(line)
                if event["trace_id"] == trace_id:
                    events.append(event)
        return events
