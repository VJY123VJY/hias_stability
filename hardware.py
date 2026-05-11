import time
import random
from typing import Tuple
from models import RelayState

class RelayController:
    def __init__(self, simulation_mode: bool = True):
        self.simulation_mode = simulation_mode

    def trigger_relay(self, device_id: str) -> Tuple[RelayState, float]:
        """
        Triggers the physical relay. 
        Returns (State, Latency in MS)
        """
        start_time = time.time()
        
        # Phase 3: RELAY_TRIGGER_REQUESTED
        print(f"[HARDWARE] {RelayState.REQUESTED} for {device_id}")
        
        try:
            if self.simulation_mode:
                # Simulate hardware latency (50ms - 200ms)
                latency = random.uniform(0.05, 0.2)
                time.sleep(latency)
                
                # Simulate occasional failure (1%)
                if random.random() < 0.01:
                    raise Exception("Hardware relay timed out")
                
                state = RelayState.SUCCESS
            else:
                # Actual GPIO logic would go here
                # Example: GPIO.output(RELAY_PIN, GPIO.HIGH)
                state = RelayState.SUCCESS
                
        except Exception as e:
            print(f"[HARDWARE ERROR] {e}")
            state = RelayState.FAILED
        
        end_time = time.time()
        latency_ms = (end_time - start_time) * 1000
        
        return state, round(latency_ms, 2)
