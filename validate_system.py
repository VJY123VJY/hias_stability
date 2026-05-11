import requests
import json
import time
import os
import subprocess

BASE_URL = "http://localhost:8000"

def log_test(name, result, detail=""):
    status = "PASS" if result else "FAIL"
    print(f"[{status}] {name}: {detail}")

def run_validation():
    print("--- HIAS FINAL INTEGRATION VALIDATION ---")
    
    # 1. Check Health
    try:
        resp = requests.get(f"{BASE_URL}/health")
        log_test("Health Check", resp.status_code == 200, resp.text)
    except Exception as e:
        log_test("Health Check", False, str(e))
        return

    # 2. Process Authorized Event
    payload = {"device_id": "gate_01", "type": "FACE_SCAN", "authorized": True}
    resp = requests.post(f"{BASE_URL}/event", json=payload)
    event_data = resp.json()
    trace_id = event_data.get("trace_id")
    log_test("Process Event", resp.status_code == 200, f"Trace ID: {trace_id}")

    # 3. Verify Truth
    resp = requests.get(f"{BASE_URL}/truth/verify")
    log_test("Truth Verification", resp.json().get("verified") == True)

    # 4. Replay Trace
    resp = requests.get(f"{BASE_URL}/truth/replay/{trace_id}")
    log_test("Trace Replay", len(resp.json()) > 0, f"Found {len(resp.json())} events")

    # 5. Corruption & Recovery Simulation
    print("\n--- SIMULATING CORRUPTION ---")
    with open("truth_store.jsonl", "r") as f:
        lines = f.readlines()
    
    # Corrupt the last line
    if lines:
        last_line = json.loads(lines[-1])
        last_line["current_hash"] = "corrupted_hash_value"
        lines[-1] = json.dumps(last_line) + "\n"
        
    with open("truth_store.jsonl", "w") as f:
        f.writelines(lines)
    
    # Verify should now fail
    resp = requests.get(f"{BASE_URL}/truth/verify")
    log_test("Verify Corrupted", resp.json().get("verified") == False)

    # Run Recovery
    print("Running recovery.py --repair...")
    subprocess.run(["python", "recovery.py", "--repair"])

    # Verify should now pass
    resp = requests.get(f"{BASE_URL}/truth/verify")
    log_test("Verify Recovered", resp.json().get("verified") == True)

    print("\n--- VALIDATION COMPLETE ---")

if __name__ == "__main__":
    # Start the server in the background
    server = subprocess.Popen(["python", "main.py"], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    time.sleep(3) # Wait for server to start
    
    try:
        run_validation()
    finally:
        server.terminate()
